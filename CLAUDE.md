# syafiqkassim.github.io

Personal academic website of Syafiq Kassim, Gtech. (PhD candidate, School of Computing, UUM; Assistant IT Officer (employer not named on the site); research on QR code phishing / cybersecurity / explainable AI).

- Live: https://syafiqkassim.github.io (GitHub Pages, served from `main`, no build step)
- The owner usually edits through Claude Code on the web. **Reply to him in Malay**; the website content itself is in **English only**. The owner decided (Nov 2026) not to make the site bilingual: don't add a BM version or language switcher for the site. **Exception (Dec 2026): articles only** may have an optional Malay version (`title_bm`, `summary_bm`, `body_bm`), because they are written for Malaysian readers; everything else stays English. Official Malay programme names (e.g. in Training) stay as they are.

## Structure

Almost everything is in `index.html`: inline CSS, inline JS, no framework, no build. Articles are in `data/articles.json`; the CMS lives in `admin/`. Do not add a build tool, package.json or extra frameworks.

Sections (in order, each `<section class="block" id="...">`): `about`, `credentials`, `projects`, `research`, `training`, `csr`, `writing`, `work`, `contact`. Section numbers ("01 / ABOUT") and nav links are recalculated by `syncSections()` in `ui-script`: hidden (empty) sections are skipped and their nav link is hidden.

Data-driven blocks added Nov 2026 (all editable in the CMS, each hidden while its file is empty; never fill them with invented data, only what the owner provides):
- `data/profile.json` (object): `{photo: "/images/profile/…", photo_alt, cv: "/files/….pdf", linkedin, orcid (ID or URL), github}`. Photo shows as a round avatar in the hero; CV adds "Download CV" buttons (hero + Contact); links add buttons in Contact.
- `credentials` section: `data/education.json` `[{qualification, institution?, period?, note?}]` (timeline, file order), `data/certifications.json` `[{name, issuer?, date?: "YYYY-MM", expires?, credential_url?}]`, `data/skills.json` `[{group, items: []}]`. The section hides when all three are empty.
- In `research`: `data/milestones.json` `[{title, date?: "YYYY-MM", status: done|current|planned, note?}]` (PhD journey timeline), `data/publications.json` `[{title, authors, venue, year, type, doi?, url?, bibtex?}]` (newest year first; "S. Kassim"/"Syafiq Kassim" bolded automatically; the old hard-coded publication now lives here), `data/talks.json` `[{title, event?, date?: "YYYY-MM-DD", location?, type?, url?}]` (newest first).

SEO/sharing files: `favicon.svg`, `favicon-32.png`, `apple-touch-icon.png`, `images/og-image.png` (1200×630 link preview), JSON-LD `Person` in `<head>` (add LinkedIn/ORCID/GitHub to its `sameAs` once known), `robots.txt`, `sitemap.xml`. `feed.xml` (RSS) is generated from `data/articles.json` by `.github/scripts/build_feed.py`; the GitHub Action `.github/workflows/feed.yml` reruns it on every change to articles and commits the result, so `git pull` after the CMS publishes an article.

Link previews for articles: articles open at `/#a-<slug>`, but WhatsApp/LinkedIn/Facebook bots ignore `#…` and don't run JS, so they would only see the home page. `.github/scripts/build_share.py` therefore writes a static page per article at `a/<slug>/index.html` (Open Graph tags for that article + instant redirect to `/#a-<slug>`) and a 1200×630 `a/<slug>/og.jpg` (the article's cover image if it has a local one and `image_whole` is false, otherwise a title card drawn with the fonts in `.github/fonts/`). The same workflow regenerates them and deletes folders of removed articles; never edit `a/` by hand. The reader's Share bar (Copy link / WhatsApp / LinkedIn) always gives the `https://syafiqkassim.github.io/a/<slug>/` URL. `404.html` forwards `/a/<slug>/` to `/#a-<slug>` for a new article whose share page hasn't been built yet.

The `projects` section is filled from `data/projects.json` (array of `{title, type: "Work"|"Side project"|"Lab"|"Research", period?, role?, challenge?, actions?, result?, tools?: [], link?: "https://…", link_label?, image?: "/images/projects/…", image_alt?, image_whole?}`), shown in file order, with type filters when more than one type exists, hidden while empty, editable in the CMS. Write project text in English, STAR style, and for work projects never include IPs, hostnames, network layout, configurations, vulnerabilities or confidential vendor details. The owner (Nov 2026) wants his identity led by his PhD at the School of Computing, not his UUMIT job (to avoid any conflict of interest as both staff and student): the owner (Nov 2026) asked for the name UUMIT to be removed from the site entirely: never write "UUMIT" anywhere on the site. His job appears only in the Work section, with the employer described generically as "Malaysian public university", with dates "Nov 2022 – present" (the owner confirmed on 2026-11-30 to keep it generic). Below it, an "Earlier experience" timeline (static HTML, `#earlier-work`) lists his past roles from Dec 2011 to Nov 2022 with dates, title, employer and town only; no duties until he provides them. The past Research Assistant role names STML, Universiti Utara Malaysia on purpose (owner's choice, 2026-11-30): only the current IT job is kept generic. The Aug 2017 overlap between HSAH and Aexis is correct. The PhD must not be linked to his IT job (no wording like "working inside a university IT department gives the research…"). The Work section sits near the bottom with a prominent disclaimer box (also at the top of Projects and in the footer) saying it is a personal site, not an official website of UUM or his employer, and that work projects exclude confidential information. Keep these disclaimers visible. The `csr` section is filled from `data/csr.json` (array of `{organisation, role, description?}`, shown in file order, hidden when empty; editable in the CMS). The `training` section is filled from `data/training.json` (array of `{title, start: "YYYY-MM-DD", end?}`; multi-day courses use one entry with `end`), grouped by year with the newest year open; it is also editable in the CMS. The hero has a "ledger" of credentials (Study / Role / Registration).

## Adding or editing an article

Articles live in **`data/articles.json`**: a JSON array, one object per article. `index.html` fetches it at load time and renders the list (newest first) and the reader page (`#a-<slug>`). The inline `<script id="articles-data">` in `index.html` is just an empty `[]` fallback; don't put articles there.

The owner can also edit articles himself through **Sveltia CMS** at https://syafiqkassim.github.io/admin/ (`admin/index.html` + `admin/config.yml`; sign in with a GitHub token). The CMS commits straight to `main` and may reformat the JSON. So **always `git pull` before editing**, and keep the field names below in sync with `admin/config.yml`.

```json
{
  "slug": "lowercase-words-with-hyphens",
  "title": "Article title",
  "date": "YYYY-MM-DD",
  "tags": ["QR phishing", "Cybersecurity"],
  "image": "/images/articles/file-name.webp",
  "image_whole": false,
  "image_alt": "Short description of the picture",
  "image_caption": "Photo: source or credit",
  "summary": "One or two sentences shown in the article list.",
  "body": "Paragraph text...\n\n## Heading\n\n- list item\n- list item\n\nCite sources as [1], [2].",
  "refs": ["Author. (Year). Title. Publisher. https://..."],
  "title_bm": "Optional Malay title",
  "summary_bm": "Optional Malay summary",
  "body_bm": "Optional Malay body, same format and same [n] citations as body"
}
```

Malay version (optional, added Dec 2026): when `body_bm` is non-empty, the reader shows an "English / Bahasa Melayu" button. The choice is remembered in `localStorage` (`articleLang`) and reflected in the hash (`#a-<slug>/bm`); reader labels (back link, Share, Copy link, References, date, "min bacaan") switch too, and the list shows an `EN · BM` tag. `refs` are shared by both versions, so `body_bm` must keep the same facts, numbers and citation numbers as `body`. `build_share.py` also writes `a/<slug>/bm/index.html` (Malay Open Graph tags, same `og.jpg`, redirect to `/#a-<slug>/bm`), and the Share bar in BM mode gives that URL. The RSS feed stays English. The 10% verbatim-copy rule applies to the Malay text too.

`image`, `image_alt` and `image_caption` are optional. Images are stored in `images/articles/` (the CMS uploads there and converts to WebP, max 1600px). The site only shows `image` values starting with `/images/` or `https://`, always cropped to 16:9 (`.cover`): a 13rem thumbnail beside the title in the list (above it under 560px) and full width at the top of the article. Recommended upload: 1600 × 900 px landscape. `image_whole: true` adds class `whole` (object-fit: contain on a plain background) for square images, diagrams and charts.

Body format (mini-markdown, parsed by `renderBody`):
- Blank line (`\n\n`) between blocks.
- `## ` at the start of a block = heading. A block where every line starts with `- ` = bullet list.
- `[n]` = citation, matching the n-th entry in `refs` (1-based). Only `https://` links in refs become clickable.
- No HTML, bold or italics in the body; it is rendered as text.

Rules:
- Keep the JSON valid (check with `python3 -c "import json;json.load(open('data/articles.json'))"`).
- `slug` must be unique; it becomes the URL `#a-<slug>`.
- Every factual claim or statistic needs a real, verifiable reference. Never invent sources, figures or DOIs; ask the owner if a source is missing.
- Write in your own words. Facts and numbers stay exact, but text copied verbatim from sources must be at most 10% of the body (count runs of 8 or more consecutive words that match a source). Use direct quotes rarely, keep them short, put them in quotation marks and cite them. Before publishing, compare the body against each source and rewrite any close phrasing. The owner does not want to be accused of plagiarism.
- Writing style: clear, for a general audience, British/Malaysian English spelling.

## Design

"Security console" look aimed at cybersecurity employers (redesigned Nov 2026; the owner plans to apply for UK jobs in 2027). Colour tokens are CSS variables on `:root` (light) with dark overrides under `prefers-color-scheme: dark` and `[data-theme="dark"]`; update **both** when changing colours. A header toggle saves the theme in `localStorage`. Fonts: Space Grotesk (display), IBM Plex Sans (body), JetBrains Mono (labels/terminal). Keep it responsive (check at ~375px width; no horizontal scroll) and respect `prefers-reduced-motion`.

Interactive parts live in `<script id="ui-script">` (after `site-script`):
- Hero terminal: commands such as `help`, `whoami`, `skills`, `training`, `csr`, `writing`, `contact`, `sudo hire`. Text is in the `commands` object; keep it factual.
- Typing role line (`roles` array), stats strip (counted from the data files via the `site:data` event / `window.SITE`), scrollspy, scroll reveal, mobile menu.
- "Quish or legit?" lab in Research: `rounds` array of **fictional** scenarios and domains. Don't use real organisations' domains as phishing examples.
- Training filter: tags are assigned from title keywords (`T_TAGS` in `site-script`); add keywords there if a new programme ends up untagged.
- "Platforms and technologies I have been trained on" chips in Work are hard-coded and derived from `data/training.json`; only list things he actually trained on.

## Leftover editor code

The JS contains an owner-only "New article" editor that only works inside a Claude artifact (`window.claude`). On GitHub Pages it stays hidden and does nothing. The old Claude artifact copy of this site is **no longer the source of truth**: this repo is. Don't remove that code unless asked.

## Publishing

1. `git pull` (the CMS may have pushed changes), then make the change in `index.html` or `data/articles.json`.
2. Check the JSON parses and the page has no obvious breakage.
3. Commit with a short clear message and push (or open a PR if working on a branch). GitHub Pages updates in 1–5 minutes.
