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
<meta property="og:image:width" content="2400">
<meta property="og:image:height" content="1260">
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
                 f"{intro}{content}"
                 f'<div class="arch"><a href="/">← 최신 뉴스와 지난 뉴스 목록</a></div>')
        open(os.path.join(p, "index.html"), "w", encoding="utf-8").write(page(title, desc, url, img, inner))
        entries.append((d, meta, intro, content, title, desc))

    if entries:
        d, meta, intro, content, title, desc = entries[0]
        arch = "".join(f'<a href="/news/{e[0]}/"><span>{label(e[0])}</span>{esc(e[1]["title"])}</a>' for e in entries)
        inner = (f'<div class="date">오늘의 간추린 뉴스 · {label(d)}</div><h1>{esc(meta["title"])}</h1>'
                 f'<a href="/news/{d}/"><img class="hero" src="/news/{d}/thumb.jpg" alt="{esc(desc)}" width="1200" height="630"></a>'
                 f"{intro}{content}"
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
