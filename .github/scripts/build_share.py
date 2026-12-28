#!/usr/bin/env python3
"""Build one real, static page per article so search engines, link previews and readers
all get the full text at https://syafiqkassim.uk/a/<slug>/.

For each article in data/articles.json this writes:
  a/<slug>/index.html  -> the full article (plain HTML, readable without JavaScript), with
                          Open Graph tags and BlogPosting structured data
  a/<slug>/og.jpg      -> 1200x630 preview: the article's cover image if it has a local
                          one, otherwise a title card in the site's style.
It also writes:
  a/article.css        -> a copy of the <style> block in index.html, so article pages
                          always follow the home page's design
  sitemap.xml          -> the home page and every article
The header and footer are copied from index.html too, so edit them there only.
Folders for deleted articles are removed. Run from the repo root (needs Pillow):
  python3 .github/scripts/build_share.py
"""
import hashlib
import html
import json
import math
import os
import re
import shutil
from urllib.parse import quote
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SITE = "https://syafiqkassim.uk"
W, H = 1200, 630
FONTS = os.path.join(os.path.dirname(__file__), "..", "fonts")
BG, INK, MUTED, ACCENT, LINE = (10, 15, 20), (230, 238, 242), (143, 161, 171), (52, 211, 153), (24, 33, 40)
MONTHS = "January February March April May June July August September October November December".split()


def font(name, size, weight):
    f = ImageFont.truetype(os.path.join(FONTS, name), size)
    f.set_variation_by_name(weight)
    return f


def nice_date(d):
    try:
        y, m, day = (int(x) for x in d.split("-"))
        return f"{day} {MONTHS[m - 1]} {y}"
    except (AttributeError, ValueError, IndexError):
        return ""


def wrap(draw, text, fnt, width):
    lines, cur = [], ""
    for word in text.split():
        test = (cur + " " + word).strip()
        if draw.textlength(test, font=fnt) <= width or not cur:
            cur = test
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def title_card(a, out):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    for x in range(0, W, 40):
        d.line([(x, 0), (x, H)], fill=LINE)
    for y in range(0, H, 40):
        d.line([(0, y), (W, y)], fill=LINE)
    glow = Image.new("RGB", (W, H), (0, 0, 0))
    ImageDraw.Draw(glow).ellipse([W - 420, -380, W + 380, 380], fill=(22, 90, 66))
    img = Image.blend(img, Image.composite(glow, img, glow.convert("L").point(lambda v: 255 if v else 0)).filter(ImageFilter.GaussianBlur(120)), 0.55)
    d = ImageDraw.Draw(img)

    mono = font("JetBrainsMono.ttf", 22, "Medium")
    label = "> article" + (" · " + nice_date(a.get("date")) if nice_date(a.get("date")) else "")
    d.text((80, 72), label, font=mono, fill=ACCENT)

    # Largest title size that fits in 4 lines.
    for size in (76, 68, 60, 54, 48, 42):
        tf = font("SpaceGrotesk.ttf", size, "Bold")
        lines = wrap(d, a["title"], tf, W - 160)
        if len(lines) <= 4:
            break
    lines = lines[:4]
    y, lh = 140, int(size * 1.12)
    for ln in lines:
        d.text((80, y), ln, font=tf, fill=INK)
        y += lh

    tags = [t for t in (a.get("tags") or []) if isinstance(t, str)][:3]
    if tags and y + 70 < H - 110:
        tx, tagf = 80, font("JetBrainsMono.ttf", 20, "Medium")
        for t in tags:
            w = d.textlength("#" + t, font=tagf)
            d.rounded_rectangle([tx, y + 28, tx + w + 24, y + 64], radius=6, outline=ACCENT, width=2)
            d.text((tx + 12, y + 33), "#" + t, font=tagf, fill=ACCENT)
            tx += w + 40

    d.line([(80, H - 100), (W - 80, H - 100)], fill=(31, 44, 53), width=2)
    d.text((80, H - 74), "Syafiq Kassim", font=font("SpaceGrotesk.ttf", 30, "Bold"), fill=INK)
    foot = "syafiqkassim.uk"
    d.text((W - 80 - d.textlength(foot, font=mono), H - 68), foot, font=mono, fill=MUTED)
    img.save(out, "JPEG", quality=86, optimize=True, progressive=True)


def cover_card(src, out):
    im = Image.open(src).convert("RGB")
    scale = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    left, top = (im.width - W) // 2, (im.height - H) // 2
    im.crop((left, top, left + W, top + H)).save(out, "JPEG", quality=84, optimize=True, progressive=True)


def esc(s):
    return html.escape(s or "", quote=True)


def cut(text, pattern, what):
    m = re.search(pattern, text, re.S)
    if not m:
        raise SystemExit(f"build_share.py: could not find the {what} in index.html")
    return m.group(1)


def site_parts():
    """Design, header and footer, taken from index.html so there is one place to edit them."""
    with open("index.html", encoding="utf-8") as f:
        home = f.read()
    css = next((c for c in re.findall(r"<style>(.*?)</style>", home, re.S) if "--accent:" in c), None)
    if not css:
        raise SystemExit("build_share.py: could not find the main <style> block in index.html")
    css = ("/* Generated by .github/scripts/build_share.py from index.html. Don't edit by hand. */\n"
           "body{margin:0}img{max-width:100%}[hidden]{display:none!important}\n" + css.strip("\n") + "\n"
           "  .cite a { color: inherit; text-decoration: none; }\n"
           "  .cite a:hover { text-decoration: underline; }\n"
           "  .refs li:target { color: var(--ink); background: var(--accent-soft); border-radius: 4px; }\n")
    header = cut(home, r'(<header id="site-header">.*?</header>)', "header")
    header = header.replace('href="#top" aria-label="Syafiq Kassim, back to top"', 'href="/" aria-label="Syafiq Kassim, home page"')
    header = header.replace('href="#writing"', 'href="/#writing" class="active"')
    header = re.sub(r'href="#', 'href="/#', header)
    fonts = cut(home, r'(<link rel="stylesheet" href="https://fonts\.googleapis\.com/[^>]*>)', "fonts link")
    return css, header, cut(home, r"(<footer>.*?</footer>)", "footer"), fonts


# The next three functions mirror inlineInto(), linkify() and renderBody() in index.html.
def inline(text, nrefs):
    def cite(m):
        n = int(m.group(1))
        inner = f'<a href="#ref-{n}" aria-label="Reference {n}">[{n}]</a>' if 1 <= n <= nrefs else m.group(0)
        return f'<span class="cite">{inner}</span>'
    return re.sub(r"\[(\d+)\]", cite, esc(text))


def linkify(text):
    out = []
    for chunk in re.split(r"(https://\S+)", text):
        out.append(f'<a href="{esc(chunk)}" target="_blank" rel="noopener">{esc(chunk)}</a>'
                   if re.fullmatch(r"https://\S+", chunk) else esc(chunk))
    return "".join(out)


def render_body(body, nrefs):
    out = []
    for block in re.split(r"\n\s*\n", body or ""):
        lines = [ln.strip() for ln in block.strip().split("\n") if ln.strip()]
        if not lines:
            continue
        if len(lines) == 1 and lines[0].startswith("## "):
            out.append(f"<h2>{esc(lines[0][3:])}</h2>")
        elif all(ln.startswith("- ") for ln in lines):
            out.append("<ul>\n" + "\n".join(f"<li>{inline(ln[2:], nrefs)}</li>" for ln in lines) + "\n</ul>")
        else:
            out.append(f"<p>{inline(' '.join(lines), nrefs)}</p>")
    return "\n".join(out)


def page(a, parts, versions):
    _, header, footer, fonts = parts
    slug, title = a["slug"], a["title"]
    url = f"{SITE}/a/{slug}/"
    desc = a.get("summary") or "An article by Syafiq Kassim on cybersecurity, QR code phishing and AI."
    tags = [t for t in (a.get("tags") or []) if isinstance(t, str)]
    refs = [r for r in (a.get("refs") or []) if isinstance(r, str)]
    date = a.get("date") or ""
    og = "".join(f'\n<meta property="article:tag" content="{esc(t)}">' for t in tags)
    if date:
        og = f'\n<meta property="article:published_time" content="{esc(date)}">' + og

    data = {
        "@context": "https://schema.org", "@type": "BlogPosting", "headline": title, "description": desc,
        "url": url, "mainEntityOfPage": url, "image": url + "og.jpg", "inLanguage": "en-GB",
        "author": {"@type": "Person", "name": "Syafiq Kassim", "url": SITE + "/"},
    }
    if date:
        data["datePublished"] = date
    if tags:
        data["keywords"] = tags
    ld = json.dumps(data, ensure_ascii=False, indent=2).replace("<", "\\u003c")

    mins = max(1, math.floor(len((a.get("body") or "").split()) / 200 + 0.5))
    when = f'<time datetime="{esc(date)}">{esc(nice_date(date) or date)}</time>' if date else ""
    meta = when + f"<span>{mins} min read</span>" + "".join(f'<span class="tag">#{esc(t)}</span>' for t in tags)
    summary = f'\n      <p class="reader-summary">{esc(a["summary"])}</p>' if a.get("summary") else ""
    src = (a.get("image") or "").strip()
    cover = ""
    if re.fullmatch(r"(/images/|https://)\S+", src):
        whole = " whole" if a.get("image_whole") is True else ""
        cap = f'\n        <figcaption>{esc(a["image_caption"])}</figcaption>' if a.get("image_caption") else ""
        cover = f"""
      <figure class="reader-cover">
        <img class="cover{whole}" src="{esc(src)}" alt="{esc(a.get("image_alt"))}" width="1600" height="900" fetchpriority="high">{cap}
      </figure>"""
    reflist = ""
    if refs:
        items = "\n".join(f'          <li id="ref-{n}">{linkify(r)}</li>' for n, r in enumerate(refs, 1))
        reflist = f"""
      <section class="refs" aria-labelledby="refs-title">
        <h2 class="label" id="refs-title">References</h2>
        <ol>
{items}
        </ol>
      </section>"""
    wa = "https://wa.me/?text=" + quote(f"{title} {url}", safe="")
    li = "https://www.linkedin.com/sharing/share-offsite/?url=" + quote(url, safe="")
    return f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<!-- Generated by .github/scripts/build_share.py from data/articles.json. Don't edit by hand. -->
<title>{esc(title)} · Syafiq Kassim</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Syafiq Kassim">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{url}og.jpg">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="{W}">
<meta property="og:image:height" content="{H}">
<meta property="og:image:alt" content="{esc(a.get("image_alt") or title)}">
<meta property="article:author" content="Syafiq Kassim">{og}
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0A0F14">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="alternate" type="application/rss+xml" title="Syafiq Kassim: articles" href="/feed.xml">
<script type="application/ld+json">
{ld}
</script>
<script>try {{ const t = localStorage.getItem('theme'); if (t === 'light' || t === 'dark') document.documentElement.dataset.theme = t; }} catch (e) {{}}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
{fonts}
<link rel="stylesheet" href="/a/article.css?v={versions[0]}">
<script src="/article.js?v={versions[1]}" defer></script>
</head>
<body>
{header}
<main id="reader">
  <div class="wrap">
    <article class="reader-inner">
      <a class="back" href="/#writing">&larr; All articles</a>
      <div class="meta">{meta}</div>
      <h1>{esc(title)}</h1>{summary}{cover}
      <div class="article-body">
{render_body(a.get("body"), len(refs))}
      </div>
      <div class="share-bar" id="r-share" role="group" aria-label="Share this article" data-url="{url}">
        <span class="label">Share</span>
        <button class="btn small" id="r-copy" type="button" hidden>Copy link</button>
        <a class="btn small" href="{esc(wa)}" target="_blank" rel="noopener">WhatsApp</a>
        <a class="btn small" href="{esc(li)}" target="_blank" rel="noopener">LinkedIn</a>
        <button class="btn small" id="r-native" type="button" hidden>More…</button>
      </div>{reflist}
    </article>
  </div>
</main>
{footer}
</body>
</html>
"""


def sitemap(articles):
    rows = [f"  <url><loc>{SITE}/</loc></url>"]
    for a in sorted(articles, key=lambda a: a.get("date") or "", reverse=True):
        d = a.get("date") or ""
        mod = f"<lastmod>{d}</lastmod>" if re.fullmatch(r"\d{4}-\d{2}-\d{2}", d) else ""
        rows.append(f"  <url><loc>{SITE}/a/{a['slug']}/</loc>{mod}</url>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "\n".join(rows) + "\n</urlset>\n")


def main():
    with open("data/articles.json", encoding="utf-8") as f:
        articles = [a for a in json.load(f) if isinstance(a, dict) and a.get("slug") and a.get("title")]
    os.makedirs("a", exist_ok=True)
    parts = site_parts()
    with open("a/article.css", "w", encoding="utf-8") as f:
        f.write(parts[0])
    with open("article.js", "rb") as f:
        js = f.read()
    # The ?v= part changes with the content, so browsers never mix an old design with a new page.
    versions = [hashlib.sha256(b).hexdigest()[:8] for b in (parts[0].encode(), js)]
    keep = set()
    for a in articles:
        slug = a["slug"]
        if not slug.replace("-", "").isalnum() or slug.lower() != slug:
            print("skip (bad slug):", slug)
            continue
        keep.add(slug)
        folder = os.path.join("a", slug)
        os.makedirs(folder, exist_ok=True)
        img = (a.get("image") or "").strip()
        local = img.lstrip("/") if img.startswith("/images/") else ""
        if local and os.path.isfile(local) and not a.get("image_whole"):
            cover_card(local, os.path.join(folder, "og.jpg"))
        else:
            title_card(a, os.path.join(folder, "og.jpg"))
        with open(os.path.join(folder, "index.html"), "w", encoding="utf-8") as f:
            f.write(page(a, parts, versions))
    for name in os.listdir("a"):
        if os.path.isdir(os.path.join("a", name)) and name not in keep:
            shutil.rmtree(os.path.join("a", name))
            print("removed:", name)
    with open("sitemap.xml", "w", encoding="utf-8") as f:
        f.write(sitemap([a for a in articles if a["slug"] in keep]))
    print(f"article pages: {len(keep)}")


if __name__ == "__main__":
    main()
