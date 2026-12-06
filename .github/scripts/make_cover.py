#!/usr/bin/env python3
"""Draw an article cover (title card) in the site's standard style.

Usage:
    python3 .github/scripts/make_cover.py SPEC.json [--png OUT.png] [--no-webp]

SPEC.json:
{
  "slug": "article-slug",                      # output: images/articles/<slug>.webp
  "kicker": "QUISHING · EXPLAINER",            # small teal label above the title
  "title_html": "Why a Phishing Page Can Get <em>Past Your MFA</em>",   # <em> = amber words
  "subtitle": "Session tokens and phishing-resistant sign-in",          # optional
  "panel_html": "<div class=\"card\">...</div>"                          # right-hand illustration
}

panel_html uses the helper classes in .github/cover/template.html (card, label, row, row.hl,
row.warn, badge teal/red/amber/ghost, dash, note, big, bar, flex, t-teal/t-amber/t-red/t-muted,
qrframe). Put {{qr}} inside it to get a decorative, NON-scannable QR-like pattern.
Never use real logos, brand names, real phone numbers or real domains in a panel.

Needs Google Chrome or Chromium (headless) and Pillow. Output is 1600x840 (16:9-ish, same as the
existing covers); the site crops covers to 16:9.
"""
import argparse, hashlib, html, json, os, random, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEMPLATE = ROOT / ".github/cover/template.html"
W, H = 1600, 840


def fake_qr(seed: str, n: int = 25, px: int = 9) -> str:
    """Decorative QR-looking SVG. Random modules plus three finder squares; it does not decode."""
    rnd = random.Random(hashlib.sha256(seed.encode()).hexdigest())
    size = n * px
    rects = []
    def finder(x, y):
        rects.append(f'<rect x="{x*px}" y="{y*px}" width="{7*px}" height="{7*px}" fill="#e8f0f2"/>')
        rects.append(f'<rect x="{(x+1)*px}" y="{(y+1)*px}" width="{5*px}" height="{5*px}" fill="#142231"/>')
        rects.append(f'<rect x="{(x+2)*px}" y="{(y+2)*px}" width="{3*px}" height="{3*px}" fill="#e8f0f2"/>')
    for (x, y) in [(0, 0), (n - 7, 0), (0, n - 7)]:
        finder(x, y)
    for y in range(n):
        for x in range(n):
            if (x < 8 and y < 8) or (x >= n - 8 and y < 8) or (x < 8 and y >= n - 8):
                continue
            if rnd.random() < 0.47:
                rects.append(f'<rect x="{x*px+1}" y="{y*px+1}" width="{px-2}" height="{px-2}" rx="1.5" fill="#e8f0f2"/>')
    pad, L, s = 16, 34, size + 32          # teal scanner corners around the code
    c = "#4fd1c5"
    corners = "".join(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="5" stroke-linecap="round"/>' for d in (
        f"M2 {L} V2 H{L}", f"M{s-L} 2 H{s-2} V{L}", f"M2 {s-L} V{s-2} H{L}", f"M{s-L} {s-2} H{s-2} V{s-L}"))
    return (f'<span class="qrframe"><svg width="{s}" height="{s}" viewBox="0 0 {s} {s}" xmlns="http://www.w3.org/2000/svg">'
            f'{corners}<g transform="translate({pad} {pad})">{"".join(rects)}</g></svg></span>')


def find_chrome() -> str:
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome"):
        p = shutil.which(name)
        if p:
            return p
    # Playwright's bundled Chromium, if installed
    for p in Path.home().glob(".cache/ms-playwright/chromium-*/chrome-linux*/chrome"):
        return str(p)
    sys.exit("Chrome/Chromium not found (install google-chrome, chromium, or `pip install playwright && playwright install chromium`).")


def render(spec: dict, png_out: Path):
    title_text = html.unescape(__import__("re").sub("<[^>]+>", "", spec["title_html"]))
    sub = spec.get("subtitle", "").strip()
    page = TEMPLATE.read_text(encoding="utf-8")
    page = (page.replace("{{kicker}}", html.escape(spec["kicker"]))
                .replace("{{title_class}}", "long" if len(title_text) > 46 else "")
                .replace("{{title_html}}", spec["title_html"])
                .replace("{{sub_html}}", f'<div class="sub">{html.escape(sub)}</div>' if sub else "")
                .replace("{{panel_html}}", spec["panel_html"].replace("{{qr}}", fake_qr(spec["slug"]))))
    # The page must sit next to the template so ../fonts/ resolves.
    with tempfile.NamedTemporaryFile("w", suffix=".html", dir=TEMPLATE.parent, delete=False, encoding="utf-8") as f:
        f.write(page)
        tmp = Path(f.name)
    try:
        with tempfile.TemporaryDirectory() as prof:
            subprocess.run([find_chrome(), "--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
                            f"--user-data-dir={prof}", "--force-device-scale-factor=1",
                            f"--window-size={W},{H}", "--virtual-time-budget=4000",
                            f"--screenshot={png_out}", tmp.as_uri()],
                           check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
    finally:
        tmp.unlink(missing_ok=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--png", help="also keep a PNG copy here (e.g. for the Drive drafts folder)")
    ap.add_argument("--no-webp", action="store_true", help="do not write images/articles/<slug>.webp")
    a = ap.parse_args()
    spec = json.loads(Path(a.spec).read_text(encoding="utf-8"))
    from PIL import Image
    png = Path(a.png) if a.png else Path(tempfile.mkstemp(suffix=".png")[1])
    render(spec, png)
    im = Image.open(png).convert("RGB")
    if im.size != (W, H):
        im = im.resize((W, H), Image.LANCZOS)
        im.save(png)
    if not a.no_webp:
        out = ROOT / "images/articles" / f"{spec['slug']}.webp"
        im.save(out, "WEBP", quality=88, method=6)
        print(out.relative_to(ROOT))
    if a.png:
        print(png)
    else:
        os.unlink(png)


if __name__ == "__main__":
    main()
