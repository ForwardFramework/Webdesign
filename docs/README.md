# Burleson Welding And Fabrication — website

Static marketing site for [Burleson Welding And Fabrication LLC](https://www.facebook.com/Burlesonwelding),
a welding and metal fabrication shop in Pittsburgh, PA. Built to deploy on Netlify.

**Read [`docs/CONTENT-NOTES.md`](CONTENT-NOTES.md) before
going live** — it lists the placeholder domain and the handful of business details that
need confirming.

## Layout

```
burleson-welding/      <- the deployable site (publish directory)
  index.html           13 indexed pages + /thank-you/ + 404.html
  services/…           5 service landing pages
  assets/              css, js, self-hosted fonts, responsive images
  sitemap.xml  robots.txt  llms.txt  site.webmanifest
tools/
  brand.py             every business fact, service, review, FAQ and area — edit here
  layout.py            <head>, header, footer and all JSON-LD
  build_site.py        page content + generator
netlify.toml           publish dir, security headers, caching, redirects
docs/                  this file + CONTENT-NOTES.md (never published)
```

## Editing

The HTML in `burleson-welding/` is **generated**. Change `tools/` and rebuild:

```bash
python3 tools/build_site.py      # no dependencies beyond the standard library
```

Then commit both the tool change and the regenerated HTML. Common edits:

| Change | File | Where |
| --- | --- | --- |
| Phone, email, address, hours | `tools/brand.py` | top of file |
| Add or reword a service | `tools/brand.py` `SERVICES` + `tools/build_site.py` `SERVICE_BODY` |
| Add a review | `tools/brand.py` `REVIEWS` | flows into the page and the JSON-LD |
| Add an FAQ | `tools/brand.py` `FAQS` | flows into `/faq/` and the `FAQPage` markup |
| Add gallery photos | `burleson-welding/assets/img/` + `GALLERY` in `tools/brand.py` |
| Add a service area | `tools/brand.py` `NEIGHBORHOODS` / `SUBURBS` |

## Deploying to Netlify

1. **New site → Import an existing project → GitHub →** this repository.
2. Netlify reads `netlify.toml`, so the settings are already correct:
   - Publish directory `burleson-welding`
   - **No build command** — the HTML is committed pre-built.
3. Deploy. The contact form is picked up automatically by Netlify Forms (form name
   `quote`); submissions appear under **Forms** in the site dashboard. Add a notification
   email there so enquiries reach the shop inbox.
4. Add the custom domain, let Netlify issue the TLS certificate, then update the domain in
   `tools/brand.py` and redeploy (see CONTENT-NOTES).

Local preview:

```bash
cd burleson-welding && python3 -m http.server 8899
```

## What is built in

**Performance.** No framework, no third-party requests, no web-font CDN. Fonts are
subset and self-hosted as WOFF2 (~52 KB for four faces). Every photo ships as WebP with a
JPEG fallback and a `srcset`; the hero preloads, everything else lazy-loads. Total CSS and
JS is roughly 30 KB uncompressed.

**SEO.** Unique title and meta description per page (all within length limits), canonical
tags, Open Graph and Twitter cards with a generated 1200×630 share image, a clean URL
structure, breadcrumbs, internal linking between every service, `sitemap.xml` and
`robots.txt`.

**Structured data.** A single `@graph` per page carrying `Organization`, `WebSite`,
`LocalBusiness`/`HomeAndConstructionBusiness`/`ProfessionalService` (with `geo`,
`areaServed`, `serviceArea`, `hasOfferCatalog`, `knowsAbout` and `aggregateRating`), the
page node, `BreadcrumbList`, plus `Service`, `FAQPage`, `Review`, `ImageGallery` and
`ItemList` nodes where they apply.

**AEO.** Questions are answered in plain language directly under the heading that asks
them, using native `<details>` so the answer is in the DOM. `FAQPage` markup on six pages.
An `llms.txt` at the root gives answer engines a structured brief of the business, and
`robots.txt` explicitly welcomes GPTBot, ClaudeBot, PerplexityBot, OAI-SearchBot and
Google-Extended.

**GEO.** `geo.region` / `geo.position` / ICBM meta tags, NAP repeated consistently in the
footer and structured data, a dedicated `/service-areas/` page naming 26 Pittsburgh
neighborhoods, 46 boroughs and townships and 5 counties, and city-qualified titles.

**Accessibility.** Zero axe-core violations (WCAG 2.1 A/AA) across the audited pages: skip
link, visible focus rings, a focus-trapped gallery dialog with keyboard navigation,
labelled form fields, underlined inline links, and `prefers-reduced-motion` support.

**Security.** CSP, HSTS, `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`
and `Permissions-Policy` set in `netlify.toml`. The contact form uses a honeypot.
