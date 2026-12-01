#!/usr/bin/env python3
"""간추린 뉴스 사이트 빌드: news/YYYY-MM-DD/{body.txt,meta.json,thumb.jpg} -> HTML."""
import json, os, re, html, datetime

SITE = "https://salary2rent.github.io"
ROOT = os.path.dirname(os.path.abspath(__file__))
NEWS = os.path.join(ROOT, "news")
DOW = "월화수목금토일"

CSS = """
*{box-sizing:border-box}
body{margin:0;background:#f4efe4;color:#14213a;font-family:'Noto Sans KR',-apple-system,'Apple SD Gothic Neo','Malgun Gothic',sans-serif;line-height:1.7;word-break:keep-all;-webkit-text-size-adjust:100%}
a{color:#c2441a}
.top{background:#14213a;color:#fff;text-align:center;padding:28px 16px 22px}
.top a{color:inherit;text-decoration:none}
.sun{display:block;margin:0 auto}
.kick{margin-top:10px;font-size:13px;letter-spacing:6px;font-weight:700;color:#f08a5d}
.brand{margin-top:6px;font-size:30px;font-weight:900;letter-spacing:-0.5px}
.tag{margin-top:4px;font-size:14px;color:#c9cfdb}
main{max-width:760px;margin:0 auto;padding:20px 16px 60px}
.date{font-size:14px;color:#6b7386;font-weight:700;letter-spacing:1px}
h1{font-size:26px;line-height:1.35;margin:6px 0 16px}
.hero{width:100%;height:auto;border-radius:10px;display:block;margin:0 0 18px}
.intro{color:#3b4660;margin:0 0 8px}
.sec{margin-top:30px;padding:10px 14px;border-radius:8px;background:#14213a;color:#fff;font-size:20px;font-weight:900}
.item{background:#fff;border-radius:10px;padding:16px 18px;margin-top:12px;box-shadow:0 1px 0 rgba(20,33,58,.08)}
.item h3{margin:0 0 8px;font-size:18px;line-height:1.4}
.item ul{margin:0;padding-left:18px}
.item li{margin:3px 0}
.src{margin-top:8px;font-size:13px;color:#6b7386}
.src a{color:#6b7386}
.plain{margin:6px 0 0 0;padding-left:18px}
.note{margin-top:28px;font-size:13px;color:#6b7386}
.auc{margin-top:30px;background:#fff;border-radius:10px;padding:16px 18px;border-top:4px solid #e2572b}
.auc h2{margin:0;font-size:18px}
.auc .sub{font-size:13px;color:#6b7386;margin:2px 0 12px}
.auc .grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
.auc .grp b{display:block;font-size:15px;margin-bottom:6px}
.auc .row{font-size:13px;color:#3b4660;margin:6px 0 2px;display:flex;justify-content:space-between}
.auc .row strong{color:#14213a;font-size:15px}
.auc .bar{height:8px;border-radius:4px;background:#eee7d8;overflow:hidden}
.auc .bar i{display:block;height:100%;background:#1f5bc4;border-radius:4px}
.auc .prev{font-size:12px;color:#8a8f9c}
.auc h3{font-size:15px;margin:20px 0 4px;padding-top:12px;border-top:1px solid #eee7d8}
.auc .item2{margin:8px 0;font-size:14px;color:#3b4660}
.auc .item2 b{color:#14213a;display:block}
.auc .note{margin-top:12px;font-size:14px;color:#3b4660}
.auc .src{margin-top:6px}
@media(max-width:420px){.auc .grid{grid-template-columns:minmax(0,1fr)}}
.nums{margin:16px 0 6px;background:#fff;border-radius:10px;padding:14px 16px;border-top:4px solid #14213a}
.nums h2{margin:0 0 6px;font-size:17px}
.nums table{width:100%;border-collapse:collapse;font-size:15px}
.nums td{padding:8px 4px;border-bottom:1px solid #eee7d8;vertical-align:baseline}
.nums tr:last-child td{border-bottom:0}
.nums .k{color:#3b4660}
.nums .k{width:46%}
.nums .v{text-align:right;font-weight:900;color:#14213a;font-size:16px}
.nums .c{display:block;font-size:12px;font-weight:700}
.nums .up{color:#c2441a}.nums .dn{color:#1f5bc4}.nums .eq{color:#8a8f9c}
.nums .a{display:block;font-size:12px;color:#8a8f9c;font-weight:400}
.nums .s{font-size:12px;color:#8a8f9c;margin-top:6px}
.nums .s a{color:#8a8f9c}
.tlist{margin-top:14px}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0}
.chips a{background:#fff;border:1px solid #e2dccd;border-radius:999px;padding:6px 14px;text-decoration:none;color:#14213a;font-size:14px;font-weight:700}
.chips a b{color:#c2441a;margin-left:4px}
.chips a.on{background:#14213a;color:#fff;border-color:#14213a}
.item .meta{font-size:13px;color:#6b7386;margin-bottom:4px}
.item .meta a{color:#6b7386}
.topcard{display:block;background:#fff;border-radius:10px;padding:14px 16px;margin-top:10px;text-decoration:none;color:#14213a}
.topcard b{font-size:17px}
.topcard span{display:block;font-size:13px;color:#6b7386;margin-top:2px}
.arch{margin-top:40px}
.arch h2{font-size:18px;margin:0 0 8px}
.arch a{display:block;padding:10px 0;border-bottom:1px solid #e2dccd;color:#14213a;text-decoration:none}
.arch a span{color:#6b7386;font-size:13px;margin-right:8px}
footer{text-align:center;font-size:12px;color:#8a8f9c;padding:24px 16px 40px}
nav.nav{background:#1b2a47;text-align:center;padding:8px 16px;font-size:14px}
nav.nav a{color:#f4c98a;text-decoration:none;margin:0 8px;font-weight:700;white-space:nowrap;display:inline-block}
.more{display:inline-block;margin-top:12px;font-size:14px;font-weight:700}
.chart{background:#fff;border-radius:10px;padding:14px 14px 8px;margin-top:14px}
.chart h2{font-size:17px;margin:0 0 2px}
.chart .sub{font-size:13px;color:#6b7386;margin:0 0 6px}
.chart svg{width:100%;max-width:620px;height:auto;display:block;margin:0 auto}
.legend{font-size:13px;color:#3b4660;margin:4px 0 0}
.legend i{display:inline-block;width:14px;height:4px;border-radius:2px;vertical-align:middle;margin:0 6px 0 12px}
.tbl{overflow-x:auto;margin-top:14px;background:#fff;border-radius:10px}
.tbl table{border-collapse:collapse;width:100%;font-size:14px;white-space:nowrap}
.tbl th,.tbl td{padding:8px 10px;text-align:right;border-bottom:1px solid #eee7d8}
.tbl th:first-child,.tbl td:first-child{text-align:left}
.tbl thead th{background:#14213a;color:#fff;font-weight:700}
.tbl tbody tr:first-child td{font-weight:700}
.srcs{font-size:13px;color:#6b7386;margin-top:14px}
mark.k{background:linear-gradient(transparent 52%,#ffe08a 52%);color:inherit;font-weight:700;padding:0 1px;white-space:nowrap}
.sch{margin-top:12px;background:#fff;border-radius:10px;overflow:hidden;box-shadow:0 1px 0 rgba(20,33,58,.08)}
.sch .d{display:flex;gap:14px;padding:12px 14px;border-bottom:1px solid #eee7d8}
.sch .d:last-child{border-bottom:0}
.sch .d.today{background:#fff6ec}
.sch .dt{flex:none;width:54px;text-align:center;border-radius:8px;background:#eef0f5;padding:6px 0 5px;align-self:flex-start}
.sch .today .dt{background:#e2572b;color:#fff}
.sch .dt b{display:block;font-size:22px;line-height:1.1;font-weight:900}
.sch .dt small{display:block;font-size:12px;font-weight:700;opacity:.75}
.sch .dt em{display:block;font-style:normal;font-size:11px;font-weight:900;margin-top:1px}
.sch .ev{flex:1;min-width:0}
.sch .e{font-size:15px;line-height:1.5;padding:3px 0;color:#14213a}
.sch .t{display:inline-block;font-size:12px;font-weight:700;color:#3b4660;background:#eef0f5;border-radius:4px;padding:0 6px;margin-right:6px}
.sch .us{display:inline-block;font-size:11px;font-weight:900;color:#fff;background:#1f5bc4;border-radius:4px;padding:0 5px;margin-right:6px;vertical-align:1px}
.sch .past{opacity:.5}
.srcs a{color:#6b7386}
"""

# 방문 통계: GoatCounter 사이트 코드 (예: "salary2rent"). 비워 두면 통계 코드를 넣지 않음
GOATCOUNTER = "salary2rent"

# 검색엔진 소유 확인용 meta 태그 (예: ["naver-site-verification", "코드"])
VERIFY = [["naver-site-verification", "87fc284e38eb2542f8fc1d98085621a197d59d9b"]]

SUN = '<svg class="sun" width="160" height="28" viewBox="0 0 320 54" aria-hidden="true"><circle cx="160" cy="52" r="50" fill="#e2572b"></circle><rect x="0" y="50" width="320" height="4" fill="#f4efe4"></rect></svg>'


def esc(s):
    return html.escape(s, quote=True)


def label(d):
    dt = datetime.date.fromisoformat(d)
    return f"{dt.year}. {dt.month}. {dt.day} ({DOW[dt.weekday()]})"


SCH_RE = re.compile(r"^(\d{1,2})월\s*(\d{1,2})일?(?:\s*~\s*(\d{1,2})일)?\s*(?:\(([월화수목금토일])\))?\s*(\(현지시간\))?\s*(.+)$")
TIME_RE = re.compile(r"^((?:오전|오후|낮|밤|새벽)?\s*\d{1,2}시(?:\s*\d{1,2}분|\s*반)?(?:\(한국시간\))?)\s+(.+)$")


def sched_html(lines, day=None):
    """다음 일정 '· 12월 1일(화) 이벤트, 이벤트' 줄들을 날짜별 카드로. 해석 못 하면 None."""
    base = datetime.date.fromisoformat(day) if day else datetime.date.today()
    groups = {}
    for l in lines:
        m = SCH_RE.match(l)
        if not m:
            return None
        mo, d1, d2, _, us_all, rest = m.groups()
        yr = base.year + (1 if int(mo) < base.month - 6 else 0)
        try:
            dt = datetime.date(yr, int(mo), int(d1))
        except ValueError:
            return None
        key = (dt, d2)
        evs = groups.setdefault(key, [])
        for e in [x.strip() for x in rest.split(",") if x.strip()]:
            us = bool(us_all) or "(현지시간)" in e
            e = e.replace("(현지시간)", "").strip()
            if us and e.startswith("미국 "):
                e = e[3:].strip()
            t = None
            tm = TIME_RE.match(e)
            if tm:
                t, e = tm.group(1).strip(), tm.group(2).strip()
            evs.append((t, e, us))
    out = []
    for (dt, d2), evs in sorted(groups.items(), key=lambda kv: kv[0][0]):
        cls = "d today" if dt == base else ("d past" if dt < base else "d")
        num = f"{dt.day}~{d2}" if d2 else str(dt.day)
        size = ' style="font-size:17px"' if d2 else ""
        dow = "" if d2 else DOW[dt.weekday()]
        tag = "<em>오늘</em>" if dt == base else ""
        items = "".join(
            f'<div class="e">{"<span class=us>미국</span>" if us else ""}{f"<span class=t>{esc(t)}</span>" if t else ""}{esc(e)}</div>'
            for t, e, us in evs)
        out.append(f'<div class="{cls}"><div class="dt"><small>{dt.month}월</small><b{size}>{num}</b><small>{dow}</small>{tag}</div><div class="ev">{items}</div></div>')
    return '<div class="sch">' + "".join(out) + "</div>"


# 요약 줄 속 핵심 숫자(금액·비율·건수)에 형광펜 표시. 날짜(월·일·년)는 제외
_N = r"\d[\d,]*(?:\.\d+)?"
_B = r"(?:조|억|만|천)"
_U = r"(?:%p|%|원|달러|엔|포인트|가구|세대|건|명|배|세|bp)"
_A = rf"{_N}{_B}?(?:\s?{_N}{_B})*(?:\s?{_N})?"
HL_RE = re.compile(
    rf"(?<![\d.,])(?:(?:연\s?)?{_A}(?:\s?~\s?{_A})?\s?{_U}"
    rf"|(?:연\s?)?{_N}{_B}(?:\s?{_N}{_B})*(?![\d가-힣])"
    rf"|\d{{1,3}}(?:,\d{{3}})+\.\d+)")

def hl(text):
    return HL_RE.sub(lambda m: f'<mark class="k">{m.group(0)}</mark>', esc(text))


def body_html(text, day=None):
    out, item, bullets = [], None, []
    lines = [l.rstrip() for l in text.replace("\r\n", "\n").split("\n")]
    in_sec_hdr = False
    intro = []
    started = False

    def flush():
        nonlocal item, bullets
        if item is not None:
            lis = "".join(f"<li>{hl(b)}</li>" for b in bullets["li"])
            srcs = "".join(bullets["src"])
            out.append(f'<div class="item"><h3>{esc(item)}</h3>{"<ul>"+lis+"</ul>" if lis else ""}{srcs}</div>')
        item = None
        bullets = {"li": [], "src": []}

    bullets = {"li": [], "src": []}
    plain = []
    cur = [""]

    def plain_html(ps):
        if "일정" in cur[0]:
            h = sched_html(ps, day)
            if h:
                return h
        return '<ul class="plain">' + "".join(f"<li>{esc(p)}</li>" for p in ps) + "</ul>"
    for l in lines:
        if not l.strip() or re.fullmatch(r"\[사진\d+\]", l.strip()):
            continue
        if set(l.strip()) == {"━"}:
            started = True
            in_sec_hdr = not in_sec_hdr
            continue
        if not started:
            intro.append(l.strip())
            continue
        if in_sec_hdr:
            flush()
            if plain:
                out.append(plain_html(plain))
                plain = []
            cur[0] = l.strip()
            out.append(f'<div class="sec">{esc(l.strip())}</div>')
            continue
        m = re.match(r"^\d+\.\s+(.*)", l.strip())
        if m:
            flush()
            item = m.group(1)
            continue
        if l.strip().startswith("출처:"):
            rest = l.strip()[3:].strip()
            mm = re.match(r"(.*?)\s*(https?://\S+)$", rest)
            if mm:
                bullets["src"].append(f'<div class="src">출처: <a href="{esc(mm.group(2))}" rel="nofollow noopener" target="_blank">{esc(mm.group(1) or mm.group(2))}</a></div>')
            else:
                bullets["src"].append(f'<div class="src">출처: {esc(rest)}</div>')
            continue
        if l.strip().startswith("·"):
            t = l.strip()[1:].strip()
            (bullets["li"] if item is not None else plain).append(t)
            continue
        # 마지막 안내 문구 등
        flush()
        if plain:
            out.append(plain_html(plain))
            plain = []
        out.append(f'<p class="note">{esc(l.strip())}</p>')
    flush()
    if plain:
        out.append(plain_html(plain))
    intro_html = "".join(f'<p class="intro">{esc(i)}</p>' for i in intro)
    return intro_html, "".join(out)


def load_auction():
    p = os.path.join(ROOT, "data", "auction.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else []


def auction_box(day, reports, more=True):
    cands = [r for r in reports if r["published"] <= day]
    if not cands:
        return ""
    r = max(cands, key=lambda x: x["published"])
    y, m = r["month"].split("-")

    def chg(now, prev, unit="%p"):
        d = round(now - prev, 1)
        return f"{'+' if d > 0 else ''}{d}{unit}"

    def bar(v, color="#1f5bc4"):
        return f'<div class="bar"><i style="width:{min(v,100)}%;background:{color}"></i></div>'

    def grp(name, g):
        rows = (f'<div class="row"><span>낙찰률</span><strong>{g["rate"]}%</strong></div>{bar(g["rate"])}'
                f'<div class="prev">전월 {g["rate_prev"]}% ({chg(g["rate"], g["rate_prev"])})</div>'
                f'<div class="row"><span>낙찰가율</span><strong>{g["ratio"]}%</strong></div>{bar(g["ratio"], "#e2572b")}'
                f'<div class="prev">전월 {g["ratio_prev"]}% ({chg(g["ratio"], g["ratio_prev"])})</div>')
        if "bidders" in g:
            rows += f'<div class="row"><span>평균 응찰자</span><strong>{g["bidders"]}명</strong></div><div class="prev">전월 {g["bidders_prev"]}명</div>'
        sold = round(g["count"] * g["rate"] / 100)
        rows += (f'<div class="row"><span>진행 건수</span><strong>{g["count"]:,}건</strong></div>'
                 f'<div class="row"><span>낙찰 건수</span><strong>약 {sold:,}건</strong></div><div class="prev">진행 건수 × 낙찰률로 계산</div>')
        return f'<div class="grp"><b>{name} 아파트</b>{rows}</div>'

    html_ = (f'<div class="auc"><h2>🔨 이달의 경매 지표</h2><div class="sub">{esc(r["source"])} 등 · {y}년 {int(m)}월 기준 · '
             f'{int(r["published"][5:7])}월 {int(r["published"][8:])}일 발표</div>'
             f'<div class="grid">{grp("전국", r["national"])}{grp("서울", r["seoul"])}</div>')

    if r.get("regions"):
        rows = "".join(f'<div class="row"><span>{esc(x["name"])}</span><strong>{x["ratio"]}%</strong></div>{bar(x["ratio"], "#e2572b")}'
                       f'<div class="prev">전월 {x["prev"]}% ({chg(x["ratio"], x["prev"])})</div>' for x in r["regions"])
        html_ += f'<h3>지역별 아파트 낙찰가율</h3>{rows}'
    if r.get("bands"):
        rows = "".join(f'<div class="row"><span>{esc(x["name"])}</span><strong>낙찰가율 {x["ratio"]}% · 낙찰률 {x["rate"]}%</strong></div>' for x in r["bands"])
        html_ += f'<h3>가격대별 (서울 아파트)</h3>{rows}'
    if r.get("types"):
        rows = ""
        for x in r["types"]:
            detail = f'진행 {x["count"]:,}건'
            if "rate" in x:
                detail += f' · 낙찰률 {x["rate"]}% ({chg(x["rate"], x["rate_prev"])}) · 낙찰가율 {x["ratio"]}% ({chg(x["ratio"], x["ratio_prev"])})'
            rows += f'<div class="item2"><b>{esc(x["name"])}</b><div>{detail}</div><div class="prev">{esc(x.get("memo",""))}</div></div>'
        html_ += f'<h3>용도별</h3>{rows}'
    if r.get("filings"):
        f = r["filings"]
        html_ += (f'<h3>선행지표: 새로 경매에 들어가는 물건</h3>'
                  f'<div class="row"><span>{esc(f["label"])}</span><strong>{f["now"]:,}건</strong></div><div class="prev">전월 {f["prev"]:,}건 · 몇 달 뒤 경매 물건으로 나와요</div>'
                  f'<div class="row"><span>{esc(f["sold_label"])}</span><strong>{f["sold"]:,}건</strong></div><div class="prev">전월 {f["sold_prev"]:,}건 · 출처 {esc(f["source"])}</div>')
    if r.get("picks"):
        rows = "".join(f'<div class="item2"><b>{esc(x["tag"])}</b><div>{esc(x["text"])}</div></div>' for x in r["picks"])
        html_ += f'<h3>이달의 물건</h3>{rows}'
    links = " · ".join(f'<a href="{esc(u)}" rel="nofollow noopener" target="_blank">{esc(n)}</a>' for n, u in r.get("links", []))
    html_ += (f'<div class="note">{esc(r.get("note",""))}</div><div class="src">출처: {links}</div>'
              + ('<a class="more" href="/auction/">월별 낙찰가율·낙찰률 추이 보기 →</a>' if more else '') + '</div>')
    return html_


def load_history():
    """월별 기본 지표: data/auction_history.json(과거) + data/auction.json(최근). 같은 달은 auction.json 우선."""
    p = os.path.join(ROOT, "data", "auction_history.json")
    hist = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else []
    by = {h["month"]: h for h in hist}
    for r in load_auction():
        by[r["month"]] = r
    return [by[k] for k in sorted(by)]


def line_chart(months, series, unit="%", labels=None):
    """series: [(이름, 색, [값 또는 None])] -> 반응형 SVG 꺾은선."""
    W, H, L, R, T, B = 560, 280, 46, 74, 14, 34
    vals = [v for _, _, vs in series for v in vs if v is not None]
    if not vals:
        return ""
    lo, hi = min(vals), max(vals)
    pad = max((hi - lo) * 0.15, 1 if hi - lo >= 2 or abs(hi) >= 50 else 0.1)
    lo, hi = lo - pad, hi + pad
    tick = (lambda v: f"{v:,.0f}") if hi - lo >= 4 else (lambda v: f"{v:.2f}")
    L = max(L, 9 * max(len(tick(lo)), len(tick(hi))) + 8)
    lastlab = [f"{v:,}" if abs(v) >= 1000 else str(v) for _, _, vs in series for v in vs[-1:] if v is not None]
    R = max(R, 10 * max((len(x) + len(unit) for x in lastlab), default=0) + 16)
    n = len(months)
    x = lambda i: L + (W - L - R) * (i / (n - 1) if n > 1 else 0.5)
    y = lambda v: T + (H - T - B) * (1 - (v - lo) / (hi - lo))
    g = []
    for k in range(5):
        v = lo + (hi - lo) * k / 4
        g.append(f'<line x1="{L}" x2="{W-R}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="#eee7d8"/>'
                 f'<text x="{L-6}" y="{y(v)+4:.1f}" text-anchor="end" font-size="15" fill="#8a8f9c">{tick(v)}</text>')
    step = 1 if n <= 6 else (2 if n <= 12 else 3)
    for i, m in enumerate(months):
        if i % step == 0 or i == n - 1:
            if labels:
                lab = labels[i]
            else:
                yy, mm = m.split("-")
                lab = f"{int(mm)}월" if mm != "01" and i else f"{yy[2:]}.{int(mm)}월"
            g.append(f'<text x="{x(i):.1f}" y="{H-8}" text-anchor="middle" font-size="15" fill="#6b7386">{lab}</text>')
    for name, color, vs in series:
        pts = [(x(i), y(v)) for i, v in enumerate(vs) if v is not None]
        # 빈 달은 선을 끊지 않고 이어 그림
        if len(pts) > 1:
            g.append(f'<polyline fill="none" stroke="{color}" stroke-width="3" stroke-linejoin="round" points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in pts)}"/>')
        for a, b in pts:
            g.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="3.5" fill="{color}"/>')
        last = [v for v in vs if v is not None]
        if last:
            a, b = pts[-1]
            lv = last[-1]
            g.append(f'<text x="{a+8:.1f}" y="{b+4:.1f}" font-size="17" font-weight="700" fill="{color}">{f"{lv:,}" if isinstance(lv, (int, float)) and abs(lv) >= 1000 else lv}{unit}</text>')
    legend = "".join(f'<i style="background:{c}"></i>{esc(nm)}' for nm, c, _ in series)
    return (f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="월별 추이 그래프">{"".join(g)}</svg>'
            f'<div class="legend">{legend}</div>')


def auction_page(reports, today):
    hist = load_history()
    if not hist:
        return None
    months = [h["month"] for h in hist]
    get = lambda grp, key: [h.get(grp, {}).get(key) for h in hist]
    N, S = "#1f5bc4", "#e2572b"
    first, last = months[0], months[-1]
    span = f"{first[:4]}년 {int(first[5:])}월~{last[:4]}년 {int(last[5:])}월"
    lh = hist[-1]
    lead = (f"법원 아파트 경매의 낙찰가율(감정가 대비 낙찰가)과 낙찰률(진행 건수 대비 낙찰 건수)을 달마다 모았어요. "
            f"지지옥션 월간 경매동향보고서를 보도한 기사를 바탕으로 했고, 매달 보고서가 나오면 새로 더해집니다. "
            f"가장 최근인 {int(last[5:])}월 서울 아파트 낙찰가율은 {lh['seoul']['ratio']}%, 전국은 {lh['national']['ratio']}%였어요.")

    def chart(title, sub, series, unit="%"):
        return f'<div class="chart"><h2>{title}</h2><div class="sub">{sub}</div>{line_chart(months, series, unit)}</div>'

    fmt = lambda v, u="": "–" if v is None else (f"{v:,}{u}" if isinstance(v, int) else f"{v}{u}")
    rows = ""
    for h in reversed(hist):
        n, s = h.get("national", {}), h.get("seoul", {})
        rows += (f'<tr><td>{h["month"][:4]}. {int(h["month"][5:])}월</td><td>{fmt(n.get("ratio"),"%")}</td><td>{fmt(n.get("rate"),"%")}</td>'
                 f'<td>{fmt(n.get("count"))}</td><td>{fmt(n.get("bidders"),"명")}</td>'
                 f'<td>{fmt(s.get("ratio"),"%")}</td><td>{fmt(s.get("rate"),"%")}</td><td>{fmt(s.get("count"))}</td></tr>')
    table = ('<div class="tbl"><table><thead><tr><th>월</th><th>전국 낙찰가율</th><th>전국 낙찰률</th><th>전국 건수</th><th>평균 응찰자</th>'
             f'<th>서울 낙찰가율</th><th>서울 낙찰률</th><th>서울 건수</th></tr></thead><tbody>{rows}</tbody></table></div>')
    srcs = "<br>".join(f'{h["month"][:4]}. {int(h["month"][5:])}월: ' + " · ".join(
        f'<a href="{esc(u)}" rel="nofollow noopener" target="_blank">{esc(nm)}</a>' for nm, u in h.get("links", [])) for h in reversed(hist))
    inner = (f'<div class="date">경매 지표 · {span}</div><h1>아파트 경매 낙찰가율·낙찰률 월별 추이</h1>'
             f'<p class="intro">{esc(lead)}</p>'
             + chart("아파트 낙찰가율", "감정가 대비 낙찰가 비율 · 100%를 넘으면 감정가보다 비싸게 낙찰",
                     [("서울", S, get("seoul", "ratio")), ("전국", N, get("national", "ratio"))])
             + chart("아파트 낙찰률", "경매 진행 건수 중 낙찰된 비율",
                     [("서울", S, get("seoul", "rate")), ("전국", N, get("national", "rate"))])
             + chart("전국 아파트 경매 진행 건수", "한 달 동안 경매가 진행된 아파트 수", [("전국", N, get("national", "count"))], "건")
             + table
             + '<p class="note">– 표시는 기사 두 곳 이상에서 확인하지 못해 비워 둔 칸이에요.</p>'
             + auction_box(today, reports, more=False)
             + f'<div class="srcs"><b>월별 출처</b><br>{srcs}</div>'
             + '<div class="arch"><a href="/">← 오늘의 간추린 뉴스</a></div>')
    title = f"아파트 경매 낙찰가율·낙찰률 추이 ({span}) | 서울·전국 월별 경매 지표"
    desc = f"서울·전국 아파트 경매 낙찰가율, 낙찰률, 진행 건수, 평균 응찰자 수를 달마다 정리했어요. 최근 {int(last[5:])}월 서울 낙찰가율 {lh['seoul']['ratio']}%."
    return title, desc, inner, last


def numbers_box(folder):
    """news/YYYY-MM-DD/numbers.json -> '숫자로 보는 오늘' 표. 파일이 없거나 비면 빈 문자열."""
    p = os.path.join(folder, "numbers.json")
    if not os.path.exists(p):
        return ""
    try:
        items = json.load(open(p, encoding="utf-8")).get("items", [])
    except Exception:
        return ""
    rows, srcs = "", {}
    num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
    for it in items:
        if it.get("value") in (None, ""):
            continue
        unit = it.get("unit", "")
        v, pv = it["value"], it.get("prev")
        val = (f"{v:,}" if num(v) else str(v)) + (unit if num(v) else "")
        chg = it.get("change", "")
        cls = "eq"
        if not chg and num(v) and num(pv):
            d = round(v - pv, 2)
            du = "%p" if unit == "%" else unit
            if d == 0:
                chg = "변동 없음"
            else:
                chg = f"{'▲' if d > 0 else '▼'} {abs(d):,}{du}"
                if unit not in ("%",) and pv:
                    chg += f" ({abs(d) / pv * 100:.2f}%)"
            cls = "up" if d > 0 else ("dn" if d < 0 else "eq")
        elif chg:
            cls = "up" if chg.startswith(("▲", "+")) else ("dn" if chg.startswith(("▼", "-")) else "eq")
        if chg and it.get("prev_label"):
            chg = f"{it['prev_label']} 대비 {chg}"
        asof = f'<span class="a">{esc(it.get("asof", ""))}</span>' if it.get("asof") else ""
        chg_html = f'<span class="c {cls}">{esc(chg)}</span>' if chg else ""
        rows += f'<tr><td class="k">{esc(it["name"])}{asof}</td><td class="v">{esc(val)}{chg_html}</td></tr>'
        if it.get("url"):
            srcs.setdefault((it["url"], it.get("src") or ""), []).append(re.sub(r"\s*\(.*?\)", "", it["name"]))
    if not rows:
        return ""
    links = [f'<a href="{esc(u)}" rel="nofollow noopener" target="_blank">{esc("·".join(ns))}{f"({esc(sn)})" if sn else ""}</a>'
             for (u, sn), ns in srcs.items()]
    src = f'<div class="s">출처: {" · ".join(links)}</div>' if links else ""
    return (f'<div class="nums"><h2>📊 숫자로 보는 오늘</h2><table>{rows}</table>{src}'
            f'<a class="more" href="/numbers/">날짜별 추이 보기 →</a></div>')


TOPICS = [
    ("loan", "금리·대출", "주담대, 가계대출, 코픽스, 기준금리 등 대출과 금리 뉴스",
     ["주담대", "대출", "코픽스", "기준금리", "금통위", "DSR", "LTV", "고정금리", "변동금리", "가계부채"]),
    ("price", "집값·거래", "아파트값 주간 동향, 매수심리, 매물과 거래량 뉴스",
     ["아파트값", "집값", "매매가", "매수우위", "전망지수", "매물", "거래량", "매매 거래", "선도아파트", "실거래", "급매", "매수 비중", "아파트 매수"]),
    ("supply", "청약·분양·공급", "청약 일정, 분양, 미분양, 인허가와 공공주택 공급 뉴스",
     ["청약", "분양", "미분양", "인허가", "착공", "입주", "공공주택", "공급", "LH", "주택 공급", "특화주택", "임대주택"]),
    ("rebuild", "재건축·재개발", "재건축·재개발과 정비사업, 선도지구 뉴스",
     ["재건축", "재개발", "정비사업", "선도지구", "재초환", "이주"]),
    ("tax", "세금", "종부세, 양도세, 취득세, 보유세, 공시가격 뉴스",
     ["종부세", "양도세", "취득세", "보유세", "재산세", "공시가", "세금", "재초환"]),
    ("rent", "전월세", "전셋값, 월세, 임대차 시장 뉴스",
     ["전세", "월세", "전셋값", "임대차", "임대"]),
    ("auction", "경매", "법원 경매 낙찰가율·낙찰률과 경매 물건 뉴스",
     ["경매", "낙찰"]),
    ("stock", "증시", "코스피·코스닥, 뉴욕증시, 수급과 증시 안정책 뉴스",
     ["코스피", "코스닥", "증시", "증안펀드", "뉴욕증시", "나스닥", "주가", "순매도", "순매수", "배당", "시장안정", "국민연금"]),
    ("fx", "환율·유가·금", "원/달러 환율, 국제유가, 금값 뉴스",
     ["환율", "유가", "브렌트", "WTI", "금값", "금 한 돈"]),
    ("macro", "경제지표·정책", "물가, 수출, 성장률, 고용, 연준 등 경제지표와 정책 뉴스",
     ["물가", "수출", "성장률", "고용", "산업활동", "FOMC", "연준", "소득", "예산", "OECD", "잠재성장률"]),
]


def parse_items(text):
    """body.txt -> [{sec, title, lis, src, url}]"""
    items, cur, sec, hdr, started = [], None, "", False, False
    for l in [x.strip() for x in text.replace("\r\n", "\n").split("\n")]:
        if not l or re.fullmatch(r"\[사진\d+\]", l):
            continue
        if set(l) == {"━"}:
            started, hdr = True, not hdr
            continue
        if not started:
            continue
        if hdr:
            sec = l
            cur = None
            continue
        m = re.match(r"^\d+\.\s+(.*)", l)
        if m and "일정" not in sec:
            cur = {"sec": sec, "title": m.group(1), "lis": [], "src": "", "url": ""}
            items.append(cur)
        elif cur and l.startswith("·"):
            cur["lis"].append(l[1:].strip())
        elif cur and l.startswith("출처:"):
            mm = re.match(r"(.*?)\s*(https?://\S+)$", l[3:].strip())
            if mm:
                cur["src"], cur["url"] = mm.group(1), mm.group(2)
    return items


def topics_of(it):
    t = it["title"]
    hit = [k for k, _, _, kws in TOPICS if any(w in t for w in kws)]
    if not hit:
        b = " ".join(it["lis"])
        hit = [k for k, _, _, kws in TOPICS if any(w in b for w in kws)]
    return hit


def item_card(d, it):
    lis = "".join(f"<li>{hl(x)}</li>" for x in it["lis"])
    src = (f'<div class="src">출처: <a href="{esc(it["url"])}" rel="nofollow noopener" target="_blank">{esc(it["src"] or it["url"])}</a></div>'
           if it["url"] else "")
    return (f'<div class="item"><div class="meta"><a href="/news/{d}/">{label(d)}</a> · {esc(re.sub(r"^[^가-힣]+", "", it["sec"]))}</div>'
            f'<h3>{esc(it["title"])}</h3><ul>{lis}</ul>{src}</div>')


def topic_pages(days_items):
    """days_items: [(date, [items])] 최신순 -> {slug: (title, desc, inner, lastmod)}"""
    buckets = {k: [] for k, *_ in TOPICS}
    for d, its in days_items:
        for it in its:
            for k in topics_of(it):
                buckets[k].append((d, it))
    out = {}
    def chips(cur=None):
        return '<div class="chips">' + "".join(
            f'<a href="/topics/{k}/"{" class=on" if k == cur else ""}>{esc(nm)}<b>{len(buckets[k])}</b></a>'
            for k, nm, *_ in TOPICS if buckets[k]) + "</div>"
    for k, nm, desc, _ in TOPICS:
        rows = buckets[k]
        if not rows:
            continue
        inner = (f'<div class="date">주제별 모아보기 · {len(rows)}건</div><h1>{esc(nm)} 뉴스 모아보기</h1>'
                 f'<p class="intro">{esc(desc)}를 날짜 순서로 모았어요. 매일 아침 새 뉴스가 더해집니다.</p>'
                 + chips(k) + "".join(item_card(d, it) for d, it in rows)
                 + '<div class="arch"><a href="/topics/">← 다른 주제 보기</a></div>')
        latest = rows[0][1]["title"]
        out[k] = (f"{nm} 뉴스 모아보기 | 간추린 뉴스",
                  f"{desc}를 매일 간추려 모았어요. 최근: {latest}", inner, rows[0][0])
    cards = "".join(f'<a class="topcard" href="/topics/{k}/"><b>{esc(nm)}</b> <span>{esc(desc)} · {len(buckets[k])}건</span></a>'
                    for k, nm, desc, _ in TOPICS if buckets[k])
    idx = ('<div class="date">주제별 모아보기</div><h1>관심 있는 주제만 골라 보기</h1>'
           '<p class="intro">매일 아침 올리는 부동산·경제 뉴스를 주제별로 나눠 모았어요.</p>' + cards
           + '<div class="arch"><a href="/">← 오늘의 간추린 뉴스</a></div>')
    last = days_items[0][0] if days_items else ""
    out[""] = ("주제별 부동산·경제 뉴스 모아보기 | 금리·청약·경매·세금·전월세", "금리·대출, 집값, 청약, 재건축, 세금, 전월세, 경매, 증시, 환율 뉴스를 주제별로 모아 볼 수 있어요.", idx, last)
    return out


def numbers_page():
    """news/*/numbers.json 을 모아 항목별 추이."""
    days = sorted(d for d in os.listdir(NEWS) if os.path.exists(os.path.join(NEWS, d, "numbers.json")))
    if not days:
        return None
    series = {}
    order = []
    for d in days:
        try:
            items = json.load(open(os.path.join(NEWS, d, "numbers.json"), encoding="utf-8")).get("items", [])
        except Exception:
            continue
        for it in items:
            if it.get("value") in (None, ""):
                continue
            nm = it["name"]
            if nm not in series:
                series[nm] = []
                order.append(nm)
            row = (d, it["value"], it.get("unit", ""), it.get("asof", ""), it.get("src", ""), it.get("url", ""))
            # 주말 등으로 같은 값을 이어 받은 날은 한 번만
            if series[nm] and series[nm][-1][1] == row[1] and series[nm][-1][3] == row[3]:
                continue
            series[nm].append(row)
    num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
    colors = ["#e2572b", "#1f5bc4", "#2f8a5f", "#8a4fbf", "#c2441a"]
    blocks = ""
    for i, nm in enumerate(order):
        rows = series[nm]
        unit = rows[-1][2]
        chart = ""
        if len(rows) < 2:
            chart = '<p class="note">값이 두 번 이상 쌓이면 그래프가 나타나요.</p>'
        elif all(num(r[1]) for r in rows):
            labels = [f"{int(r[0][5:7])}/{int(r[0][8:])}" for r in rows]
            chart = line_chart([r[0] for r in rows], [(nm, colors[i % len(colors)], [r[1] for r in rows])], unit, labels)
        trs = "".join(
            f'<tr><td>{int(r[0][5:7])}월 {int(r[0][8:])}일</td><td>{esc((f"{r[1]:,}" if num(r[1]) else str(r[1])) + (unit if num(r[1]) else ""))}</td>'
            f'<td>{esc(r[3])}</td><td>{f"<a href=\"{esc(r[5])}\" rel=\"nofollow noopener\" target=\"_blank\">{esc(r[4] or "기사")}</a>" if r[5] else ""}</td></tr>'
            for r in reversed(rows))
        table = (f'<div class="tbl"><table><thead><tr><th>뉴스 날짜</th><th>값</th><th>기준</th><th>출처</th></tr></thead>'
                 f'<tbody>{trs}</tbody></table></div>')
        blocks += f'<div class="chart"><h2>{esc(nm)}</h2><div class="sub">값이 바뀐 날만 기록했어요</div>{chart}</div>{table}'
    first = days[0]
    inner = (f'<div class="date">숫자 추이 · {int(first[5:7])}월 {int(first[8:])}일부터</div>'
             '<h1>기준금리·주담대 금리·환율·코스피·서울 아파트값 추이</h1>'
             '<p class="intro">매일 아침 뉴스의 \'숫자로 보는 오늘\'에 실린 값을 날짜별로 쌓았어요. '
             f'{int(first[5:7])}월 {int(first[8:])}일부터 모으기 시작해서, 날이 갈수록 그래프가 길어집니다. 모든 값은 출처 기사에서 확인한 숫자예요.</p>'
             + blocks + '<div class="arch"><a href="/">← 오늘의 간추린 뉴스</a></div>')
    title = "기준금리·주담대 금리·환율·코스피·서울 아파트값 추이 | 간추린 뉴스"
    desc = "기준금리, 5대 은행 주담대 변동금리, 원/달러 환율, 코스피, 서울 아파트 주간 변동률을 날짜별로 기록해요."
    return title, desc, inner, days[-1]


def page(title, desc, url, img, inner):
    verify = "".join(f'<meta name="{esc(n)}" content="{esc(c)}">\n' for n, c in VERIFY)
    stats = (f'<script data-goatcounter="https://{GOATCOUNTER}.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>\n'
             if GOATCOUNTER else "")
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="간추린 뉴스">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="alternate" type="application/rss+xml" title="간추린 뉴스" href="{SITE}/feed.xml">
{verify}<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;700;900&display=swap">
<style>{CSS}</style>
{stats}</head>
<body>
<header class="top"><a href="/">{SUN}<div class="kick">MORNING BRIEFING</div><div class="brand">간추린 뉴스</div><div class="tag">매일 아침 부동산 · 경제</div></a></header>
<nav class="nav"><a href="/">오늘의 뉴스</a><a href="/topics/">주제별</a><a href="/numbers/">숫자 추이</a><a href="/auction/">경매 지표</a></nav>
<main>{inner}</main>
<footer>뉴스 요약은 각 기사 내용을 줄인 것입니다. 정확한 내용은 출처 기사를 확인해 주세요.</footer>
</body>
</html>
"""


def main():
    reports = load_auction()
    days = sorted([d for d in os.listdir(NEWS) if re.fullmatch(r"\d{4}-\d{2}-\d{2}", d)], reverse=True)
    entries, days_items = [], []
    for d in days:
        p = os.path.join(NEWS, d)
        meta = json.load(open(os.path.join(p, "meta.json"), encoding="utf-8"))
        body = open(os.path.join(p, "body.txt"), encoding="utf-8").read()
        intro, content = body_html(body, d)
        heads = meta.get("heads", [])
        title = f"[{label(d)}] {meta['title']}"
        desc = " · ".join(heads) or meta["title"]
        url = f"{SITE}/news/{d}/"
        img = f"{SITE}/news/{d}/thumb.jpg"
        inner = (f'<div class="date">{label(d)}</div><h1>{esc(meta["title"])}</h1>'
                 f'<img class="hero" src="thumb.jpg" alt="{esc(desc)}" width="1200" height="630">'
                 f"{intro}{numbers_box(p)}{content}{auction_box(d, reports)}"
                 f'<div class="arch"><a href="/">← 최신 뉴스와 지난 뉴스 목록</a></div>')
        open(os.path.join(p, "index.html"), "w", encoding="utf-8").write(page(title, desc, url, img, inner))
        entries.append((d, meta, intro, content, title, desc))
        days_items.append((d, parse_items(body)))

    if entries:
        d, meta, intro, content, title, desc = entries[0]
        arch = "".join(f'<a href="/news/{e[0]}/"><span>{label(e[0])}</span>{esc(e[1]["title"])}</a>' for e in entries)
        inner = (f'<div class="date">오늘의 간추린 뉴스 · {label(d)}</div><h1>{esc(meta["title"])}</h1>'
                 f'<a href="/news/{d}/"><img class="hero" src="/news/{d}/thumb.jpg" alt="{esc(desc)}" width="1200" height="630"></a>'
                 f"{intro}{numbers_box(os.path.join(NEWS, d))}{content}{auction_box(d, reports)}"
                 f'<div class="arch"><h2>지난 뉴스</h2>{arch}</div>')
        open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(
            page("간추린 뉴스 | 매일 아침 부동산 · 경제", desc, SITE + "/", f"{SITE}/news/{d}/thumb.jpg", inner))

    today = entries[0][0] if entries else datetime.date.today().isoformat()
    urls = [(SITE + "/", today)]
    ap = auction_page(reports, today)
    if ap:
        title, desc, inner, last = ap
        os.makedirs(os.path.join(ROOT, "auction"), exist_ok=True)
        img = f"{SITE}/news/{today}/thumb.jpg"
        open(os.path.join(ROOT, "auction", "index.html"), "w", encoding="utf-8").write(page(title, desc, SITE + "/auction/", img, inner))
        pub = max(r["published"] for r in load_history())
        urls.append((SITE + "/auction/", pub))
    img = f"{SITE}/news/{today}/thumb.jpg"
    for slug, (title, desc, inner, lm) in topic_pages(days_items).items():
        path = os.path.join(ROOT, "topics", slug) if slug else os.path.join(ROOT, "topics")
        os.makedirs(path, exist_ok=True)
        u = f"{SITE}/topics/{slug + '/' if slug else ''}"
        open(os.path.join(path, "index.html"), "w", encoding="utf-8").write(page(title, desc, u, img, inner))
        urls.append((u, lm))
    npg = numbers_page()
    if npg:
        title, desc, inner, lm = npg
        os.makedirs(os.path.join(ROOT, "numbers"), exist_ok=True)
        open(os.path.join(ROOT, "numbers", "index.html"), "w", encoding="utf-8").write(page(title, desc, SITE + "/numbers/", img, inner))
        urls.append((SITE + "/numbers/", lm))
    urls += [(f"{SITE}/news/{e[0]}/", e[0]) for e in entries]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sm += "".join(f"<url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n" for u, d in urls) + "</urlset>\n"
    open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write(sm)

    # RSS (최근 30일)
    def rfc822(d):
        dt = datetime.datetime.fromisoformat(d + "T07:00:00+09:00")
        return dt.strftime("%a, %d %b %Y %H:%M:%S +0900")
    items = ""
    for d, meta, intro, content, title, desc in entries[:30]:
        u = f"{SITE}/news/{d}/"
        items += (f"<item><title>{esc(title)}</title><link>{u}</link><guid isPermaLink=\"true\">{u}</guid>"
                  f"<pubDate>{rfc822(d)}</pubDate><description>{esc(desc)}</description></item>\n")
    rss = ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>'
           f"<title>간추린 뉴스</title><link>{SITE}/</link><description>매일 아침 부동산 · 경제 뉴스를 간추려 올려요.</description>"
           f"<language>ko</language>{('<lastBuildDate>' + rfc822(today) + '</lastBuildDate>') if entries else ''}\n{items}</channel></rss>\n")
    open(os.path.join(ROOT, "feed.xml"), "w", encoding="utf-8").write(rss)
    open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    open(os.path.join(ROOT, ".nojekyll"), "w").write("")
    print("built", len(entries), "days")


if __name__ == "__main__":
    main()
