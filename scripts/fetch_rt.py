"""국토교통부 연립다세대 매매 실거래가 API → data/rt/*.json

GitHub Actions에서 매일 실행된다. 인증키는 저장소 비밀값 MOLIT_API_KEY 로만 받는다.
- 최근 RECENT개월은 매일 새로 받아 덮어쓴다 (늦게 신고된 거래·해제 반영).
- 그보다 오래된 달은 기존 파일에 있던 것을 그대로 두고, KEEP개월이 지나면 버린다.
- 표준 라이브러리만 사용.
"""
import json, os, sys, time, concurrent.futures as cf, urllib.parse, urllib.request, xml.etree.ElementTree as ET
from datetime import date, datetime, timezone, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'rt')
URL = 'https://apis.data.go.kr/1613000/RTMSDataSvcRHTrade2/getRTMSDataSvcRHTrade2'
KEEP = int(os.environ.get('RT_KEEP_MONTHS', '12'))
RECENT = int(os.environ.get('RT_RECENT_MONTHS', '3'))
KEY = os.environ.get('MOLIT_API_KEY', '').strip()
KST = timezone(timedelta(hours=9))
WORKERS = int(os.environ.get('RT_WORKERS', '4'))  # 8개 동시 호출은 서버가 연결을 자주 끊어 4개로 줄임


def months_back(n):
    d = datetime.now(KST).date().replace(day=1)
    out = []
    for _ in range(n):
        out.append(f'{d.year}{d.month:02d}')
        d = (d - timedelta(days=1)).replace(day=1)
    return out


def call(code, ym, page):
    # 키는 Decoding 키든 Encoding 키든 받도록 한 번 풀어서 다시 인코딩한다
    key = urllib.parse.unquote(KEY)
    q = urllib.parse.urlencode({'serviceKey': key, 'LAWD_CD': code, 'DEAL_YMD': ym,
                                'pageNo': page, 'numOfRows': 1000})
    for t in range(4):
        try:
            with urllib.request.urlopen(f'{URL}?{q}', timeout=30) as r:
                return r.read()
        except Exception as e:  # 일시 오류는 잠깐 쉬고 다시
            err = e
            time.sleep(3 * (t + 1))
    raise err


def wait_for_api(code, ym):
    # 국토부 서버가 잠깐 응답하지 않는 때가 있어, 한 건이 받아질 때까지 5분 간격으로 최대 4번 기다린다
    for t in range(4):
        try:
            fetch(code, ym)
            return
        except Exception as e:
            print(f'국토부 서버 응답 확인 실패 ({t + 1}/4): {e}', flush=True)
            if t < 3:
                time.sleep(300)
    sys.exit('국토부 서버가 20분 넘게 응답하지 않습니다. 기존 자료는 그대로 둡니다.')


def txt(it, *names):
    for n in names:
        v = it.findtext(n)
        if v is not None and v.strip() != '':
            return v.strip()
    return ''


def num(s):
    try:
        return float(str(s).replace(',', '').strip())
    except ValueError:
        return None


def fetch(code, ym):
    rows, page = [], 1
    while True:
        root = ET.fromstring(call(code, ym, page))
        rc = txt(root, './/resultCode')
        if rc not in ('', '00', '000'):
            raise RuntimeError(f'{code} {ym}: {rc} {txt(root, ".//resultMsg")}')
        items = root.findall('.//item')
        for it in items:
            price = num(txt(it, 'dealAmount', '거래금액'))
            if price is None:
                continue
            area = num(txt(it, 'excluUseAr', '전용면적'))
            year = num(txt(it, 'buildYear', '건축년도'))
            cancel = txt(it, 'cdealType', '해제여부')
            gbn = txt(it, 'dealingGbn', '거래유형')
            rows.append([
                txt(it, 'umdNm', '법정동'),
                txt(it, 'jibun', '지번'),
                txt(it, 'mhouseNm', '연립다세대'),
                area,
                f"{int(num(txt(it, 'dealYear', '년'))):04d}{int(num(txt(it, 'dealMonth', '월'))):02d}",
                txt(it, 'dealDay', '일'),
                int(price),
                txt(it, 'floor', '층'),
                int(year) if year else None,
                1 if cancel.upper() == 'O' else 0,
                1 if '직거래' in gbn else 0,
            ])
        total = int(num(txt(root, './/totalCount')) or 0)
        if page * 1000 >= total or not items:
            return rows
        page += 1


def main():
    if not KEY:
        sys.exit('MOLIT_API_KEY 가 없습니다. 저장소 Settings → Secrets → Actions 에 등록하세요.')
    os.makedirs(OUT, exist_ok=True)
    meta = json.load(open(os.path.join(ROOT, 'scripts', 'lawd_codes.json'), encoding='utf-8'))
    full = meta['sido_full']
    keep = months_back(KEEP)
    first_run = not os.path.exists(os.path.join(OUT, 'index.json'))
    want = keep if first_run or os.environ.get('RT_FULL') == '1' else months_back(RECENT)
    regions, empty, errors = [], [], []
    olds = {}
    for code, sido, sgg in meta['codes']:
        path = os.path.join(OUT, f'{code}.json')
        old = {}
        if os.path.exists(path):
            for r in json.load(open(path, encoding='utf-8'))['rows']:
                old.setdefault(r[4], []).append(r)
        olds[code] = {ym: old.get(ym, []) for ym in keep}
    # 처음 보는 지역(코드가 새로 생겼거나 바뀐 곳)은 보관 기간 전체를 받는다
    fresh = {c for c, _, _ in meta['codes'] if not os.path.exists(os.path.join(OUT, f'{c}.json'))}
    jobs = [(c, ym) for c, _, _ in meta['codes'] for ym in (keep if c in fresh else want)]
    # 목록에서 빠진 옛 코드 파일은 지운다
    listed = {c for c, _, _ in meta['codes']}
    for fn in os.listdir(OUT):
        if fn.endswith('.json') and fn != 'index.json' and fn[:-5] not in listed:
            os.remove(os.path.join(OUT, fn))
    print(f'호출할 건수 {len(jobs)} (지역 {len(meta["codes"])} × {len(want)}개월)', flush=True)
    if jobs:
        wait_for_api(*jobs[0])
    done = ok = 0
    t0 = time.time()
    failed = []
    with cf.ThreadPoolExecutor(max_workers=WORKERS) as ex:
        futs = {ex.submit(fetch, c, ym): (c, ym) for c, ym in jobs}
        for fu in cf.as_completed(futs):
            c, ym = futs[fu]
            done += 1
            try:
                olds[c][ym] = fu.result()
                ok += 1
            except Exception as e:
                errors.append(f'{c} {ym}: {e}')
                failed.append((c, ym))
            if done == 30 and ok == 0:
                ex.shutdown(wait=False, cancel_futures=True)
                sys.exit('처음 30번 호출이 모두 실패했습니다. 인증키나 접속을 확인하세요:\n' + '\n'.join(errors[:5]))
            if done % 200 == 0 or done == len(jobs):
                print(f'  {done}/{len(jobs)} 완료 · 실패 {len(errors)} · {time.time()-t0:.0f}초', flush=True)
    # 끊긴 호출은 잠깐 쉬었다가 천천히 한 번 더 받는다
    if failed:
        print(f'실패한 {len(failed)}건 다시 받기', flush=True)
        time.sleep(30)
        errors = []
        with cf.ThreadPoolExecutor(max_workers=2) as ex:
            futs = {ex.submit(fetch, c, ym): (c, ym) for c, ym in failed}
            for fu in cf.as_completed(futs):
                c, ym = futs[fu]
                try:
                    olds[c][ym] = fu.result()
                except Exception as e:
                    errors.append(f'{c} {ym}: {e}')
        print(f'  다시 받은 뒤 남은 실패 {len(errors)}건', flush=True)
    for code, sido, sgg in meta['codes']:
        rows = [r for ym in keep for r in olds[code][ym]]
        n = len(rows)
        if n == 0:
            empty.append(f'{code} {sido} {sgg}')
        json.dump({'code': code, 'sido': full.get(sido, sido), 'sgg': sgg, 'rows': rows},
                  open(os.path.join(OUT, f'{code}.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        regions.append({'code': code, 'sido': full.get(sido, sido), 'sgg': sgg, 'n': n})
    calls = len(jobs)
    if len(errors) > len(meta['codes']):
        # 키 문제 등으로 거의 다 실패하면 기존 자료를 지키기 위해 index 를 건드리지 않는다
        sys.exit('API 오류가 너무 많습니다:\n' + '\n'.join(errors[:20]))
    idx = {'updated': datetime.now(KST).strftime('%Y-%m-%d %H:%M'), 'months': keep[::-1],
           'fields': ['동', '지번', '건물명', '전용면적', '계약년월', '계약일', '거래금액', '층', '건축년도', '해제', '직거래'],
           'regions': regions}
    json.dump(idx, open(os.path.join(OUT, 'index.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, separators=(',', ':'))
    print(f'호출 {calls}회, 지역 {len(regions)}곳, 거래 {sum(r["n"] for r in regions):,}건')
    if empty:
        print('거래 0건 지역 (코드가 바뀌었는지 확인):', ', '.join(empty))
    if errors:
        print(f'오류 {len(errors)}건:', *errors[:20], sep='\n  ')


if __name__ == '__main__':
    main()
