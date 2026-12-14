#!/usr/bin/env python3
"""간추린 뉴스 사이트 빌드: news/YYYY-MM-DD/{body.txt,meta.json,thumb.jpg} -> HTML."""
import json, os, re, html, datetime

SITE = "https://salary2rent.github.io"
ROOT = os.path.dirname(os.path.abspath(__file__))
NEWS = os.path.join(ROOT, "news")
DOW = "월화수목금토일"

CSS = """
*{box-sizing:border-box}
:root{--paper:#f6f3ec;--ink:#141414;--sub:#55524c;--mute:#8b877e;--rule:#d9d3c5;--red:#b4321e;--blue:#1c4fa0;--serif:'Noto Serif KR','Nanum Myeongjo',serif}
body{margin:0;background:var(--paper);color:var(--ink);font-family:'Noto Sans KR',-apple-system,'Apple SD Gothic Neo','Malgun Gothic',sans-serif;line-height:1.7;word-break:keep-all;-webkit-text-size-adjust:100%}
a{color:inherit}
/* 시세 띠 */
.ticker{background:var(--ink);color:#e9e5db;font-size:13px;white-space:nowrap;overflow-x:auto;scrollbar-width:none}
.ticker::-webkit-scrollbar{display:none}
.ticker .in{max-width:1180px;margin:0 auto;padding:7px 16px;display:flex;gap:26px}
.ticker span b{color:#fff;font-weight:700;margin-left:6px}
.ticker .up{color:#ff8a70;margin-left:5px}.ticker .dn{color:#8fb3ff;margin-left:5px}.ticker .eq{color:#aaa;margin-left:5px}
.ticker .lb{color:#f0b38a;font-weight:700;letter-spacing:1px}
/* 제호 */
.mast{max-width:1180px;margin:0 auto;padding:14px 16px 0;text-align:center}
.mast .mrow{display:flex;justify-content:space-between;gap:12px;font-size:12px;color:var(--sub);letter-spacing:.5px;border-bottom:1px solid var(--ink);padding-bottom:8px}
.mast .name{display:inline-flex;align-items:center;gap:14px;margin:14px 0 4px;font-family:var(--serif);font-weight:900;font-size:64px;line-height:1.05;letter-spacing:-1px;text-decoration:none;color:var(--ink)}
.mast .name svg{width:58px;height:30px;flex:none}
.mast .motto{font-size:13px;color:var(--sub);letter-spacing:3px;margin-bottom:12px}
.mast .rule{border-top:3px solid var(--ink);border-bottom:1px solid var(--ink);height:6px}
.mast nav{display:flex;justify-content:center;flex-wrap:wrap;gap:4px 26px;padding:9px 0;border-bottom:1px solid var(--ink);font-size:14px;font-weight:700}
.mast nav a{text-decoration:none}
.mast nav a:hover{color:var(--red)}
.mast nav details{position:relative}
.mast nav summary{cursor:pointer;list-style:none}
.mast nav summary::-webkit-details-marker{display:none}
.mast nav summary:after{content:" ▾";font-size:11px}
.mast nav summary:hover{color:var(--red)}
.mast nav .menu{position:absolute;top:calc(100% + 9px);left:50%;transform:translateX(-50%);z-index:30;background:var(--paper);border:1px solid var(--ink);box-shadow:0 6px 18px rgba(0,0,0,.12);min-width:230px;padding:6px 0;text-align:left;font-weight:400}
.mast nav .menu a{display:block;padding:7px 14px;font-size:14px;white-space:nowrap}
.mast nav .menu a b{font-weight:700}
.mast nav .menu a.all{border-top:1px solid var(--rule);margin-top:4px;color:var(--sub);font-size:13px}
/* 1면 */
.front{max-width:1180px;margin:0 auto;padding:22px 16px 50px;display:grid;grid-template-columns:minmax(0,1fr) 320px;gap:0 40px}
.front .rail{border-left:1px solid var(--rule);padding-left:28px}
.dline{font-size:13px;color:var(--sub);padding-bottom:14px;margin-bottom:18px;border-bottom:1px solid var(--rule)}
.kick{font-size:12px;font-weight:900;letter-spacing:2px;color:var(--red)}
.lead h1{font-weight:900;font-size:36px;line-height:1.32;letter-spacing:-.6px;margin:6px 0 14px}
.lead p{font-size:17px;line-height:1.8;color:#1f1d1a;margin:0 0 10px}
.lead{padding-bottom:22px;border-bottom:3px double var(--ink)}
.sname{display:flex;align-items:baseline;gap:10px;margin:30px 0 4px;padding-top:8px;border-top:3px solid var(--ink);font-family:var(--serif);font-weight:900;font-size:24px}
.sname small{font-family:'Noto Sans KR',sans-serif;font-size:12px;font-weight:700;color:var(--mute);letter-spacing:1px}
.cols{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 28px}
.art{padding:16px 0 18px;border-bottom:1px solid var(--rule)}
.art h3{font-weight:700;font-size:19px;line-height:1.45;letter-spacing:-.3px;margin:0 0 8px}
.art p{font-size:15.5px;line-height:1.78;color:#26241f;margin:0 0 6px}
.src{margin-top:8px;font-size:12px;color:var(--mute)}
.src a{color:var(--mute)}
mark.k{background:linear-gradient(transparent 68%,#f3dc93 68%);color:inherit;font-weight:700;padding:0 1px;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.foot-note{margin-top:22px;font-size:12px;color:var(--mute)}
/* 오른쪽 칸 */
.box{padding:0 0 18px;margin-bottom:20px;border-bottom:1px solid var(--rule)}
.box h2{margin:0 0 10px;padding-top:6px;border-top:3px solid var(--ink);font-family:var(--serif);font-weight:900;font-size:18px}
.heads{margin:0;padding:0;list-style:none;counter-reset:h}
.heads li{counter-increment:h;display:flex;gap:10px;padding:8px 0;border-bottom:1px solid var(--rule);font-weight:700;font-size:15px;line-height:1.5}
.heads li:last-child{border-bottom:0}
.heads li:before{content:counter(h);font-weight:900;color:var(--red);font-size:15px;line-height:1.5;width:12px;flex:none}
.nums table{width:100%;border-collapse:collapse;font-size:14px}
.nums td{padding:8px 0;border-bottom:1px solid var(--rule);vertical-align:baseline}
.nums tr:last-child td{border-bottom:0}
.nums .k{color:var(--sub);width:48%}
.nums .v{text-align:right;font-weight:900;font-size:16px}
.nums .c{display:block;font-size:12px;font-weight:700}
.up{color:var(--red)}.dn{color:var(--blue)}.eq{color:var(--mute)}
.nums .a{display:block;font-size:11px;color:var(--mute);font-weight:400}
.nums .s{font-size:11px;color:var(--mute);margin-top:6px}
.nums .s a{color:var(--mute)}
.more{display:inline-block;margin-top:10px;font-size:13px;font-weight:700;color:var(--red);text-decoration:none}
.mini .r{display:flex;justify-content:space-between;font-size:14px;padding:6px 0;border-bottom:1px solid var(--rule)}
.mini .r b{font-size:16px}
.mini .r small{display:block;font-size:11px;color:var(--mute);text-align:right}
.pub{font-size:13px;color:var(--sub);line-height:1.7}
.pub b{color:var(--ink)}
.pub a{color:var(--red);font-weight:700;text-decoration:none}
.past a{display:block;padding:7px 0;border-bottom:1px solid var(--rule);text-decoration:none;font-size:14px;line-height:1.5;color:#26241f}
.past a span{display:block;font-size:11px;color:var(--mute)}
/* 일정 */
.sch .d{display:flex;gap:12px;padding:9px 0;border-bottom:1px solid var(--rule)}
.sch .d:last-child{border-bottom:0}
.sch .dt{flex:none;width:42px;text-align:center;border:1px solid var(--ink);padding:3px 0 2px;align-self:flex-start;line-height:1.15}
.sch .today .dt{background:var(--red);border-color:var(--red);color:#fff}
.sch .dt b{display:block;font-family:var(--serif);font-size:19px;font-weight:900}
.sch .dt small{display:block;font-size:10px;font-weight:700}
.sch .dt em{display:block;font-style:normal;font-size:10px;font-weight:900}
.sch .ev{flex:1;min-width:0}
.sch .e{font-size:13px;line-height:1.5;padding:2px 0}
.sch .t{font-size:11px;font-weight:700;color:var(--sub);margin-right:4px}
.sch .us{display:inline-block;font-size:10px;font-weight:900;color:#fff;background:var(--blue);padding:0 4px;margin-right:5px;vertical-align:1px}
.sch .past{opacity:.45}
/* 경매 지표 */
.auc{margin-top:34px;padding-top:8px;border-top:3px solid var(--ink)}
.auc h2{margin:0;font-family:var(--serif);font-weight:900;font-size:24px}
.auc .sub{font-size:12px;color:var(--mute);margin:2px 0 14px}
.auc .grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px}
.auc .grp b{display:block;font-size:16px;margin-bottom:6px}
.auc .row{font-size:13px;color:var(--sub);margin:7px 0 3px;display:flex;justify-content:space-between}
.auc .row strong{color:var(--ink);font-size:15px}
.auc .bar{height:6px;background:#e6e0d2;overflow:hidden}
.auc .bar i{display:block;height:100%}
.auc .prev{font-size:11px;color:var(--mute)}
.auc h3{font-size:16px;margin:22px 0 4px;padding-top:10px;border-top:1px solid var(--rule)}
.auc .item2{margin:8px 0;font-size:14px;color:var(--sub)}
.auc .item2 b{color:var(--ink);display:block}
.auc .note{margin-top:12px;font-size:14px;color:var(--sub)}
.past-all{margin-top:34px;padding-top:8px;border-top:3px solid var(--ink)}
.past-all h2{margin:0 0 6px;font-family:var(--serif);font-weight:900;font-size:22px}
.past-all a{display:flex;gap:14px;padding:10px 0;border-bottom:1px solid var(--rule);text-decoration:none}
.past-all a span{flex:none;width:120px;font-size:13px;color:var(--mute)}
/* 하위 페이지 공통 */
main.narrow{max-width:860px;margin:0 auto;padding:24px 16px 60px}
.date{font-size:12px;color:var(--red);font-weight:900;letter-spacing:2px}
main.narrow h1{font-weight:900;font-size:32px;line-height:1.3;letter-spacing:-.6px;margin:6px 0 14px;padding-bottom:14px;border-bottom:3px double var(--ink)}
.intro{color:#34322d;margin:0 0 8px}
.item{padding:16px 0;border-bottom:1px solid var(--rule)}
.item h3{font-weight:700;font-size:19px;line-height:1.45;margin:0 0 6px}
.item ul{margin:0;padding-left:18px;font-size:15.5px;color:#26241f}
.item li{margin:3px 0}
.item .meta{font-size:12px;color:var(--mute);margin-bottom:4px}
.item .meta a{color:var(--mute)}
.note{margin-top:20px;font-size:13px;color:var(--mute)}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0}
.chips a{border:1px solid var(--ink);padding:4px 12px;text-decoration:none;font-size:13px;font-weight:700}
.chips a b{color:var(--red);margin-left:4px}
.chips a.on{background:var(--ink);color:#fff}
.topcard{display:block;padding:14px 0;border-bottom:1px solid var(--rule);text-decoration:none}
.topcard b{font-size:18px}
.topcard span{display:block;font-size:13px;color:var(--mute);margin-top:2px}
.arch{margin-top:34px}
.arch a{font-weight:700;color:var(--red);text-decoration:none}
.chart{padding-top:8px;margin-top:26px;border-top:3px solid var(--ink)}
.chart h2{font-family:var(--serif);font-weight:900;font-size:21px;margin:0 0 2px}
.chart .sub{font-size:12px;color:var(--mute);margin:0 0 8px}
.chart svg{width:100%;max-width:640px;height:auto;display:block;margin:0 auto}
.legend{font-size:13px;color:var(--sub);margin:4px 0 0}
.legend i{display:inline-block;width:14px;height:3px;vertical-align:middle;margin:0 6px 0 12px}
.tbl{overflow-x:auto;margin-top:14px}
.tbl table{border-collapse:collapse;width:100%;font-size:14px;white-space:nowrap}
.tbl th,.tbl td{padding:8px 10px;text-align:right;border-bottom:1px solid var(--rule)}
.tbl th:first-child,.tbl td:first-child{text-align:left}
.tbl thead th{border-top:2px solid var(--ink);border-bottom:1px solid var(--ink);font-weight:700}
.tbl tbody tr:first-child td{font-weight:700}
.srcs{font-size:12px;color:var(--mute);margin-top:14px}
.srcs a{color:var(--mute)}
footer{max-width:1180px;margin:0 auto;padding:16px 16px 40px;border-top:3px double var(--ink);font-size:12px;color:var(--mute);display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap}
footer a{color:var(--sub)}
@media(max-width:900px){
 .front{grid-template-columns:minmax(0,1fr)}
 .front .rail{border-left:0;padding-left:0;margin-top:30px}
 .mast .name{font-size:44px}
 .mast .name svg{width:40px;height:21px}
}
@media(max-width:620px){
 .cols{grid-template-columns:minmax(0,1fr)}
 .lead h1{font-size:26px}
 .lead p{font-size:16px}
 .mast .name{font-size:38px;gap:10px}
 .mast .mrow span:first-child{display:none}
 .mast .mrow{justify-content:center}
 .mast nav{gap:4px 16px;font-size:13px}
 .mast nav .menu{left:auto;right:-8px;transform:none}
 .auc .grid{grid-template-columns:minmax(0,1fr)}
 main.narrow h1{font-size:25px}
 .past-all a span{width:92px}
}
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


# 요약 줄에서 ==핵심 문장== 으로 표시한 부분에 형광펜. 기사마다 한 곳
HL_RE = re.compile(r"==(.+?)==")


def hl(text):
    return HL_RE.sub(lambda m: f'<mark class="k">{m.group(1)}</mark>', esc(text)).replace("==", "")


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

    def bar(v, color="#141414"):
        return f'<div class="bar"><i style="width:{min(v,100)}%;background:{color}"></i></div>'

    def grp(name, g):
        rows = (f'<div class="row"><span>낙찰률</span><strong>{g["rate"]}%</strong></div>{bar(g["rate"])}'
                f'<div class="prev">전월 {g["rate_prev"]}% ({chg(g["rate"], g["rate_prev"])})</div>'
                f'<div class="row"><span>낙찰가율</span><strong>{g["ratio"]}%</strong></div>{bar(g["ratio"], "#b4321e")}'
                f'<div class="prev">전월 {g["ratio_prev"]}% ({chg(g["ratio"], g["ratio_prev"])})</div>')
        if "bidders" in g:
            rows += f'<div class="row"><span>평균 응찰자</span><strong>{g["bidders"]}명</strong></div><div class="prev">전월 {g["bidders_prev"]}명</div>'
        sold = round(g["count"] * g["rate"] / 100)
        rows += (f'<div class="row"><span>진행 건수</span><strong>{g["count"]:,}건</strong></div>'
                 f'<div class="row"><span>낙찰 건수</span><strong>약 {sold:,}건</strong></div><div class="prev">진행 건수 × 낙찰률로 계산</div>')
        return f'<div class="grp"><b>{name} 아파트</b>{rows}</div>'

    html_ = (f'<div class="auc"><h2>이달의 경매 지표</h2><div class="sub">{esc(r["source"])} 등 · {y}년 {int(m)}월 기준 · '
             f'{int(r["published"][5:7])}월 {int(r["published"][8:])}일 발표</div>'
             f'<div class="grid">{grp("전국", r["national"])}{grp("서울", r["seoul"])}</div>')

    if r.get("regions"):
        rows = "".join(f'<div class="row"><span>{esc(x["name"])}</span><strong>{x["ratio"]}%</strong></div>{bar(x["ratio"], "#b4321e")}'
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
    return (f'<div class="box nums"><h2>숫자로 보는 오늘</h2><table>{rows}</table>{src}'
            f'<a class="more" href="/numbers/">날짜별 추이 →</a></div>')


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


# ---------------- 신문형 1면 ----------------
DOWL = ["월요일", "화요일", "수요일", "목요일", "금요일", "토요일", "일요일"]


def long_date(d):
    dt = datetime.date.fromisoformat(d)
    return f"{dt.year}년 {dt.month}월 {dt.day}일 {DOWL[dt.weekday()]}"


def ticker_html(folder):
    """numbers.json -> 맨 위 시세 띠. 숫자 값만."""
    p = os.path.join(folder, "numbers.json")
    try:
        items = json.load(open(p, encoding="utf-8")).get("items", []) if os.path.exists(p) else []
    except Exception:
        items = []
    num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
    out = []
    for it in items:
        v, pv, unit = it.get("value"), it.get("prev"), it.get("unit", "")
        if not num(v):
            continue
        nm = re.sub(r"\s*\(.*?\)", "", it["name"])
        val = f"{v:,}{unit}"
        chg = ""
        if num(pv) and pv:
            d = round(v - pv, 2)
            if d == 0:
                chg = '<i class="eq">-</i>'
            else:
                arrow, cls = ("▲", "up") if d > 0 else ("▼", "dn")
                amt = f"{abs(d):.2f}%p" if unit == "%" else f"{abs(d) / pv * 100:.2f}%"
                chg = f'<i class="{cls}">{arrow}{amt}</i>'
        out.append(f"<span>{esc(nm)}<b>{esc(val)}</b>{chg.replace('<i', '<em style=font-style:normal').replace('</i>', '</em>')}</span>")
    if not out:
        return ""
    return '<div class="ticker"><div class="in"><span class="lb">MARKET</span>' + "".join(out) + "</div></div>"


SUN_SM = '<svg viewBox="0 0 120 62" aria-hidden="true"><circle cx="60" cy="58" r="40" fill="#b4321e"/><rect x="0" y="56" width="120" height="6" fill="#141414"/></svg>'


def masthead(day, issue, ticker):
    right = f"{long_date(day)} · 제{issue}호" if day else ""
    return (f'{ticker}<header class="mast"><div class="mrow"><span>매일 아침 7시 발행 · 부동산 · 경제</span><span>{right}</span></div>'
            f'<a class="name" href="/">{SUN_SM}간추린 뉴스</a>'
            '<div class="motto">THE MORNING BRIEFING</div><div class="rule"></div>'
            '<nav><a href="/">오늘의 1면</a><a href="/topics/">주제별</a><a href="/numbers/">숫자 추이</a>'
            '<a href="/auction/">경매 지표</a><a href="/tools/calc/">부동산 수익률 계산기</a><a href="/tools/map/">실거래가 지도 분석기</a>'
            f'{tools_menu()}<a href="/#past">지난 신문</a></nav></header>'
            '<script>document.addEventListener("click",function(e){document.querySelectorAll(".mast details[open]").forEach(function(d){if(!d.contains(e.target))d.removeAttribute("open")})})</script>')


def tools_menu():
    links = "".join(f'<a href="/tools/{slug}/">{esc(title)}</a>' for slug, title, _ in TOOLS)
    return f'<details><summary>투자 도구</summary><div class="menu">{links}<a class="all" href="/tools/">전체 도구 보기</a></div></details>'


def parse_paper(text):
    """body.txt -> intro 줄, [(섹션명, [기사])], 일정 줄, 끝 안내문"""
    intro, secs, sched, notes = [], [], [], []
    sec, hdr, started, cur = None, False, False, None
    for l in [x.strip() for x in text.replace("\r\n", "\n").split("\n")]:
        if not l or re.fullmatch(r"\[사진\d+\]", l):
            continue
        if set(l) == {"━"}:
            started, hdr = True, not hdr
            continue
        if not started:
            intro.append(l)
            continue
        if hdr:
            sec = re.sub(r"^[^가-힣A-Za-z]+", "", l)
            cur = None
            if "일정" not in sec:
                secs.append((sec, []))
            continue
        if sec and "일정" in sec:
            if l.startswith("·"):
                sched.append(l[1:].strip())
            else:
                notes.append(l)
            continue
        m = re.match(r"^\d+\.\s+(.*)", l)
        if m and secs:
            cur = {"title": m.group(1), "lis": [], "src": "", "url": "", "sec": sec}
            secs[-1][1].append(cur)
        elif cur and l.startswith("·"):
            cur["lis"].append(l[1:].strip())
        elif cur and l.startswith("출처:"):
            rest = l[3:].strip()
            mm = re.match(r"(.*?)\s*(https?://\S+)$", rest)
            cur["src"], cur["url"] = (mm.group(1), mm.group(2)) if mm else (rest, "")
        else:
            notes.append(l)
    return intro, secs, sched, notes


def src_html(it):
    if it["url"]:
        return f'<div class="src">출처 · <a href="{esc(it["url"])}" rel="nofollow noopener" target="_blank">{esc(it["src"] or "기사 원문")}</a></div>'
    return f'<div class="src">출처 · {esc(it["src"])}</div>' if it["src"] else ""


def art_html(it):
    ps = "".join(f"<p>{hl(x)}</p>" for x in it["lis"])
    return f'<article class="art"><h3>{esc(it["title"])}</h3>{ps}{src_html(it)}</article>'


def auction_mini(day, reports):
    cands = [r for r in reports if r["published"] <= day]
    if not cands:
        return ""
    r = max(cands, key=lambda x: x["published"])
    m = int(r["month"][5:])

    def row(nm, g, key, unit="%"):
        v, pv = g[key], g.get(key + "_prev")
        chg = ""
        if pv is not None:
            d = round(v - pv, 1)
            chg = f'<small class="{"up" if d > 0 else "dn" if d < 0 else "eq"}">전월 대비 {"▲" if d > 0 else "▼" if d < 0 else ""}{abs(d)}%p</small>'
        return f'<div class="r"><span>{nm}</span><span style="text-align:right"><b>{v}{unit}</b>{chg}</span></div>'
    return (f'<div class="box mini"><h2>{m}월 아파트 경매</h2>'
            + row("서울 낙찰가율", r["seoul"], "ratio") + row("전국 낙찰가율", r["national"], "ratio")
            + row("서울 낙찰률", r["seoul"], "rate") + row("전국 낙찰률", r["national"], "rate")
            + '<a class="more" href="/auction/">월별 추이 →</a></div>')


PUB = ('<div class="box pub"><h2>발행인</h2><b>이정혁</b> · 『월급 받는 아빠, 월세 받는 아빠』 『월급 받는 엄마, 월세 받는 엄마』 저자.'
       ' 경매·법인·세금 실전 기록을 블로그에 연재합니다.<br><a href="https://blog.naver.com/salary2rent" target="_blank" rel="noopener">블로그 「월급에서 월세로」 →</a></div>')


def front_inner(d, meta, body, folder, reports, entries, is_index):
    intro, secs, sched, notes = parse_paper(body)
    allits = [it for _, its in secs for it in its]
    lead = allits[0] if allits else None
    main_ = f'<div class="dline">{esc(" ".join(intro))}</div>' if intro else ""
    if lead:
        ps = "".join(f"<p>{hl(x)}</p>" for x in lead["lis"])
        main_ += f'<section class="lead"><div class="kick">오늘의 톱 · {esc(lead["sec"])}</div><h1>{esc(lead["title"])}</h1>{ps}{src_html(lead)}</section>'
    for name, its in secs:
        its = [it for it in its if it is not lead]
        if not its:
            continue
        main_ += (f'<section><div class="sname">{esc(name)}<small>{len(its)}건</small></div>'
                  f'<div class="cols">{"".join(art_html(it) for it in its)}</div></section>')
    main_ += auction_box(d, reports)
    if notes:
        main_ += "".join(f'<p class="foot-note">{esc(n)}</p>' for n in notes)
    if is_index:
        lst = "".join(f'<a href="/news/{e[0]}/"><span>{label(e[0])}</span>{esc(e[1]["title"])}</a>' for e in entries)
        main_ += f'<div class="past-all" id="past"><h2>지난 신문</h2>{lst}</div>'
    else:
        main_ += '<div class="arch"><a href="/">← 오늘의 1면으로</a></div>'

    heads = meta.get("heads", [])
    rail = ""
    if heads:
        rail += '<div class="box"><h2>오늘의 헤드라인</h2><ol class="heads">' + "".join(f"<li>{esc(h)}</li>" for h in heads) + "</ol></div>"
    rail += numbers_box(folder)
    if sched:
        sh = sched_html(sched, d) or ('<ul>' + "".join(f"<li>{esc(x)}</li>" for x in sched) + "</ul>")
        rail += f'<div class="box"><h2>다음 일정</h2>{sh}</div>'
    rail += auction_mini(d, reports)
    others = [e for e in entries if e[0] != d][:5]
    if others:
        rail += '<div class="box past"><h2>지난 신문</h2>' + "".join(
            f'<a href="/news/{e[0]}/"><span>{label(e[0])}</span>{esc(e[1]["title"])}</a>' for e in others) + "</div>"
    # rail += PUB  # 블로그 연결은 사용자가 다시 요청할 때까지 끔
    return f'<div class="front"><div class="col">{main_}</div><aside class="rail">{rail}</aside></div>'


MAST = {"day": "", "issue": "", "ticker": ""}


def page(title, desc, url, img, inner, mast=None):
    verify = "".join(f'<meta name="{esc(n)}" content="{esc(c)}">\n' for n, c in VERIFY)
    m = mast or MAST
    body_ = inner if inner.startswith('<div class="front">') else f'<main class="narrow">{inner}</main>'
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
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;700;900&family=Noto+Serif+KR:wght@700;900&display=swap">
<style>{CSS}</style>
{stats}</head>
<body>
{masthead(m["day"], m["issue"], m["ticker"])}
{body_}
<footer><span>간추린 뉴스 · 발행인 이정혁</span><span>뉴스 요약은 각 기사를 줄인 것입니다. 정확한 내용은 출처 기사를 확인해 주세요.</span></footer>
</body>
</html>
"""


TOOLS = [
    ("calc", "부동산 수익률 계산기", "낙찰가와 팔 값을 넣으면 비용, 세금, 세후 순이익, 내 돈 대비 수익률과 최고 입찰가를 계산합니다. 입력한 정보는 저장하지 않습니다."),
    ("map", "실거래가 지도 분석기", "지역만 고르면 연립·다세대 매매 실거래가를 지도에 점으로 찍고, 동별 거래 건수 순위와 월별 거래량을 보여 줍니다. 자료는 매일 새벽 자동으로 업데이트됩니다."),
    ("loan", "대출 한도 계산기", "낙찰가와 연소득을 넣으면 2026년 규정(LTV·DSR·스트레스 DSR·방공제·금액 상한)으로 대출이 얼마까지 나오는지, 잔금 때 내 돈이 얼마 필요한지 계산합니다."),
    ("plan", "6개월 매도 일정표", "낙찰일만 넣으면 매각허가, 잔금, 명도, 수리, 매물 등록, 매도 잔금, 세금 신고까지 날짜가 박힌 일정표를 만들고 휴대폰 달력 파일로 내려받을 수 있습니다."),
    ("checklist", "임장·전화조사 체크리스트", "관리사무소, 중개사무소(파는 사람·사는 사람 입장), 현장에서 확인할 것을 한 장에 모은 조사 양식입니다. 화면에 적고 인쇄하거나 PDF로 저장합니다."),
    ("tax", "개인 vs 매매사업자 세금 비교", "같은 집을 사고팔 때 개인(양도소득세)과 부동산 매매사업자(종합소득세)의 세금과 세후 순이익을 나란히 비교합니다. 비교과세와 중과도 반영합니다."),
    ("auction-schedule", "경매·공매 일정 모아보기", "지역을 고르면 앞으로 2주 안에 입찰하는 빌라 공매 물건을 매일 새벽 자동으로 모아 보여 주고, 그 지역 법원경매를 맡는 법원과 검색 방법을 알려 줍니다."),
]


def tools_pages(img):
    """tools/<slug>/app.html(도구 본문)을 사이트 틀에 넣어 index.html로 만든다."""
    urls = []
    cards = ""
    for slug, title, desc in TOOLS:
        src = os.path.join(ROOT, "tools", slug, "app.html")
        if not os.path.exists(src):
            continue
        inner = open(src, encoding="utf-8").read()
        u = f"{SITE}/tools/{slug}/"
        open(os.path.join(ROOT, "tools", slug, "index.html"), "w", encoding="utf-8").write(
            page(f"{title} | 간추린 뉴스", desc, u, img, inner))
        urls.append(u)
        cards += f'<a class="topcard" href="/tools/{slug}/"><b>{esc(title)}</b><span>{esc(desc)}</span></a>'
    inner = ('<div class="date">투자 도구</div><h1>투자 도구</h1>'
             '<p class="intro">경매·빌라 단타에 쓰는 계산기와 분석기입니다. 모두 무료이고, 입력한 숫자와 올린 파일은 저장하지 않습니다.</p>'
             f'{cards}<p class="note">계산 결과는 참고용입니다. 세금과 대출은 입찰·계약 전에 세무사와 금융기관에 꼭 확인하세요.</p>')
    os.makedirs(os.path.join(ROOT, "tools"), exist_ok=True)
    open(os.path.join(ROOT, "tools", "index.html"), "w", encoding="utf-8").write(
        page("투자 도구 | 간추린 뉴스", ", ".join(t for _, t, _ in TOOLS), f"{SITE}/tools/", img, inner))
    return [f"{SITE}/tools/"] + urls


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
        entries.append((d, meta, intro, content, title, desc, body, p, url, img))
        days_items.append((d, parse_items(body)))

    issue = {d: i + 1 for i, d in enumerate(sorted(days))}
    if entries:
        MAST.update(day=entries[0][0], issue=issue[entries[0][0]], ticker=ticker_html(entries[0][7]))
    for d, meta, intro, content, title, desc, body, p, url, img in entries:
        mast = {"day": d, "issue": issue[d], "ticker": ticker_html(p)}
        inner = front_inner(d, meta, body, p, reports, entries, False)
        open(os.path.join(p, "index.html"), "w", encoding="utf-8").write(page(title, desc, url, img, inner, mast))

    if entries:
        d, meta, intro, content, title, desc, body, p, url, img = entries[0]
        inner = front_inner(d, meta, body, p, reports, entries, True)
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
    urls += [(u, today) for u in tools_pages(img)]
    urls += [(f"{SITE}/news/{e[0]}/", e[0]) for e in entries]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sm += "".join(f"<url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n" for u, d in urls) + "</urlset>\n"
    open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write(sm)

    # RSS (최근 30일)
    def rfc822(d):
        dt = datetime.datetime.fromisoformat(d + "T07:00:00+09:00")
        return dt.strftime("%a, %d %b %Y %H:%M:%S +0900")
    items = ""
    for d, meta, intro, content, title, desc, *_ in entries[:30]:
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
