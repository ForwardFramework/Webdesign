# Fullers Renovations & Contracting — website

Static marketing site for **Fullers Renovations & Contracting**, a renovation and
contracting company serving Pittsburgh, PA. Built to deploy on Netlify with no
runtime dependencies: plain HTML, one stylesheet, one small JavaScript file and a
self-hosted font.

- **22 pages** — home, 7 service pages + hub, 5 local area pages + hub, about,
  gallery, reviews, contact, thank-you, privacy, 404
- **Brand** taken directly from the company logo: blue `#0263B0`, grays `#6E6F71`
  and `#A8A9AE`, black `#111111`
- **No build dependencies** — the generator is Python 3 standard library only
- **Lighthouse-friendly** — no frameworks, no third-party requests, no tracking

---

## Quick start

```bash
python3 tools/build.py        # regenerate site/ from tools/config.py
python3 tools/validate.py     # check links, JSON-LD, meta, a11y basics
cd site && python3 -m http.server 8000     # preview at http://localhost:8000
```

## Deploy to Netlify

1. Push this repository to GitHub.
2. In Netlify: **Add new site → Import an existing project**, pick the repo.
3. Netlify reads `netlify.toml`, so the settings are already correct:
   - Build command: `python3 tools/build.py`
   - Publish directory: `site`
4. Deploy. The contact forms work immediately — they use
   [Netlify Forms](https://docs.netlify.com/forms/setup/) (`data-netlify="true"`),
   with a honeypot field for spam and a redirect to `/thank-you/`.
5. Turn on form notifications: **Site configuration → Forms → Form notifications
   → Add notification → Email notification**, sending to
   `fullersreno1224@gmail.com`. Without this step, submissions are stored in the
   Netlify dashboard but nobody gets an email.
6. Add the custom domain under **Domain management**, then set the canonical URL:

```bash
# edit SITE_URL in tools/config.py, or build once with an override:
python3 tools/build.py --domain https://www.yourdomain.com
```

The canonical URL is baked into `<link rel="canonical">`, Open Graph tags,
`sitemap.xml`, `robots.txt`, `llms.txt` and every JSON-LD block, so it must match
the live domain before launch.

---

## Editing content

**Everything lives in `tools/config.py`** — phone number, email, hours, the seven
services with their copy and FAQs, the service-area list, the local pages and the
customer reviews. Edit that file, run `python3 tools/build.py`, commit and push.
Netlify rebuilds automatically.

Do not hand-edit files in `site/` other than `site/assets/` — the build overwrites
every generated `index.html`.

| I want to… | Edit |
| --- | --- |
| Change the phone, email or hours | `BUSINESS` in `tools/config.py` |
| Reword a service or add an FAQ | `SERVICES` in `tools/config.py` |
| Add a town to the service list | `AREAS` in `tools/config.py` |
| Add a full local landing page | `AREA_PAGES` in `tools/config.py` |
| Add a customer review | `REVIEWS` in `tools/config.py` |
| Add project photos | drop files in `site/assets/img/gallery/` |
| Change colors, spacing, layout | `site/assets/css/styles.css` |
| Regenerate the logo or social card | `python3 tools/make_assets.py` |

### Adding photos

Drop images into `site/assets/img/gallery/` and rebuild — the gallery page finds
them automatically. See `site/assets/img/gallery/README.md` for naming and sizing.

---

## Brand assets

Everything in `site/assets/img/` is generated from the two logo images in
`brand-source/` by `tools/make_assets.py`, which traces the logo into clean vector
paths:

| File | Use |
| --- | --- |
| `logo-lockup.svg` | Horizontal logo for the header |
| `logo-lockup-light.svg` | Same, for dark backgrounds (footer) |
| `logo-mark.svg` / `logo-mark-light.svg` | House mark on its own |
| `og-image.jpg` | 1200×630 social sharing card |
| `icon-192.png`, `icon-512.png`, `apple-touch-icon.png` | App icons |
| `../favicon.svg`, `../favicon.ico` | Favicons |

Regenerating them needs `Pillow numpy opencv-python-headless fonttools cairosvg`;
the generated files are committed, so a normal build never needs those.

The wordmark is set in [Archivo](https://fonts.google.com/specimen/Archivo)
(SIL Open Font License), self-hosted as a 35 KB variable WOFF2 — no Google Fonts
request, so nothing leaks to a third party and there is no render-blocking
round trip.

---

## SEO / AEO / GEO

**On-page SEO**
- Unique title and meta description on every page, length-checked by `validate.py`
- Canonical URLs, Open Graph and Twitter card tags, `theme-color`
- One `<h1>` per page, semantic landmarks, descriptive `alt` text, breadcrumbs
- `sitemap.xml` with per-page priorities, `robots.txt`, `site.webmanifest`
- Clean directory-style URLs (`/services/kitchen-remodeling/`)
- 301 redirects for short vanity paths (`/kitchens`, `/decks`, `/quote`, …)

**Structured data** (JSON-LD `@graph` on every page)
- `GeneralContractor` / `HomeAndConstructionBusiness` / `LocalBusiness` with NAP,
  geo coordinates, opening hours, service radius, payment methods, offer catalog
  and the Facebook profile as `sameAs`
- `Service` on each service page, with its own scope catalog and `areaServed`
- `FAQPage` on every page that has an FAQ section (22 pages, 90+ Q&As)
- `BreadcrumbList`, `WebSite`, `WebPage`, `ContactPage`, `ImageGallery`
- `Review` for the Facebook recommendation

**AEO (answer engines / AI assistants)**
- `llms.txt` at the site root — a plain-text brief with NAP, services, service
  area and FAQs, formatted for assistants that read it
- Explicit `Allow` rules for GPTBot, OAI-SearchBot, ClaudeBot, PerplexityBot,
  Google-Extended and Applebot-Extended in `robots.txt`
- Question-shaped headings with short, self-contained, quotable answers
- "At a glance" spec tables on service pages (typical cost, timeline, permit
  needed, service area) so an assistant can lift a fact without parsing prose
- Answer-box summary paragraphs that name the business, the service and the city
  in one sentence

**GEO (local search)**
- Dedicated landing pages for Pittsburgh, New Kensington, Monroeville, Plum and
  Lower Burrell, each with genuinely local content and its own FAQ set
- 56 named communities, `geo.*` / `ICBM` meta tags, `GeoCircle` service area
- City and neighborhood names used naturally in headings and body copy

### After launch

1. **Google Business Profile** — claim or verify it. For a local contractor this
   moves the needle more than anything on the site. Use the exact same name,
   phone and hours as this site, and link to the homepage.
2. **Google Search Console** — verify the domain and submit
   `https://yourdomain.com/sitemap.xml`.
3. **Bing Webmaster Tools** — same, it feeds several AI answer engines.
4. **Check NAP consistency** — the name, phone and address must match exactly on
   the site, Google Business Profile, Facebook, Yelp and every directory.
   Mismatches are the single most common local-SEO problem.
5. **Ask for reviews.** One review is thin. Ten Google reviews will outperform
   any amount of on-page work. Once there are several, add them to `REVIEWS` in
   `tools/config.py` and an `aggregateRating` becomes worth adding to the schema.
6. **Add real project photos** — see above. The gallery is the page that converts.

---

## Before you launch — please verify

These were written from the brief and need the owner's confirmation:

- **Pricing ranges.** Every dollar figure on the service pages and in the "at a
  glance" tables is a realistic Pittsburgh-market estimate, **not** a quote from
  Fullers. Replace them in `tools/config.py` (`SERVICES` → `faqs`, and `SPECS` in
  `tools/build.py`) with the real numbers, or delete them.
- **Service area.** The brief says Pittsburgh, PA; the phone number is a Florida
  (352) area code. If the business operates from Florida, or from both, the city
  and area lists need to change.
- **Business hours.** Mon–Fri 7–6, Sat 8–2 is an assumption.
- **Years in business** — "about 20 years" and a 2005 founding date.
- **Insurance and licensing.** The About page says the company is insured and can
  provide a certificate. Confirm this is accurate, and add a PA HICPA contractor
  registration number if one exists — Pennsylvania home improvement contractors
  are generally required to register with the Attorney General and display the
  number in advertising.
- **Reviewer name.** The Facebook recommendation is published as "Anthony Patrick
  Nolan" and dated 2026-05-13. Confirm the spelling and the year.
- **Postal code** `15201` and the map coordinates are a Pittsburgh city-center
  placeholder. If you want a street address in the schema, fill in
  `BUSINESS["street"]` in `tools/config.py`.

---

## Layout

```
├── netlify.toml                Build, headers, redirects
├── brand-source/               Original logo images + Archivo TTFs
├── tools/
│   ├── config.py               ← all site content lives here
│   ├── build.py                Generator (stdlib only)
│   ├── make_assets.py          Logo tracing, favicons, OG image
│   └── validate.py             Link / schema / meta / a11y checks
└── site/                       Netlify publish directory
    ├── index.html, …           Generated — do not hand-edit
    ├── assets/{css,js,img,fonts}
    ├── robots.txt, sitemap.xml, llms.txt, site.webmanifest
    └── favicon.svg, favicon.ico, 404.html
```

## Design tooling

The repository also vendors the [UI/UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill)
Claude Code skills in `.claude/skills/` and registers the
[21st.dev](https://21st.dev) MCP server in `.mcp.json`. Neither is needed to build
or deploy the site. See [.claude/skills/VENDORED.md](.claude/skills/VENDORED.md)
for the upstream version, and set `API_KEY_21ST` in your environment to use the
MCP server.
