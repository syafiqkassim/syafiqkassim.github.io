# syafiqkassim.github.io

Personal website of Syafiq Kassim, Gtech., positioned (Dec 2026) for data centre, infrastructure and cybersecurity roles. Assistant IT Officer (employer not named on the site); EXIN Data Centre Foundation certified. His research interest (owner's decision, 13 Dec 2026) is interdisciplinary: IT work and ADHD/neurodiversity. On the site it is framed as "my family has lived experience of ADHD and autism" (owner's choice, 13 Dec 2026): do not write that he himself has ADHD unless he adds it to a specific article. He is openly the parent of an AuDHD child (owner confirmed 16 Dec 2026): "As a parent of a child who is AuDHD" is fine in articles, but add no other details about the child (name, age, school, results). QR phishing was his earlier focus (2025) and is no longer presented as the main interest. A future PhD in the UK is planned but its field is undecided, so the site does not mention it.

- Live: https://syafiqkassim.uk (custom domain via `CNAME`, set Dec 2026; syafiqkassim.github.io redirects there; GitHub Pages, served from `main`, no build step). Use the .uk domain in all canonical, Open Graph, sitemap, feed and share URLs.
- The owner usually edits through Claude Code on the web. **Reply to him in Malay**; the website content itself is in **English only**. The owner decided (Nov 2026) not to make the site bilingual: don't add a BM version or language switcher. Official Malay programme names (e.g. in Training) stay as they are.

## Structure

Almost everything is in `index.html`: inline CSS, inline JS, no framework, no build. Articles are in `data/articles.json`; the CMS lives in `admin/`. Do not add a build tool, package.json or extra frameworks.

Sections (in order, each `<section class="block" id="...">`): `about`, `expertise`, `work` (heading "Experience"), `projects` ("Applied projects"), `research` ("Research and direction", includes a static "Longer-term direction" card on human-centred computing), `credentials` ("Qualifications"), `training`, `writing`, `csr` ("Community"), `contact`. Keep the IDs: old links use them. Section numbers ("01 / ABOUT") and nav links are recalculated by `syncSections()` in `ui-script`: hidden (empty) sections are skipped and their nav link is hidden.

Data-driven blocks added Nov 2026 (all editable in the CMS, each hidden while its file is empty; never fill them with invented data, only what the owner provides):
- `data/profile.json` (object): `{photo: "/images/profile/…", photo_alt, cv: "/files/….pdf", linkedin, orcid (ID or URL), github}`. Photo shows as a round avatar in the hero; CV adds "Download CV" buttons (hero + Contact); links add buttons in Contact.
- `credentials` section: `data/education.json` `[{qualification, institution?, period?, note?}]` (timeline, file order), `data/certifications.json` `[{name, issuer?, date?: "YYYY-MM", expires?, credential_url?}]`, `data/education.json` and `data/certifications.json` fill `credentials` (hidden when both are empty). `data/skills.json` `[{group, items: []}]` fills the separate `expertise` section (cards; hidden while empty); mark skills from training, a PoC or a backup role in brackets.
- In `research`: `data/milestones.json` `[{title, date?: "YYYY-MM", status: done|current|planned, note?}]` (research milestones timeline), `data/publications.json` `[{title, authors, venue, year, type, doi?, url?, bibtex?}]` (newest year first; "S. Kassim"/"Syafiq Kassim" bolded automatically; the old hard-coded publication now lives here), `data/talks.json` `[{title, event?, date?: "YYYY-MM-DD", location?, type?, url?}]` (newest first).

SEO/sharing files: `favicon.svg`, `favicon-32.png`, `apple-touch-icon.png`, `images/og-image.png` (1200×630 link preview), JSON-LD `Person` in `<head>` (add LinkedIn/ORCID/GitHub to its `sameAs` once known), `robots.txt`, `sitemap.xml`. `feed.xml` (RSS) is generated from `data/articles.json` by `.github/scripts/build_feed.py`; the GitHub Action `.github/workflows/feed.yml` reruns it on every change to articles and commits the result, so `git pull` after the CMS publishes an article.

Article pages (Dec 2026): `.github/scripts/build_share.py` writes a real static page per article at `a/<slug>/index.html` (full text, Open Graph tags, `BlogPosting` JSON-LD, `[n]` citations linked to the references; readable without JavaScript), a 1200×630 `a/<slug>/og.jpg` (the article's cover image if it has a local one and `image_whole` is false, otherwise a title card drawn with the fonts in `.github/fonts/`), `a/article.css` and `sitemap.xml`. The CSS, header and footer are copied from `index.html`, so edit the design there only; `article.js` (theme, menu, share buttons) is hand-written. The workflow regenerates everything when `data/articles.json`, `index.html`, `article.js`, images or the scripts change, and deletes folders of removed articles; never edit `a/` or `sitemap.xml` by hand. The home page list links to `/a/<slug>/`. The in-page reader at `/#a-<slug>` stays for old links and for new articles whose page isn't built yet (`404.html` forwards `/a/<slug>/` there), so don't redirect `#a-` to `/a/`: that could loop. If `renderBody()`, `inlineInto()` or `linkify()` in `index.html` change, change `render_body()`, `inline()` and `linkify()` in `build_share.py` too. RSS links use `/a/<slug>/`, while each `guid` keeps the old `#a-` address so feed readers don't show old articles as new.

The `projects` section is filled from `data/projects.json` (array of `{title, type: "Work"|"Side project"|"Lab"|"Research", period?, role?, challenge?, actions?, result?, tools?: [], link?: "https://…", link_label?, image?: "/images/projects/…", image_alt?, image_whole?}`), shown in file order, with type filters when more than one type exists, hidden while empty, editable in the CMS. Write project text in English, STAR style, and for work projects never include IPs, hostnames, network layout, configurations, vulnerabilities or confidential vendor details. Since Dec 2026 his identity is led by his IT work (infrastructure and security operations). The owner (Nov 2026) asked for the name UUMIT to be removed from the site entirely: never write "UUMIT" anywhere on the site. His job appears only in the Work section, with the employer described generically as "Malaysian public university", with dates "Nov 2022 – present" (the owner confirmed on 2026-11-30 to keep it generic). Below it, an "Earlier experience" timeline (static HTML, `#earlier-work`) lists his past roles from Dec 2011 to Nov 2022 with dates, title, employer and town only; no duties until he provides them. The past Research Assistant role names STML, Universiti Utara Malaysia on purpose (owner's choice, 2026-11-30): only the current IT job is kept generic. The Aug 2017 overlap between HSAH and Aexis is correct. Don't link his research to his IT job (no wording like "working inside a university IT department gives the research…"). Section order (Dec 2026): about, expertise, work, projects, research, credentials, training, writing, csr, contact. Projects may have an optional `focus` field ("Design focus" row: how the tool was designed to be easy to use). The Work section has a prominent disclaimer box (also at the top of Projects and in the footer) saying it is a personal site, not an official website of UUM or his employer, and that work projects exclude confidential information. Keep these disclaimers visible. The `csr` section is filled from `data/csr.json` (array of `{organisation, role, description?}`, shown in file order, hidden when empty; editable in the CMS). The `training` section is filled from `data/training.json` (array of `{title, start: "YYYY-MM-DD", end?}`; multi-day courses use one entry with `end`), grouped by year with the newest year open; it is also editable in the CMS. The hero has a "ledger" of credentials (Study / Role / Registration).

CV (Dec 2026): `files/Syafiq_Kassim_CV.pdf` is generated from `.github/cv/cv.html` (UK style, 2 pages, no photo/date of birth/IC). To update: edit the HTML, then print it to PDF with headless Chrome (`--print-to-pdf --no-pdf-header-footer`) and check it is still 2 pages. Only facts already on the site; employer stays generic in this public copy; no unverified claims (e.g. language levels).

## Adding or editing an article

Articles live in **`data/articles.json`**: a JSON array, one object per article. `index.html` fetches it at load time and renders the list (newest first) and the fallback reader (`#a-<slug>`). The inline `<script id="articles-data">` in `index.html` is just an empty `[]` fallback; don't put articles there.

The owner can also edit articles himself through **Sveltia CMS** at https://syafiqkassim.uk/admin/ (`admin/index.html` + `admin/config.yml`; sign in with a GitHub token). The CMS commits straight to `main` and may reformat the JSON. So **always `git pull` before editing**, and keep the field names below in sync with `admin/config.yml`.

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
  "refs": ["Author. (Year). Title. Publisher. https://..."]
}
```

`image`, `image_alt` and `image_caption` are optional. Images are stored in `images/articles/` (the CMS uploads there and converts to WebP, max 1600px). The site only shows `image` values starting with `/images/` or `https://`, always cropped to 16:9 (`.cover`): a 13rem thumbnail beside the title in the list (above it under 560px) and full width at the top of the article. Recommended upload: 1600 × 900 px landscape. `image_whole: true` adds class `whole` (object-fit: contain on a plain background) for square images, diagrams and charts.

Cover images (owner's request, Dec 2026: every new article gets a cover in the same title-card style). Write a spec in `.github/cover/specs/<slug>.json` (`slug`, `kicker`, `title_html` with `<em>` for the amber words, optional `subtitle`, `panel_html` for the right-hand card) and run `python3 .github/scripts/make_cover.py .github/cover/specs/<slug>.json --png "<draft doc title>.png"`. It renders `.github/cover/template.html` with headless Chrome/Chromium into `images/articles/<slug>.webp` (1600×840). Set `image`, a descriptive `image_alt` and `image_whole: false`. Panel content must match facts in the article (cite the source in a `.note`) and use no real logos, brand names, phone numbers or domains; `{{qr}}` draws a decorative QR that does not scan.

Body format (mini-markdown, parsed by `renderBody`):
- Blank line (`\n\n`) between blocks.
- `## ` at the start of a block = heading. A block where every line starts with `- ` = bullet list.
- `[n]` = citation, matching the n-th entry in `refs` (1-based). Only `https://` links in refs become clickable.
- No HTML, bold or italics in the body; it is rendered as text.

Rules:
- Keep the JSON valid (check with `python3 -c "import json;json.load(open('data/articles.json'))"`).
- `slug` must be unique; it becomes the URL `/a/<slug>/`.
- Every factual claim or statistic needs a real, verifiable reference. Never invent sources, figures or DOIs; ask the owner if a source is missing.
- Write in your own words. Facts and numbers stay exact, but text copied verbatim from sources must be at most 10% of the body (count runs of 8 or more consecutive words that match a source). Use direct quotes rarely, keep them short, put them in quotation marks and cite them. Before publishing, compare the body against each source and rewrite any close phrasing. The owner does not want to be accused of plagiarism.
- Writing style: clear, for a general audience, British/Malaysian English spelling.
- Formal, serious tone (owner's decision, 21 Dec 2026). Never open with "Imagine", "Just imagine", "Picture this" or a second-person scenario ("You are...", "Your phone buzzes..."), and never write "This is only a scenario". Open by stating the issue directly; if a concrete situation helps, describe it in the third person. The owner finds the casual style sounds AI-written.
- Only list study programmes that are in `data/education.json`; describe his research simply as "research" (owner's decision, Dec 2026). Older articles end with "QR phishing has been my main research interest since 2025."; leave them as written. New articles that add a research note use: "My research interest is where IT work meets ADHD."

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
