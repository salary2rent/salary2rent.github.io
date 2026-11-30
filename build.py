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
.arch{margin-top:40px}
.arch h2{font-size:18px;margin:0 0 8px}
.arch a{display:block;padding:10px 0;border-bottom:1px solid #e2dccd;color:#14213a;text-decoration:none}
.arch a span{color:#6b7386;font-size:13px;margin-right:8px}
footer{text-align:center;font-size:12px;color:#8a8f9c;padding:24px 16px 40px}
nav.nav{background:#1b2a47;text-align:center;padding:8px 16px;font-size:14px}
nav.nav a{color:#f4c98a;text-decoration:none;margin:0 10px;font-weight:700}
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
.srcs a{color:#6b7386}
"""

# 검색엔진 소유 확인용 meta 태그 (예: ["naver-site-verification", "코드"])
VERIFY = [["naver-site-verification", "87fc284e38eb2542f8fc1d98085621a197d59d9b"]]

SUN = '<svg class="sun" width="160" height="28" viewBox="0 0 320 54" aria-hidden="true"><circle cx="160" cy="52" r="50" fill="#e2572b"></circle><rect x="0" y="50" width="320" height="4" fill="#f4efe4"></rect></svg>'


def esc(s):
    return html.escape(s, quote=True)


def label(d):
    dt = datetime.date.fromisoformat(d)
    return f"{dt.year}. {dt.month}. {dt.day} ({DOW[dt.weekday()]})"


def body_html(text):
    out, item, bullets = [], None, []
    lines = [l.rstrip() for l in text.replace("\r\n", "\n").split("\n")]
    in_sec_hdr = False
    intro = []
    started = False

    def flush():
        nonlocal item, bullets
        if item is not None:
            lis = "".join(f"<li>{esc(b)}</li>" for b in bullets["li"])
            srcs = "".join(bullets["src"])
            out.append(f'<div class="item"><h3>{esc(item)}</h3>{"<ul>"+lis+"</ul>" if lis else ""}{srcs}</div>')
        item = None
        bullets = {"li": [], "src": []}

    bullets = {"li": [], "src": []}
    plain = []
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
                out.append('<ul class="plain">' + "".join(f"<li>{esc(p)}</li>" for p in plain) + "</ul>")
                plain = []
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
            out.append('<ul class="plain">' + "".join(f"<li>{esc(p)}</li>" for p in plain) + "</ul>")
            plain = []
        out.append(f'<p class="note">{esc(l.strip())}</p>')
    flush()
    if plain:
        out.append('<ul class="plain">' + "".join(f"<li>{esc(p)}</li>" for p in plain) + "</ul>")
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


def line_chart(months, series, unit="%"):
    """series: [(이름, 색, [값 또는 None])] -> 반응형 SVG 꺾은선."""
    W, H, L, R, T, B = 560, 280, 46, 74, 14, 34
    vals = [v for _, _, vs in series for v in vs if v is not None]
    if not vals:
        return ""
    lo, hi = min(vals), max(vals)
    pad = max((hi - lo) * 0.15, 1)
    lo, hi = lo - pad, hi + pad
    n = len(months)
    x = lambda i: L + (W - L - R) * (i / (n - 1) if n > 1 else 0.5)
    y = lambda v: T + (H - T - B) * (1 - (v - lo) / (hi - lo))
    g = []
    for k in range(5):
        v = lo + (hi - lo) * k / 4
        g.append(f'<line x1="{L}" x2="{W-R}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="#eee7d8"/>'
                 f'<text x="{L-6}" y="{y(v)+4:.1f}" text-anchor="end" font-size="15" fill="#8a8f9c">{v:.0f}</text>')
    step = 1 if n <= 6 else (2 if n <= 12 else 3)
    for i, m in enumerate(months):
        if i % step == 0 or i == n - 1:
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
            g.append(f'<text x="{a+8:.1f}" y="{b+4:.1f}" font-size="17" font-weight="700" fill="{color}">{last[-1]}{unit}</text>')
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
    return f'<div class="nums"><h2>📊 숫자로 보는 오늘</h2><table>{rows}</table>{src}</div>'


def page(title, desc, url, img, inner):
    verify = "".join(f'<meta name="{esc(n)}" content="{esc(c)}">\n' for n, c in VERIFY)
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
</head>
<body>
<header class="top"><a href="/">{SUN}<div class="kick">MORNING BRIEFING</div><div class="brand">간추린 뉴스</div><div class="tag">매일 아침 부동산 · 경제</div></a></header>
<nav class="nav"><a href="/">오늘의 뉴스</a><a href="/auction/">경매 지표</a></nav>
<main>{inner}</main>
<footer>뉴스 요약은 각 기사 내용을 줄인 것입니다. 정확한 내용은 출처 기사를 확인해 주세요.</footer>
</body>
</html>
"""


def main():
    reports = load_auction()
    days = sorted([d for d in os.listdir(NEWS) if re.fullmatch(r"\d{4}-\d{2}-\d{2}", d)], reverse=True)
    entries = []
    for d in days:
        p = os.path.join(NEWS, d)
        meta = json.load(open(os.path.join(p, "meta.json"), encoding="utf-8"))
        body = open(os.path.join(p, "body.txt"), encoding="utf-8").read()
        intro, content = body_html(body)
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
