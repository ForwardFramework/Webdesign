"""Page shell: <head>, header, footer and every block of structured data."""

import json
import brand as B


# =====================================================================  JSON-LD
def ld(obj):
    return ('<script type="application/ld+json">\n%s\n</script>'
            % json.dumps(obj, indent=2, ensure_ascii=False))


BUSINESS_ID = B.SITE_URL + "/#business"
WEBSITE_ID = B.SITE_URL + "/#website"
ORG_ID = B.SITE_URL + "/#organization"


def postal_address():
    return {
        "@type": "PostalAddress",
        "streetAddress": B.STREET,
        "addressLocality": B.CITY,
        "addressRegion": B.REGION,
        "postalCode": B.POSTAL,
        "addressCountry": B.COUNTRY,
    }


def area_served():
    served = [{"@type": "City", "name": "Pittsburgh",
               "containedInPlace": {"@type": "AdministrativeArea",
                                    "name": "Allegheny County"}}]
    served += [{"@type": "AdministrativeArea", "name": c} for c in B.COUNTIES]
    served += [{"@type": "Place", "name": n} for n in B.SUBURBS[:24]]
    return served


def service_catalog():
    return {
        "@type": "OfferCatalog",
        "name": "Welding and metal fabrication services",
        "itemListElement": [
            {
                "@type": "Offer",
                "itemOffered": {
                    "@type": "Service",
                    "name": _plain(s["title"]),
                    "description": _plain(s["teaser"]),
                    "url": "%s/services/%s/" % (B.SITE_URL, s["slug"]),
                    "serviceType": _plain(s["title"]),
                    "provider": {"@id": BUSINESS_ID},
                    "areaServed": {"@type": "City", "name": "Pittsburgh"},
                },
            }
            for s in B.SERVICES
        ],
    }


def _plain(s):
    return (s.replace("&amp;", "&").replace("&mdash;", "—").replace("&rsquo;", "’")
             .replace("&ldquo;", "“").replace("&rdquo;", "”").replace("&nbsp;", " "))


def review_nodes(limit=None):
    out = []
    for r in (B.REVIEWS if limit is None else B.REVIEWS[:limit]):
        node = {
            "@type": "Review",
            "author": {"@type": "Person", "name": r["name"]},
            "reviewBody": _plain(r["text"]),
            "reviewRating": {"@type": "Rating", "ratingValue": "5",
                             "bestRating": "5", "worstRating": "1"},
            "itemReviewed": {"@id": BUSINESS_ID},
            "publisher": {"@type": "Organization", "name": "Facebook"},
        }
        if r["iso"]:
            node["datePublished"] = r["iso"]
        out.append(node)
    return out


def aggregate_rating():
    # Every public recommendation on the company's Facebook page is positive;
    # Facebook recommendations are binary, so each is mapped to 5/5.
    return {
        "@type": "AggregateRating",
        "ratingValue": "5",
        "bestRating": "5",
        "worstRating": "1",
        "ratingCount": str(B.REVIEW_COUNT),
        "reviewCount": str(B.REVIEW_COUNT),
    }


def business_node():
    return {
        "@type": ["LocalBusiness", "HomeAndConstructionBusiness", "ProfessionalService"],
        "@id": BUSINESS_ID,
        "name": B.NAME,
        "alternateName": B.PLAIN_SHORT,
        "legalName": B.NAME,
        "slogan": B.TAGLINE,
        "description": (
            "Burleson Welding And Fabrication LLC is a family-run welding and metal "
            "fabrication shop in Pittsburgh, Pennsylvania, building custom indoor and "
            "outdoor railings, CNC plasma-cut artwork and signs, structural and equipment "
            "repairs and one-off custom steel, with mobile welding across Allegheny County."
        ),
        "url": B.SITE_URL + "/",
        "telephone": B.PHONE_TEL,
        "email": B.EMAIL,
        "foundingDate": B.FOUNDED,
        "founder": {"@type": "Person", "name": B.OWNER},
        "address": postal_address(),
        "geo": {"@type": "GeoCoordinates", "latitude": B.LAT, "longitude": B.LON},
        "hasMap": ("https://www.google.com/maps/search/?api=1&query="
                   + "88+Linshaw+Ave+Pittsburgh+PA+15205"),
        "image": [B.SITE_URL + "/assets/img/og-image.jpg",
                  B.SITE_URL + "/assets/img/cnc-sun-panels-1400.jpg",
                  B.SITE_URL + "/assets/img/railing-cnc-panel-960.jpg"],
        "logo": {"@type": "ImageObject", "url": B.SITE_URL + "/assets/img/logo-960.png",
                 "width": 960, "height": 598},
        "sameAs": [B.FACEBOOK],
        "areaServed": area_served(),
        "serviceArea": {
            "@type": "GeoCircle",
            "geoMidpoint": {"@type": "GeoCoordinates",
                            "latitude": B.LAT, "longitude": B.LON},
            "geoRadius": "64000",
        },
        "knowsAbout": [
            "MIG welding", "TIG welding", "stick welding", "CNC plasma cutting",
            "structural steel repair", "custom steel railings", "ornamental ironwork",
            "mobile welding", "metal signage fabrication",
        ],
        "hasOfferCatalog": service_catalog(),
        "aggregateRating": aggregate_rating(),
        "review": review_nodes(6),
        "currenciesAccepted": "USD",
        "parentOrganization": {"@id": ORG_ID},
    }


def organization_node():
    return {
        "@type": "Organization",
        "@id": ORG_ID,
        "name": B.NAME,
        "url": B.SITE_URL + "/",
        "logo": {"@type": "ImageObject", "url": B.SITE_URL + "/assets/img/logo-960.png"},
        "sameAs": [B.FACEBOOK],
        "contactPoint": [{
            "@type": "ContactPoint",
            "telephone": B.PHONE_TEL,
            "email": B.EMAIL,
            "contactType": "customer service",
            "areaServed": "US-PA",
            "availableLanguage": "English",
        }],
    }


def website_node():
    return {
        "@type": "WebSite",
        "@id": WEBSITE_ID,
        "url": B.SITE_URL + "/",
        "name": B.NAME,
        "publisher": {"@id": ORG_ID},
        "inLanguage": "en-US",
    }


def breadcrumb_node(trail, url):
    items = [{"@type": "ListItem", "position": 1, "name": "Home",
              "item": B.SITE_URL + "/"}]
    for i, (label, href) in enumerate(trail, start=2):
        entry = {"@type": "ListItem", "position": i, "name": _plain(label)}
        entry["item"] = B.SITE_URL + href if href else B.SITE_URL + url
        items.append(entry)
    return {"@type": "BreadcrumbList", "itemListElement": items}


def faq_node(faqs):
    return {
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": _plain(f["q"]),
             "acceptedAnswer": {"@type": "Answer", "text": _plain(f["a"])}}
            for f in faqs
        ],
    }


def graph(url, title, description, extra=None, trail=None, page_type="WebPage",
          page_extra=None):
    page = {
        "@type": page_type,
        "@id": B.SITE_URL + url + "#webpage",
        "url": B.SITE_URL + url,
        "name": _plain(title),
        "description": _plain(description),
        "isPartOf": {"@id": WEBSITE_ID},
        "about": {"@id": BUSINESS_ID},
        "inLanguage": "en-US",
        "primaryImageOfPage": {"@type": "ImageObject",
                               "url": B.SITE_URL + "/assets/img/og-image.jpg"},
    }
    if page_extra:
        page.update(page_extra)
    nodes = [organization_node(), website_node(), business_node(), page]
    if trail:
        nodes.append(breadcrumb_node(trail, url))
    if extra:
        nodes.extend(extra)
    return ld({"@context": "https://schema.org", "@graph": nodes})


# ======================================================================  SHELL
def head(url, title, description, *, keywords="", og_image="/assets/img/og-image.jpg",
         og_type="website", robots="index, follow, max-image-preview:large, "
                                  "max-snippet:-1, max-video-preview:-1"):
    canonical = B.SITE_URL + url
    kw = ('\n  <meta name="keywords" content="%s">' % keywords) if keywords else ""
    return """<!doctype html>
<html lang="en-US">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{desc}">{kw}
  <link rel="canonical" href="{canonical}">
  <meta name="robots" content="{robots}">
  <meta name="author" content="{name}">

  <!-- Local / geo signals -->
  <meta name="geo.region" content="US-PA">
  <meta name="geo.placename" content="Pittsburgh, Pennsylvania">
  <meta name="geo.position" content="{lat};{lon}">
  <meta name="ICBM" content="{lat}, {lon}">

  <!-- Open Graph -->
  <meta property="og:type" content="{ogtype}">
  <meta property="og:site_name" content="{name}">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{site}{ogimg}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="Burleson Welding And Fabrication LLC — custom metal fabrication in Pittsburgh, Pennsylvania">
  <meta property="og:locale" content="en_US">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{title}">
  <meta name="twitter:description" content="{desc}">
  <meta name="twitter:image" content="{site}{ogimg}">

  <meta name="theme-color" content="#0a0b0c">
  <link rel="icon" href="/assets/img/favicon.ico" sizes="any">
  <link rel="icon" type="image/png" sizes="32x32" href="/assets/img/favicon-32.png">
  <link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
  <link rel="manifest" href="/site.webmanifest">

  <link rel="preload" as="font" type="font/woff2" href="/assets/fonts/bigshoulders-bold.woff2" crossorigin>
  <link rel="preload" as="font" type="font/woff2" href="/assets/fonts/worksans-regular.woff2" crossorigin>
  <link rel="stylesheet" href="/assets/css/site.css">
""".format(title=title, desc=description, kw=kw, canonical=canonical, robots=robots,
           name=B.NAME, lat=B.LAT, lon=B.LON, ogtype=og_type, site=B.SITE_URL,
           ogimg=og_image)


NAV = [
    ("Home", "/"),
    ("Services", "/services/"),
    ("Gallery", "/gallery/"),
    ("Reviews", "/reviews/"),
    ("Areas", "/service-areas/"),
    ("About", "/about/"),
    ("Contact", "/contact/"),
]


def header(current):
    """Closes <head> (JSON-LD is emitted between head() and header())."""
    def cur(href):
        return ' aria-current="page"' if href == current else ""

    submenu = "".join(
        '<li><a href="/services/%s/">%s</a></li>' % (s["slug"], s["title"])
        for s in B.SERVICES)

    links = []
    for label, href in NAV:
        if label == "Services":
            active = current.startswith("/services")
            links.append(
                '<li class="nav__item nav__item--has-menu">'
                '<button class="nav__toggle" type="button" data-submenu-toggle '
                'aria-expanded="false"%s>Services %s</button>'
                '<ul class="nav__menu">'
                '<li><a href="/services/">All services</a></li>%s</ul></li>'
                % (' style="color:var(--amber)"' if active else "",
                   B.icon("chev"), submenu))
        else:
            links.append('<li class="nav__item"><a class="nav__link" href="%s"%s>%s</a></li>'
                         % (href, cur(href), label))

    return """</head>
<body>
<a class="skip" href="#main">Skip to main content</a>
<header class="site-header">
  <div class="wrap site-header__bar">
    <a class="brand" href="/" aria-label="{name} — home">
      <img src="/assets/img/icon-192.png" width="192" height="192" alt="{name} logo" fetchpriority="high" decoding="async">
      <span class="brand__text">
        <span class="brand__name">Burleson Welding</span>
        <span class="brand__tag">&amp; Fabrication LLC</span>
      </span>
    </a>

    <button class="nav-burger" type="button" data-nav-burger aria-expanded="false" aria-controls="primary-nav">
      {menu}<span class="nav-burger__label">Menu</span>
    </button>

    <nav class="nav" id="primary-nav" aria-label="Main">
      <ul class="nav__list">
        {links}
      </ul>
      <div class="wrap nav__cta-mobile">
        <a class="btn btn--primary btn--block" href="tel:{tel}">{phone_icon} Call {phone}</a>
        <a class="btn btn--ghost btn--block" href="/contact/">Request a quote</a>
      </div>
    </nav>

    <a class="btn btn--primary btn--sm header__cta" href="tel:{tel}" aria-label="Call {phone}">{phone_icon} <span class="header__cta-text">{phone}</span></a>
  </div>
</header>
<div class="hazard" aria-hidden="true"></div>
<main id="main">
""".format(name=B.NAME, menu=B.icon("menu"), links="\n        ".join(links),
           tel=B.PHONE_TEL, phone=B.PHONE_DISPLAY, phone_icon=B.icon("phone"))


def crumbs(trail):
    """trail = [(label, href|None)] — the last item is the current page."""
    items = ['<li><a href="/">Home</a></li>']
    for label, href in trail:
        if href:
            items.append('<li><a href="%s">%s</a></li>' % (href, label))
        else:
            items.append('<li><span aria-current="page">%s</span></li>' % label)
    return ('<nav class="crumbs" aria-label="Breadcrumb"><div class="wrap"><ol>%s</ol>'
            '</div></nav>' % "".join(items))


def cta_band(title="Ready to get it built?",
             text=None,
             primary=("Call " + B.PHONE_DISPLAY, "tel:" + B.PHONE_TEL),
             secondary=("Request a quote", "/contact/")):
    if text is None:
        text = ("Tell us what you need &mdash; a railing, a repair, a sign or something "
                "nobody sells off a shelf. Send a photo and a rough measurement and "
                "you&rsquo;ll get a straight answer on what it takes.")
    return """<section class="cta-band">
  <div class="wrap cta-band__inner">
    <div>
      <h2 class="chrome">{title}</h2>
      <p>{text}</p>
    </div>
    <div class="btn-row">
      <a class="btn btn--primary" href="{ph}">{pi} {pl}</a>
      <a class="btn btn--ghost" href="{sh}">{sl}</a>
    </div>
  </div>
</section>""".format(title=title, text=text, pl=primary[0], ph=primary[1],
                     pi=B.icon("phone"), sl=secondary[0], sh=secondary[1])


def footer():
    services = "".join('<li><a href="/services/%s/">%s</a></li>' % (s["slug"], s["title"])
                       for s in B.SERVICES)
    areas = "".join('<li><a href="/service-areas/">%s</a></li>' % a
                    for a in ["Pittsburgh", "Crafton &amp; Ingram", "Green Tree",
                              "Robinson Township", "Mt. Lebanon &amp; Dormont",
                              "Carnegie &amp; Bridgeville"])
    return """</main>

<footer class="site-footer">
  <div class="wrap site-footer__grid">
    <div class="site-footer__brand">
      <img src="/assets/img/logo-480.png" width="480" height="299" alt="{name}" loading="lazy" decoding="async">
      <p>Family-run welding and metal fabrication in Pittsburgh, PA. Railings, CNC artwork
         and signs, mobile welding, repairs and fresh builds.</p>
      <p class="amber-text"><strong>&ldquo;{tagline}&rdquo;</strong></p>
      <div class="social">
        <a href="{fb}" rel="noopener" target="_blank" aria-label="Burleson Welding And Fabrication on Facebook">{fbi}</a>
      </div>
    </div>

    <div>
      <h2>Services</h2>
      <ul>{services}</ul>
    </div>

    <div>
      <h2>Service areas</h2>
      <ul>{areas}<li><a href="/service-areas/">All areas we serve</a></li></ul>
    </div>

    <div>
      <h2>Contact</h2>
      <address>
        <ul>
          <li><a href="tel:{tel}">{phone}</a></li>
          <li><a href="mailto:{email}">{email}</a></li>
          <li>{street}<br>{city}, {region} {postal}</li>
        </ul>
      </address>
      <ul style="margin-top:1rem">
        <li><a href="/faq/">Frequently asked questions</a></li>
        <li><a href="/contact/">Request a quote</a></li>
        <li><a href="/reviews/">Customer reviews</a></li>
      </ul>
    </div>
  </div>

  <div class="wrap site-footer__legal">
    <p>&copy; <span data-year>2026</span> {name}. All rights reserved.</p>
    <p>{street} &middot; {city}, {region} {postal} &middot; <a href="tel:{tel}">{phone}</a></p>
  </div>
</footer>

<div class="callbar">
  <a class="callbar__call" href="tel:{tel}">{phonei} Call now</a>
  <a class="callbar__quote" href="/contact/">{maili} Get a quote</a>
</div>

<script src="/assets/js/site.js" defer></script>
</body>
</html>
""".format(name=B.NAME, tagline=B.TAGLINE, fb=B.FACEBOOK, fbi=B.icon("facebook"),
           services=services, areas=areas, tel=B.PHONE_TEL, phone=B.PHONE_DISPLAY,
           email=B.EMAIL, street=B.STREET, city=B.CITY, region=B.REGION,
           postal=B.POSTAL, phonei=B.icon("phone"), maili=B.icon("mail"))
