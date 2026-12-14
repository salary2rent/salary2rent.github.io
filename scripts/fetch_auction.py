"""온비드 공매 물건 공식 공개 API(공공데이터포털) → data/auction_sched/*.json

앞으로 2주 안에 입찰이 진행되는 주거용 건물(다세대·연립 위주) 공매 물건을 모아
시도별 파일로 저장한다. GitHub Actions에서 하루 한 번 실행한다.

- 출처: 한국자산관리공사_온비드 부동산 물건목록 조회서비스
  https://www.data.go.kr/data/15157207/openapi.do
- 인증키는 저장소 비밀값 MOLIT_API_KEY(공공데이터포털 일반 인증키)를 함께 쓴다.
  공공데이터포털에서 위 서비스 '활용신청'이 되어 있어야 한다.
- 법원경매정보(courtauction.go.kr)는 자동 조회를 막고 있어 수집하지 않는다.
- 실패하면 이전 자료를 지우지 않고 상태만 기록한다.
표준 라이브러리만 사용.
"""
import json, os, re, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'auction_sched')
BASE = 'https://apis.data.go.kr/B010003/OnbidRlstListSrvc2'
URLS = [BASE + '/getRlstCltrList2', BASE + '/getRlstCltrList', BASE + '/getOnbidRlstCltrList', BASE]
KEY = os.environ.get('MOLIT_API_KEY', '').strip()
KST = timezone(timedelta(hours=9))
DAYS = int(os.environ.get('AUC_DAYS', '14'))
ROWS = 100
MAX_PAGES = 60

SIDO = [('11', '서울', '서울'), ('41', '경기', '경기'), ('28', '인천', '인천'), ('26', '부산', '부산'),
        ('27', '대구', '대구'), ('29', '광주', '광주'), ('30', '대전', '대전'), ('31', '울산', '울산'),
        ('36', '세종', '세종'), ('51', '강원', '강원'), ('43', '충북', '충청북|충북'), ('44', '충남', '충청남|충남'),
        ('52', '전북', '전북|전라북'), ('46', '전남', '전남|전라남'), ('47', '경북', '경상북|경북'),
        ('48', '경남', '경상남|경남'), ('50', '제주', '제주')]
NOT = re.compile(r'아파트|오피스텔')


def call(url, page, a, b):
    key = urllib.parse.unquote(KEY)
    q = urllib.parse.urlencode({
        'serviceKey': key, 'pageNo': page, 'numOfRows': ROWS, 'resultType': 'json',
        'prptDivCd': '0007,0010,0005,0002,0003,0006,0008,0011,0013', 'pvctTrgtYn': 'N',
        'dspsMthodCd': '0001', 'cltrUsgMclsCtgrNm': '주거용건물',
        'bidPrdYmdStart': a, 'bidPrdYmdEnd': b})
    err = None
    for t in range(3):
        try:
            with urllib.request.urlopen(f'{url}?{q}', timeout=30) as r:
                return r.read().decode('utf-8', 'replace')
        except urllib.error.HTTPError as e:
            return e.read().decode('utf-8', 'replace')
        except Exception as e:
            err = e
            time.sleep(3 * (t + 1))
    raise err


def pick(d, *names):
    low = {k.lower(): v for k, v in d.items()}
    for n in names:
        v = low.get(n.lower())
        if v not in (None, ''):
            return v
    return ''


def num(s):
    try:
        return int(float(str(s).replace(',', '')))
    except (TypeError, ValueError):
        return None


def dt(s):
    s = re.sub(r'\D', '', str(s or ''))
    if len(s) >= 12:
        return f'{s[:4]}-{s[4:6]}-{s[6:8]} {s[8:10]}:{s[10:12]}'
    if len(s) >= 8:
        return f'{s[:4]}-{s[4:6]}-{s[6:8]}'
    return ''


def items_of(js):
    root = js.get('response', js)
    body = root.get('body') or {}
    items = body.get('items') or []
    if isinstance(items, dict):
        items = items.get('item') or []
    if isinstance(items, dict):
        items = [items]
    total = num(body.get('totalCount')) or 0
    head = root.get('header') or {}
    return items, total, head


def norm(it):
    name = str(pick(it, 'onbidCltrNm', 'cltrNm'))
    usg = ' '.join(str(pick(it, k)) for k in ('cltrUsgSclsCtgrNm', 'cltrUsgMclsCtgrNm')).strip()
    addr = str(pick(it, 'lctnAddr', 'lctnLdnmAddr', 'ldnmAdrs', 'lctnRdnmAddr', 'nmrdAdrs')) or name
    return {
        'name': name[:90], 'use': usg[:40], 'addr': addr[:90],
        'sd': str(pick(it, 'lctnSdnm', 'sdNm')) or addr.split(' ')[0],
        'sgg': str(pick(it, 'lctnSggnm', 'sggNm')), 'dong': str(pick(it, 'lctnEmdNm', 'emdNm')),
        'gam': num(pick(it, 'apslEvlAmt', 'apslAsesAvgAmt')),
        'low': num(pick(it, 'lowstBidPrc', 'minBidPrc')),
        'fail': num(pick(it, 'usbdNft', 'usbdCnt')) or 0,
        'start': dt(pick(it, 'bidBgngDt', 'bidPrdBgngDt', 'bidBgngDtm', 'pbctBegnDtm')),
        'end': dt(pick(it, 'bidClsDt', 'bidPrdEndDt', 'bidEndDt', 'bidClsDtm', 'pbctClsDtm')),
        'open': dt(pick(it, 'opbdDt', 'opbdDtm')),
        'bsq': str(pick(it, 'bldSqms', 'bldArea')), 'org': str(pick(it, 'orgNm', 'rqstOrgNm'))[:30],
        'prpt': str(pick(it, 'prptDivNm'))[:12], 'no': str(pick(it, 'onbidCltrNo', 'cltrMngNo')),
        'alc': str(pick(it, 'alcYn')),
        'x': {k: v for k, v in it.items() if v not in (None, '') and len(str(v)) < 60},
    }


def main():
    os.makedirs(OUT, exist_ok=True)
    now = datetime.now(KST)
    a, b = now.strftime('%Y%m%d'), (now + timedelta(days=DAYS)).strftime('%Y%m%d')
    idx_path = os.path.join(OUT, 'index.json')
    idx = {'regions': {}}
    status, raw, url, total = 'error: 인증키 없음', [], None, 0
    if KEY:
        for u in URLS:
            txt = ''
            try:
                txt = call(u, 1, a, b)
                js = json.loads(txt)
                if 'OpenAPI_ServiceResponse' in js:
                    h = js['OpenAPI_ServiceResponse'].get('cmmMsgHeader', {})
                    js = {'header': {'resultCode': 'E' + str(h.get('returnReasonCode', '')),
                                     'resultMsg': h.get('errMsg', '')}}
                items, total, head = items_of(js)
                code = str(head.get('resultCode', ''))
                print(u.rsplit('/', 1)[-1], '결과', code, head.get('resultMsg'), total)
                if code in ('00', '0', '000') or items:
                    url = u
                    if items:
                        print('  키:', sorted(items[0].keys()))
                    raw += items
                    break
                if code == 'E12' and 'need' in status:
                    continue  # 없는 주소: 앞에서 얻은 '활용신청 필요' 상태를 유지
                status = 'need_apply' if code == 'E30' else f"api: {code} {head.get('resultMsg', '')}"[:120]
                if code == 'E30':
                    status = 'need_apply: 공공데이터포털에서 온비드 부동산 물건목록 조회서비스 활용신청 필요'
                print('  응답:', re.sub(r'\s+', ' ', txt)[:300])
            except Exception as e:
                status = f'error: {type(e).__name__}'
                print(u.rsplit('/', 1)[-1], '오류', e, '|', re.sub(r'\s+', ' ', txt)[:200])
    if url:
        status = 'ok'
        p = 2
        while len(raw) < total and p <= MAX_PAGES:
            time.sleep(0.5)
            items, _, _ = items_of(json.loads(call(url, p, a, b)))
            if not items:
                break
            raw += items
            p += 1
        rows = []
        for it in raw:
            r = norm(it)
            text = r['use'] + ' ' + r['name']
            if r['alc'] == 'Y' or (NOT.search(text) and not re.search(r'다세대|연립|빌라', text)):
                continue
            rows.append(r)
        groups = {sd: [] for sd, _, _ in SIDO}
        for r in rows:
            for sd, short, pat in SIDO:
                if re.match(pat, r['sd']) or re.match(pat, r['addr']):
                    groups[sd].append(r)
                    break
        for sd, short, _ in SIDO:
            g = sorted(groups[sd], key=lambda x: (x['end'], x['sgg'], x['dong']))
            json.dump({'sido': sd, 'name': short, 'updated': now.isoformat(timespec='minutes'),
                       'from': dt(a), 'to': dt(b), 'items': g},
                      open(os.path.join(OUT, f'{sd}.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
            idx['regions'][sd] = {'name': short, 'count': len(g)}
        idx['updated'] = now.isoformat(timespec='minutes')
        print('저장', len(rows), '건 / 받은 것', len(raw))
    else:
        try:
            old = json.load(open(idx_path, encoding='utf-8'))
            if old.get('source') == 'onbid':
                idx['regions'] = old.get('regions', {})
                if old.get('updated'):
                    idx['updated'] = old['updated']
        except Exception:
            pass
    idx.update({'last_try': now.isoformat(timespec='minutes'), 'status': status, 'from': dt(a), 'to': dt(b),
                'source': 'onbid', 'order': [s for s, _, _ in SIDO]})
    json.dump(idx, open(idx_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('done', status)


if __name__ == '__main__':
    main()
