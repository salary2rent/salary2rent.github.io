"""대법원 법원경매정보(courtauction.go.kr) 공개 검색 → data/auction_sched/*.json

앞으로 2주 안에 매각기일이 잡힌 연립·다세대(공동주택 중 아파트 제외) 물건을
시도별로 모은다. GitHub Actions에서 하루 한 번 실행한다.

사이트에 부담을 주지 않도록:
- 한 번에 한 요청씩, 요청 사이 3~4초 쉰다.
- 차단 신호(403/429, ipcheck=false, 자동입력방지)가 보이면 바로 멈추고
  이전 자료를 그대로 둔다 (재시도하지 않는다).
- 실패한 시도는 이전 파일을 지우지 않는다.
표준 라이브러리만 사용.
"""
import json, os, random, re, sys, time, http.cookiejar, urllib.request, urllib.error
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'auction_sched')
BASE = 'https://www.courtauction.go.kr'
INIT = BASE + '/pgj/index.on?w2xPath=/pgj/ui/pgj100/PGJ151F00.xml&pgjId=151F00'
SEARCH = BASE + '/pgj/pgjsearch/searchControllerMain.on'
KST = timezone(timedelta(hours=9))
DAYS = int(os.environ.get('AUC_DAYS', '14'))
PAGE = 100
MAX_PAGES = 30
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'

SIDO = [('11', '서울'), ('41', '경기'), ('28', '인천'), ('26', '부산'), ('27', '대구'), ('29', '광주'),
        ('30', '대전'), ('31', '울산'), ('36', '세종'), ('51', '강원'), ('43', '충북'), ('44', '충남'),
        ('52', '전북'), ('46', '전남'), ('47', '경북'), ('48', '경남'), ('50', '제주')]
# 시도 코드는 사이트가 쓰는 값이 바뀔 수 있어 예전 코드도 함께 시도한다
ALT = {'51': ['42'], '52': ['45'], '29': ['12'], '46': ['12']}
APT = {'21201'}  # 아파트 소분류


class Blocked(Exception):
    pass


jar = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
last = [0.0]


def wait():
    d = last[0] + 3 + random.random() - time.time()
    if d > 0:
        time.sleep(d)
    last[0] = time.time()


def req(url, body=None):
    wait()
    h = {'User-Agent': UA, 'Accept-Language': 'ko-KR,ko;q=0.9'}
    data = None
    if body is None:
        h['Accept'] = 'text/html,application/xhtml+xml,*/*;q=0.8'
    if body is not None:
        data = json.dumps(body).encode()
        h.update({'Referer': INIT, 'Origin': BASE, 'Content-Type': 'application/json;charset=UTF-8', 'Accept': 'application/json',
                  'submissionid': 'mf_wfm_mainFrame_sbm_selectGdsDtlSrch', 'sc-userid': 'SYSTEM',
                  'X-Requested-With': 'XMLHttpRequest'})
    r = urllib.request.Request(url, data=data, headers=h, method='POST' if data else 'GET')
    try:
        with opener.open(r, timeout=30) as res:
            text = res.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        if e.code in (401, 403, 429):
            raise Blocked(f'http {e.code}')
        try:
            msg = e.read().decode('utf-8', 'replace')[:400]
        except Exception:
            msg = ''
        print('  HTTP', e.code, 'GET' if data is None else 'POST', url[:80], '|', msg)
        raise
    if body is None:
        return None
    try:
        js = json.loads(text)
    except ValueError:
        if re.search(r'captcha|자동입력|차단', text, re.I):
            raise Blocked('challenge page')
        raise RuntimeError('JSON이 아닌 응답: ' + text[:200])
    s = json.dumps(js, ensure_ascii=False)
    if re.search(r'"ipcheck"\s*:\s*false', s, re.I) or '자동입력' in s:
        raise Blocked('ipcheck')
    return js


def body(sd, page, a, b):
    return {
        'dma_pageInfo': {'pageNo': page, 'pageSize': PAGE, 'bfPageNo': '', 'startRowNo': '',
                         'totalCnt': '', 'totalYn': 'Y', 'groupTotalCount': ''},
        'dma_srchGdsDtlSrchInfo': {
            'rletDspslSpcCondCd': '', 'bidDvsCd': '', 'mvprpRletDvsCd': '00031R',
            'cortAuctnSrchCondCd': '0004601', 'rprsAdongSdCd': sd, 'rprsAdongSggCd': '',
            'rprsAdongEmdCd': '', 'rdnmSdCd': '', 'rdnmSggCd': '', 'rdnmNo': '',
            'mvprpDspslPlcAdongSdCd': '', 'mvprpDspslPlcAdongSggCd': '', 'mvprpDspslPlcAdongEmdCd': '',
            'rdDspslPlcAdongSdCd': '', 'rdDspslPlcAdongSggCd': '', 'rdDspslPlcAdongEmdCd': '',
            'cortOfcCd': '', 'jdbnCd': '', 'execrOfcDvsCd': '', 'lclDspslGdsLstUsgCd': '20000',
            'mclDspslGdsLstUsgCd': '21200', 'sclDspslGdsLstUsgCd': '', 'cortAuctnMbrsId': '',
            'aeeEvlAmtMin': '', 'aeeEvlAmtMax': '', 'lwsDspslPrcRateMin': '', 'lwsDspslPrcRateMax': '',
            'flbdNcntMin': '', 'flbdNcntMax': '', 'objctArDtsMin': '', 'objctArDtsMax': '',
            'mvprpArtclKndCd': '', 'mvprpArtclNm': '', 'mvprpAtchmPlcTypCd': '', 'notifyLoc': 'off',
            'lafjOrderBy': '', 'pgmId': 'PGJ151F01', 'csNo': '', 'cortStDvs': '2', 'statNum': 1,
            'bidBgngYmd': a, 'bidEndYmd': b, 'dspslDxdyYmd': '', 'fstDspslHm': '', 'scndDspslHm': '',
            'thrdDspslHm': '', 'fothDspslHm': '', 'dspslPlcNm': '', 'lwsDspslPrcMin': '',
            'lwsDspslPrcMax': '', 'grbxTypCd': '', 'gdsVendNm': '', 'fuelKndCd': '', 'carMdyrMax': '',
            'carMdyrMin': '', 'carMdlNm': '', 'sideDvsCd': ''}}


def clean(s):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', str(s or ''))).strip()


def num(s):
    try:
        return int(float(str(s).replace(',', '')))
    except (TypeError, ValueError):
        return None


def ymd(s):
    s = re.sub(r'\D', '', str(s or ''))
    return f'{s[:4]}-{s[4:6]}-{s[6:8]}' if len(s) >= 8 else ''


def row(r):
    if str(r.get('sclsUtilCd') or '') in APT:
        return None
    gam, low = num(r.get('gamevalAmt')), num(r.get('minmaePrice'))
    bld = clean(r.get('buldList')) or clean(r.get('pjbBuldList'))
    if '아파트' in bld and not re.search(r'다세대|연립|빌라', bld):
        return None
    addr = ' '.join(x for x in [clean(r.get('hjguSigu')), clean(r.get('hjguDong')), clean(r.get('hjguRd')),
                                clean(r.get('daepyoLotno')), clean(r.get('buldNm'))] if x)
    return {
        'd': ymd(r.get('maeGiil')),
        'court': clean(r.get('jiwonNm')),
        'dept': clean(r.get('jpDeptNm')),
        'case': clean(r.get('srnSaNo')) or clean(r.get('printCsNo')),
        'no': clean(r.get('maemulSer') or r.get('mokmulSer')),
        'sgg': clean(r.get('hjguSigu')),
        'dong': clean(r.get('hjguDong')),
        'addr': addr or clean(r.get('printSt')),
        'bld': bld[:80],
        'area': clean(r.get('areaList'))[:60],
        'gam': gam, 'low': low,
        'fail': num(r.get('yuchalCnt')) or 0,
        'use': str(r.get('sclsUtilCd') or ''),
        'note': clean(r.get('mulBigo'))[:120],
        'id': clean(r.get('docid')),
    }


def fetch_sido(sd, a, b):
    items, seen, total = [], set(), None
    for p in range(1, MAX_PAGES + 1):
        js = req(SEARCH, body(sd, p, a, b))
        data = (js or {}).get('data') or {}
        lst = data.get('dlt_srchResult') or []
        if total is None:
            total = num((data.get('dma_pageInfo') or {}).get('totalCnt')) or 0
            if os.environ.get('AUC_DEBUG') and lst:
                print('  키:', sorted(lst[0].keys()))
                from collections import Counter
                print('  용도:', Counter((str(r.get('sclsUtilCd')), clean(r.get('buldList'))[:12]) for r in lst).most_common(12))
            if not lst:
                print('  응답:', json.dumps(js, ensure_ascii=False)[:300])
        for r in lst:
            it = row(r)
            if not it:
                continue
            k = it['id'] or (it['court'], it['case'], it['no'])
            if k in seen:
                continue
            seen.add(k)
            items.append(it)
        if not lst or p * PAGE >= total:
            break
    return items, total


def main():
    os.makedirs(OUT, exist_ok=True)
    now = datetime.now(KST)
    a, b = now.strftime('%Y%m%d'), (now + timedelta(days=DAYS)).strftime('%Y%m%d')
    idx_path = os.path.join(OUT, 'index.json')
    try:
        idx = json.load(open(idx_path, encoding='utf-8'))
    except Exception:
        idx = {'regions': {}}
    idx.setdefault('regions', {})
    status, ok = 'ok', 0
    try:
        for u in (BASE + '/', BASE + '/pgj/index.on', INIT):
            try:
                req(u)
                print('  열기 성공', u, len(jar))
            except Blocked:
                raise
            except Exception as e:
                print('  열기 실패', u, e)
        for sd, name in SIDO:
            got = None
            for code in [sd] + ALT.get(sd, []):
                try:
                    items, total = fetch_sido(code, a, b)
                except Blocked:
                    raise
                except Exception as e:
                    print(name, code, '오류', e)
                    continue
                if total or items:
                    got = items
                    break
                got = items
            if got is None:
                continue
            got.sort(key=lambda x: (x['d'], x['sgg'], x['dong']))
            json.dump({'sido': sd, 'name': name, 'updated': now.isoformat(timespec='minutes'),
                       'from': ymd(a), 'to': ymd(b), 'items': got},
                      open(os.path.join(OUT, f'{sd}.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
            idx['regions'][sd] = {'name': name, 'count': len(got), 'updated': now.isoformat(timespec='minutes')}
            ok += 1
            print(name, len(got))
    except Blocked as e:
        status = f'blocked: {e}'
        print('사이트가 자동 조회를 막았습니다. 이전 자료를 그대로 둡니다.', e)
    except Exception as e:
        status = f'error: {type(e).__name__}: {e}'[:200]
        print('수집 오류', e)
    idx.update({'last_try': now.isoformat(timespec='minutes'), 'status': status, 'from': ymd(a), 'to': ymd(b),
                'order': [s for s, _ in SIDO]})
    if ok:
        idx['updated'] = now.isoformat(timespec='minutes')
    json.dump(idx, open(idx_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('done', ok, status)


if __name__ == '__main__':
    main()
