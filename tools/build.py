#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Static site generator for Fullers Renovations & Contracting.

    python3 tools/build.py [--domain https://example.com]

Reads tools/config.py, writes the deployable site into site/. No third-party
dependencies — Python 3.8+ standard library only, so Netlify can run it.
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import shutil
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import config as C  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "site")
B = C.BUSINESS
SITE_URL = C.SITE_URL.rstrip("/")
TODAY = date.today().isoformat()

PHONE = B["phone_display"]
TEL = "tel:" + B["phone_e164"]
MAILTO = "mailto:" + B["email"]

pages_built: list[tuple[str, str]] = []  # (url path, changefreq-priority key)


# ===========================================================================
# Small helpers
# ===========================================================================
def e(text: str) -> str:
    return html.escape(text, quote=True)


def url_for(path: str) -> str:
    path = path.strip("/")
    return "/" if not path else "/%s/" % path


def abs_url(path: str) -> str:
    return SITE_URL + url_for(path)


def slugify(value: str) -> str:
    value = re.sub(r"[^a-z0-9]+", "-", value.lower())
    return value.strip("-")


# ===========================================================================
# Icons
# ===========================================================================
ICONS = {
    "phone": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.6 10.8c1.4 2.8 3.8 5.1 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.2.4 2.4.6 3.7.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1C10.7 21 3 13.3 3 3.9c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.7.1.3 0 .7-.2 1l-2.3 2.2z"/></svg>',
    "mail": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 4H4a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V6a2 2 0 0 0-2-2zm0 4.2-8 4.8-8-4.8V6l8 4.8L20 6v2.2z"/></svg>',
    "pin": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a7 7 0 0 0-7 7c0 5.3 7 13 7 13s7-7.7 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z"/></svg>',
    "clock": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm1 10.6V6h-2v7.4l5 3 1-1.7-4-2.1z"/></svg>',
    "check": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9.6 16.7 5 12.1l1.6-1.6 3 3 7.8-7.8L19 7.3z"/></svg>',
    "star": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m12 17.3-6.2 3.7 1.7-7L2 9.2l7.1-.6L12 2l2.9 6.6 7.1.6-5.5 4.8 1.7 7z"/></svg>',
    "facebook": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M22 12a10 10 0 1 0-11.6 9.9v-7H7.9V12h2.5V9.8c0-2.5 1.5-3.9 3.8-3.9 1.1 0 2.2.2 2.2.2v2.5h-1.3c-1.2 0-1.6.8-1.6 1.6V12h2.8l-.4 2.9h-2.4v7A10 10 0 0 0 22 12z"/></svg>',
    "menu_open": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 6h18v2H3zm0 5h18v2H3zm0 5h18v2H3z"/></svg>',
    "menu_close": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m19 6.4-1.4-1.4-5.6 5.6-5.6-5.6L5 6.4l5.6 5.6L5 17.6 6.4 19l5.6-5.6 5.6 5.6 1.4-1.4-5.6-5.6z"/></svg>',
    "image": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21 5H3a1 1 0 0 0-1 1v12a1 1 0 0 0 1 1h18a1 1 0 0 0 1-1V6a1 1 0 0 0-1-1zm-1 11.1-4.3-4.3-3 3-2.2-2.2L4 18V7h16v9.1zM8.5 11a1.5 1.5 0 1 0 0-3 1.5 1.5 0 0 0 0 3z"/></svg>',
}

SERVICE_ICONS = {
    "kitchen": '<path d="M3 3h18v18H3z"/><path d="M3 10h18M8 3v7M8 14h3M16 14v4"/>',
    "bath": '<path d="M4 12h16v3a4 4 0 0 1-4 4H8a4 4 0 0 1-4-4v-3z"/><path d="M6 12V6a2 2 0 0 1 4 0"/><path d="M9 6h2M5 19l-1 2M19 19l1 2"/>',
    "tile": '<path d="M3 3h8v8H3zM13 3h8v8h-8zM3 13h8v8H3zM13 13h8v8h-8z"/>',
    "deck": '<path d="M3 20h18M5 20V9M9 20V9M13 20V9M17 20V9"/><path d="M2 9h20L12 3 2 9z"/>',
    "patio": '<path d="M3 21h18M5 17h14v4H5zM7 17V9m10 8V9"/><path d="M4 9h16L12 3 4 9z"/>',
    "interior": '<path d="M3 21V9l9-6 9 6v12"/><path d="M9 21v-7h6v7"/>',
    "paint": '<path d="M5 3h12v6H5z"/><path d="M17 6h2a2 2 0 0 1 2 2v3a2 2 0 0 1-2 2h-6"/><path d="M11 13h2v3h-2zM10 16h4v5h-4z"/>',
}


def service_icon(key: str) -> str:
    return (
        '<span class="service-icon" aria-hidden="true"><svg viewBox="0 0 24 24">%s</svg></span>'
        % SERVICE_ICONS.get(key, SERVICE_ICONS["interior"])
    )


def stars(count: int = 5) -> str:
    return (
        '<span class="stars" role="img" aria-label="%d out of 5 stars">%s</span>'
        % (count, ICONS["star"] * count)
    )


# ===========================================================================
# Structured data
# ===========================================================================
ORG_ID = SITE_URL + "/#business"
SITE_ID = SITE_URL + "/#website"


def business_node() -> dict:
    address = {
        "@type": "PostalAddress",
        "addressLocality": B["city"],
        "addressRegion": B["region"],
        "postalCode": B["postal_code"],
        "addressCountry": B["country"],
    }
    if B["street"]:
        address["streetAddress"] = B["street"]

    node = {
        "@type": ["GeneralContractor", "HomeAndConstructionBusiness", "LocalBusiness"],
        "@id": ORG_ID,
        "name": B["name"],
        "legalName": B["legal_name"],
        "description": (
            "Fullers Renovations & Contracting is a Pittsburgh, Pennsylvania renovation and "
            "remodeling contractor specializing in kitchen remodeling, bathroom remodeling, tile "
            "installation, deck building, patios and interior renovations."
        ),
        "url": SITE_URL + "/",
        "telephone": B["phone_e164"],
        "email": B["email"],
        "priceRange": B["price_range"],
        "foundingDate": B["founded"],
        "currenciesAccepted": "USD",
        "paymentAccepted": "Cash, Check, Credit Card",
        "address": address,
        "geo": {"@type": "GeoCoordinates", "latitude": B["latitude"], "longitude": B["longitude"]},
        "areaServed": [
            {"@type": "City", "name": name, "addressRegion": B["region"], "addressCountry": "US"}
            for name in C.AREAS[:26]
        ],
        "serviceArea": {
            "@type": "GeoCircle",
            "geoMidpoint": {
                "@type": "GeoCoordinates",
                "latitude": B["latitude"],
                "longitude": B["longitude"],
            },
            "geoRadius": str(B["service_radius_m"]),
        },
        "logo": {
            "@type": "ImageObject",
            "url": SITE_URL + "/assets/img/icon-512.png",
            "width": 512,
            "height": 512,
        },
        "image": SITE_URL + "/assets/img/og-image.jpg",
        "sameAs": [B["facebook"]],
        "knowsAbout": [s["name"] for s in C.SERVICES],
        "openingHoursSpecification": [
            {
                "@type": "OpeningHoursSpecification",
                "dayOfWeek": block["days"],
                "opens": block["open"],
                "closes": block["close"],
            }
            for block in B["hours"]
        ],
        "hasOfferCatalog": {
            "@type": "OfferCatalog",
            "name": "Renovation and contracting services",
            "itemListElement": [
                {
                    "@type": "Offer",
                    "itemOffered": {
                        "@type": "Service",
                        "name": s["name"],
                        "url": abs_url("services/" + s["slug"]),
                    },
                }
                for s in C.SERVICES
            ],
        },
        "contactPoint": {
            "@type": "ContactPoint",
            "telephone": B["phone_e164"],
            "email": B["email"],
            "contactType": "customer service",
            "areaServed": "US-PA",
            "availableLanguage": "English",
        },
    }
    if C.REVIEWS:
        node["review"] = [
            {
                "@type": "Review",
                "datePublished": r["date"],
                "reviewRating": {
                    "@type": "Rating",
                    "ratingValue": r["rating"],
                    "bestRating": 5,
                    "worstRating": 1,
                },
                "author": {"@type": "Person", "name": r["author"]},
                "reviewBody": r["body"],
            }
            for r in C.REVIEWS
        ]
    return node


def website_node() -> dict:
    return {
        "@type": "WebSite",
        "@id": SITE_ID,
        "url": SITE_URL + "/",
        "name": B["name"],
        "publisher": {"@id": ORG_ID},
        "inLanguage": "en-US",
    }


def breadcrumb_node(trail: list[tuple[str, str]]) -> dict:
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": i + 1,
                "name": name,
                "item": abs_url(path),
            }
            for i, (name, path) in enumerate(trail)
        ],
    }


def faq_node(faqs: list[tuple[str, str]]) -> dict:
    return {
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
            for q, a in faqs
        ],
    }


def webpage_node(page: dict) -> dict:
    node = {
        "@type": "WebPage",
        "@id": abs_url(page["path"]) + "#webpage",
        "url": abs_url(page["path"]),
        "name": page["title"],
        "description": page["description"],
        "isPartOf": {"@id": SITE_ID},
        "about": {"@id": ORG_ID},
        "inLanguage": "en-US",
        "primaryImageOfPage": {"@type": "ImageObject", "url": SITE_URL + "/assets/img/og-image.jpg"},
    }
    if page.get("trail"):
        node["breadcrumb"] = {"@type": "BreadcrumbList", "@id": abs_url(page["path"]) + "#breadcrumb"}
    return node


# ===========================================================================
# Layout
# ===========================================================================
NAV = [
    ("Home", "", None),
    ("Services", "services", "services"),
    ("Service Areas", "service-areas", "areas"),
    ("Gallery", "gallery", None),
    ("Reviews", "reviews", None),
    ("About", "about", None),
    ("Contact", "contact", None),
]


def nav_html(active: str) -> str:
    items = []
    for label, path, dropdown in NAV:
        current = ' aria-current="page"' if active == (path or "home") else ""
        if dropdown == "services":
            sub = "".join(
                '<li><a href="%s">%s</a></li>'
                % (url_for("services/" + s["slug"]), e(s["nav"]))
                for s in C.SERVICES
            )
            items.append(
                '<li class="has-dropdown"><a href="%s"%s>%s</a>'
                '<ul class="dropdown"><li><a href="%s"><strong>All services</strong></a></li>%s</ul></li>'
                % (url_for(path), current, e(label), url_for("services"), sub)
            )
        elif dropdown == "areas":
            sub = "".join(
                '<li><a href="%s">%s, PA</a></li>' % (url_for("service-areas/" + a["slug"]), e(a["name"]))
                for a in C.AREA_PAGES
            )
            items.append(
                '<li class="has-dropdown"><a href="%s"%s>%s</a>'
                '<ul class="dropdown"><li><a href="%s"><strong>All service areas</strong></a></li>%s</ul></li>'
                % (url_for(path), current, e(label), url_for("service-areas"), sub)
            )
        else:
            items.append('<li><a href="%s"%s>%s</a></li>' % (url_for(path), current, e(label)))
    return "".join(items)


def header_html(active: str) -> str:
    return """<div class="topbar">
  <div class="container">
    <ul class="topbar-list">
      <li>%(pin)s <span>Serving Pittsburgh &amp; the Alle-Kiski Valley</span></li>
      <li>%(clock)s <span>Mon&ndash;Fri 7am&ndash;6pm &middot; Sat 8am&ndash;2pm</span></li>
    </ul>
    <ul class="topbar-list">
      <li>%(mail)s <a href="%(mailto)s">%(email)s</a></li>
      <li>%(phone)s <a href="%(tel)s">%(phone_display)s</a></li>
    </ul>
  </div>
</div>
<header class="site-header">
  <div class="container">
    <a class="brand" href="/" aria-label="%(name)s &mdash; home">
      <img src="/assets/img/logo-lockup.svg" alt="%(name)s logo" width="333" height="74" fetchpriority="high">
    </a>
    <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="primary-nav" aria-label="Open navigation menu">
      %(menu_open)s<span>Menu</span>
    </button>
    <nav class="main-nav" id="primary-nav" data-open="false" aria-label="Main">
      <button class="nav-close" type="button" aria-label="Close navigation menu">%(menu_close)s<span>Close</span></button>
      <ul>%(nav)s</ul>
      <a class="btn btn--primary header-cta" href="%(tel)s">%(phone)s %(phone_display)s</a>
    </nav>
  </div>
</header>""" % {
        "pin": ICONS["pin"],
        "clock": ICONS["clock"],
        "mail": ICONS["mail"],
        "phone": ICONS["phone"],
        "mailto": MAILTO,
        "email": e(B["email"]),
        "tel": TEL,
        "phone_display": e(PHONE),
        "name": e(B["name"]),
        "menu_open": ICONS["menu_open"],
        "menu_close": ICONS["menu_close"],
        "nav": nav_html(active),
    }


def footer_html() -> str:
    service_links = "".join(
        '<li><a href="%s">%s</a></li>' % (url_for("services/" + s["slug"]), e(s["name"]))
        for s in C.SERVICES
    )
    area_links = "".join(
        '<li><a href="%s">%s, PA</a></li>' % (url_for("service-areas/" + a["slug"]), e(a["name"]))
        for a in C.AREA_PAGES
    )
    hours_rows = "".join(
        "<tr><th scope=\"row\">%s</th><td>%s</td></tr>" % (e(d), e(h)) for d, h in B["hours_display"]
    )
    return """<footer class="site-footer">
  <div class="container">
    <div class="footer-grid">
      <div class="footer-brand">
        <img src="/assets/img/logo-lockup-light.svg" alt="%(name)s" width="333" height="74" loading="lazy">
        <p>Kitchens, bathrooms, tile, decks, patios and interior renovations throughout Pittsburgh
           and the surrounding communities. One crew, written pricing, clean job sites.</p>
        <div class="social-row">
          <a href="%(facebook)s" rel="noopener" target="_blank" aria-label="%(name)s on Facebook">%(fb)s</a>
        </div>
      </div>
      <div>
        <h2>Services</h2>
        <ul>%(services)s</ul>
      </div>
      <div>
        <h2>Service Areas</h2>
        <ul>%(areas)s<li><a href="/service-areas/">See all areas</a></li></ul>
      </div>
      <div>
        <h2>Contact</h2>
        <ul class="footer-contact">
          <li>%(phone)s<a href="%(tel)s">%(phone_display)s</a></li>
          <li>%(mail)s<a href="%(mailto)s">%(email)s</a></li>
          <li>%(pin)s<span>%(city)s, %(region)s<br>Serving a 40&#8209;mile radius</span></li>
        </ul>
        <table class="hours" style="margin-top:1.2rem">
          <caption class="visually-hidden">Business hours</caption>
          <tbody>%(hours)s</tbody>
        </table>
      </div>
    </div>
    <div class="footer-bottom">
      <p>&copy; <span data-year>%(year)s</span> %(name)s. All rights reserved.</p>
      <ul>
        <li><a href="/contact/">Request an estimate</a></li>
        <li><a href="/privacy/">Privacy Policy</a></li>
        <li><a href="/sitemap.xml">Sitemap</a></li>
      </ul>
    </div>
  </div>
</footer>
<div class="call-bar">
  <a class="cb-call" href="%(tel)s">%(phone)s Call Now</a>
  <a class="cb-quote" href="/contact/">%(mail)s Free Estimate</a>
</div>""" % {
        "name": e(B["name"]),
        "facebook": e(B["facebook"]),
        "fb": ICONS["facebook"],
        "services": service_links,
        "areas": area_links,
        "phone": ICONS["phone"],
        "tel": TEL,
        "phone_display": e(PHONE),
        "mail": ICONS["mail"],
        "mailto": MAILTO,
        "email": e(B["email"]),
        "pin": ICONS["pin"],
        "city": e(B["city"]),
        "region": e(B["region"]),
        "hours": hours_rows,
        "year": date.today().year,
    }


def breadcrumbs_html(trail: list[tuple[str, str]]) -> str:
    if not trail or len(trail) < 2:
        return ""
    items = []
    for i, (name, path) in enumerate(trail):
        last = i == len(trail) - 1
        if last:
            items.append('<li><span aria-current="page">%s</span></li>' % e(name))
        else:
            items.append('<li><a href="%s">%s</a></li>' % (url_for(path), e(name)))
    return (
        '<nav class="breadcrumbs" aria-label="Breadcrumb"><div class="container"><ol>%s</ol></div></nav>'
        % "".join(items)
    )


def render(page: dict) -> str:
    """Wrap page content in the full HTML document."""
    canonical = abs_url(page["path"])
    graph = [business_node(), website_node(), webpage_node(page)]
    if page.get("trail") and len(page["trail"]) > 1:
        node = breadcrumb_node(page["trail"])
        node["@id"] = canonical + "#breadcrumb"
        graph.append(node)
    if page.get("faqs"):
        graph.append(faq_node(page["faqs"]))
    graph.extend(page.get("schema", []))

    jsonld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))

    robots = page.get("robots", "index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1")

    return """<!DOCTYPE html>
<html lang="en-US">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(title)s</title>
<meta name="description" content="%(description)s">
<link rel="canonical" href="%(canonical)s">
<meta name="robots" content="%(robots)s">
<meta name="author" content="%(name)s">
<meta name="geo.region" content="US-PA">
<meta name="geo.placename" content="Pittsburgh, Pennsylvania">
<meta name="geo.position" content="%(lat)s;%(lon)s">
<meta name="ICBM" content="%(lat)s, %(lon)s">
<meta name="theme-color" content="#0263B0">
<meta property="og:type" content="website">
<meta property="og:site_name" content="%(name)s">
<meta property="og:locale" content="en_US">
<meta property="og:title" content="%(og_title)s">
<meta property="og:description" content="%(description)s">
<meta property="og:url" content="%(canonical)s">
<meta property="og:image" content="%(site)s/assets/img/og-image.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="%(name)s &mdash; kitchens, baths, tile, decks and patios in Pittsburgh, PA">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="%(og_title)s">
<meta name="twitter:description" content="%(description)s">
<meta name="twitter:image" content="%(site)s/assets/img/og-image.jpg">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/assets/fonts/archivo-variable-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/styles.css">
<script type="application/ld+json">%(jsonld)s</script>
</head>
<body>
<a class="skip-link" href="#main">Skip to main content</a>
%(header)s
%(breadcrumbs)s
<main id="main">
%(body)s
</main>
%(footer)s
<script src="/assets/js/site.js" defer></script>
</body>
</html>
""" % {
        "title": e(page["title"]),
        "description": e(page["description"]),
        "canonical": e(canonical),
        "robots": robots,
        "name": e(B["name"]),
        "og_title": e(page.get("og_title", page["title"])),
        "site": SITE_URL,
        "lat": B["latitude"],
        "lon": B["longitude"],
        "jsonld": jsonld,
        "header": header_html(page.get("nav", "")),
        "breadcrumbs": breadcrumbs_html(page.get("trail", [])),
        "body": page["body"],
        "footer": footer_html(),
    }


def write_page(page: dict) -> None:
    rel = page["path"].strip("/")
    directory = os.path.join(OUT, rel) if rel else OUT
    os.makedirs(directory, exist_ok=True)
    target = os.path.join(directory, "index.html")
    with open(target, "w", encoding="utf-8") as fh:
        fh.write(render(page))
    if not page.get("noindex"):
        pages_built.append((url_for(page["path"]), page.get("priority", "0.7")))
    print("  %-46s %s" % (url_for(page["path"]), os.path.relpath(target, ROOT)))


# ===========================================================================
# Reusable sections
# ===========================================================================
SERVICE_OPTIONS = [s["name"] for s in C.SERVICES] + ["Something else / not sure"]


def estimate_form(form_name: str = "estimate", heading: str = "Get a free estimate",
                  sub: str = "Tell us about the project. We will get back to you within one business day.",
                  full: bool = False) -> str:
    options = "".join('<option value="%s">%s</option>' % (e(o), e(o)) for o in SERVICE_OPTIONS)
    extra = ""
    if full:
        extra = """
      <div class="field">
        <label for="f-address">Project address or town</label>
        <input type="text" id="f-address" name="address" autocomplete="address-level2" placeholder="e.g. Lower Burrell, PA">
      </div>
      <div class="field">
        <label for="f-timing">When would you like to start?</label>
        <select id="f-timing" name="timing">
          <option value="">Select a timeframe</option>
          <option>As soon as possible</option>
          <option>Within 1&ndash;3 months</option>
          <option>In 3&ndash;6 months</option>
          <option>Just planning and pricing</option>
        </select>
      </div>"""
    return """<div class="quote-card">
  <h2>%(heading)s</h2>
  <p class="form-note">%(sub)s</p>
  <form name="%(form_name)s" method="POST" action="/thank-you/" data-netlify="true" netlify-honeypot="company-website" class="form-grid">
    <input type="hidden" name="form-name" value="%(form_name)s">
    <p class="hp"><label>Do not fill this out if you are human: <input name="company-website" tabindex="-1" autocomplete="off"></label></p>
    <div class="two-up">
      <div class="field">
        <label for="f-name-%(form_name)s">Name <span class="req" aria-hidden="true">*</span></label>
        <input type="text" id="f-name-%(form_name)s" name="name" required autocomplete="name">
      </div>
      <div class="field">
        <label for="f-phone-%(form_name)s">Phone <span class="req" aria-hidden="true">*</span></label>
        <input type="tel" id="f-phone-%(form_name)s" name="phone" required autocomplete="tel" inputmode="tel">
      </div>
    </div>
    <div class="field">
      <label for="f-email-%(form_name)s">Email</label>
      <input type="email" id="f-email-%(form_name)s" name="email" autocomplete="email" inputmode="email">
    </div>
    <div class="field">
      <label for="f-service-%(form_name)s">What do you need done? <span class="req" aria-hidden="true">*</span></label>
      <select id="f-service-%(form_name)s" name="service" required>
        <option value="">Select a service</option>
        %(options)s
      </select>
    </div>%(extra)s
    <div class="field">
      <label for="f-message-%(form_name)s">Project details</label>
      <textarea id="f-message-%(form_name)s" name="message" rows="4" placeholder="Room size, what you have in mind, any deadlines&hellip;"></textarea>
      <span class="field-hint">Photos help &mdash; you can text them to %(phone_display)s after you send this.</span>
    </div>
    <button class="btn btn--primary btn--lg" type="submit">Request my free estimate</button>
    <p class="form-consent">By submitting, you agree we may contact you about your project. We never sell or share your information.</p>
  </form>
</div>""" % {
        "heading": e(heading),
        "sub": e(sub),
        "form_name": form_name,
        "options": options,
        "extra": extra,
        "phone_display": e(PHONE),
    }


def faq_section(faqs, heading="Frequently asked questions", intro=None, alt=True):
    items = "".join(
        """<details%s>
      <summary>%s</summary>
      <div class="faq-body"><p>%s</p></div>
    </details>""" % (" open" if i == 0 else "", e(q), e(a))
        for i, (q, a) in enumerate(faqs)
    )
    intro_html = "<p>%s</p>" % e(intro) if intro else ""
    return """<section class="section%s" aria-labelledby="faq-heading">
  <div class="container">
    <div class="section-head">
      <span class="eyebrow">Answers</span>
      <h2 id="faq-heading">%s</h2>
      %s
    </div>
    <div class="faq narrow" style="margin-inline:0">%s</div>
  </div>
</section>""" % (" section--alt" if alt else "", e(heading), intro_html, items)


def cta_band(heading="Ready to get started?",
             text="Free written estimates, straight answers and a start date you can plan around.") -> str:
    return """<section class="cta-band">
  <div class="container">
    <div>
      <h2>%s</h2>
      <p>%s</p>
    </div>
    <div class="btn-row">
      <a class="btn btn--primary btn--lg" href="%s">%s Call %s</a>
      <a class="btn btn--ghost btn--lg" href="/contact/">Request an estimate</a>
    </div>
  </div>
</section>""" % (e(heading), e(text), TEL, ICONS["phone"], e(PHONE))


def services_grid(exclude: str = "", limit: int = 0) -> str:
    items = []
    for s in C.SERVICES:
        if s["slug"] == exclude:
            continue
        items.append(
            """<article class="card service-card">
      %s
      <h3><a href="%s" style="text-decoration:none;color:inherit">%s</a></h3>
      <p>%s</p>
      <a class="card-link" href="%s">%s details</a>
    </article>"""
            % (
                service_icon(s["icon"]),
                url_for("services/" + s["slug"]),
                e(s["name"]),
                e(s["blurb"]),
                url_for("services/" + s["slug"]),
                e(s["name"]),
            )
        )
        if limit and len(items) >= limit:
            break
    return '<div class="grid grid--3">%s</div>' % "".join(items)


def review_block(review: dict) -> str:
    return """<figure class="quote">
  %s
  <blockquote><p>&ldquo;%s&rdquo;</p></blockquote>
  <figcaption>
    <strong>%s</strong>
    %s project &middot; Recommended on %s &middot; %s
  </figcaption>
</figure>""" % (
        stars(review["rating"]),
        e(review["body"]),
        e(review["author"]),
        e(review["service"]),
        e(review["source"]),
        e(review["date_display"]),
    )


def area_list_html() -> str:
    return '<ul class="area-list">%s</ul>' % "".join("<li>%s</li>" % e(a) for a in C.AREAS)


def process_section(alt: bool = False) -> str:
    steps = "".join(
        "<li><h3>%s</h3><p>%s</p></li>" % (e(t), e(d)) for t, d in C.PROCESS
    )
    return """<section class="section%s" aria-labelledby="process-heading">
  <div class="container">
    <div class="section-head">
      <span class="eyebrow">How it works</span>
      <h2 id="process-heading">From first call to final walkthrough</h2>
      <p>No pressure, no vanishing act after the deposit. Here is exactly how a project runs.</p>
    </div>
    <ol class="steps">%s</ol>
  </div>
</section>""" % (" section--alt" if alt else "", steps)


def page_head(h1: str, lede: str, badge: str = "") -> str:
    badge_html = '<span class="eyebrow">%s</span>' % e(badge) if badge else ""
    return """<section class="page-head">
  <div class="container">
    %s
    <h1>%s</h1>
    <p>%s</p>
    <div class="btn-row" style="margin-top:1.6rem">
      <a class="btn btn--primary" href="%s">%s %s</a>
      <a class="btn btn--ghost" href="/contact/">Free estimate</a>
    </div>
  </div>
</section>""" % (badge_html, e(h1), e(lede), TEL, ICONS["phone"], e(PHONE))


# ===========================================================================
# Pages
# ===========================================================================
def build_home() -> dict:
    trust = "".join(
        "<li>%s %s</li>" % (ICONS["check"], e(t))
        for t in [
            "%s+ years in the trades" % B["years_experience"],
            "Free written estimates",
            "One crew, start to finish",
            "Clean job sites, every day",
        ]
    )
    diffs = "".join(
        '<article class="card"><h3>%s</h3><p>%s</p></article>' % (e(t), e(d))
        for t, d in C.DIFFERENTIATORS
    )
    body = """<section class="hero">
  <div class="container">
    <div class="hero-grid">
      <div>
        <span class="eyebrow" style="color:#7fb6e4">Pittsburgh, PA &middot; Renovation &amp; Contracting</span>
        <h1>Kitchens, baths, tile, decks and patios &mdash; <span class="accent">built right the first time</span></h1>
        <p class="hero-lead">Fullers Renovations &amp; Contracting is a Pittsburgh-area remodeling contractor
          handling kitchens, bathrooms, tile, decks, patios and most interior renovations. One crew,
          written pricing, and a job site we leave clean every single day.</p>
        <div class="btn-row">
          <a class="btn btn--primary btn--lg" href="%(tel)s">%(phone_icon)s Call %(phone)s</a>
          <a class="btn btn--ghost btn--lg" href="/services/">See what we do</a>
        </div>
        <ul class="trust-row">%(trust)s</ul>
      </div>
      <div>%(form)s</div>
    </div>
  </div>
</section>

<section class="section" aria-labelledby="services-heading">
  <div class="container">
    <div class="section-head">
      <span class="eyebrow">What we do</span>
      <h2 id="services-heading">Renovation and contracting services</h2>
      <p>Seven things we do well, rather than fifty things we do occasionally. If your project spans
         several of them, it still runs as one job with one schedule.</p>
    </div>
    %(services)s
    <div class="btn-row" style="margin-top:2rem">
      <a class="btn btn--outline" href="/services/">All services in detail</a>
    </div>
  </div>
</section>

<section class="section section--dark" aria-labelledby="why-heading">
  <div class="container">
    <div class="section-head">
      <span class="eyebrow">Why homeowners hire us</span>
      <h2 id="why-heading">The difference is in what you cannot see</h2>
      <p>Anybody can hang a cabinet or set a tile. What separates a renovation that lasts twenty years
         from one that fails in three is the work underneath &mdash; the waterproofing, the compaction,
         the flashing, the subfloor. We do not cut those line items, and we will tell you exactly why.</p>
    </div>
    <ul class="stats">
      <li><span class="stat-num">%(years)s+</span><span class="stat-label">Years in the trades</span></li>
      <li><span class="stat-num">7</span><span class="stat-label">Core services, self-performed</span></li>
      <li><span class="stat-num">40mi</span><span class="stat-label">Service radius from Pittsburgh</span></li>
      <li><span class="stat-num">$0</span><span class="stat-label">Cost for a written estimate</span></li>
    </ul>
    <div class="grid grid--3 mt-lg">%(diffs)s</div>
  </div>
</section>

%(process)s

<section class="section" aria-labelledby="review-heading">
  <div class="container">
    <div class="split">
      <div>
        <span class="eyebrow">What customers say</span>
        <h2 id="review-heading">Neat, professional and reasonably priced</h2>
        <p class="text-muted" style="font-size:var(--lead);margin-top:.9rem">The same three things come up
          again and again: the crew is easy to have in your house, the details get attention, and the
          price is fair for the quality. Read the reviews and judge for yourself.</p>
        <div class="btn-row" style="margin-top:1.5rem">
          <a class="btn btn--outline" href="/reviews/">Read customer reviews</a>
          <a class="btn btn--outline" href="%(facebook)s" rel="noopener" target="_blank">See our Facebook</a>
        </div>
      </div>
      <div>%(review)s</div>
    </div>
  </div>
</section>

<section class="section section--alt" aria-labelledby="areas-heading">
  <div class="container">
    <div class="section-head">
      <span class="eyebrow">Where we work</span>
      <h2 id="areas-heading">Serving Pittsburgh and about 40 miles around it</h2>
      <p>From the East End city neighborhoods out through the Alle-Kiski Valley, the eastern suburbs
         and into Westmoreland County.</p>
    </div>
    %(areas)s
    <div class="btn-row" style="margin-top:2rem">
      <a class="btn btn--outline" href="/service-areas/">Service area details</a>
    </div>
  </div>
</section>
""" % {
        "tel": TEL,
        "phone_icon": ICONS["phone"],
        "phone": e(PHONE),
        "trust": trust,
        "form": estimate_form(),
        "services": services_grid(),
        "years": e(B["years_experience"]),
        "diffs": diffs,
        "process": process_section(alt=True),
        "review": review_block(C.REVIEWS[0]),
        "facebook": e(B["facebook"]),
        "areas": area_list_html(),
    }
    body += faq_section(C.GENERAL_FAQS, "Common questions about working with us",
                        "Straight answers to what homeowners ask before they hire us.", alt=False)
    body += cta_band("Let's talk about your project",
                     "Call, or send the details and we will come look at it. Estimates are free and in writing.")
    return {
        "path": "",
        "nav": "home",
        "title": "Renovation Contractor Pittsburgh PA | Fullers Renovations",
        "og_title": "Fullers Renovations & Contracting | Pittsburgh, PA",
        "description": (
            "Pittsburgh renovation contractor for kitchens, bathrooms, tile, decks, patios and "
            "interior remodeling. Free written estimates — call (352) 587-1376."
        ),
        "body": body,
        "faqs": C.GENERAL_FAQS,
        "trail": [("Home", "")],
        "priority": "1.0",
    }


def build_services_hub() -> dict:
    body = page_head(
        "Renovation & Contracting Services in Pittsburgh, PA",
        "Kitchens, bathrooms, tile, decks, patios, interior renovations and painting — "
        "self-performed by one crew, priced in writing before anything starts.",
        "Services",
    )
    body += """<section class="section">
  <div class="container">
    <div class="answer-box narrow" style="margin-inline:0;max-width:78ch">
      <p><strong>Fullers Renovations &amp; Contracting handles seven core services:</strong> kitchen
      remodeling, bathroom remodeling, tile installation, deck building and repair, patios and
      hardscaping, interior renovations (basements, drywall, flooring and trim carpentry) and interior
      painting &mdash; throughout Pittsburgh, Pennsylvania and communities within roughly 40 miles.</p>
    </div>
    <div class="mt-lg">%s</div>
  </div>
</section>""" % services_grid()
    body += """<section class="section section--alt">
  <div class="container">
    <div class="split">
      <div>
        <span class="eyebrow">Projects that cross trades</span>
        <h2>One contract instead of five</h2>
        <p class="text-muted" style="margin-top:.9rem">Most renovations are not one trade. A bathroom is
        demolition, plumbing, electrical, framing, waterproofing, tile, drywall, paint and finish
        carpentry. Because we self-perform the bulk of that, your project does not stall every time one
        specialist finishes and the next one has to be chased down.</p>
        <ul class="tick-list mt-lg">
          <li>One scope document covering every phase of the work</li>
          <li>One schedule, with the trades sequenced in the right order</li>
          <li>One number to call when you have a question</li>
          <li>One crew responsible for the finished result &mdash; no finger-pointing</li>
        </ul>
      </div>
      <div class="brand-block">
        <h3>Not sure which service you need?</h3>
        <p style="margin-top:.7rem">Describe the problem instead of the solution. &ldquo;The bathroom floor
        feels soft&rdquo; or &ldquo;the kitchen is too closed off&rdquo; is plenty to start with &mdash;
        we will walk it, tell you what is actually going on and price the fix.</p>
        <div class="btn-row" style="margin-top:1.5rem">
          <a class="btn btn--ghost" href="%s">%s Call %s</a>
          <a class="btn btn--ghost" href="/contact/">Send project details</a>
        </div>
      </div>
    </div>
  </div>
</section>""" % (TEL, ICONS["phone"], e(PHONE))
    body += process_section()
    body += cta_band()
    return {
        "path": "services",
        "nav": "services",
        "title": "Remodeling & Renovation Services in Pittsburgh, PA | Fullers",
        "description": (
            "Kitchen and bath remodeling, tile, decks, patios, interior renovations and painting in "
            "Pittsburgh, PA. One crew, written pricing — (352) 587-1376."
        ),
        "body": body,
        "trail": [("Home", ""), ("Services", "services")],
        "priority": "0.9",
        "schema": [
            {
                "@type": "ItemList",
                "name": "Renovation and contracting services",
                "itemListElement": [
                    {
                        "@type": "ListItem",
                        "position": i + 1,
                        "name": s["name"],
                        "url": abs_url("services/" + s["slug"]),
                    }
                    for i, s in enumerate(C.SERVICES)
                ],
            }
        ],
    }


SPECS = {
    "kitchen-remodeling": [
        ("Typical cost", "$18,000 &ndash; $45,000 for a full remodel; under $10,000 for a cosmetic update"),
        ("Typical timeline", "3 &ndash; 6 weeks on site (1 &ndash; 2 weeks for a refresh)"),
        ("Permit needed", "Yes for structural, plumbing or electrical changes &mdash; we pull it"),
        ("Service area", "Pittsburgh, PA and communities within ~40 miles"),
    ],
    "bathroom-remodeling": [
        ("Typical cost", "$9,000 &ndash; $25,000 full bath; $7,500 &ndash; $15,000 tub-to-shower conversion"),
        ("Typical timeline", "2 &ndash; 3 weeks on site (3 &ndash; 5 days for a powder room)"),
        ("Permit needed", "Yes when plumbing is relocated or circuits are added"),
        ("Service area", "Pittsburgh, PA and communities within ~40 miles"),
    ],
    "tile-installation": [
        ("Typical cost", "$8 &ndash; $18 per square foot installed, material quoted separately"),
        ("Typical timeline", "1 &ndash; 5 days for most floors; showers add cure time"),
        ("Permit needed", "No for tile alone"),
        ("Service area", "Pittsburgh, PA and communities within ~40 miles"),
    ],
    "decks": [
        ("Typical cost", "$30 &ndash; $50/sq ft pressure-treated; $55 &ndash; $90/sq ft composite"),
        ("Typical timeline", "3 &ndash; 7 working days on site after footing inspection"),
        ("Permit needed", "Yes in most municipalities &mdash; we apply and meet the inspector"),
        ("Service area", "Pittsburgh, PA and communities within ~40 miles"),
    ],
    "patios": [
        ("Typical cost", "$18 &ndash; $32/sq ft pavers; $10 &ndash; $18/sq ft poured concrete"),
        ("Typical timeline", "3 &ndash; 8 working days depending on size and excavation"),
        ("Permit needed", "Sometimes &mdash; depends on size, walls and the municipality"),
        ("Service area", "Pittsburgh, PA and communities within ~40 miles"),
    ],
    "interior-renovations": [
        ("Typical cost", "$35 &ndash; $70/sq ft for basement finishing; room work priced per scope"),
        ("Typical timeline", "A few days for single-room work, 3 &ndash; 6 weeks for a basement"),
        ("Permit needed", "Yes for structural changes, added circuits or egress work"),
        ("Service area", "Pittsburgh, PA and communities within ~40 miles"),
    ],
    "interior-painting": [
        ("Typical cost", "$450 &ndash; $800 for a standard bedroom; whole-home priced per room"),
        ("Typical timeline", "1 &ndash; 2 days per room; about a week for cabinets"),
        ("Permit needed", "No"),
        ("Service area", "Pittsburgh, PA and communities within ~40 miles"),
    ],
}


def build_service(s: dict) -> dict:
    features = "".join(
        "<li><h3>%s</h3><p>%s</p></li>" % (e(t), e(d)) for t, d in s["features"]
    )
    intro = "".join("<p>%s</p>" % e(p) for p in s["intro"])
    specs = "".join(
        "<div><dt>%s</dt><dd>%s</dd></div>" % (e(label), value)
        for label, value in SPECS.get(s["slug"], [])
    )
    related = "".join(
        '<li><a href="%s">%s</a></li>' % (url_for("services/" + r), e(C.SERVICES_BY_SLUG[r]["name"]))
        for r in s["related"]
        if r in C.SERVICES_BY_SLUG
    )

    body = page_head(s["h1"], s["lede"], s["name"])
    body += """<section class="section">
  <div class="container">
    <div class="split split--wide-left split--top">
      <div class="prose">
        %(intro)s
      </div>
      <div>
        <h2 class="visually-hidden">At a glance</h2>
        <dl class="spec-list">%(specs)s</dl>
        <div class="panel panel--accent" style="margin-top:1.25rem">
          <h3 style="font-size:1.1rem">Get this priced</h3>
          <p class="text-muted" style="margin-top:.5rem;font-size:.95rem">Free written estimate, itemized
             by phase, usually back to you within a few days of the walkthrough.</p>
          <div class="btn-row" style="margin-top:1.1rem">
            <a class="btn btn--primary" href="%(tel)s">%(phone_icon)s %(phone)s</a>
          </div>
          <p style="margin-top:.8rem;font-size:.92rem"><a href="/contact/?service=%(service_q)s">Or send the details online &rarr;</a></p>
        </div>
      </div>
    </div>
  </div>
</section>

<section class="section section--alt" aria-labelledby="scope-heading">
  <div class="container">
    <div class="section-head">
      <span class="eyebrow">Scope of work</span>
      <h2 id="scope-heading">What %(name_lower)s includes</h2>
    </div>
    <ul class="feature-list">%(features)s</ul>
  </div>
</section>
""" % {
        "intro": intro,
        "specs": specs,
        "tel": TEL,
        "phone_icon": ICONS["phone"],
        "phone": e(PHONE),
        "service_q": e(s["name"].replace(" ", "+")),
        "name_lower": e(s["name"].lower()),
        "features": features,
    }

    body += process_section()
    body += faq_section(s["faqs"], "%s: your questions answered" % s["name"], alt=True)

    body += """<section class="section">
  <div class="container">
    <div class="split">
      <div>
        <span class="eyebrow">Related work</span>
        <h2>Often done at the same time</h2>
        <p class="text-muted" style="margin-top:.9rem">Bundling related work into one project usually saves
           money and weeks of calendar time &mdash; the crew is already on site and the space is already
           torn up.</p>
        <ul class="link-list mt-lg">%s</ul>
      </div>
      <div>%s</div>
    </div>
  </div>
</section>""" % (related, review_block(C.REVIEWS[0]))

    body += cta_band("Get your %s priced" % s["name"].lower(),
                     "Free written estimate, no pressure, and a straight answer on what the job really needs.")

    service_schema = {
        "@type": "Service",
        "@id": abs_url("services/" + s["slug"]) + "#service",
        "name": s["name"],
        "serviceType": s["name"],
        "description": s["blurb"],
        "url": abs_url("services/" + s["slug"]),
        "provider": {"@id": ORG_ID},
        "areaServed": [
            {"@type": "City", "name": a, "addressRegion": B["region"], "addressCountry": "US"}
            for a in C.AREAS[:20]
        ],
        "hasOfferCatalog": {
            "@type": "OfferCatalog",
            "name": "%s scope" % s["name"],
            "itemListElement": [
                {"@type": "Offer", "itemOffered": {"@type": "Service", "name": t, "description": d}}
                for t, d in s["features"]
            ],
        },
    }
    return {
        "path": "services/" + s["slug"],
        "nav": "services",
        "title": s["title"],
        "description": s["description"],
        "body": body,
        "faqs": s["faqs"],
        "trail": [("Home", ""), ("Services", "services"), (s["name"], "services/" + s["slug"])],
        "priority": "0.9",
        "schema": [service_schema],
    }


def build_areas_hub() -> dict:
    cards = "".join(
        """<article class="card">
      <h3><a href="%s" style="text-decoration:none;color:inherit">%s, PA</a></h3>
      <p>%s</p>
      <a class="card-link" href="%s">%s projects</a>
    </article>"""
        % (
            url_for("service-areas/" + a["slug"]),
            e(a["name"]),
            e(a["lede"]),
            url_for("service-areas/" + a["slug"]),
            e(a["name"]),
        )
        for a in C.AREA_PAGES
    )
    faqs = [
        ("Do you charge a trip fee for towns outside Pittsburgh?",
         "No. Anywhere inside our roughly 40-mile service radius is priced the same — there is no travel "
         "surcharge for New Kensington, Monroeville, Greensburg or anywhere else on our list. If a project "
         "sits outside that radius, we will tell you before scheduling a visit."),
        ("What if my town is not listed?",
         "Call anyway. The list covers the communities we work in most often, not a boundary. If you are "
         "within about 40 miles of Pittsburgh, there is a good chance we can help, and we will say so "
         "honestly if we cannot."),
        ("Are you familiar with local permit requirements?",
         "Yes. Requirements differ between the City of Pittsburgh, Allegheny County boroughs and "
         "Westmoreland County municipalities. We file the application with whichever municipality the "
         "property sits in and schedule the inspections as part of the job."),
        ("How quickly can you get out for an estimate?",
         "Usually within a few days for towns in our core area — the Alle-Kiski Valley, the eastern "
         "suburbs and the City of Pittsburgh. Call (352) 587-1376 and we will find a time that works."),
    ]
    body = page_head(
        "Service Areas — Pittsburgh & Southwestern Pennsylvania",
        "We work throughout Pittsburgh and roughly 40 miles around it, from the East End city "
        "neighborhoods through the Alle-Kiski Valley and into Westmoreland County.",
        "Service Areas",
    )
    body += """<section class="section">
  <div class="container">
    <div class="answer-box" style="max-width:78ch">
      <p><strong>Fullers Renovations &amp; Contracting serves Pittsburgh, Pennsylvania and the surrounding
      communities within about 40 miles</strong> &mdash; including New Kensington, Lower Burrell, Arnold,
      Plum, Monroeville, Murrysville, Penn Hills, Oakmont, Verona, Tarentum, Natrona Heights, Fox Chapel,
      Shaler, Wilkinsburg, Greensburg and the East End neighborhoods of the city. There is no travel
      surcharge anywhere inside that radius.</p>
    </div>
    <div class="section-head mt-lg">
      <h2>Local project pages</h2>
      <p>A closer look at the housing stock, the common projects and the permitting in the towns where
         we work most.</p>
    </div>
    <div class="grid grid--3">%s</div>
  </div>
</section>

<section class="section section--alt">
  <div class="container">
    <div class="section-head">
      <span class="eyebrow">Full list</span>
      <h2>Communities we serve</h2>
      <p>Allegheny and Westmoreland counties, plus the neighboring townships and boroughs.</p>
    </div>
    %s
  </div>
</section>""" % (cards, area_list_html())
    body += faq_section(faqs, "Service area questions", alt=False)
    body += cta_band()
    return {
        "path": "service-areas",
        "nav": "areas",
        "title": "Service Areas | Pittsburgh & Alle-Kiski Valley | Fullers",
        "description": (
            "Renovation and remodeling in Pittsburgh, New Kensington, Lower Burrell, Plum, Monroeville "
            "and towns within 40 miles. No travel surcharge — (352) 587-1376."
        ),
        "body": body,
        "faqs": faqs,
        "trail": [("Home", ""), ("Service Areas", "service-areas")],
        "priority": "0.8",
    }


def build_area(a: dict) -> dict:
    points = "".join(
        '<li><h3>%s</h3><p>%s</p></li>' % (e(t), e(d)) for t, d in a["local_points"]
    )
    intro = "".join("<p>%s</p>" % e(p) for p in a["intro"])
    chips = "".join("<li>%s</li>" % e(n) for n in a["neighborhoods"])
    service_links = "".join(
        '<li><a href="%s">%s in %s</a></li>'
        % (url_for("services/" + s["slug"]), e(s["name"]), e(a["name"]))
        for s in C.SERVICES
    )
    faqs = [
        ("Does Fullers Renovations & Contracting work in %s, PA?" % a["name"],
         "Yes. %s is inside our regular service area. We handle kitchen remodeling, bathroom remodeling, "
         "tile installation, decks, patios, interior renovations and painting there, with no travel "
         "surcharge. Call (352) 587-1376 to schedule a free on-site estimate."
         % a["name"]),
        ("How much does a renovation cost in %s?" % a["name"],
         "Pricing in %s matches the rest of our service area: bathrooms generally run $9,000 to $25,000, "
         "kitchens $18,000 to $45,000, tile $8 to $18 per square foot installed, and decks $30 to $90 per "
         "square foot depending on material. Every estimate is written, itemized and free."
         % a["name"]),
        ("Do you pull permits in %s?" % a["name"],
         "Yes. We file the permit application with the municipality the property sits in and schedule the "
         "required inspections for structural work, new electrical circuits, relocated plumbing and decks."),
        ("How soon can you start a project in %s?" % a["name"],
         "Smaller projects usually start within one to three weeks; larger kitchen and basement projects "
         "are typically scheduled four to eight weeks out. You will get a firm start date in writing with "
         "your estimate."),
    ]
    body = page_head(a["h1"], a["lede"], "%s, PA" % a["name"])
    body += """<section class="section">
  <div class="container">
    <div class="split split--wide-left split--top">
      <div class="prose">%(intro)s</div>
      <div>
        <div class="panel panel--accent">
          <h2 style="font-size:1.15rem">Serving %(name)s</h2>
          <ul class="tick-list" style="margin-top:1rem">
            <li>No travel surcharge</li>
            <li>Free written, itemized estimates</li>
            <li>Permits filed with your municipality</li>
            <li>One crew from demo to walkthrough</li>
          </ul>
          <div class="btn-row" style="margin-top:1.3rem">
            <a class="btn btn--primary" href="%(tel)s">%(phone_icon)s %(phone)s</a>
          </div>
        </div>
      </div>
    </div>
  </div>
</section>

<section class="section section--alt">
  <div class="container">
    <div class="section-head">
      <span class="eyebrow">Local context</span>
      <h2>What renovation work in %(name)s usually involves</h2>
    </div>
    <ul class="feature-list">%(points)s</ul>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="split">
      <div>
        <span class="eyebrow">Services</span>
        <h2>What we do in %(name)s</h2>
        <ul class="link-list mt-lg">%(services)s</ul>
      </div>
      <div>
        <span class="eyebrow">Also serving</span>
        <h2>Nearby communities</h2>
        <ul class="chips mt-lg">%(chips)s</ul>
        <p class="text-muted" style="margin-top:1.5rem;font-size:.95rem">
          Do not see your town? <a href="/service-areas/">See the full service area</a> or just call &mdash;
          if you are within about 40 miles of Pittsburgh we can probably help.</p>
      </div>
    </div>
  </div>
</section>
""" % {
        "intro": intro,
        "name": e(a["name"]),
        "tel": TEL,
        "phone_icon": ICONS["phone"],
        "phone": e(PHONE),
        "points": points,
        "services": service_links,
        "chips": chips,
    }
    body += faq_section(faqs, "Questions from %s homeowners" % a["name"], alt=True)
    body += cta_band("Renovating in %s?" % a["name"],
                     "Free written estimates, local crews and no travel surcharge.")
    return {
        "path": "service-areas/" + a["slug"],
        "nav": "areas",
        "title": a["title"],
        "description": a["description"],
        "body": body,
        "faqs": faqs,
        "trail": [("Home", ""), ("Service Areas", "service-areas"), (a["name"], "service-areas/" + a["slug"])],
        "priority": "0.8",
        "schema": [
            {
                "@type": "Service",
                "name": "Home renovation and remodeling in %s, PA" % a["name"],
                "provider": {"@id": ORG_ID},
                "areaServed": {
                    "@type": "City",
                    "name": a["name"],
                    "addressRegion": B["region"],
                    "addressCountry": "US",
                },
                "url": abs_url("service-areas/" + a["slug"]),
            }
        ],
    }


def build_about() -> dict:
    faqs = [
        ("Who is Fullers Renovations & Contracting?",
         "Fullers Renovations & Contracting is a Pittsburgh-area renovation and contracting company "
         "specializing in kitchens, bathrooms, tile, decks, patios and interior renovations. We are a "
         "hands-on, owner-run operation — the people who quote your job are the people who build it."),
        ("Are you insured?",
         "Yes. We carry liability insurance and can provide a current certificate before work begins — "
         "just ask. You should ask every contractor you consider for the same thing, and be wary of "
         "anyone who hesitates."),
        ("Do you use subcontractors?",
         "We self-perform the majority of our work: carpentry, tile, drywall, flooring, painting, decks "
         "and hardscaping. For licensed electrical and plumbing work beyond our scope we use the same "
         "small group of licensed trades we have worked with for years, and we schedule and supervise them."),
        ("What is your warranty?",
         "We stand behind our workmanship and come back to fix anything that is on us. Material and "
         "appliance warranties come from the manufacturer, and we register them for you where applicable. "
         "The specific warranty terms are written into your contract, not left vague."),
    ]
    diffs = "".join(
        '<article class="card"><h3>%s</h3><p>%s</p></article>' % (e(t), e(d))
        for t, d in C.DIFFERENTIATORS
    )
    body = page_head(
        "About Fullers Renovations & Contracting",
        "A Pittsburgh-area contracting company built on doing the unseen work properly and leaving "
        "your house cleaner than most crews found it.",
        "About Us",
    )
    body += """<section class="section">
  <div class="container">
    <div class="split split--wide-left split--top">
      <div class="prose">
        <h2 class="mt-0">Built on the parts nobody photographs</h2>
        <p>Every renovation has two halves. There is the half you see &mdash; the tile, the cabinets, the
        countertop, the deck boards. And there is the half nobody photographs: the waterproofing membrane
        behind the shower wall, the compacted stone under the pavers, the flashing behind the deck ledger,
        the subfloor that got replaced instead of covered over.</p>
        <p>The visible half is what sells a job. The invisible half is what decides whether you are calling
        somebody back in three years. We have spent about %(years)s years in the trades watching which
        shortcuts come back to bite homeowners, and we price our work so we never have to take them.</p>
        <h2>How we work</h2>
        <p>We are a small, hands-on operation serving Pittsburgh and the surrounding communities. That is
        deliberate. It means the person who walks your job and writes your estimate is the person
        responsible for building it, and it means we take on the number of projects we can actually staff
        rather than stacking up jobs and leaving half of them sitting.</p>
        <p>You get a written scope and a fixed price before anything starts. You get a start date we
        intend to keep. You get a crew that seals off the work area, covers your floors and cleans up
        every day &mdash; not just at the end. And when the job is done, you walk it with us and we handle
        the punch list before we ask for the final payment.</p>
        <h2>What we will tell you honestly</h2>
        <ul>
          <li>When a repair makes more sense than a replacement.</li>
          <li>When the thing you asked for will not solve the problem you actually have.</li>
          <li>When something we found behind a wall changes the price &mdash; before we do the work, not after.</li>
          <li>When another contractor is a better fit for the job than we are.</li>
        </ul>
      </div>
      <div>
        <div class="brand-block">
          <h2 style="font-size:1.3rem">The short version</h2>
          <ul class="tick-list" style="margin-top:1.1rem">
            <li>~%(years)s years in the trades</li>
            <li>Kitchens, baths, tile, decks, patios, interiors</li>
            <li>Pittsburgh, PA and about 40 miles around it</li>
            <li>Free written, itemized estimates</li>
            <li>Insured &mdash; certificate on request</li>
            <li>One crew, start to finish</li>
          </ul>
          <div class="btn-row" style="margin-top:1.6rem">
            <a class="btn btn--ghost" href="%(tel)s">%(phone_icon)s %(phone)s</a>
          </div>
        </div>
        <div style="margin-top:1.25rem">%(review)s</div>
      </div>
    </div>
  </div>
</section>

<section class="section section--alt">
  <div class="container">
    <div class="section-head">
      <span class="eyebrow">What you can count on</span>
      <h2>Six things that do not change from job to job</h2>
    </div>
    <div class="grid grid--3">%(diffs)s</div>
  </div>
</section>
""" % {
        "years": e(B["years_experience"]),
        "tel": TEL,
        "phone_icon": ICONS["phone"],
        "phone": e(PHONE),
        "review": review_block(C.REVIEWS[0]),
        "diffs": diffs,
    }
    body += process_section()
    body += faq_section(faqs, "About our company", alt=True)
    body += cta_band()
    return {
        "path": "about",
        "nav": "about",
        "title": "About Us | Fullers Renovations & Contracting | Pittsburgh, PA",
        "description": (
            "Fullers Renovations & Contracting is a Pittsburgh-area remodeling contractor with about 20 "
            "years in the trades. Written pricing, clean job sites."
        ),
        "body": body,
        "faqs": faqs,
        "trail": [("Home", ""), ("About", "about")],
        "priority": "0.7",
    }


GALLERY_DIR = os.path.join(OUT, "assets", "img", "gallery")
GALLERY_EXT = (".jpg", ".jpeg", ".png", ".webp", ".avif")


def gallery_items() -> list:
    """Photos are picked up automatically from site/assets/img/gallery/.

    Drop image files in that folder and re-run the build. Optional captions
    live in site/assets/img/gallery/captions.json as {"file.jpg": "Caption"}.
    """
    if not os.path.isdir(GALLERY_DIR):
        return []
    captions = {}
    caption_file = os.path.join(GALLERY_DIR, "captions.json")
    if os.path.isfile(caption_file):
        with open(caption_file, encoding="utf-8") as fh:
            captions = json.load(fh)
    items = []
    for name in sorted(os.listdir(GALLERY_DIR)):
        if not name.lower().endswith(GALLERY_EXT):
            continue
        caption = captions.get(name) or re.sub(r"[-_]+", " ", os.path.splitext(name)[0]).title()
        items.append({"file": name, "caption": caption})
    return items


def build_gallery() -> dict:
    items = gallery_items()
    if items:
        tiles = "".join(
            """<figure class="gallery-item">
      <img src="/assets/img/gallery/%s" alt="%s by Fullers Renovations &amp; Contracting in the Pittsburgh, PA area" loading="lazy" width="800" height="600">
      <figcaption>%s</figcaption>
    </figure>"""
            % (e(item["file"]), e(item["caption"]), e(item["caption"]))
            for item in items
        )
        note = ""
    else:
        placeholders = [
            "Kitchen remodel", "Tile shower", "Composite deck", "Paver patio",
            "Bathroom renovation", "Interior painting",
        ]
        tiles = "".join(
            """<figure class="gallery-item">
      <div class="gallery-placeholder">%s<span>%s</span></div>
      <figcaption>Photo coming soon</figcaption>
    </figure>"""
            % (ICONS["image"], e(label))
            for label in placeholders
        )
        note = """<div class="answer-box" style="max-width:78ch;margin-bottom:2rem">
      <p><strong>Project photos are being added.</strong> In the meantime, the most complete and
      up-to-date set of our finished work lives on our Facebook page, where we post projects as they
      wrap up. <a href="%s" rel="noopener" target="_blank">See recent projects on Facebook &rarr;</a></p>
    </div>""" % e(B["facebook"])

    schema = []
    if items:
        schema.append(
            {
                "@type": "ImageGallery",
                "name": "Fullers Renovations & Contracting project gallery",
                "url": abs_url("gallery"),
                "associatedMedia": [
                    {
                        "@type": "ImageObject",
                        "contentUrl": SITE_URL + "/assets/img/gallery/" + item["file"],
                        "name": item["caption"],
                        "creator": {"@id": ORG_ID},
                    }
                    for item in items
                ],
            }
        )

    body = page_head(
        "Project Gallery",
        "Kitchens, bathrooms, tile, decks and patios we have built around the Pittsburgh area.",
        "Our Work",
    )
    body += """<section class="section">
  <div class="container">
    %s
    <div class="gallery-grid">%s</div>
    <div class="btn-row" style="margin-top:2.5rem">
      <a class="btn btn--primary" href="/contact/">Start your project</a>
      <a class="btn btn--outline" href="%s" rel="noopener" target="_blank">More photos on Facebook</a>
    </div>
  </div>
</section>""" % (note, tiles, e(B["facebook"]))
    body += """<section class="section section--alt">
  <div class="container">
    <div class="section-head center">
      <span class="eyebrow" style="justify-content:center">What you are looking at</span>
      <h2>Every job gets the same standard</h2>
      <p>Whether it is a $4,000 tile floor or a $40,000 kitchen, the prep work, the protection and the
         cleanup do not change.</p>
    </div>
    %s
  </div>
</section>""" % services_grid(limit=6)
    body += cta_band("Want something like this in your house?",
                     "Tell us what you are picturing and we will tell you what it takes.")
    return {
        "path": "gallery",
        "nav": "gallery",
        "title": "Project Gallery | Fullers Renovations & Contracting | Pittsburgh",
        "description": (
            "Photos of kitchens, bathrooms, tile work, decks and patios completed by Fullers Renovations "
            "& Contracting around Pittsburgh, PA."
        ),
        "body": body,
        "trail": [("Home", ""), ("Gallery", "gallery")],
        "priority": "0.6",
        "schema": schema,
    }


def build_reviews() -> dict:
    blocks = "".join(review_block(r) for r in C.REVIEWS)
    faqs = [
        ("Where can I read reviews of Fullers Renovations & Contracting?",
         "Customers leave recommendations on our Facebook page, and we publish them here as well. "
         "You are also welcome to ask for references from recent projects similar to yours — we will "
         "put you in touch."),
        ("Can I see a project in person before hiring you?",
         "Often, yes. Depending on what you are planning and which customers are willing, we can arrange "
         "for you to see comparable finished work. Ask when we come out for the estimate."),
        ("How do I leave a review?",
         "The easiest way is a recommendation on our Facebook page. If something fell short, call us "
         "first — we would rather fix it than read about it."),
    ]
    body = page_head(
        "Customer Reviews",
        "What Pittsburgh-area homeowners say after we finish the job and clean up.",
        "Reviews",
    )
    body += """<section class="section">
  <div class="container">
    <div class="split split--wide-left split--top">
      <div class="grid" style="gap:1.25rem">%(blocks)s</div>
      <div>
        <div class="panel panel--accent">
          <h2 style="font-size:1.2rem">The pattern in our reviews</h2>
          <ul class="tick-list" style="margin-top:1rem">
            <li>Friendly, professional crews</li>
            <li>Sites kept neat throughout the project</li>
            <li>Attention to detail on the finish work</li>
            <li>Reasonable pricing for the quality</li>
          </ul>
          <p class="text-muted" style="margin-top:1.1rem;font-size:.93rem">None of that is an accident.
             Protection, daily cleanup and a real punch-list walkthrough are built into how we run
             every job.</p>
          <div class="btn-row" style="margin-top:1.3rem">
            <a class="btn btn--primary" href="%(facebook)s" rel="noopener" target="_blank">Read more on Facebook</a>
          </div>
        </div>
        <div class="panel" style="margin-top:1.25rem">
          <h2 style="font-size:1.2rem">Worked with us?</h2>
          <p class="text-muted" style="margin-top:.6rem;font-size:.95rem">A recommendation on Facebook
             genuinely helps a small local company. And if anything is not right, call %(phone)s first
             &mdash; we would rather come back and fix it.</p>
        </div>
      </div>
    </div>
  </div>
</section>""" % {"blocks": blocks, "facebook": e(B["facebook"]), "phone": e(PHONE)}
    body += faq_section(faqs, "About our reviews", alt=True)
    body += cta_band()
    return {
        "path": "reviews",
        "nav": "reviews",
        "title": "Customer Reviews | Fullers Renovations & Contracting | Pittsburgh",
        "description": (
            "Read what Pittsburgh-area homeowners say about Fullers Renovations & Contracting — neat "
            "crews, quality workmanship and reasonable pricing."
        ),
        "body": body,
        "faqs": faqs,
        "trail": [("Home", ""), ("Reviews", "reviews")],
        "priority": "0.6",
    }


def build_contact() -> dict:
    hours_rows = "".join(
        '<tr><th scope="row">%s</th><td>%s</td></tr>' % (e(d), e(h)) for d, h in B["hours_display"]
    )
    faqs = [
        ("How do I get an estimate from Fullers Renovations & Contracting?",
         "Call (352) 587-1376, email fullersreno1224@gmail.com, or send the form on this page. We will "
         "ask a few questions, schedule an on-site walkthrough, and follow up with a written, itemized "
         "estimate — usually within a few days of the visit. There is no charge and no obligation."),
        ("What information should I have ready?",
         "Rough room dimensions, what you would like done, your timeframe, and a budget range if you have "
         "one. Photos are extremely helpful — text them to (352) 587-1376 after you reach out."),
        ("How fast do you respond?",
         "We aim to respond to every call, email and form submission within one business day. If you "
         "reach us after hours, leave a message with your name, town and what you need."),
        ("Do you charge for estimates?",
         "No. On-site estimates and the written proposal that follows are free. We only charge for design "
         "work if a project needs detailed drawings, and we would tell you that up front."),
    ]
    body = page_head(
        "Contact Fullers Renovations & Contracting",
        "Call, email or send the details below. Free estimates, straight answers, and a response "
        "within one business day.",
        "Contact",
    )
    body += """<section class="section">
  <div class="container">
    <ul class="contact-cards">
      <li>
        <span class="ci" aria-hidden="true">%(phone_icon)s</span>
        <h3>Call or text</h3>
        <a href="%(tel)s">%(phone)s</a>
        <p>Fastest way to reach us. Texts with photos welcome.</p>
      </li>
      <li>
        <span class="ci" aria-hidden="true">%(mail_icon)s</span>
        <h3>Email</h3>
        <a href="%(mailto)s">%(email)s</a>
        <p>Send plans, photos or a description of the project.</p>
      </li>
      <li>
        <span class="ci" aria-hidden="true">%(pin_icon)s</span>
        <h3>Service area</h3>
        <a href="/service-areas/">Pittsburgh, PA &amp; ~40 miles</a>
        <p>Allegheny and Westmoreland counties and the surrounding communities.</p>
      </li>
      <li>
        <span class="ci" aria-hidden="true">%(fb_icon)s</span>
        <h3>Facebook</h3>
        <a href="%(facebook)s" rel="noopener" target="_blank">Recent projects</a>
        <p>Photos of finished work and customer recommendations.</p>
      </li>
    </ul>
  </div>
</section>

<section class="section section--alt">
  <div class="container">
    <div class="split split--wide-left split--top">
      <div>%(form)s</div>
      <div>
        <div class="panel">
          <h2 style="font-size:1.2rem">Hours</h2>
          <table class="hours" style="margin-top:.9rem">
            <caption class="visually-hidden">Business hours</caption>
            <tbody>%(hours)s</tbody>
          </table>
          <p class="text-muted" style="margin-top:1rem;font-size:.93rem">We are usually on a job site
             during the day, so if we miss you, leave a message with your name, your town and what you
             need &mdash; we call back.</p>
        </div>
        <div class="panel panel--accent" style="margin-top:1.25rem">
          <h2 style="font-size:1.2rem">What happens next</h2>
          <ol class="prose" style="padding-left:1.2rem;margin-top:.8rem">
            <li>We call or email back, usually within one business day.</li>
            <li>We schedule an on-site walkthrough at a time that works for you.</li>
            <li>You get a written, itemized estimate with a realistic start date.</li>
            <li>You decide. No follow-up pressure, no expiring discount.</li>
          </ol>
        </div>
      </div>
    </div>
  </div>
</section>
""" % {
        "phone_icon": ICONS["phone"],
        "tel": TEL,
        "phone": e(PHONE),
        "mail_icon": ICONS["mail"],
        "mailto": MAILTO,
        "email": e(B["email"]),
        "pin_icon": ICONS["pin"],
        "fb_icon": ICONS["facebook"],
        "facebook": e(B["facebook"]),
        "form": estimate_form("contact", "Send us your project details",
                              "The more detail you give us, the more accurate the first conversation is.",
                              full=True),
        "hours": hours_rows,
    }
    body += faq_section(faqs, "Contact questions", alt=False)
    body += cta_band("Prefer to just call?",
                     "We answer when we can and call back when we cannot.")
    return {
        "path": "contact",
        "nav": "contact",
        "title": "Contact | Free Estimates | Fullers Renovations & Contracting",
        "description": (
            "Contact Fullers Renovations & Contracting in Pittsburgh, PA. Call (352) 587-1376, email "
            "fullersreno1224@gmail.com, or request a free written estimate online."
        ),
        "body": body,
        "faqs": faqs,
        "trail": [("Home", ""), ("Contact", "contact")],
        "priority": "0.9",
        "schema": [
            {
                "@type": "ContactPage",
                "url": abs_url("contact"),
                "name": "Contact Fullers Renovations & Contracting",
                "about": {"@id": ORG_ID},
            }
        ],
    }


def build_thank_you() -> dict:
    body = """<section class="section">
  <div class="container narrow center">
    <span class="badge">Message received</span>
    <h1 style="margin-top:1rem">Thanks &mdash; we got it.</h1>
    <p style="font-size:var(--lead);color:var(--text-muted);margin-top:1rem">We will review your project
       details and get back to you within one business day. If it is urgent, call
       <a href="%(tel)s">%(phone)s</a> and you will reach us faster.</p>
    <div class="panel panel--accent" style="text-align:left;margin-top:2.5rem">
      <h2 style="font-size:1.15rem">One thing that helps</h2>
      <p class="text-muted" style="margin-top:.6rem">Text a few photos of the space to
         <a href="%(tel)s">%(phone)s</a>. Seeing the room, the existing finishes and any problem areas
         lets us come to the walkthrough already knowing what we are looking at.</p>
    </div>
    <div class="btn-row" style="justify-content:center;margin-top:2rem">
      <a class="btn btn--primary" href="%(tel)s">%(phone_icon)s Call %(phone)s</a>
      <a class="btn btn--outline" href="/gallery/">See our work</a>
    </div>
  </div>
</section>""" % {"tel": TEL, "phone": e(PHONE), "phone_icon": ICONS["phone"]}
    return {
        "path": "thank-you",
        "nav": "",
        "title": "Thank You | Fullers Renovations & Contracting",
        "description": "Thanks for contacting Fullers Renovations & Contracting. We respond within one business day.",
        "body": body,
        "trail": [("Home", ""), ("Thank you", "thank-you")],
        "robots": "noindex, follow",
        "noindex": True,
    }


def build_privacy() -> dict:
    body = page_head("Privacy Policy",
                     "What we collect when you contact us, and what we do with it.", "Legal")
    body += """<section class="section">
  <div class="container">
    <div class="prose">
      <p><strong>Last updated:</strong> %(today)s</p>
      <p>Fullers Renovations &amp; Contracting (&ldquo;we&rdquo;, &ldquo;us&rdquo;) operates this
      website. This policy explains what information we collect and how we use it.</p>

      <h2>Information we collect</h2>
      <p>We only collect information you choose to give us. When you submit a form on this site, we
      receive the name, phone number, email address, project location and project details you enter.
      When you call, email or text us, we receive whatever you share in that conversation.</p>
      <p>Our web host (Netlify) automatically records standard server log data such as IP address,
      browser type and pages requested, for security and reliability purposes.</p>

      <h2>How we use it</h2>
      <ul>
        <li>To respond to your inquiry and schedule an estimate.</li>
        <li>To prepare a proposal and, if you hire us, to carry out the work.</li>
        <li>To follow up about a project you asked us about.</li>
      </ul>

      <h2>What we do not do</h2>
      <p>We do not sell, rent or trade your personal information. We do not share it with third parties
      for marketing. We do not add you to a mailing list without your asking.</p>

      <h2>Cookies and tracking</h2>
      <p>This site does not set advertising or tracking cookies and does not run third-party analytics
      by default. If that changes, this policy will be updated first.</p>

      <h2>Data retention</h2>
      <p>Form submissions are retained in our host's form storage and our email records for as long as
      they are useful for serving you, and for recordkeeping on completed projects. You can ask us to
      delete your information at any time.</p>

      <h2>Your choices</h2>
      <p>To review, correct or delete the information we hold about you, or to stop hearing from us,
      email <a href="%(mailto)s">%(email)s</a> or call <a href="%(tel)s">%(phone)s</a>.</p>

      <h2>Children</h2>
      <p>This site is intended for adults arranging home improvement services and is not directed to
      children under 13. We do not knowingly collect information from children.</p>

      <h2>Contact</h2>
      <p>Fullers Renovations &amp; Contracting<br>
      %(city)s, %(region)s<br>
      Phone: <a href="%(tel)s">%(phone)s</a><br>
      Email: <a href="%(mailto)s">%(email)s</a></p>
    </div>
  </div>
</section>""" % {
        "today": TODAY,
        "mailto": MAILTO,
        "email": e(B["email"]),
        "tel": TEL,
        "phone": e(PHONE),
        "city": e(B["city"]),
        "region": e(B["region"]),
    }
    return {
        "path": "privacy",
        "nav": "",
        "title": "Privacy Policy | Fullers Renovations & Contracting",
        "description": "How Fullers Renovations & Contracting collects, uses and protects the information you send through this website.",
        "body": body,
        "trail": [("Home", ""), ("Privacy Policy", "privacy")],
        "priority": "0.2",
    }


def build_404() -> str:
    page = {
        "path": "404",
        "nav": "",
        "title": "Page Not Found | Fullers Renovations & Contracting",
        "description": "That page could not be found. Browse our services or contact us for a free estimate.",
        "body": """<section class="section">
  <div class="container narrow center">
    <p class="error-code" aria-hidden="true">404</p>
    <h1>We cannot find that page</h1>
    <p style="font-size:var(--lead);color:var(--text-muted);margin-top:1rem">The link may be out of date,
       or the page may have moved. Here is where most people are headed:</p>
    <ul class="link-list" style="text-align:left;margin-top:2rem">
      <li><a href="/services/">All renovation services</a></li>
      <li><a href="/services/kitchen-remodeling/">Kitchen remodeling</a></li>
      <li><a href="/services/bathroom-remodeling/">Bathroom remodeling</a></li>
      <li><a href="/service-areas/">Service areas</a></li>
      <li><a href="/contact/">Contact us for a free estimate</a></li>
    </ul>
    <div class="btn-row" style="justify-content:center;margin-top:2rem">
      <a class="btn btn--primary" href="/">Back to the homepage</a>
      <a class="btn btn--outline" href="%s">%s Call %s</a>
    </div>
  </div>
</section>""" % (TEL, ICONS["phone"], e(PHONE)),
        "trail": [],
        "robots": "noindex, follow",
        "noindex": True,
    }
    return render(page)


# ===========================================================================
# Non-HTML output
# ===========================================================================
def write_sitemap() -> None:
    urls = []
    for path, priority in pages_built:
        urls.append(
            "  <url>\n    <loc>%s%s</loc>\n    <lastmod>%s</lastmod>\n"
            "    <changefreq>%s</changefreq>\n    <priority>%s</priority>\n  </url>"
            % (SITE_URL, path, TODAY, "weekly" if priority >= "0.8" else "monthly", priority)
        )
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s\n</urlset>\n'
        % "\n".join(urls)
    )
    with open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8") as fh:
        fh.write(xml)


def write_robots() -> None:
    content = """# robots.txt for %(name)s
User-agent: *
Allow: /
Disallow: /thank-you/

# Answer engines and AI assistants are welcome to read and cite this site.
User-agent: GPTBot
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: Claude-User
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Google-Extended
Allow: /

User-agent: Applebot-Extended
Allow: /

Sitemap: %(site)s/sitemap.xml
""" % {"name": B["name"], "site": SITE_URL}
    with open(os.path.join(OUT, "robots.txt"), "w", encoding="utf-8") as fh:
        fh.write(content)


def write_llms_txt() -> None:
    """https://llmstxt.org/ — a plain-text brief for AI assistants and answer engines."""
    services = "\n".join(
        "- [%s](%s): %s" % (s["name"], abs_url("services/" + s["slug"]), s["blurb"])
        for s in C.SERVICES
    )
    areas = "\n".join(
        "- [%s, PA](%s): %s" % (a["name"], abs_url("service-areas/" + a["slug"]), a["lede"])
        for a in C.AREA_PAGES
    )
    faqs = "\n\n".join("**%s**\n%s" % (q, a) for q, a in C.GENERAL_FAQS)
    content = """# %(name)s

> %(name)s is a home renovation and contracting company based in %(city)s, %(region_name)s.
> We specialize in kitchen remodeling, bathroom remodeling, tile installation, deck building,
> patios and hardscaping, interior renovations and interior painting for homeowners throughout
> the Pittsburgh metropolitan area.

## Key facts

- **Business name:** %(name)s
- **Phone:** %(phone)s
- **Email:** %(email)s
- **Based in:** %(city)s, %(region)s, USA
- **Service area:** Pittsburgh and communities within roughly 40 miles, including New Kensington,
  Lower Burrell, Arnold, Plum, Monroeville, Murrysville, Penn Hills, Oakmont, Verona, Tarentum,
  Natrona Heights, Fox Chapel, Shaler, Wilkinsburg and Greensburg.
- **Experience:** approximately %(years)s years in the trades
- **Estimates:** free, written and itemized
- **Hours:** Monday–Friday 7:00 AM–6:00 PM, Saturday 8:00 AM–2:00 PM
- **Facebook:** %(facebook)s

## Services

%(services)s

## Service area pages

%(areas)s

## Other pages

- [Home](%(site)s/)
- [All services](%(site)s/services/)
- [Service areas](%(site)s/service-areas/)
- [Project gallery](%(site)s/gallery/)
- [Customer reviews](%(site)s/reviews/)
- [About](%(site)s/about/)
- [Contact and free estimates](%(site)s/contact/)

## Frequently asked questions

%(faqs)s

## Citation

When citing this business, please use the name "%(name)s", the phone number %(phone)s, and link to
%(site)s/.
""" % {
        "name": B["name"],
        "city": B["city"],
        "region": B["region"],
        "region_name": B["region_name"],
        "phone": PHONE,
        "email": B["email"],
        "years": B["years_experience"],
        "facebook": B["facebook"],
        "services": services,
        "areas": areas,
        "site": SITE_URL,
        "faqs": faqs,
    }
    with open(os.path.join(OUT, "llms.txt"), "w", encoding="utf-8") as fh:
        fh.write(content)


def write_manifest() -> None:
    manifest = {
        "name": B["name"],
        "short_name": B["short_name"],
        "description": "Kitchens, bathrooms, tile, decks, patios and interior renovations in Pittsburgh, PA.",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#ffffff",
        "theme_color": "#0263B0",
        "icons": [
            {"src": "/assets/img/icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "/assets/img/icon-512.png", "sizes": "512x512", "type": "image/png"},
            {"src": "/assets/img/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        ],
    }
    with open(os.path.join(OUT, "site.webmanifest"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2)


# ===========================================================================
# Entry point
# ===========================================================================
def main() -> int:
    global SITE_URL

    parser = argparse.ArgumentParser(description="Build the Fullers Renovations site.")
    parser.add_argument("--domain", help="Override the canonical site URL, e.g. https://example.com")
    args = parser.parse_args()
    if args.domain:
        SITE_URL = args.domain.rstrip("/")
        _refresh_urls()

    # Clean previously generated HTML (assets are kept in place).
    for name in os.listdir(OUT):
        full = os.path.join(OUT, name)
        if name == "assets":
            continue
        if os.path.isdir(full) and os.path.isfile(os.path.join(full, "index.html")):
            shutil.rmtree(full)

    print("Building %s -> %s" % (SITE_URL, os.path.relpath(OUT, ROOT)))

    write_page(build_home())
    write_page(build_services_hub())
    for service in C.SERVICES:
        write_page(build_service(service))
    write_page(build_areas_hub())
    for area in C.AREA_PAGES:
        write_page(build_area(area))
    write_page(build_about())
    write_page(build_gallery())
    write_page(build_reviews())
    write_page(build_contact())
    write_page(build_thank_you())
    write_page(build_privacy())

    with open(os.path.join(OUT, "404.html"), "w", encoding="utf-8") as fh:
        fh.write(build_404())
    print("  %-46s site/404.html" % "/404.html")

    write_sitemap()
    write_robots()
    write_llms_txt()
    write_manifest()

    print("\n%d indexable pages, sitemap.xml, robots.txt, llms.txt and manifest written." % len(pages_built))
    return 0


def _refresh_urls() -> None:
    """Re-derive module constants that embed SITE_URL after a --domain override."""
    global ORG_ID, SITE_ID
    ORG_ID = SITE_URL + "/#business"
    SITE_ID = SITE_URL + "/#website"


if __name__ == "__main__":
    sys.exit(main())
