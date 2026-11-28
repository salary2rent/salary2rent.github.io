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
.arch{margin-top:40px}
.arch h2{font-size:18px;margin:0 0 8px}
.arch a{display:block;padding:10px 0;border-bottom:1px solid #e2dccd;color:#14213a;text-decoration:none}
.arch a span{color:#6b7386;font-size:13px;margin-right:8px}
footer{text-align:center;font-size:12px;color:#8a8f9c;padding:24px 16px 40px}
"""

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


def auction_box(day, reports):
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
    html_ += f'<div class="note">{esc(r.get("note",""))}</div><div class="src">출처: {links}</div></div>'
    return html_


def page(title, desc, url, img, inner):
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
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;700;900&display=swap">
<style>{CSS}</style>
</head>
<body>
<header class="top"><a href="/">{SUN}<div class="kick">MORNING BRIEFING</div><div class="brand">간추린 뉴스</div><div class="tag">매일 아침 부동산 · 경제</div></a></header>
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
                 f"{intro}{content}{auction_box(d, reports)}"
                 f'<div class="arch"><a href="/">← 최신 뉴스와 지난 뉴스 목록</a></div>')
        open(os.path.join(p, "index.html"), "w", encoding="utf-8").write(page(title, desc, url, img, inner))
        entries.append((d, meta, intro, content, title, desc))

    if entries:
        d, meta, intro, content, title, desc = entries[0]
        arch = "".join(f'<a href="/news/{e[0]}/"><span>{label(e[0])}</span>{esc(e[1]["title"])}</a>' for e in entries)
        inner = (f'<div class="date">오늘의 간추린 뉴스 · {label(d)}</div><h1>{esc(meta["title"])}</h1>'
                 f'<a href="/news/{d}/"><img class="hero" src="/news/{d}/thumb.jpg" alt="{esc(desc)}" width="1200" height="630"></a>'
                 f"{intro}{content}{auction_box(d, reports)}"
                 f'<div class="arch"><h2>지난 뉴스</h2>{arch}</div>')
        open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(
            page("간추린 뉴스 | 매일 아침 부동산 · 경제", desc, SITE + "/", f"{SITE}/news/{d}/thumb.jpg", inner))

    urls = [SITE + "/"] + [f"{SITE}/news/{e[0]}/" for e in entries]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sm += "".join(f"<url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n"
    open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write(sm)
    open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    open(os.path.join(ROOT, ".nojekyll"), "w").write("")
    print("built", len(entries), "days")


if __name__ == "__main__":
    main()
