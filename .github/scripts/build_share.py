#!/usr/bin/env python3
"""Build a small static "share page" per article so link previews (WhatsApp, LinkedIn,
Facebook, X) show that article's title, summary and picture instead of the home page.

Articles are read in the browser at /#a-<slug>, but link-preview bots ignore everything
after "#" and don't run JavaScript. So for each article this writes:
  a/<slug>/index.html  -> Open Graph tags + an instant redirect to /#a-<slug>
  a/<slug>/bm/index.html -> the same for the optional Malay version (title_bm, summary_bm,
                          body_bm), forwarding to /#a-<slug>/bm and reusing ../og.jpg
  a/<slug>/og.jpg      -> 1200x630 preview: the article's cover image if it has a local
                          one, otherwise a title card in the site's style.
Folders for deleted articles are removed. Run from the repo root (needs Pillow):
  python3 .github/scripts/build_share.py
"""
import html
import json
import os
import shutil
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SITE = "https://syafiqkassim.github.io"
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
    foot = "syafiqkassim.github.io"
    d.text((W - 80 - d.textlength(foot, font=mono), H - 68), foot, font=mono, fill=MUTED)
    img.save(out, "JPEG", quality=86, optimize=True, progressive=True)


def cover_card(src, out):
    im = Image.open(src).convert("RGB")
    scale = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    left, top = (im.width - W) // 2, (im.height - H) // 2
    im.crop((left, top, left + W, top + H)).save(out, "JPEG", quality=84, optimize=True, progressive=True)


def has_bm(a):
    return isinstance(a.get("body_bm"), str) and a["body_bm"].strip() != ""


def page(a, bm=False):
    slug, e = a["slug"], lambda s: html.escape(s or "", quote=True)
    base = f"{SITE}/a/{slug}/"
    url, target = (base + "bm/", f"/#a-{slug}/bm") if bm else (base, f"/#a-{slug}")
    title = (a.get("title_bm") or a["title"]) if bm else a["title"]
    if bm:
        desc = a.get("summary_bm") or "Artikel oleh Syafiq Kassim tentang keselamatan siber, pancingan data kod QR dan AI."
    else:
        desc = a.get("summary") or "An article by Syafiq Kassim on cybersecurity, QR code phishing and AI."
    lang, opening = ("ms", "Membuka") if bm else ("en", "Opening")
    locale = '\n<meta property="og:locale" content="ms_MY">' if bm else ""
    tags = "".join(f'\n<meta property="article:tag" content="{e(t)}">' for t in (a.get("tags") or []) if isinstance(t, str))
    date = f'\n<meta property="article:published_time" content="{e(a["date"])}">' if a.get("date") else ""
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<!-- Generated by .github/scripts/build_share.py from data/articles.json. Don't edit by hand. -->
<title>{e(title)} · Syafiq Kassim</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Syafiq Kassim">
<meta property="og:title" content="{e(title)}">{locale}
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{base}og.jpg">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="{W}">
<meta property="og:image:height" content="{H}">
<meta property="og:image:alt" content="{e(a.get("image_alt") or title)}">
<meta property="article:author" content="Syafiq Kassim">{date}{tags}
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<meta http-equiv="refresh" content="0; url={target}">
<script>location.replace({json.dumps(target)});</script>
<style>body{{font:16px/1.5 system-ui,sans-serif;background:#0A0F14;color:#E6EEF2;display:grid;place-items:center;min-height:100vh;margin:0;padding:16px;text-align:center}}a{{color:#34D399}}</style>
</head>
<body>
<p>{opening} <a href="{target}">{e(title)}</a>…</p>
</body>
</html>
"""


def main():
    with open("data/articles.json", encoding="utf-8") as f:
        articles = [a for a in json.load(f) if isinstance(a, dict) and a.get("slug") and a.get("title")]
    os.makedirs("a", exist_ok=True)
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
            f.write(page(a))
        bm_dir = os.path.join(folder, "bm")
        if has_bm(a):
            os.makedirs(bm_dir, exist_ok=True)
            with open(os.path.join(bm_dir, "index.html"), "w", encoding="utf-8") as f:
                f.write(page(a, bm=True))
        elif os.path.isdir(bm_dir):
            shutil.rmtree(bm_dir)
    for name in os.listdir("a"):
        if os.path.isdir(os.path.join("a", name)) and name not in keep:
            shutil.rmtree(os.path.join("a", name))
            print("removed:", name)
    print(f"share pages: {len(keep)}")


if __name__ == "__main__":
    main()
