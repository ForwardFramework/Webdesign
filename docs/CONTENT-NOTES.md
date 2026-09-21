# Content notes — things to verify before launch

This site was built from the logo, the contact details, the public Facebook
recommendations and the project photos supplied. A handful of details were not in that
material. Nothing below is wrong on the site today — these are the points where the
business should confirm or supply the real answer.

## 1. Domain — must be changed

`https://burlesonweldingpgh.com` is a placeholder. It appears in every canonical tag,
Open Graph URL, sitemap entry, `robots.txt` and the structured data.

```bash
# from the repository root, with the real domain (no trailing slash)
sed -i 's|https://burlesonweldingpgh.com|https://YOURDOMAIN.com|' tools/brand.py
python3 tools/build_site.py
```

## 2. Opening hours — deliberately omitted

No hours were supplied, so none are published and none are in the `LocalBusiness`
structured data. Wrong hours are worse than no hours. To add them, put an
`openingHoursSpecification` block in `tools/layout.py::business_node()` and mention the
hours on `/contact/`.

## 3. Map coordinates — approximate

`LAT` / `LON` in `tools/brand.py` (40.4423, -80.0574) are the approximate centroid of the
15205 area, not a surveyed position for 88 Linshaw Ave. Replace them with the exact
coordinates from the Google Business Profile. Google geocodes from the postal address
anyway, so this is a refinement rather than a defect.

## 4. Review rating — how it was derived

Facebook recommendations are a yes/no signal, not a star rating. All 15 public
recommendations are positive, so the `AggregateRating` is published as 5/5 with a count of
15, and each individual `Review` node carries a 5/5 rating. The pages themselves say
"Recommends on Facebook" rather than showing invented star graphics, and `/reviews/`
explains the mapping and links out to Facebook so anyone can verify it.

Note that Google generally ignores self-serving review markup — markup about your own
business, on your own site — for star rich results. It is published here because answer
engines and AI assistants do read it.

One reviewer's date (Thomas Elder, "February 15") was shown by Facebook without a year, so
that review has **no** `datePublished` in the structured data rather than a guessed one.

## 5. Claims that were deliberately softened

- **"Free estimates"** is *not* claimed anywhere; the site says estimates are provided.
  If estimates are free, say so — it is a strong conversion driver. Search
  `tools/build_site.py` for "Request a quote".
- **"Licensed and insured"** is not claimed. Add it once the licence/insurance details are
  confirmed; it belongs in the hero badge list and on `/about/`.
- **Materials** — the copy talks about steel, which the reviews and photos support. If the
  shop also works routinely in stainless or aluminium, add that to the FAQ answer
  "What can you cut on the CNC table?" and to the service pages.
- **Founded 2017** is inferred from the earliest public Facebook recommendation
  (William Durandetto, December 2017). The real founding date may be earlier — it drives
  the "9+ years serving Pittsburgh" figure on the home page.

## 6. Code requirements in the FAQ

The railing-code answer on `/faq/` and `/services/railings/` describes the general
International Residential Code rules Pennsylvania follows (36" guards, 4" sphere, guards
required above a 30" drop). It is written as a rule of thumb and tells the customer to
flag inspection jobs up front. Have the owner confirm it matches how they talk about code
to customers.

## 7. Photos

Only three project photos were supplied. They are used across the gallery, the home page
and the service pages. The gallery links to Facebook for more. Adding 10–20 more photos is
the single highest-value improvement available — drop the files in
`burleson-welding/assets/img/` and add entries to `GALLERY` in `tools/brand.py`.

The interior-railing photo was a Facebook screenshot; the app chrome was cropped out.
