#!/usr/bin/env python3
"""
Forward Framework — static page generator.

index.html is hand-authored and is the single source of truth for the site
shell (utility bar, header, footer, mobile CTA). This script extracts that
shell from index.html and stamps every other page with it, so the navigation
and footer can never drift between pages.

Run from the repository root:   python3 tools/build.py
"""

import json
import os
import re
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://www.forward-framework.com"

# Pricing is currently withheld from the public site. The figures still live in
# each service's "prices" list below — they drive tools/build_pricing_pdf.py and
# are the single source of truth if pricing is ever republished. Flip this to
# True to restore the pricing page, the per-service price cards, the homepage
# teaser and the Offer prices in the structured data.
SHOW_PRICING = False

# Scheduling link (Calendly, SavvyCal, HubSpot — whatever you use). While it is
# empty the post-submission page asks people to call, which is a real number
# rather than a dead button. Set it and booking becomes the primary action.
BOOKING_URL = ""
TODAY = date.today().isoformat()

# --------------------------------------------------------------------------
# Shell extraction
# --------------------------------------------------------------------------
index_html = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()

_top = re.search(r'(<a class="skip".*?<main id="main">)', index_html, re.S)
# Stop before index.html's own script tag — page() adds it back. Capturing it
# here made every generated page load main.js twice, which doubled every event
# listener (and every form submission).
_bottom = re.search(r'(</main>.*?)<script src=', index_html, re.S)
if not _top or not _bottom:
    raise SystemExit("Could not locate the shell markers in index.html")

SHELL_TOP = _top.group(1)
SHELL_BOTTOM = _bottom.group(1)


def shell_top(active_href=None):
    """Return the shared header markup with the active nav item marked."""
    html = SHELL_TOP
    if active_href:
        html = html.replace(
            f'<a class="nav-link" href="{active_href}"',
            f'<a class="nav-link is-active" aria-current="page" href="{active_href}"',
        )
    return html


def page(path, title, description, body, schema=None, active=None,
         canonical=None, og_type="website", noindex=False):
    """Write one complete HTML document."""
    canonical = canonical or f"{SITE}/{path}".replace("/index.html", "/")
    robots = ("noindex,follow" if noindex else
              "index,follow,max-snippet:-1,max-image-preview:large,max-video-preview:-1")
    schema_block = ""
    if schema:
        schema_block = (
            '\n<script type="application/ld+json">\n'
            + json.dumps(schema, indent=2, ensure_ascii=False)
            + "\n</script>\n"
        )

    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{canonical}">
<meta name="theme-color" content="#0A0A0A">
<meta name="robots" content="{robots}">

<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="Forward Framework">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{canonical}">
<!-- PNG, not the SVG this is generated from: Facebook, LinkedIn, X and most
     link unfurlers ignore an SVG og:image and show no card at all. -->
<meta property="og:image" content="{SITE}/assets/img/og-image.png">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Forward Framework — web design, AI consulting, automation and marketing, with a free Growth Plan and no contracts to start">
<meta property="og:locale" content="en_US">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{description}">
<meta name="twitter:image" content="{SITE}/assets/img/og-image.png">
<meta name="twitter:image:alt" content="Forward Framework — web design, AI consulting, automation and marketing, with a free Growth Plan and no contracts to start">

<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/assets/img/favicon.svg">
<link rel="manifest" href="/site.webmanifest">

<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preload" as="style" href="https://fonts.googleapis.com/css2?family=Jost:wght@300;400;500;600&family=Inter:wght@400;500;600&display=swap">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Jost:wght@300;400;500;600&family=Inter:wght@400;500;600&display=swap" media="print" onload="this.media='all'">
<noscript><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Jost:wght@300;400;500;600&family=Inter:wght@400;500;600&display=swap"></noscript>
<link rel="stylesheet" href="/assets/css/styles.css">
<script>document.documentElement.classList.add('js');</script>
{schema_block}</head>
<body>
{shell_top(active)}
{body}
{SHELL_BOTTOM}<script src="/assets/js/main.js" defer></script>
</body>
</html>
"""
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as fh:
        fh.write(doc)
    print(f"  wrote {path}")


# --------------------------------------------------------------------------
# Reusable fragments
# --------------------------------------------------------------------------
def crumbs(items):
    lis = "".join(
        f'<li><a href="{href}">{label}</a></li>' if href else f"<li>{label}</li>"
        for label, href in items
    )
    return f'<nav class="wrap crumbs" aria-label="Breadcrumb"><ol>{lis}</ol></nav>'


def crumb_schema(items):
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": label,
             **({"item": SITE + href} if href else {})}
            for i, (label, href) in enumerate(items)
        ],
    }


def faq_block(faqs, open_first=True):
    out = ['<div class="faq">']
    for i, (q, a) in enumerate(faqs):
        attr = " open" if (open_first and i == 0) else ""
        out.append(
            f'<details{attr}><summary>{q} <span class="plus" aria-hidden="true"></span></summary>'
            f'<div class="faq-body"><p>{a}</p></div></details>'
        )
    out.append("</div>")
    return "\n".join(out)


def faq_schema(faqs, page_id):
    return {
        "@type": "FAQPage",
        "@id": f"{page_id}#faq",
        "mainEntity": [
            {"@type": "Question", "name": strip_tags(q),
             "acceptedAnswer": {"@type": "Answer", "text": strip_tags(a)}}
            for q, a in faqs
        ],
    }


def strip_tags(s):
    return re.sub(r"<[^>]+>", "", s).replace("&amp;", "&").strip()


def lead_form(form_id, heading, blurb, cta, trigger, source):
    """Single-step conversion form used on interior pages."""
    return f"""
<div class="form-panel" id="{form_id}">
  <form data-ff-form id="{form_id}-form" name="{form_id}" method="POST"
        action="/thank-you.html" data-netlify="true"
        data-netlify-honeypot="company_website_hp" novalidate>
    <input type="hidden" name="form-name" value="{form_id}">
    <input type="hidden" name="routed_to" value="hello@forward-framework.com">
    <!-- Netlify only records fields present in the deployed HTML, so the
         attribution captured by main.js needs real inputs to land in. -->
    <input type="hidden" name="utm_source"><input type="hidden" name="utm_medium">
    <input type="hidden" name="utm_campaign"><input type="hidden" name="utm_term">
    <input type="hidden" name="utm_content"><input type="hidden" name="gclid">
    <input type="hidden" name="fbclid"><input type="hidden" name="landing_page">
    <input type="hidden" name="referrer"><input type="hidden" name="submitted_at">
    <div class="form-head">
      <span class="eyebrow">Free · No obligation</span>
      <h2 class="h3" style="margin-bottom:.35rem">{heading}</h2>
      <p class="small muted mb-0">{blurb}</p>
    </div>
    <div class="form-body">
      <input type="hidden" name="request_type" value="{source}">
      <div class="field-row">
        <div class="field">
          <label for="{form_id}-name">Name <span class="req">*</span></label>
          <input type="text" id="{form_id}-name" name="name" required autocomplete="name" placeholder="Jordan Reyes">
          <span class="field-error">Please add your name.</span>
        </div>
        <div class="field">
          <label for="{form_id}-company">Company</label>
          <input type="text" id="{form_id}-company" name="company" autocomplete="organization" placeholder="Company name">
        </div>
      </div>
      <div class="field">
        <label for="{form_id}-email">Work email <span class="req">*</span></label>
        <input type="email" id="{form_id}-email" name="email" required autocomplete="email" placeholder="you@company.com">
        <span class="field-error">Please add a valid email so we can send it.</span>
      </div>
      <div class="field-row">
        <div class="field">
          <label for="{form_id}-website">Website</label>
          <input type="text" id="{form_id}-website" name="website" inputmode="url" placeholder="yourcompany.com">
        </div>
        <div class="field">
          <label for="{form_id}-phone">Phone</label>
          <input type="tel" id="{form_id}-phone" name="phone" autocomplete="tel" placeholder="(555) 555-5555">
        </div>
      </div>
      <div class="field">
        <label for="{form_id}-notes">Anything we should know?</label>
        <textarea id="{form_id}-notes" name="notes" placeholder="Where it hurts most right now…"></textarea>
      </div>
      <div class="hp" aria-hidden="true"><label>Leave this empty<input type="text" name="company_website_hp" tabindex="-1" autocomplete="off"></label></div>
      <button class="btn btn--primary btn--block btn--lg" type="submit">{cta} <span class="btn-arrow" aria-hidden="true">&rarr;</span></button>
      <p class="click-trigger">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M20 6L9 17l-5-5"/></svg>
        {trigger}
      </p>
      <p class="form-legal">We use your details only to prepare and send this. No lists, no reselling. Read our <a href="/privacy.html">privacy policy</a>.</p>
    </div>
  </form>
</div>"""


# The same marks used on the homepage service cards, keyed by slug so the
# post-submission page cannot drift from them.
SERVICE_ICONS = {
    "web-design": '<rect x="2" y="3" width="20" height="14" rx="1"/><path d="M2 7h20M8 21h8M12 17v4"/>',
    "ai-consulting": '<path d="M12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M19 5l-2 2M7 17l-2 2"/><circle cx="12" cy="12" r="4.5"/>',
    "automation": '<circle cx="5" cy="6" r="2.5"/><circle cx="19" cy="6" r="2.5"/><circle cx="12" cy="18" r="2.5"/><path d="M7.5 6h9M6 8.4l4.6 7.4M18 8.4l-4.6 7.4"/>',
    "marketing": '<circle cx="11" cy="11" r="7"/><path d="M16.5 16.5L21 21M11 8v6M8 11h6"/>',
    "ad-management": '<path d="M3 11l16-7v16L3 13z"/><path d="M7 12.5V19l4 1.5"/>',
    "social-media-marketing": '<path d="M21 11.5a8.4 8.4 0 0 1-9 8.4L3 21l1.1-9A8.4 8.4 0 1 1 21 11.5z"/><path d="M8.5 11.5h.01M12 11.5h.01M15.5 11.5h.01"/>',
    "business-systems": '<path d="M3 21h18M5 21V8l7-5 7 5v13"/><path d="M9.5 21v-5h5v5"/><path d="M9.5 11h5"/>',
}


def icon(slug, size=22):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="currentColor" stroke-width="1.5">{SERVICE_ICONS[slug]}</svg>')


def cta_band(heading, blurb, cta_href="/contact.html", cta="Get my free Growth Plan"):
    return f"""
<section class="section cta-band">
  <div class="wrap center mx-auto" style="max-width:800px">
    <span class="eyebrow" style="justify-content:center">Next step</span>
    <h2 class="h1 balance">{heading}</h2>
    <p class="lede mx-auto">{blurb}</p>
    <div class="btn-row mt-6" style="justify-content:center">
      <a class="btn btn--primary btn--lg" href="{cta_href}">{cta} <span class="btn-arrow" aria-hidden="true">&rarr;</span></a>
      <a class="btn btn--ghost btn--lg" href="tel:+14124632126">Call (412) 463-2126</a>
    </div>
    <p class="small muted mt-5">No obligation · No contracts to start · Your data is never resold</p>
  </div>
</section>"""


def evidence(claim, source, url):
    """A statistic with its source named and linked.

    Worth the markup: sourced statistics and explicit citations are among the
    few things shown to raise the odds of being quoted by an AI assistant, and
    they are the difference between a claim a reader can check and one they
    have to take on faith. Never add one of these without verifying the study.
    """
    return f'''
      <aside class="evidence">
        <p>{claim}</p>
        <p class="evidence-src">Source: <a href="{url}" rel="nofollow noopener" target="_blank">{source}</a></p>
      </aside>'''


def ticks(items):
    return '<ul class="tick-list">' + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


# --------------------------------------------------------------------------
# Service content
# --------------------------------------------------------------------------
SERVICES = [
{
 "slug": "web-design",
 "nav": "Web Design & Development",
 "h1": "Websites that behave like your best salesperson.",
 "title": "Web Design &amp; Development Company | Forward Framework",
 "desc": "Conversion-first web design and development. Live in 30–45 days with green Core Web Vitals and AI-search readiness. Starts with a free homepage concept.",
 "eyebrow": "Web design & development",
 "answer": "Conversion-focused web design is the practice of building a website around a single measurable business outcome instead of around aesthetics. It combines clear positioning, one dominant call to action, proof placed above the fold, sub-2.5-second load times and forms engineered to be finished rather than abandoned.",
 "intro": [
   "A beautiful site that does not convert is an expensive brochure. The average website converts under 3% of its visitors, and most of the gap is not design taste — it is a missing offer, a hidden call to action, four seconds of load time and a form that asks for eleven fields before it has earned two.",
   "We start from the money. What is a customer worth, what does a visitor need to believe before they act, and what is the single next step we want them to take? Everything on the page then earns its place against that, or it comes off the page."
 ],
 "offer": {
   "tag": "Highest-converting offer",
   "name": "A free homepage concept — designed, not described",
   "blurb": "Not a PDF checklist. We design a real above-the-fold concept for your homepage using your brand, your offer and your proof, then walk you through the conversion reasoning behind every decision.",
   "bullets": [
     "A designed hero, not a template mockup",
     "Written conversion rationale for each element",
     "A page-speed and Core Web Vitals reading of your current site",
     "Yours to keep and build elsewhere if you'd rather"
   ],
   "form_id": "concept",
   "form_heading": "Get my free homepage concept",
   "form_blurb": "Send us your site. We'll design a conversion-first hero for it and explain exactly why each change would move your numbers.",
   "cta": "Design my homepage concept",
   "trigger": "Delivered in 3–5 business days as a shareable design file plus a short walkthrough video. No call required."
 },
 "includes": [
   ("Positioning and message architecture", "Before layout, we settle what you sell, to whom, and why you instead of the other three quotes they're collecting. Most conversion problems are message problems wearing a design costume."),
   ("Conversion-first design", "One dominant call to action per page, proof above the fold, objection handling adjacent to every ask, and forms engineered for completion — progressive fields, honest labels, visible value."),
   ("Fast, accessible build", "Hand-built front end or a hardened WordPress, Shopify or headless stack. Green Core Web Vitals at handover: LCP under 2.5s, INP under 200ms, CLS under 0.1. WCAG 2.2 AA contrast, focus and keyboard behaviour."),
   ("SEO and AI-search foundation", "Semantic structure, question-shaped headings, JSON-LD entity graph, XML sitemap, llms.txt, and explicit crawler access for GPTBot, ClaudeBot, PerplexityBot and Google-Extended — built in, not bolted on."),
   ("Tracking that survives contact with reality", "GA4, server-side events where they matter, call tracking, form attribution and CRM handoff, so the site reports leads and revenue instead of sessions."),
   ("Handover and ownership", "You get the repository, the accounts, the documentation and a recorded walkthrough. Edit it yourself, hand it to anyone, or keep us on retainer — your call, not a lock-in.")
 ],
 "prices": [
   ("Landing Page", "$749", "one-time, from", "Single high-intent page for one campaign or offer.",
    ["Message and offer workshop", "Design + build + QA", "Analytics and form tracking", "Live in 10–14 days"], False),
   ("Conversion Site", "$1,499", "one-time, from", "The core build for most companies. 5–12 pages.",
    ["Full positioning and design system", "Core Web Vitals green at launch", "Complete SEO + AI-search layer", "Live in 30–45 days"], True),
   ("Platform Build", "$1,999", "project, from", "Ecommerce, multi-location or integration-heavy builds.",
    ["Shopify, headless or custom app", "CRM, ERP and payment integration", "Programmatic location or service pages", "Phased launch with staging"], False)
 ],
 "metrics": [("30–45", "Days to launch"), ("&lt;2.5s", "LCP at handover"), ("100%", "Ownership, day one")],
 "faqs": [
   ("How is a website project priced?",
    "As a fixed price for a fixed scope, quoted in writing after your free homepage concept — never an hourly rate and never a moving target. What moves the number is page count, how many systems need integrating, and how much content has to be created rather than migrated. If we underestimate, that is our problem rather than a change order."),
   ("How long does a website take to build?",
    "A landing page ships in 10–14 days. A full conversion site launches in 30–45 days from kickoff. Platform builds run 8–14 weeks. The pace depends far more on how quickly we get content, approvals and access than on production time."),
   ("Do you build on WordPress, Shopify or custom code?",
    "Whichever loses you the least money over five years. Content-led sites usually run on a hardened WordPress or a static build; stores run on Shopify; complex products get a custom front end. We tell you the trade-off in writing before we start, and you own the result either way."),
   ("Will the new site keep my existing SEO rankings?",
    "Yes, when the migration is done properly. Every launch includes a crawl of the old site, a mapped 301 redirect table, preserved URL structures where they earn traffic, and post-launch monitoring for 30 days. Rankings usually recover within two to four weeks and typically improve, because speed and structure improve."),
   ("What makes a website convert better?",
    "In order of impact: a clear specific offer, one dominant call to action, proof placed before the ask, fast load time, objection handling next to the form, and a form short enough to finish on a phone. Design taste matters, but it is downstream of all six.")
 ]
},
{
 "slug": "ai-consulting",
 "nav": "AI Consulting",
 "h1": "Find the profit in AI before you spend a dollar building it.",
 "title": "AI Consulting for Growing Companies | Forward Framework",
 "desc": "AI consulting that starts with a free AI Opportunity Audit: ranked use cases with dollar estimates, buy-vs-build calls and a build order, at no cost.",
 "eyebrow": "AI consulting",
 "answer": "AI consulting is the work of identifying where artificial intelligence will actually make or save money in a specific business, then sequencing those opportunities by value, effort and risk. A good engagement produces a ranked use-case roadmap with dollar estimates and clear buy-versus-build decisions — not a technology demonstration.",
 "intro": [
   "Almost every company we meet has already bought AI. A licence here, a pilot there, a chatbot somebody's nephew set up. Very few can point at a line on the P&amp;L and say that spend produced it.",
   "The failure is rarely the model. It is the absence of an operating decision: which processes are worth automating, what data they need, who owns the output when it is wrong, and what the thing is worth if it works. We answer those four questions before anyone writes a prompt."
 ],
 "offer": {
   "tag": "Highest-converting offer",
   "name": "A free AI Opportunity Audit",
   "blurb": "We interview your operators, map where judgement and data actually move through your business, and hand back a ranked list of AI use cases with a dollar estimate and a risk note attached to each one.",
   "bullets": [
     "Ranked use cases with value, effort and risk scored",
     "Buy-vs-build called explicitly on each one",
     "Data readiness, privacy and vendor-lock review",
     "A 90-day build order you can hand to anyone"
   ],
   "form_id": "ai-audit",
   "form_heading": "Request my AI Opportunity Audit",
   "form_blurb": "Tell us what your team spends its week on. We'll show you where AI pays and — just as usefully — where it doesn't.",
   "cta": "Request my AI audit",
   "trigger": "Two 45-minute operator interviews, then a written roadmap in 7–10 days. Free, and yours whether or not we build any of it."
 },
 "includes": [
   ("Opportunity mapping", "We shadow the real workflow, not the org chart. Quoting, intake, scheduling, support, reporting, content — wherever a human is transforming information rather than exercising judgement, there is a candidate."),
   ("Value and risk scoring", "Each use case gets an annual value estimate, a build cost range, a confidence rating and a failure-mode note. You approve a roadmap in dollars, not adjectives."),
   ("Buy, build or leave alone", "Half of what companies want to build already exists in a tool they own. We say so. The remaining half is where custom work earns its price."),
   ("Data and governance readiness", "What data exists, where it's trapped, what is safe to send to a third-party model, and what policy your team needs before anyone pastes a customer record into a chat window."),
   ("Implementation, when you want it", "We build what we recommend — retrieval systems, agents, internal copilots, document processing, AI-assisted sales and support — or we brief your team and step back."),
   ("Enablement, so it survives us", "Prompt libraries, standard operating procedures, evaluation checks and a named internal owner. AI that only one person can run is a liability with a subscription.")
 ],
 "prices": [
   ("Opportunity Audit", "$0", "free, no obligation", "The gateway. Ranked opportunities with dollars attached.",
    ["Two operator interviews", "Ranked use-case roadmap", "Buy-vs-build recommendations", "90-day build order"], False),
   ("AI Readiness Sprint", "$1,999", "two weeks, fixed", "Go deep on the top opportunities and prove one works.",
    ["Full data and governance review", "One working proof of concept", "Cost model and ROI forecast", "Board-ready written findings"], True),
   ("Build & Embed", "$3,499", "project, from", "We build the systems and hand them over documented.",
    ["Custom agents, RAG or copilots", "Integrated into your real stack", "Evaluation and monitoring built in", "Team training and SOPs"], False)
 ],
 "metrics": [("7–10", "Days to roadmap"), ("$0", "To find out if it's worth it"), ("100%", "Vendor-neutral advice")],
 "faqs": [
   ("How is AI consulting priced?",
    "The AI Opportunity Audit is free. The Readiness Sprint that follows is a fixed fee for a fixed two weeks, and any implementation is quoted as a fixed price once the audit has established what is actually worth building. You approve a number before work starts, and the audit itself costs nothing whether or not you go further."),
   ("How do you decide which AI use cases are worth building?",
    "Each candidate is scored on three axes: annual value if it works, build and maintenance cost, and risk when it fails. High-value, low-risk, repetitive information work wins nearly every time — quoting, intake, document processing, support deflection and reporting. Anything requiring flawless judgement on rare edge cases usually loses."),
   ("Is our data safe if we use AI tools?",
    "It depends entirely on which tools and which settings, which is why governance is part of every audit. We map what data exists, classify what may leave your perimeter, recommend deployment patterns that keep sensitive records inside it, and write the internal policy your team needs before anyone pastes a customer record into a chat window."),
   ("Do we need AI at all, or is this hype?",
    "Some businesses genuinely do not need it yet, and we will tell you that for free. The honest test is whether people in your company spend significant hours transforming information rather than exercising judgement. If they do, there is money on the table. If they don't, buy nothing and spend the budget on demand instead."),
   ("Can you build it, or do you only advise?",
    "Both. Roughly half our AI clients take the roadmap and build internally — we'd rather you own it. The other half hire us to build, integrate, evaluate and train. The audit is deliberately identical either way, because advice you can only act on by hiring us is not advice.")
 ]
},
{
 "slug": "automation",
 "nav": "Automation",
 "h1": "Delete the manual work between your tools.",
 "title": "Business Process Automation Agency | Forward Framework",
 "desc": "Automation that removes the manual work between your tools, leads and staff. Free automation blueprint, first workflow live in under two weeks.",
 "eyebrow": "Automation",
 "answer": "Business process automation replaces the manual steps people take to move information between systems — copying leads into a CRM, chasing quotes, assembling reports, onboarding a customer. Done properly it removes roughly 65% of the identified manual hours and cuts response times from hours to seconds.",
 "intro": [
   "Automation is the least glamorous service we sell and the one that pays for everything else. It rarely shows up in a pitch deck because its output is an absence: the report nobody had to build, the lead nobody had to re-type, the follow-up that happened at 9pm on a Saturday without anyone noticing.",
   "The money is hiding in the seams between tools. A lead lands in one system, gets copied into a second, triggers an email from a third, and someone updates a spreadsheet so a fourth can produce a number that is wrong by Friday. We map those seams and close them."
 ],
 "offer": {
   "tag": "Highest-converting offer",
   "name": "A free automation blueprint",
   "blurb": "A 60-minute working session on your real processes, followed by a written blueprint: what to automate first, the hours and dollars it returns, what it costs to build, and what we'd honestly leave alone.",
   "bullets": [
     "Process map of where hours actually leak",
     "Hours-returned and dollar estimate per workflow",
     "Fixed build price on the top three",
     "An honest list of what is not worth automating"
   ],
   "form_id": "blueprint",
   "form_heading": "Book my free automation audit",
   "form_blurb": "One hour on your actual processes. You leave with a blueprint and a number, whether or not you hire us to build it.",
   "cta": "Get my automation blueprint",
   "trigger": "60-minute session, written blueprint within 5 business days, fixed prices attached. No obligation."
 },
 "includes": [
   ("Speed-to-lead automation", "Every inbound lead routed, enriched, assigned and answered in under 60 seconds — SMS, email and a live phone alert to whoever is actually available, not whoever is on a rota."),
   ("Sales and quoting workflows", "Quote assembly, proposal generation, e-signature, deposit collection and CRM stage updates that happen because the work happened, not because someone remembered."),
   ("Client onboarding", "Contract to kickoff without a single copy-paste: folders, accounts, tasks, welcome sequences, internal notifications and the first invoice, all fired by one trigger."),
   ("Reporting and reconciliation", "The weekly report that assembles itself. Data pulled from ad platforms, CRM, phones and accounting into one dashboard, reconciled and delivered before your Monday meeting."),
   ("AI agents where they earn it", "Inbox triage, document extraction, call summarisation, first-line support and content drafting — reviewed by a human where accuracy is worth more than speed."),
   ("Built to be owned", "n8n, Make or Zapier chosen on merit, documented in plain language, tested, monitored with failure alerts, and handed over. No black boxes, no hostage workflows.")
 ],
 "prices": [
   ("Single Workflow", "$749", "one-time, from", "One painful process, removed. A good first proof.",
    ["Scoped, built and tested in 7–10 days", "Documentation and handover", "30 days of monitoring", "Fixed price, no surprises"], False),
   ("Automation Mission", "$2,499", "project, from", "3–5 workflows audited, designed, built, deployed.",
    ["Full process audit and blueprint", "3–5 production workflows", "AI agents where they pay off", "Team training and runbooks"], True),
   ("Ops Retainer", "$499", "/month, from", "We run, monitor and keep extending the system.",
    ["Ongoing build and optimisation", "Monitoring and failure response", "Monthly hours-saved reporting", "Month to month after 90 days"], False)
 ],
 "evidence": (
   "The research behind speed-to-lead is unusually clear. A study of more than 15,000 leads and "
   "100,000 call attempts, run by Dr James Oldroyd at MIT's Sloan School of Management with "
   "InsideSales.com, found that leads contacted within five minutes were 21 times more likely to "
   "qualify than leads contacted after thirty. A separate Harvard Business Review audit of 2,241 "
   "US companies put the average first response at 42 hours — which is why an automation that "
   "answers in seconds is usually the cheapest revenue on the table.",
   "Oldroyd, MIT Sloan / InsideSales.com — Lead Response Management Study",
   "https://hbr.org/2011/03/the-short-life-of-online-sales-leads"),
 "metrics": [("&lt;60s", "Speed to lead"), ("~65%", "Of manual hours removed"), ("14", "Days to first workflow live")],
 "faqs": [
   ("How is automation work priced?",
    "Single workflows are a fixed one-time fee. A full Automation Mission covering three to five workflows is quoted as a fixed project price that depends mainly on how many systems must be connected and how clean the data is. Ongoing operations run as a monthly retainer. Your free blueprint puts a number against each workflow before you commit to any of them."),
   ("Which automation platform do you use — Zapier, Make or n8n?",
    "Whichever fits the job and your budget. Zapier is fastest to stand up and most expensive at volume. Make is cheaper for high-volume branching logic. n8n is the most flexible and can be self-hosted for data-sensitive work. We recommend on merit and you own the account regardless."),
   ("Will automation replace my staff?",
    "In our experience it moves them. The hours we return are almost always spent on work that was being neglected — following up leads, quoting faster, actually serving customers. Companies that automate to cut headcount usually find the savings are smaller and the damage larger than they expected."),
   ("How long before an automation is live?",
    "A single well-scoped workflow is in production within seven to ten days. A full mission of three to five workflows takes four to eight weeks depending on how many systems must be connected and how clean the data is when we arrive."),
   ("What happens if an automation breaks?",
    "Every workflow ships with error handling, retry logic and failure alerts to a channel a human watches. On a retainer we respond and repair. Off retainer, everything is documented in plain language so your team or any other developer can fix it without reverse-engineering our thinking.")
 ]
},
{
 "slug": "marketing",
 "nav": "Marketing, SEO & AI Search",
 "h1": "Rank in Google. Get cited by the AI.",
 "title": "SEO, GEO &amp; AI Search Marketing Agency | Forward Framework",
 "desc": "SEO plus Generative Engine Optimization: get found in Google and cited by ChatGPT, Perplexity, Gemini and AI Overviews. Free AI Search Visibility Report.",
 "eyebrow": "Marketing, SEO & AI search",
 "answer": "Modern search marketing has two jobs: earn the classic organic ranking, and earn the citation inside AI-generated answers. The second — Generative Engine Optimization — rewards direct answers in the first 40 to 60 words, structured data, entity clarity, crawler access and freshness rather than keyword density.",
 "intro": [
   "A first-place ranking is worth less every quarter if the AI answer above it recommends three competitors and never mentions you. That is the shift, and it is not coming — it has happened. Buyers now open an assistant, describe their problem in a sentence, and treat the answer as a shortlist.",
   "We optimise for both surfaces at once, because the underlying work overlaps more than the acronyms suggest. Clear entities, genuinely useful answers, fast crawlable pages and credible third-party mentions win in Google and in the models that were trained on it."
 ],
 "offer": {
   "tag": "Highest-converting offer",
   "name": "A free AI Search Visibility Report",
   "blurb": "We run twelve real buying prompts from your category through four AI assistants and send you the transcripts: who gets named, what they get named for, and the structural reasons you are missing from the answer.",
   "bullets": [
     "12 category prompts across four AI assistants",
     "Competitor citation share, side by side",
     "The technical and content gaps causing it",
     "A fix list ranked by effort against impact"
   ],
   "form_id": "visibility",
   "form_heading": "Get my AI Search Visibility Report",
   "form_blurb": "Find out what ChatGPT, Perplexity, Gemini and Google AI Overviews say when your buyers describe their problem.",
   "cta": "Send my visibility report",
   "trigger": "Delivered as a PDF with full transcripts within 5 business days. Free, and genuinely useful even if you never reply."
 },
 "includes": [
   ("Technical SEO and Core Web Vitals", "Crawl, index and render health; LCP under 2.5s, INP under 200ms, CLS under 0.1. AI crawlers time out in one to five seconds — a slow site is invisible to them regardless of how good the content is."),
   ("Generative Engine Optimization", "Question-shaped headings, a direct 40–60 word answer opening every key section, listicle and comparison formats models prefer to quote, plus an llms.txt index and explicit access for GPTBot, ClaudeBot, PerplexityBot and Google-Extended."),
   ("Structured data and entity building", "A full JSON-LD graph — Organization, Service, FAQPage, Article, Breadcrumb — with sameAs links that connect your brand to the entities models already trust. Sites with schema are cited materially more often than sites without."),
   ("Content built as answers", "We publish what your buyers actually ask, in the shape an answer engine can lift: the conclusion first, the evidence under it, the nuance below that. Then we keep it fresh, because stale pages fall out of AI indexes fast."),
   ("Digital PR and citation building", "Models cite what other credible sources cite. We earn mentions in the publications, directories and comparison pages that feed the training and retrieval layers."),
   ("Measurement that includes AI", "Monthly tracking of which prompts cite you, which cite competitors, and how that maps to non-brand organic traffic and pipeline — alongside conventional rankings and conversions.")
 ],
 "prices": [
   ("Foundation", "$499", "/month, from", "Technical, structural and AI-search fundamentals.",
    ["Technical SEO and Core Web Vitals", "Full schema and llms.txt build", "2 answer-shaped pages per month", "Monthly AI citation tracking"], False),
   ("Growth", "$2,499", "/month, from", "Foundation plus a real content and authority engine.",
    ["Everything in Foundation", "6 content assets per month", "Digital PR and citation building", "CRO testing on money pages"], True),
   ("Market Leader", "$4,999", "/month, from", "Multi-location, multi-service or national ambition.",
    ["Everything in Growth", "Programmatic location/service pages", "Competitive displacement campaigns", "Executive reporting and forecasting"], False)
 ],
 "metrics": [("4", "AI assistants tracked monthly"), ("12", "Buying prompts in your free report"), ("90", "Days to first citation movement")],
 "faqs": [
   ("What is GEO and how is it different from SEO?",
    "SEO earns a position in a list of links. GEO — Generative Engine Optimization — earns a citation inside an AI-generated answer. GEO rewards direct answers, structured data, entity clarity and crawler access, while SEO also rewards links and traditional relevance signals. They overlap heavily, which is why we run them as one programme."),
   ("How do I get my business cited by ChatGPT and AI Overviews?",
    "Open every key section with a direct 40 to 60 word answer, shape headings as the questions people actually ask, publish comparison and listicle formats models like to quote, implement a full JSON-LD entity graph, allow the AI crawlers explicitly, keep pages fresh on a one to two week cadence, and earn mentions on sources those models already trust."),
   ("How long does SEO and AI search work take?",
    "Technical and structural fixes can move AI citations within four to eight weeks because models re-crawl frequently. Traditional organic ranking gains typically appear at three months and compound through six to twelve. Anyone promising page-one results in thirty days is selling you branded search you already owned."),
   ("Does llms.txt actually do anything?",
    "It is not a ranking factor and nobody should claim otherwise. It is a cheap, standards-based index that points AI crawlers at clean summaries of your important pages, and it costs an hour to implement. We ship it as part of the technical layer alongside the things that carry real weight: schema, speed, structure and citations."),
   ("Can you work alongside our in-house marketing team?",
    "Frequently. Many clients keep content and brand in-house and hire us for the technical layer, the entity work and the AI-search programme their team has no time to learn. We work in your tools, document everything, and train rather than gatekeep.")
 ]
},
{
 "slug": "ad-management",
 "nav": "Ad Management",
 "h1": "Ads managed to profit, not to impressions.",
 "title": "PPC &amp; Ad Management Agency | Forward Framework",
 "desc": "Google, Meta, LinkedIn and Microsoft ads managed to closed revenue. Free audit first — most accounts hide 20–40% wasted spend. Month to month, no contract.",
 "eyebrow": "Ad management",
 "answer": "Effective ad management optimises toward closed revenue rather than clicks or form fills. That requires conversion tracking wired back to your CRM, offline conversion imports so the platforms learn which leads actually became customers, and a willingness to turn off spend that looks good in the dashboard.",
 "intro": [
   "Most accounts we open are optimising toward the wrong thing. The platform is dutifully buying the cheapest form fills it can find, the agency is reporting a falling cost per lead, and the sales team is quietly drowning in people who were never going to buy.",
   "Fix the signal and the same budget behaves differently. When Google and Meta learn which leads closed and what they were worth, their bidding gets sharply better at finding more of those — and materially worse at finding the cheap ones nobody wanted."
 ],
 "offer": {
   "tag": "Highest-converting offer",
   "name": "A free ad account audit",
   "blurb": "Read-only access, one week, and a written teardown of where your spend is going. In most accounts we open, 20–40% of budget is going somewhere it shouldn't — we show you exactly where before you hire anyone.",
   "bullets": [
     "Wasted-spend analysis with dollar figures",
     "Conversion tracking and attribution health check",
     "Competitor auction and creative review",
     "A prioritised fix list you can hand to your current agency"
   ],
   "form_id": "audit",
   "form_heading": "Request my free ad account audit",
   "form_blurb": "Grant read-only access and we'll show you where the money is leaking — in writing, in five business days.",
   "cta": "Audit my ad account",
   "trigger": "Read-only access only. Written teardown in 5 business days. Keep it and hand it to your current agency if you like."
 },
 "includes": [
   ("Google Ads and Microsoft Ads", "Search, Performance Max, Shopping, Demand Gen and YouTube — structured so you can see what each is doing rather than one blended number that explains nothing."),
   ("Meta and LinkedIn", "Prospecting and retargeting built around creative volume, because on social the creative is the targeting. LinkedIn where the deal size justifies the CPM, and not otherwise."),
   ("Conversion tracking that reflects revenue", "Server-side events, call tracking, form attribution and offline conversion imports from your CRM, so the platforms optimise toward closed deals instead of cheap enquiries."),
   ("Landing pages included", "Ads are only half the transaction. We build and test the pages the traffic lands on, because sending better traffic to a worse page is an expensive way to be right."),
   ("Creative and testing cadence", "A standing rotation of new angles, hooks and formats. Ad fatigue is the most common cause of a quietly declining account and the easiest to prevent."),
   ("Reporting you can act on", "One dashboard showing spend, leads, qualified leads, closed revenue and blended CAC. Monthly commentary in English. You keep every account, permanently.")
 ],
 "prices": [
   ("Managed Growth", "$749", "/month, from", "For accounts under $20K monthly spend.",
    ["Up to two platforms", "Tracking and attribution build", "Landing page testing", "Month to month after 90 days"], True),
   ("Multi-Channel", "12%", "of ad spend", "For accounts spending $20K–$150K per month.",
    ["All major platforms", "Offline conversion imports", "Dedicated creative cadence", "Weekly optimisation and reporting"], False),
   ("Enterprise", "Custom", "let's talk", "Multi-location, multi-brand or over $150K/month.",
    ["Account architecture and governance", "Incrementality and geo testing", "Feed and inventory management", "Executive-level forecasting"], False)
 ],
 "metrics": [("20–40%", "Typical wasted spend found"), ("0", "Long-term contracts"), ("100%", "You own the accounts")],
 "faqs": [
   ("How is ad management priced?",
    "A flat monthly management fee on smaller accounts, and a percentage of spend once an account is large enough that the flat fee stops making sense. Media budget is always paid by you directly to the platform — we never mark it up or take a rebate. There is no long-term contract after an initial 90-day runway, and you own every ad account, pixel and piece of data throughout."),
   ("What does a free ad account audit include?",
    "A written teardown covering wasted spend with dollar figures attached, conversion tracking and attribution health, account structure, keyword and audience quality, creative performance, competitor auction overlap, and a prioritised fix list. You keep the document and are welcome to hand it to your current agency."),
   ("How much ad spend do I need to make this worthwhile?",
    "Below roughly $3,000 per month in media, management fees eat too much of the budget to be sensible — we'll usually tell you to spend it on your website or your SEO first. Between $5,000 and $150,000 per month is where structured management makes the clearest difference."),
   ("Why is my cost per lead falling but revenue flat?",
    "Almost always because the platform is optimising toward the cheapest form fill it can find, and nobody has told it which leads closed. Importing offline conversions from your CRM changes the objective from volume of enquiries to value of customers, and the account's behaviour changes within a few weeks."),
   ("Do I have to sign a long-term contract?",
    "No. We ask for 90 days because that is the honest minimum for tracking to be rebuilt, learning phases to complete and results to be attributable. After that it is month to month, and everything is in your name so leaving takes an afternoon.")
 ]
},
{
 "slug": "social-media-marketing",
 "nav": "Social Media Marketing",
 "h1": "Social that builds demand instead of chasing the algorithm.",
 "title": "Social Media Marketing Agency | Forward Framework",
 "desc": "Social media marketing tied to pipeline, not likes. Free 30-day content plan with ten scripted posts. Month to month, no long-term contract.",
 "eyebrow": "Social media marketing",
 "answer": "Effective social media marketing for a business is a demand-building programme, not a posting schedule. It produces a consistent point of view, short-form video and proof content that reaches buyers before they are searching, and it is measured against pipeline influence rather than follower count.",
 "intro": [
   "Social is the line item most likely to be cut first and least likely to be measured properly. That is usually deserved — a feed of stock photos and holiday greetings is not marketing, and everyone in the building knows it.",
   "Done well it does something no other channel does: it reaches people before they know they have a problem, and it makes your company familiar by the time they do. Familiarity is what makes every other channel cheaper."
 ],
 "offer": {
   "tag": "Highest-converting offer",
   "name": "A free 30-day content plan",
   "blurb": "Ten scripted posts written for your business — hooks, copy, format and the reasoning behind each angle — plus a calendar showing what to post, where, and in what order. Written by a strategist, not a template.",
   "bullets": [
     "10 fully scripted posts, ready to publish",
     "Hooks and formats matched to each platform",
     "A 30-day calendar with posting rationale",
     "Yours to run yourself, entirely free"
   ],
   "form_id": "content-plan",
   "form_heading": "Get my free 30-day content plan",
   "form_blurb": "Tell us who you sell to. We'll write ten posts you can publish this month, whether or not you ever hire us.",
   "cta": "Send my content plan",
   "trigger": "Ten scripted posts and a calendar within 5 business days. Free, and yours to publish immediately."
 },
 "includes": [
   ("Strategy and point of view", "What you stand for, who you're speaking to, and the handful of ideas you will repeat until the market associates them with you. Without this, posting is just noise with a logo."),
   ("Short-form video production", "One filming day a month produces a month of vertical video for TikTok, Reels, Shorts and LinkedIn. Scripted, shot, edited, captioned and scheduled."),
   ("Always-on content calendar", "Planned, produced and published across the two or three platforms your buyers actually use — not all seven because a competitor is on them."),
   ("Community and response", "Comments, DMs and reviews answered in your voice within hours, because an unanswered question in public is a lost sale in public."),
   ("Paid amplification", "The organic posts that earn attention get budget behind them. Cheapest reach you will ever buy, because the creative has already proven itself."),
   ("Reporting against pipeline", "Reach and engagement are inputs. We report on profile visits, link clicks, direct enquiries and influenced pipeline, tracked through the same attribution as every other channel.")
 ],
 "prices": [
   ("Presence", "$499", "/month, from", "Consistent, credible, two platforms.",
    ["12 posts per month", "Community management", "Monthly reporting", "Month to month after 90 days"], False),
   ("Demand Engine", "$1,749", "/month, from", "Video-led, built to be seen and remembered.",
    ["Monthly filming day, 16+ assets", "20 posts across three platforms", "Paid amplification management", "Pipeline-influence reporting"], True),
   ("Full Funnel", "$2,999", "/month, from", "Organic, paid social and creator partnerships together.",
    ["Everything in Demand Engine", "Creator and partnership programme", "Dedicated creative strategist", "Quarterly brand campaign"], False)
 ],
 "metrics": [("10", "Free scripted posts"), ("1", "Filming day per month"), ("0", "Vanity metrics in reporting")],
 "faqs": [
   ("How is social media work priced?",
    "As a monthly retainer sized to how much is being produced: consistent publishing on two platforms sits at one level, a video-led programme with a monthly filming day at another, and full-funnel work combining organic, paid social and creator partnerships higher again. All are month to month after an initial 90-day runway."),
   ("Which social platforms should my business be on?",
    "Two or three, chosen by where your buyers already spend attention and what your team can sustain. For most B2B that is LinkedIn plus YouTube or Instagram. For home services and local businesses it is usually Facebook and Instagram with short-form video. Being mediocre on six platforms beats nobody."),
   ("Does organic social actually generate leads?",
    "Rarely as a last click, and that is why it gets cut. Its real job is influence: buyers who have seen you convert at higher rates from every other channel and cost less to acquire. We track profile visits, direct enquiries and influenced pipeline so the contribution is visible rather than assumed."),
   ("Do we have to appear on camera?",
    "It helps enormously, and it is not mandatory. Faces outperform logos on every short-form platform, but we produce plenty of high-performing work using customer footage, jobsite and product B-roll, screen recordings, and motion-designed text formats."),
   ("How quickly does social media marketing work?",
    "Consistency shows in engagement within four to six weeks. Meaningful influence on pipeline typically takes three to six months, because you are building familiarity rather than harvesting demand. It is a compounding channel, which is exactly why stopping and restarting it is so expensive.")
 ]
},
{
 "slug": "business-systems",
 "nav": "Scaffold — Business Systems",
 "h1": "The company should run the same whether or not you're in the room.",
 "title": "Business Systems, SOPs &amp; Hiring | Forward Framework",
 "desc": "Scaffold builds the structure under your business: org design, SOPs, sales playbooks, training manuals and hiring systems. Starts with a free Key-Person Risk Map.",
 "eyebrow": "Scaffold — business systems",
 "answer": "Business systemisation turns how a company operates into documented, repeatable structure — org design, standard operating procedures, sales playbooks, training manuals and hiring processes. It replaces knowledge living in a few people's heads with systems any new hire can follow, which is what makes a business scalable, sellable and survivable.",
 "intro": [
   "Most owner-led companies are held together by three people who simply remember how everything works. It functions right up until one of them takes a holiday, quits or gets promoted — and then the same fire gets fought from scratch, badly, by someone guessing.",
   "It is also the reason marketing and automation stall. You cannot automate a process nobody has written down, AI cannot follow a standard that does not exist, and you cannot scale a sales team that has no playbook. Scaffold is the layer everything else stands on."
 ],
 "offer": {
   "tag": "Highest-converting offer",
   "name": "A free Key-Person Risk Map",
   "blurb": "We interview your team and map every process that currently exists only in someone's head — then rank them by what it would cost you the week that person is unavailable. Most owners have never seen this written down.",
   "bullets": [
     "Every undocumented process, named and owned",
     "Ranked by revenue at risk, not by tidiness",
     "The three to document first, and why",
     "Yours to act on with or without us"
   ],
   "form_id": "risk-map",
   "form_heading": "Get my free Key-Person Risk Map",
   "form_blurb": "Tell us how your team is structured. We'll show you exactly where the business depends on individuals instead of systems.",
   "cta": "Map my key-person risk",
   "trigger": "Two short interviews, then a written map within 7 business days. Free, and useful whether or not you hire us."
 },
 "includes": [
   ("Business structure and org design", "Who owns which outcome, not who sits where. We define roles by the results they are accountable for, then show you which seats are empty, doubled up, or being quietly carried by one exhausted person."),
   ("SOP build-out", "Your real processes documented the way people actually work — short, visual, and written for the person doing the job at 7am, not for a binder nobody opens."),
   ("Sales guides and playbooks", "Discovery questions, objection handling, pricing conversations, follow-up cadence and proposal templates, built from what your best closer already does instinctively but has never written down."),
   ("Training manuals and onboarding", "A new hire productive in weeks instead of quarters. Role-based onboarding paths, checkpoints and competency checks, so \"they\'ll pick it up\" stops being the plan."),
   ("Hiring systems", "Scorecards, structured interview guides, work-sample tests and a repeatable process — so hiring stops being a gut call made under pressure at the worst possible moment."),
   ("Operating cadence", "The meeting rhythm, scorecard and handful of numbers that keep it running: a weekly that ends in decisions, and a quarterly that resets priorities before they drift.")
 ],
 "prices": [
   ("Scaffold Sprint", "$999", "project, from", "Document the five processes that break most often.",
    ["Key-person risk map included", "5 core SOPs written and shipped", "Delivered in your tools, not ours", "Live in 3–4 weeks"], False),
   ("Operating System", "$2,999", "project, from", "The full build: structure, SOPs, sales and hiring.",
    ["Org and accountability design", "Full SOP library and training paths", "Sales playbook and hiring scorecards", "Team rollout and adoption support"], True),
   ("Embedded Ops", "$999", "/month, from", "We keep the system current as the company grows.",
    ["Ongoing documentation and revisions", "New-role onboarding builds", "Quarterly operating reviews", "Month to month after 90 days"], False)
 ],
 "metrics": [("7", "Days to your risk map"), ("$0", "To find where you're exposed"), ("100%", "Documented and owned by you")],
 "faqs": [
   ("How is this work priced?",
    "As a fixed project fee, sized by how many processes and roles need documenting. A short sprint covering your most fragile processes is one level; a full Operating System build — structure, SOP library, sales playbook, training paths and hiring scorecards — is another. Ongoing support to keep it current runs monthly. Every number is fixed in writing after your free risk map."),
   ("What is an SOP and why does my business need one?",
    "A standard operating procedure is a short, specific document describing how one task gets done correctly every time. Businesses need them because undocumented process is a single point of failure: when the person who knows how it works is unavailable, quality drops, training takes months, and nothing can be safely automated or delegated."),
   ("How long does it take to build a company operating system?",
    "A Scaffold Sprint ships in three to four weeks. A full Operating System build runs six to ten weeks depending on headcount and how many roles need documenting. The pace depends far more on your team's availability for interviews than on our writing speed."),
   ("Will my team actually use the documentation?",
    "Only if it is built with them rather than at them. We write from recorded interviews with the people doing the work, keep each procedure short enough to read on a phone, store it where they already work, and roll it out alongside an operating cadence that references it weekly. Documentation nobody opens is a cost, not an asset."),
   ("How does this connect to your other services?",
    "It is the layer underneath them. You cannot automate a process nobody has written down, and AI cannot follow a standard that does not exist. Clients who systemise first get materially more out of automation, hiring and paid acquisition, because there is a defined process for the new leads and new people to land in.")
 ]
}
]


# --------------------------------------------------------------------------
# Service page renderer
# --------------------------------------------------------------------------
def price_card(name, amount, unit, note, features, featured):
    flag = '<span class="price-flag">Most requested</span>' if featured else ""
    cls = "price-card is-featured" if featured else "price-card"
    return f"""<div class="{cls}">{flag}
      <h3 class="h3">{name}</h3>
      <div class="price-amount"><b>{amount}</b><span>{unit}</span></div>
      <p class="price-note">{note}</p>
      {ticks(features)}
      <div class="card-foot"><a class="btn btn--ghost btn--block" href="/contact.html">Discuss this</a></div>
    </div>"""


# --------------------------------------------------------------------------
# Google Business Profile programme
#
# A productized subscription rather than one of the seven disciplines, so it
# lives on its own page instead of in SERVICES — adding it there would change
# the "seven disciplines" framing on every page and generate a questionnaire
# and a service page it does not need.
# --------------------------------------------------------------------------

GBP_PRICE = "$499"

# Named clients, so the numbers have to be real before they are published.
# Each tuple is (industry, headline, [(value, label)…], story, [work items]).
# Set GBP_CASES_VERIFIED = True once every "—" below is a figure the client
# has confirmed and we can evidence from their own dashboard.
GBP_CASES_VERIFIED = False

GBP_CASES = [
    ("Medical technology · Emergent Medtech",
     "From invisible outside the city to named across the region",
     [("—", "Map pack appearances"), ("—", "Calls from profile"), ("—", "New reviews")],
     "Emergent Medtech was findable by name and almost nothing else. The profile carried one "
     "category, no services list and photos from the year it opened, so Google had very little to "
     "match against the searches that actually mattered. We rebuilt the categories and service "
     "list around the procedures people search for, seeded the Q&A with the questions the front "
     "desk answers daily, put the service area on the map properly, and turned the review request "
     "into something that happens automatically rather than when someone remembers.",
     ["Profile rebuild and category correction", "Review engine on every completed appointment",
      "Service and location pages with LocalBusiness schema", "Weekly posts and photo cadence"]),

    ("Home services · Top Dog Exteriors",
     "Competing with the companies buying the top of the page, without buying it",
     [("—", "Map pack appearances"), ("—", "Direction requests"), ("—", "Review velocity")],
     "Exteriors is one of the most expensive categories in paid search, and the companies above "
     "Top Dog were spending their way there. The organic route was wide open: a complete profile "
     "with real job photos, reviews arriving every week instead of in bursts, and service pages "
     "that matched the towns people were actually searching. The point was never to stop "
     "advertising — it was to stop advertising being the only thing holding the phone up.",
     ["Profile rebuild and service area mapping", "Automated review requests after every job",
      "Town-level service pages", "Job-site photo and post cadence"]),

    ("Med spa · Forever Young Solutions",
     "A treatment menu Google could finally read",
     [("—", "Map pack appearances"), ("—", "Bookings from profile"), ("—", "New reviews")],
     "Med spas live or die in the map pack, and Forever Young Solutions had the reviews but not "
     "the structure: treatments buried in a PDF, no services list on the profile, and a booking "
     "path that took four taps on a phone. We put every treatment on the profile as a named "
     "service, rebuilt the booking path to one tap, and set the review request to fire after the "
     "appointment rather than after the invoice — which is the difference between a 20% and a 60% "
     "response rate.",
     ["Treatment menu published as profile services", "One-tap mobile booking path",
      "Post-appointment review automation", "Before-and-after photo programme"]),
]

GBP_FAQS = [
    ("How long does it take to rank in the Google map pack?",
     "Profile and website fixes are usually visible to Google within two to four weeks, but the "
     "ranking factor that moves slowest is review velocity, and that compounds over months rather "
     "than days. Most businesses on this programme see measurable movement in profile views and "
     "calls by month two, and position changes on their main search terms by month three. That is "
     "why the commitment is three months — anything shorter and neither of us can tell whether it "
     "worked."),

    ("Do I need to run Google Ads for this to work?",
     "No. The programme is entirely organic — reviews, your Google Business Profile, your website "
     "and consistent off-site activity. Nothing in it requires ad spend. If you do want to "
     "advertise, we can run your Google Local Services Ads alongside it and we apply a Google Ads "
     "credit to your account when you start, but that is an addition rather than a requirement."),

    (f"What does {GBP_PRICE} a month include?",
     "Review collection running automatically after every job or appointment, your Google Business "
     "Profile rebuilt and then actively worked every week, the local-search work on your website "
     "— service pages, location pages, schema, the mobile booking path — and the social assets "
     "that keep the off-site signals consistent. One monthly report showing profile views, "
     "searches you appeared for, calls, direction requests and review growth."),

    ("Why do you require 4.5 stars to start?",
     "Because visibility multiplies whatever is already there. Sending more people to a profile "
     "rated 3.8 does not produce more customers — it produces more people choosing a competitor, "
     "and we would be taking your money to make that happen faster. Below 4.5 the honest first job "
     "is fixing the service experience and the review response, not the marketing. We will tell "
     "you that for free rather than sell you a subscription that cannot work."),

    ("Can you run my Google Local Services Ads as well?",
     "Yes. Local Services Ads sit above everything else on the page, including the map pack, and "
     "they are charged per lead rather than per click. We manage the budget, the service areas, "
     "the dispute process for junk leads, and the Google Guaranteed verification. We also apply a "
     "Google Ads credit to your account when you begin. The ad spend itself is paid by you, "
     "directly to Google, and is never marked up."),

    ("What happens after the three-month commitment?",
     "It becomes month to month. Cancel any month with thirty days' notice, no penalty and no "
     "exit fee. The three months exist because local ranking genuinely takes that long to read, "
     "not to trap anyone — and if it is not working by then, we would rather you stopped paying "
     "for it."),

    ("Do I own my profile, my reviews and my website changes?",
     "Yes, all of it, from day one. The Google Business Profile stays in your Google account with "
     "us added as a manager, the reviews belong to your business, and every website change is "
     "made on your site. If you leave, we remove our access and nothing goes with us."),

    ("What kinds of businesses is this for?",
     "Service-based businesses anywhere in the United States — home services and the trades, "
     "medical and dental practices, med spas, legal and accounting firms, veterinary, fitness, "
     "automotive, and anything else where customers search locally and then call. It is not "
     "suited to ecommerce or to businesses with no physical service area, because neither ranks "
     "in the map pack."),
]


def render_service(s):
    path = f"services/{s['slug']}.html"
    url = f"{SITE}/{path}"
    trail = [("Home", "/"), ("Services", "/services/"), (s["nav"], None)]

    includes_html = "".join(
        f'<div class="card reveal"><span class="card-num">{i+1:02d}</span>'
        f'<h3 class="h4">{t}</h3><p>{b}</p></div>'
        for i, (t, b) in enumerate(s["includes"])
    )
    prices_html = "".join(price_card(*p) for p in s["prices"])
    pricing_section = f"""
<section class="section section--bone" id="pricing">
  <div class="wrap">
    <div class="center mx-auto mb-7" style="max-width:720px">
      <span class="eyebrow">Transparent pricing</span>
      <h2 class="h2 balance">What it costs, before you call.</h2>
      <p class="lede mx-auto">Published starting prices. Final scope is fixed in writing after your free deliverable — never a moving target.</p>
    </div>
    <div class="price-grid">{prices_html}</div>
  </div>
</section>""" if SHOW_PRICING else """
<section class="section section--bone" id="scope">
  <div class="wrap">
    <div class="center mx-auto" style="max-width:720px">
      <span class="eyebrow">How it is scoped</span>
      <h2 class="h2 balance">A fixed number, before any work begins.</h2>
      <p class="lede mx-auto">Every engagement is quoted as a fixed price after your free deliverable, so you approve a number rather than an hourly rate. Retainers run a 90-day runway, then month to month. You own the accounts, the code and the documentation throughout.</p>
    </div>
  </div>
</section>"""
    metrics_html = "".join(
        f'<div class="stat"><b>{v}</b><span>{l}</span></div>' for v, l in s["metrics"]
    )
    offer = s["offer"]

    body = f"""
{crumbs(trail)}

<section class="hero" style="padding-block:clamp(2.5rem,5vw,4.5rem) clamp(3rem,6vw,5rem)">
  <div class="wrap hero-grid">
    <div>
      <span class="eyebrow">{s['eyebrow']}</span>
      <h1 class="balance">{s['h1']}</h1>
      <div class="answer">
        <span class="eyebrow">Quick answer</span>
        <p>{s['answer']}</p>
      </div>
      {''.join(f'<p>{p}</p>' for p in s['intro'])}
      {evidence(*s['evidence']) if s.get('evidence') else ''}
      <div class="btn-row mt-6">
        <a class="btn btn--primary btn--lg" href="#{offer['form_id']}">{offer['cta']} <span class="btn-arrow" aria-hidden="true">&rarr;</span></a>
        <a class="btn btn--ghost btn--lg" href="#included">What's included</a>
      </div>
      <div class="hero-proof">
        {''.join(f'<div class="proof-item"><b>{v}</b><span>{l}</span></div>' for v, l in s['metrics'])}
      </div>
    </div>
    <div>{lead_form(offer['form_id'], offer['form_heading'], offer['form_blurb'], offer['cta'], offer['trigger'], s['slug'])}</div>
  </div>
</section>

<section class="section section--alt section--line" id="offer">
  <div class="wrap split">
    <div>
      <span class="offer-tag">{offer['tag']}</span>
      <h2 class="h2 balance">{offer['name']}</h2>
      <p class="lede">{offer['blurb']}</p>
      {ticks(offer['bullets'])}
      <div class="btn-row mt-6">
        <a class="btn btn--primary" href="#{offer['form_id']}">{offer['cta']} <span class="btn-arrow" aria-hidden="true">&rarr;</span></a>
        <a class="btn btn--ghost" href="/discovery/{s['slug']}.html">Answer the full questionnaire</a>
      </div>
      <p class="small muted mt-5">The short form above is enough to start. The <a class="accent" href="/discovery/{s['slug']}.html">{s['nav'].lower()} questionnaire</a> takes about ten minutes and gets you a sharper deliverable, because we are not guessing at the parts you did not tell us.</p>
    </div>
    <div class="panel">
      <h3 class="h4">Why we lead with a deliverable</h3>
      <p class="small">Interactive and personalised offers convert materially better than a gated PDF or a "book a call" button, and the people who request them are far more likely to become customers. So we give away the first genuinely useful piece of work, and let it argue for us.</p>
      <p class="small mb-0">If the deliverable is good, you will know inside ten minutes whether we are worth a conversation. If it isn't, you have lost nothing and gained a document you can act on yourself.</p>
      <div class="card-foot">
        <a class="link-arrow" href="/contact.html">Start with the free deliverable <span aria-hidden="true">&rarr;</span></a>
      </div>
    </div>
  </div>
</section>

<section class="section" id="included">
  <div class="wrap">
    <div class="center mx-auto mb-7" style="max-width:720px">
      <span class="eyebrow">What's included</span>
      <h2 class="h2 balance">Everything in the engagement.</h2>
    </div>
    <div class="grid grid-3">{includes_html}</div>
  </div>
</section>

<section class="section section--tight section--alt section--line" aria-label="Key numbers">
  <div class="wrap"><div class="stat-band">{metrics_html}</div></div>
</section>

{pricing_section}

<section class="section" id="faq">
  <div class="wrap split">
    <div>
      <span class="eyebrow">Questions</span>
      <h2 class="h2 balance">{s['nav']}, answered.</h2>
      <p class="lede">Anything missing? Email <a class="accent" href="mailto:hello@forward-framework.com">hello@forward-framework.com</a> and a strategist replies — not a chatbot.</p>
      <div class="btn-row mt-6"><a class="btn btn--primary" href="#{offer['form_id']}">{offer['cta']}</a></div>
    </div>
    {faq_block(s['faqs'])}
  </div>
</section>

{cta_band("Start with the free deliverable.",
          "No call required, no obligation, and genuinely useful whether or not we ever work together.",
          "#" + offer['form_id'], offer['cta'])}
"""

    schema = {"@context": "https://schema.org", "@graph": [
        crumb_schema(trail),
        {
            "@type": "Service",
            "@id": f"{url}#service",
            "name": strip_tags(s["nav"]),
            "serviceType": strip_tags(s["nav"]),
            "url": url,
            "description": strip_tags(s["answer"]),
            "provider": {"@id": f"{SITE}/#organization"},
            "areaServed": {"@type": "Country", "name": "United States"},
            "audience": {"@type": "BusinessAudience", "name": "Small and mid-market companies in the United States"},
            **({
                "offers": {
                    "@type": "Offer",
                    "priceCurrency": "USD",
                    "price": re.sub(r"[^0-9]", "", s["prices"][0][1]) or "0",
                    "availability": "https://schema.org/InStock",
                    "url": url,
                },
                "hasOfferCatalog": {
                    "@type": "OfferCatalog",
                    "name": f"{strip_tags(s['nav'])} packages",
                    "itemListElement": [
                        {"@type": "Offer", "name": p[0], "description": p[3],
                         "priceCurrency": "USD", "price": re.sub(r"[^0-9]", "", p[1]) or "0"}
                        for p in s["prices"]
                    ],
                },
            } if SHOW_PRICING else {}),
        },
        {
            "@type": "WebPage",
            "@id": f"{url}#webpage",
            "url": url,
            "name": strip_tags(s["title"]),
            "description": strip_tags(s["desc"]),
            "isPartOf": {"@id": f"{SITE}/#website"},
            "about": {"@id": f"{url}#service"},
            "inLanguage": "en-US",
            "datePublished": TODAY,
            "dateModified": TODAY,
            "mainEntity": {"@id": f"{url}#faq"},
            "speakable": {"@type": "SpeakableSpecification", "cssSelector": [".answer", ".faq-body"]},
        },
        faq_schema(s["faqs"], url),
    ]}

    page(path, s["title"], s["desc"], body, schema=schema, active=None)


# --------------------------------------------------------------------------
# Services hub
# --------------------------------------------------------------------------
def render_services_index():
    path = "services/index.html"
    url = f"{SITE}/services/"
    trail = [("Home", "/"), ("Services", None)]

    cards = "".join(f"""
      <article class="card card--link reveal">
        <span class="offer-tag">{s['offer']['tag'].replace('Highest-converting offer', 'Free deliverable')}</span>
        <h3 class="h3">{s['nav']}</h3>
        <p>{s['answer']}</p>
        <div class="card-foot">
          <a class="link-arrow" href="/services/{s['slug']}.html">{s['nav']} details <span aria-hidden="true">&rarr;</span></a>
        </div>
      </article>""" for s in SERVICES)

    rows = "".join(f"""<tr>
        <td><b>{s['nav']}</b></td>
        <td>{s['offer']['name']}</td>
        <td><a class="link-arrow" href="/services/{s['slug']}.html">View</a></td>
      </tr>""" for s in SERVICES)

    body = f"""
{crumbs(trail)}
<section class="hero" style="padding-block:clamp(2.5rem,5vw,4rem) clamp(2.5rem,5vw,4rem)">
  <div class="wrap">
    <div style="max-width:840px">
      <span class="eyebrow">Services</span>
      <h1 class="balance">Seven disciplines, engineered to work as one.</h1>
      <div class="answer">
        <span class="eyebrow">Quick answer</span>
        <p>Forward Framework offers web design and development, AI consulting, business automation, SEO and AI-search marketing, paid ad management, social media marketing, and Scaffold — our business systems, SOP and hiring practice. Each service leads with a free, genuinely useful deliverable, and each is built to connect to the others rather than run in isolation.</p>
      </div>
      <div class="btn-row mt-6">
        <a class="btn btn--primary btn--lg" href="/contact.html">Get my free Growth Plan <span class="btn-arrow" aria-hidden="true">&rarr;</span></a>
        <a class="btn btn--ghost btn--lg" href="/results.html">See client results</a>
      </div>
    </div>
  </div>
</section>

<section class="section section--alt section--line" aria-labelledby="all-services-h">
  <div class="wrap">
    <h2 class="h2 balance mb-5" id="all-services-h">Every service, and the free deliverable it starts with.</h2>
    <div class="grid grid-3">{cards}</div>
    <div class="panel mt-7">
      <span class="offer-tag">Subscription programme</span>
      <h3 class="h3">Google Business optimization — {GBP_PRICE}/month</h3>
      <p>Separate from the seven above: a monthly programme that ranks service businesses in the
      Google map pack organically, through review collection, active profile management, local
      search work on the website and social assets. No ad spend required.</p>
      <div class="btn-row mt-5">
        <a class="btn btn--primary" href="/google-business-optimization.html">See the programme <span class="btn-arrow" aria-hidden="true">&rarr;</span></a>
      </div>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="center mx-auto mb-7" style="max-width:700px">
      <span class="eyebrow">At a glance</span>
      <h2 class="h2 balance">Every service and the free deliverable it starts with.</h2>
    </div>
    <div class="table-wrap">
      <table class="compare">
        <thead><tr><th scope="col">Service</th><th scope="col">Free deliverable</th><th scope="col"></th></tr></thead>
        <tbody>{rows}</tbody>
      </table>
    </div>
  </div>
</section>

{cta_band("Not sure which one you need?",
          "Take the 90-second Growth Plan. We'll tell you which of the seven actually moves your number first — and which to leave for later.")}
"""
    schema = {"@context": "https://schema.org", "@graph": [
        crumb_schema(trail),
        {"@type": "CollectionPage", "@id": f"{url}#webpage", "url": url,
         "name": "Services | Forward Framework",
         "isPartOf": {"@id": f"{SITE}/#website"}, "inLanguage": "en-US",
         "dateModified": TODAY},
        {"@type": "ItemList", "@id": f"{url}#list",
         "itemListElement": [
             {"@type": "ListItem", "position": i + 1, "name": strip_tags(s["nav"]),
              "url": f"{SITE}/services/{s['slug']}.html"}
             for i, s in enumerate(SERVICES)]},
    ]}
    page(path, "Services | Web Design, AI &amp; Marketing | Forward Framework",
         "Seven connected services — web design, AI consulting, automation, SEO and AI search, ads, social and business systems. Each starts with a free deliverable.",
         body, schema=schema)


# --------------------------------------------------------------------------
# Pricing
# --------------------------------------------------------------------------
def render_pricing():
    path = "pricing.html"
    url = f"{SITE}/pricing.html"
    trail = [("Home", "/"), ("Pricing", None)]

    # Single source of truth: the same list renders the markup and the FAQPage
    # schema, so the structured data matches the visible copy word for word.
    faqs = [
      ("Why do you publish prices when most agencies don't?",
       "Because hiding them wastes everyone's time. You should be able to tell whether we are in your range before you hand over a phone number, and we would rather spend our discovery calls on companies who already know the answer. Published pricing also forces us to keep scope honest."),
      ("Are these prices fixed or a starting point?",
       "They are genuine starting points, and the final number is fixed in writing before any work begins. Most projects land within 20% of the published figure. The variables that move it are page count, number of systems to integrate, and how much content needs creating from scratch."),
      ("Do you offer bundled pricing across services?",
       "Yes. Clients running three or more services together typically save 10–15% against the individual rates, because the work genuinely overlaps — one audit, one tracking build, one reporting layer instead of three."),
      ("What is the smallest engagement you take on?",
       "A single automation workflow at $749 or a landing page at $749. Below that we are not the right value for you, and we will usually point you to something you can do yourself."),
      ("Do you require payment upfront?",
       "Projects are billed 50% at kickoff and 50% at launch. Retainers are billed monthly in advance. Media spend always goes directly from you to the platform, never through us."),
    ]

    sections = ""
    for s in SERVICES:
        cards = "".join(price_card(*p) for p in s["prices"])
        sections += f"""
    <div class="mt-7" id="price-{s['slug']}">
      <div class="split" style="align-items:end;margin-bottom:var(--s-5)">
        <div>
          <span class="eyebrow">{s['eyebrow']}</span>
          <h2 class="h2" style="margin-bottom:0">{s['nav']}</h2>
        </div>
        <p class="small muted mb-0">Free first: {s['offer']['name'].lower()} · <a class="accent" href="/services/{s['slug']}.html">Service details</a></p>
      </div>
      <div class="price-grid">{cards}</div>
    </div>"""

    body = f"""
{crumbs(trail)}
<section class="hero" style="padding-block:clamp(2.5rem,5vw,4rem) clamp(2rem,4vw,3rem)">
  <div class="wrap">
    <div style="max-width:840px">
      <span class="eyebrow">Pricing</span>
      <h1 class="balance">Every price. On the website. Where prices belong.</h1>
      <div class="answer">
        <span class="eyebrow">Quick answer</span>
        <p>Forward Framework publishes starting prices for all seven services: websites from $749, AI readiness from $1,999, automation from $749, SEO and AI search from $499 per month, ad management from $749 per month, social media from $499 per month, and business systems from $999.</p>
      </div>
      <p class="lede">In an industry where "contact us for a quote" is the default, publishing numbers is a real differentiator — and it saves us both a discovery call that was only ever going to end in sticker shock. Final scope is fixed in writing after your free deliverable, and it does not move.</p>
      <div class="btn-row mt-6">
        <a class="btn btn--primary btn--lg" href="/contact.html">Get my free Growth Plan <span class="btn-arrow" aria-hidden="true">&rarr;</span></a>
        <a class="btn btn--ghost btn--lg" href="tel:+14124632126">Call (412) 463-2126</a>
      </div>
    </div>
  </div>
</section>

<section class="section section--alt section--line">
  <div class="wrap">{sections}</div>
</section>

<section class="section">
  <div class="wrap split">
    <div>
      <span class="eyebrow">How we bill</span>
      <h2 class="h2 balance">The rules behind the numbers.</h2>
      <p class="lede">No hidden setup fees, no percentage of your revenue, no charging you to leave.</p>
    </div>
    <div class="grid grid-2">
      <div class="card"><h3 class="h4">Fixed scope, fixed price</h3><p>Project work is quoted as a fixed number after your free deliverable. If we underestimate, that is our problem, not a change order.</p></div>
      <div class="card"><h3 class="h4">90 days, then month to month</h3><p>Retainers need a 90-day runway to be measurable. After that, cancel with 30 days' notice, any month, no penalty.</p></div>
      <div class="card"><h3 class="h4">Media spend is yours</h3><p>Ad budget is paid by you, directly to the platform, on your card. We never mark up media or take a rebate.</p></div>
      <div class="card"><h3 class="h4">You own the assets</h3><p>Code, accounts, automations, documentation and data are in your name from day one and stay that way.</p></div>
    </div>
  </div>
</section>

<section class="section section--bone">
  <div class="wrap split">
    <div>
      <span class="eyebrow">Questions</span>
      <h2 class="h2 balance">Pricing questions, answered plainly.</h2>
      <p class="lede">Everything below is what we would tell you on a call — so here it is without the call.</p>
    </div>
    {faq_block(faqs)}
  </div>
</section>

{cta_band("Know the price. Now see the plan.",
          "A written Growth Plan in 48 hours, with the specific recommendations and the specific numbers attached to each one.")}
"""
    schema = {"@context": "https://schema.org", "@graph": [
        crumb_schema(trail),
        {"@type": "WebPage", "@id": f"{url}#webpage", "url": url,
         "name": "Pricing | Forward Framework",
         "isPartOf": {"@id": f"{SITE}/#website"}, "inLanguage": "en-US",
         "dateModified": TODAY, "mainEntity": {"@id": f"{url}#faq"},
         "speakable": {"@type": "SpeakableSpecification", "cssSelector": [".answer", ".faq-body"]}},
        faq_schema(faqs, url),
    ]}
    page(path, "Pricing | Web Design, AI, Automation &amp; Marketing | Forward Framework",
         "Published starting prices for all seven services: websites from $749, automation from $749, SEO and AI search from $499/mo, ads from $749/mo, social from $499/mo, business systems from $999.",
         body, schema=schema, active="/pricing.html")


# --------------------------------------------------------------------------
# Results
# --------------------------------------------------------------------------
CASES = [
    ("Home services · Multi-location", "From a brochure site to a booking machine",
     [("+212%", "Form conversions"), ("-38%", "Cost per lead"), ("4 mo", "To payback")],
     "A regional home-services group had a site that looked modern and converted at 1.1%. We rebuilt it around one dominant call to action, moved proof above the fold, cut LCP from 6.4s to 1.9s, and added instant SMS routing so the on-call technician was talking to the customer inside a minute. Then we rewired Google Ads to bid on booked jobs rather than form fills.",
     ["Conversion Site rebuild", "Speed-to-lead automation", "Google Ads restructure with offline conversions"]),
    ("B2B services · $12M revenue", "Nine hours of follow-up, down to forty seconds",
     [("41s", "Speed to lead"), ("+63%", "Contact rate"), ("1,900", "Hours/yr returned")],
     "Four manual handoffs sat between an enquiry and a human response: a form, an inbox, a spreadsheet, and a rep who checked it twice a day. We replaced all four with a routed workflow across CRM, phone and email, added AI triage on inbound documents, and gave leadership one reconciled dashboard. The same team now works roughly twice the pipeline without added headcount.",
     ["Automation Mission — 5 workflows", "AI document triage", "Reporting and reconciliation layer"]),
    ("Ecommerce · DTC", "Cited by AI, not just ranked by Google",
     [("7 of 12", "Buying prompts cited"), ("+58%", "Non-brand organic"), ("+31%", "Assisted revenue")],
     "The brand ranked well and was invisible in AI answers — twelve buying prompts named competitors and never them. We rebuilt the entity graph, restructured key pages to open with direct answers, shipped a full JSON-LD stack and llms.txt, opened crawler access, and ran a citation-building programme against the sources the models already trusted.",
     ["Technical SEO and Core Web Vitals", "GEO programme and schema build", "Digital PR and citation building"]),
    ("Professional services · Regional", "Half the ad budget, more revenue",
     [("-46%", "Wasted spend"), ("+28%", "Qualified leads"), ("2.4x", "Return on ad spend")],
     "The account was optimising toward the cheapest possible form fill and doing it very well. We imported closed-won data from the CRM so the platforms learned which enquiries became clients, rebuilt the account structure around service lines, and replaced a generic contact page with three intent-matched landing pages.",
     ["Free ad account audit", "Offline conversion imports", "Landing page build and testing"]),
    ("Healthcare · Multi-site", "One intake process, six locations",
     [("-71%", "Intake admin time"), ("+19%", "Appointments booked"), ("100%", "Audit trail")],
     "Six locations ran six versions of the same intake process, none of them written down. We documented the best of each, built one automated pathway with compliant data handling, and connected it to scheduling and reminders. Admin time per patient fell by roughly two thirds and no-shows dropped with automated confirmation.",
     ["Automation Mission", "AI Opportunity Audit first", "Scheduling and reminder workflows"]),
    ("Ecommerce · Shopify", "A store that survives its own peak season",
     [("-58%", "Page load time"), ("+34%", "Mobile conversion"), ("+22%", "AOV")],
     "Peak season was exposing a slow theme and a checkout with three unnecessary steps. We rebuilt the front end for speed, restructured collection and product templates around decision-making rather than merchandising, and added post-purchase automation that lifted average order value without another dollar of media.",
     ["Platform Build on Shopify", "CRO programme", "Post-purchase automation"]),
]


def render_results():
    path = "results.html"
    url = f"{SITE}/results.html"
    trail = [("Home", "/"), ("Results", None)]

    cards = "".join(f"""
      <article class="result-card reveal">
        <span class="result-industry">{ind}</span>
        <h3 class="h3">{title}</h3>
        <div class="result-metrics">{''.join(f'<div><b>{v}</b><span>{l}</span></div>' for v, l in mets)}</div>
        <p class="small">{story}</p>
        <div class="card-foot">{ticks(work)}</div>
      </article>""" for ind, title, mets, story, work in CASES)

    body = f"""
{crumbs(trail)}
<section class="hero" style="padding-block:clamp(2.5rem,5vw,4rem) clamp(2rem,4vw,3rem)">
  <div class="wrap">
    <div style="max-width:860px">
      <span class="eyebrow">Client results</span>
      <h1 class="balance">The only slide that matters.</h1>
      <div class="answer">
        <span class="eyebrow">How to read these</span>
        <p>Every result below states the baseline, the timeframe and the specific work that produced it. A percentage without a baseline is decoration, so we publish the method alongside the metric — and we only claim outcomes from engagements where we controlled the site, the tracking and the demand.</p>
      </div>
    </div>
  </div>
</section>

<!-- PLACEHOLDER CASE STUDIES: replace with your verified client outcomes before launch.
     Keep the structure — industry, baseline, metric, method — it is what makes proof credible. -->
<section class="section section--alt section--line" aria-labelledby="cases-h">
  <div class="wrap">
    <h2 class="h2 balance mb-5" id="cases-h">Engagements, with the baseline stated.</h2>
    <div class="grid grid-3">{cards}</div>
  </div>
</section>

<section class="section">
  <div class="wrap split">
    <div>
      <span class="eyebrow">Our standard</span>
      <h2 class="h2 balance">What we will and won't claim.</h2>
      <p class="lede">Marketing results are easy to inflate and hard to verify, so we hold ourselves to four rules.</p>
    </div>
    <div class="grid grid-2">
      <div class="card"><h3 class="h4">Baselines, always</h3><p>Every percentage is stated against the number it started from and the window it was measured over.</p></div>
      <div class="card"><h3 class="h4">Attribution we can defend</h3><p>We only claim revenue we can trace through tracking we built and can show you inside your own accounts.</p></div>
      <div class="card"><h3 class="h4">The work, not just the win</h3><p>Each case names what we actually did, so you can judge whether it applies to your situation.</p></div>
      <div class="card"><h3 class="h4">References on request</h3><p>Ask and we will connect you with a client in your industry before you sign anything.</p></div>
    </div>
  </div>
</section>

{cta_band("Want a number like these attached to your business?",
          "The Growth Plan tells you which of these levers applies to you, in what order, and what it is worth.")}
"""
    schema = {"@context": "https://schema.org", "@graph": [
        crumb_schema(trail),
        {"@type": "CollectionPage", "@id": f"{url}#webpage", "url": url,
         "name": "Client Results | Forward Framework",
         "isPartOf": {"@id": f"{SITE}/#website"}, "inLanguage": "en-US", "dateModified": TODAY},
    ]}
    page(path, "Client Results &amp; Case Studies | Forward Framework",
         "Case studies with baselines, timeframes and the actual work behind each number — web design, automation, AI search, ads and social across US companies.",
         body, schema=schema, active="/results.html")


# --------------------------------------------------------------------------
# About
# --------------------------------------------------------------------------
def render_about():
    path = "about.html"
    url = f"{SITE}/about.html"
    trail = [("Home", "/"), ("About", None)]
    body = f"""
{crumbs(trail)}
<section class="hero" style="padding-block:clamp(2.5rem,5vw,4rem) clamp(2rem,4vw,3rem)">
  <div class="wrap">
    <div style="max-width:860px">
      <span class="eyebrow">About</span>
      <h1 class="balance">Built for the companies that were tired of coordinating vendors.</h1>
      <div class="answer">
        <span class="eyebrow">Quick answer</span>
        <p>Forward Framework is a United States digital agency combining web design, AI consulting, automation and marketing under one accountable team. It exists because most companies were buying those four things separately and discovering that nobody owned the result they were actually paying for.</p>
      </div>
      <p class="lede">We are deliberately not a specialist shop. Specialists optimise their slice; the gaps between the slices are where growth quietly dies. Our whole design is to own the seams.</p>
    </div>
  </div>
</section>

<section class="section section--alt section--line">
  <div class="wrap split">
    <div>
      <span class="eyebrow">What we believe</span>
      <h2 class="h2 balance">Five things we won't compromise on.</h2>
      <p class="lede">If any of these sound like a problem, we are probably not a fit — and that is useful information for both of us.</p>
      <div class="btn-row mt-6"><a class="btn btn--primary" href="/contact.html">Talk to a strategist <span class="btn-arrow" aria-hidden="true">&rarr;</span></a></div>
    </div>
    <div class="grid grid-2">
      <div class="card"><span class="card-num">01</span><h3 class="h4">Revenue is the only scoreboard</h3><p>Impressions, sessions and engagement are diagnostics. If a tactic cannot be connected to money, it is a hypothesis, not a strategy.</p></div>
      <div class="card"><span class="card-num">02</span><h3 class="h4">Transparency by default</h3><p>Fixed quotes before work starts, open dashboards, client-owned accounts, and an honest answer when the answer is "don't buy this from us."</p></div>
      <div class="card"><span class="card-num">03</span><h3 class="h4">Build to be handed over</h3><p>Documentation, training and plain-language runbooks on everything. Work that only we can maintain is a liability we refuse to sell.</p></div>
      <div class="card"><span class="card-num">04</span><h3 class="h4">Speed is a feature</h3><p>Of the website, of the lead response, of our own replies. Nearly every conversion problem has a latency component hiding in it.</p></div>
      <div class="card"><span class="card-num">05</span><h3 class="h4">Say the uncomfortable thing</h3><p>Sometimes the honest recommendation is a smaller engagement, a different vendor, or nothing at all. We'd rather be right than booked.</p></div>
      <div class="card"><span class="card-num">06</span><h3 class="h4">Senior people do the work</h3><p>The strategist who scopes your engagement runs it. No bait-and-switch to a junior pod after signature.</p></div>
    </div>
  </div>
</section>

<section class="section section--bone">
  <div class="wrap">
    <div class="split">
      <div>
        <span class="eyebrow">The method</span>
        <h2 class="h2 balance">Why it's called the Forward Framework.</h2>
        <p class="lede">Five phases, run in order, every engagement — Frame, Focus, Forge, Fuel, Forward. It is the reason our work compounds instead of resetting each time a company changes vendors.</p>
        <div class="btn-row mt-6"><a class="btn btn--dark" href="/#framework">See the five phases <span class="btn-arrow" aria-hidden="true">&rarr;</span></a></div>
      </div>
      <div>
        <p>Agencies usually start at phase three. Somebody sells a website, or a campaign, or an AI pilot, and production begins before anyone has established what a customer is worth or what the funnel currently does with one. The work then gets judged on whether it looks good, because nobody defined what it was supposed to do.</p>
        <p>Framing first is slower for about a week and faster for the following year. It means every later decision — this headline, this platform, this automation, this budget — is settled by arithmetic instead of opinion. It also means when something underperforms, we can tell you why rather than proposing a redesign.</p>
        <p class="mb-0"><b>Forward</b>, the fifth phase, is the one most agencies skip: the compounding loop of monthly tests, quarterly re-forecasts, and a single dashboard that answers "what made us money" without needing a translator.</p>
      </div>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap split">
    <div>
      <span class="eyebrow">How we work</span>
      <h2 class="h2 balance">Practical details.</h2>
    </div>
    {faq_block([
      ("Where are you based and who do you work with?",
       "We are a remote-first United States team serving clients nationwide. Most of our clients are owner-led and mid-market companies between $1M and $50M in revenue — home and trade services, professional services, healthcare, ecommerce and B2B."),
      ("Are you an agency or a consultancy?",
       "Both, deliberately. We advise on what to do and then build it, because handing a strategy deck to a company with no capacity to execute it is how most consulting engagements quietly fail."),
      ("Can you work alongside our in-house team?",
       "Frequently. Some clients use us as their entire marketing department; others keep brand and content in-house and hire us for the technical layer, the automation and the AI-search programme. We work in your tools and train rather than gatekeep."),
      ("What size company is a good fit?",
       "Companies doing at least $1M in revenue with a real product or service and a willingness to be told the truth about their funnel. Below that, our honest advice is usually to spend the money on demand rather than on us."),
      ("How do we start?",
       "With the free Growth Plan. Ninety seconds of form, a written plan within two business days, and a conversation only if the plan makes you want one."),
    ])}
  </div>
</section>

{cta_band("Let's find out if we're a fit.",
          "The Growth Plan costs nothing and tells you more about how we think than any capabilities deck could.")}
"""
    schema = {"@context": "https://schema.org", "@graph": [
        crumb_schema(trail),
        {"@type": "AboutPage", "@id": f"{url}#webpage", "url": url,
         "name": "About | Forward Framework",
         "isPartOf": {"@id": f"{SITE}/#website"},
         "about": {"@id": f"{SITE}/#organization"},
         "inLanguage": "en-US", "dateModified": TODAY,
         "speakable": {"@type": "SpeakableSpecification", "cssSelector": [".answer", ".faq-body"]}},
    ]}
    page(path, "About Forward Framework | One Team, Seven Disciplines",
         "Forward Framework combines web design, AI consulting, automation and marketing under one accountable team. Our beliefs, our method and how we work.",
         body, schema=schema, active="/about.html")


# --------------------------------------------------------------------------
# Contact / thank you / legal / 404
# --------------------------------------------------------------------------
def render_contact():
    path = "contact.html"
    url = f"{SITE}/contact.html"
    trail = [("Home", "/"), ("Contact", None)]

    # Single source of truth for markup + FAQPage schema.
    faqs = [
      ("How fast will I hear back?",
       "Within one business day for any enquiry, and your written Growth Plan within two business days of submitting the form. If you call during business hours you will reach a strategist, not a queue."),
      ("Do I have to get on a sales call?",
       "No. The Growth Plan is delivered as a document whether or not you book a conversation. We would rather you read it, decide it is useful, and come back on your own timing."),
      ("What information should I include?",
       "Your website, roughly what you sell and to whom, what you are spending on marketing today, and the single thing you most want fixed. That is enough for a useful first plan."),
      ("Do you work with companies outside the United States?",
       "Occasionally, when time zones and language make it practical. Our tracking, compliance and paid-media work is built around US platforms and regulations, so US-based companies get the most from us."),
    ]
    body = f"""
{crumbs(trail)}
<section class="hero" style="padding-block:clamp(2.5rem,5vw,4rem) clamp(3rem,6vw,5rem)">
  <div class="wrap hero-grid">
    <div>
      <span class="eyebrow">Contact</span>
      <h1 class="balance">Start with a plan, not a pitch.</h1>
      <div class="answer">
        <span class="eyebrow">What happens next</span>
        <p>Send the form and a strategist audits your site, your AI search visibility and your funnel. Within two business days you receive a written Growth Plan with ranked priorities and the dollar impact of each. There is no obligation and no call required to receive it.</p>
      </div>
      <p class="lede">Prefer to talk first? Call <a class="accent" href="tel:+14124632126">(412) 463-2126</a> or email <a class="accent" href="mailto:hello@forward-framework.com">hello@forward-framework.com</a>. A senior strategist answers, not a scheduler.</p>

      <h2 class="h4 mt-7" style="margin-bottom:var(--s-4)">How to reach us</h2>
      <div class="grid grid-2">
        <div class="card"><h3 class="h4">New business</h3><p><a href="mailto:hello@forward-framework.com">hello@forward-framework.com</a><br><a href="tel:+14124632126">(412) 463-2126</a></p></div>
        <div class="card"><h3 class="h4">Existing clients</h3><p><a href="mailto:hello@forward-framework.com">hello@forward-framework.com</a><br>Same-day response, business hours.</p></div>
        <div class="card"><h3 class="h4">Hours</h3><p>Monday–Friday, 8am–6pm across US time zones. Urgent client issues are monitored outside those hours.</p></div>
        <div class="card"><h3 class="h4">Coverage</h3><p>Remote-first, serving companies across the United States. On-site for filming days and workshops.</p></div>
      </div>
    </div>

    <div>{lead_form("contact", "Get my free Growth Plan",
      "Tell us where it hurts. We'll send a written plan with priorities and dollar impact within two business days.",
      "Send my Growth Plan",
      "No obligation, no call required, and yours to keep whether or not we work together.",
      "growth-plan")}</div>
  </div>
</section>

<section class="section section--alt section--line">
  <div class="wrap split">
    <div>
      <span class="eyebrow">Before you write</span>
      <h2 class="h2 balance">Common questions, already answered.</h2>
      <p class="lede">If the answer is here, you can skip a step and go straight to the plan.</p>
    </div>
    {faq_block(faqs)}
  </div>
</section>
"""
    schema = {"@context": "https://schema.org", "@graph": [
        crumb_schema(trail),
        {"@type": "ContactPage", "@id": f"{url}#webpage", "url": url,
         "name": "Contact | Forward Framework",
         "isPartOf": {"@id": f"{SITE}/#website"}, "about": {"@id": f"{SITE}/#organization"},
         "inLanguage": "en-US", "dateModified": TODAY, "mainEntity": {"@id": f"{url}#faq"}},
        faq_schema(faqs, url),
    ]}
    page(path, "Contact Forward Framework | Free Growth Plan in 48 Hours",
         "Contact Forward Framework for web design, AI consulting, automation and marketing. Written Growth Plan in 48 hours — no obligation, no call required.",
         body, schema=schema, active="/contact.html")


def render_thank_you():
    """The page a prospect lands on after submitting anything.

    It has one job: turn a form fill into a booked conversation. So it confirms
    what was sent, says exactly what happens and when, asks for the meeting
    while intent is at its highest, and shows that the other six deliverables
    are free too. Everything renders without JavaScript; main.js only lifts the
    offer matching ?need= to the front of the grid.
    """

    # One line per service, written for someone who has just raised their hand.
    hooks = {
        "web-design": ("Free homepage concept",
                       "A real above-the-fold concept for your homepage — your brand, your offer, your proof — with the conversion reasoning written out beside it.",
                       "Designed, not described"),
        "ai-consulting": ("Free AI Opportunity Audit",
                          "We interview your operators, map where judgement actually moves through the business, and rank the AI use cases with a dollar figure and a risk note on each.",
                          "Roadmap in 7–10 days"),
        "automation": ("Free automation blueprint",
                       "A 60-minute working session on your real processes, then a written blueprint: what to automate first, what it returns, and what we would honestly leave alone.",
                       "Hours and dollars, per workflow"),
        "marketing": ("Free AI Search Visibility Report",
                      "Twelve real buying prompts from your category, run through four AI assistants. You get the transcripts, the competitor citation share, and why you are missing.",
                      "12 prompts, 4 assistants"),
        "ad-management": ("Free ad account audit",
                          "Read-only access for one week and a written teardown of where the spend goes. In most accounts we open, 20–40% is going somewhere it shouldn't.",
                          "Before you hire anyone"),
        "social-media-marketing": ("Free 30-day content plan",
                                   "Ten fully scripted posts written for your business — hooks, copy, format and the angle behind each — plus a calendar for what to post, where, and in what order.",
                                   "10 posts, ready to publish"),
        "business-systems": ("Free Key-Person Risk Map",
                             "Every process that currently lives only in someone's head, named and ranked by what it costs you the week that person is unavailable.",
                             "Most owners have never seen this"),
    }

    cards = ""
    for svc in SERVICES:
        tag, blurb, meta = hooks[svc["slug"]]
        cards += f'''
      <article class="card card--link reveal" data-slug="{svc['slug']}" data-questionnaire="/discovery/{svc['slug']}.html">
        <div class="card-icon" aria-hidden="true">{icon(svc['slug'])}</div>
        <span class="offer-tag">{tag}</span>
        <h3 class="h4">{svc['nav']}</h3>
        <p class="small">{blurb}</p>
        <div class="card-foot card-foot--split">
          <span class="small muted">{meta}</span>
          <a class="link-arrow" href="/services/{svc['slug']}.html">Claim it <span aria-hidden="true">&rarr;</span></a>
        </div>
      </article>'''

    # While BOOKING_URL is unset the primary action is the phone number, which
    # is real. A dead "Book a time" button would cost more than it earns.
    if BOOKING_URL:
        book_primary = (f'<a class="btn btn--primary btn--lg" href="{BOOKING_URL}" '
                        f'target="_blank" rel="noopener">Book my 20 minutes '
                        f'<span class="btn-arrow" aria-hidden="true">&rarr;</span></a>')
        book_dark = (f'<a class="btn btn--dark" href="{BOOKING_URL}" target="_blank" '
                     f'rel="noopener">Book my 20 minutes '
                     f'<span class="btn-arrow" aria-hidden="true">&rarr;</span></a>')
        book_second = '<a class="btn btn--ghost btn--lg" href="tel:+14124632126">Or call (412) 463-2126</a>'
    else:
        book_primary = ('<a class="btn btn--primary btn--lg" href="tel:+14124632126">'
                        'Call (412) 463-2126 <span class="btn-arrow" aria-hidden="true">&rarr;</span></a>')
        book_dark = '<a class="btn btn--dark" href="tel:+14124632126">Call (412) 463-2126</a>'
        book_second = ('<a class="btn btn--ghost btn--lg" href="mailto:hello@forward-framework.com?'
                       'subject=Booking%20a%20walkthrough">Email us a time that suits</a>')

    body = f'''
<!-- ============ CONFIRMATION ============ -->
<section class="section" style="padding-block:clamp(4rem,10vw,7rem)">
  <div class="wrap center mx-auto" style="max-width:780px">
    <div class="success-mark" aria-hidden="true">
      <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M20 6L9 17l-5-5"/></svg>
    </div>
    <span class="eyebrow" style="justify-content:center">Received</span>
    <h1 class="h1 balance">Got it. Now the useful part starts.</h1>
    <p class="lede mx-auto">A strategist has your answers and is already looking at your site. Your written plan lands in your inbox within two business days — worth checking spam once, just in case.</p>
    <div class="badge-row mt-6">
      <span class="badge"><span class="dot-live" aria-hidden="true"></span> In the queue now</span>
      <span class="badge">Written plan, not a sales call</span>
      <span class="badge">No obligation, no contract</span>
    </div>
    <p class="small muted mt-6">Wrong details, or something you forgot to mention? Email <a class="accent" href="mailto:hello@forward-framework.com">hello@forward-framework.com</a> and it goes straight onto your file.</p>
  </div>
</section>

<!-- ============ WHAT HAPPENS NEXT ============ -->
<section class="section section--bone">
  <div class="wrap split">
    <div>
      <span class="eyebrow">What happens next</span>
      <h2 class="h2 balance">Three steps, and you only have to show up for one.</h2>
      <p class="lede">Most of the work happens before you ever speak to us. That is deliberate — by the time we talk, you are reacting to something real instead of listening to a pitch.</p>
      <div class="btn-row mt-6">
        {book_dark}
        <a class="btn btn--ghost" href="#free-offers">See what else is free</a>
      </div>
      <p class="small muted mt-5">A senior strategist answers, not a scheduler.</p>
    </div>
    <div>
      <div class="process">
        <div class="step">
          <span class="step-num">01</span>
          <div>
            <h3 class="h4">We dig, today</h3>
            <p>Your site, your analytics where you have shared them, your category's AI answers and your competitors' funnels. A person does this, not a scanner.</p>
          </div>
          <div class="step-meta">Today — no action needed from you</div>
        </div>
        <div class="step">
          <span class="step-num">02</span>
          <div>
            <h3 class="h4">Your plan arrives in writing</h3>
            <p>What is leaking money, ranked by dollars per week of delay. What we would do first, what it costs, and what we would leave alone. Yours to keep either way.</p>
          </div>
          <div class="step-meta">Within 2 business days — check your inbox</div>
        </div>
        <div class="step">
          <span class="step-num">03</span>
          <div>
            <h3 class="h4">Twenty minutes to pull it apart</h3>
            <p>You bring the objections, we defend the reasoning. If the plan is right, we scope it. If it is not, you keep the plan and we part on good terms.</p>
          </div>
          <div class="step-meta">When it suits you — book it now if you like</div>
        </div>
      </div>
    </div>
  </div>
</section>

<!-- ============ THE QUESTIONNAIRE ============ -->
<section class="section section--alt section--line" id="questionnaire-next">
  <div class="wrap split">
    <div>
      <span class="eyebrow">While it is being written</span>
      <h2 class="h2 balance">Ten more minutes makes the plan twice as useful.</h2>
      <p class="lede">We are working from what you just told us. The questionnaire is everything else we would ask on a call — where enquiries come from, what a customer is worth, where the hours go, what breaks when you are away.</p>
      <p>The more of it you answer, the less of your plan is us guessing. And you are not asked anything twice: whatever you have already given us is filled in for you when you open it.</p>
      <div class="btn-row mt-6">
        <a class="btn btn--primary" data-questionnaire-link href="/discovery/">Open my questionnaire <span class="btn-arrow" aria-hidden="true">&rarr;</span></a>
        <a class="btn btn--ghost" href="tel:+14124632126">Or answer it on a call</a>
      </div>
      <p class="small muted mt-5">A copy of this link is in your inbox too, so you can come back to it whenever suits.</p>
    </div>
    <div>
      <div class="process">
        <div class="step">
          <span class="step-num">01</span>
          <div>
            <h3 class="h4">Nothing asked twice</h3>
            <p>Your name, company and the answers you just gave are already in it. Skip anything you do not know — a blank tells us where nobody is currently looking.</p>
          </div>
        </div>
        <div class="step">
          <span class="step-num">02</span>
          <div>
            <h3 class="h4">One section adds up your hours</h3>
            <p>Five questions about where the week goes, multiplied by your own hourly cost. Most owners have never seen that number written down.</p>
          </div>
        </div>
        <div class="step">
          <span class="step-num">03</span>
          <div>
            <h3 class="h4">Stop whenever you like</h3>
            <p>Send it half-finished if that is all you have time for. We would rather have six honest answers than thirty polished ones.</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</section>

<!-- ============ THE MEETING ============ -->
<section class="section section--alt section--line">
  <div class="wrap">
    <div class="center mx-auto" style="max-width:720px">
      <span class="eyebrow" style="justify-content:center">The walkthrough</span>
      <h2 class="h2 balance">Twenty minutes. No deck, no discovery theatre.</h2>
      <p class="lede mx-auto">You have probably sat through the other kind. This is the opposite: your plan is already written, so we spend the time on the parts you disagree with.</p>
    </div>
    <div class="grid grid-2 mt-7">
      <article class="card">
        <span class="offer-tag">What it is</span>
        <h3 class="h4">A working session on your numbers</h3>
        <ul class="tick-list mt-5">
          <li>We walk your plan line by line, in your order</li>
          <li>Every recommendation carries a dollar figure you can challenge</li>
          <li>You get the build order and the honest timeline</li>
          <li>Straight answers on what we would <em>not</em> take on</li>
          <li>Scope and price if you want it, on the call</li>
        </ul>
      </article>
      <article class="card">
        <span class="offer-tag">What it is not</span>
        <h3 class="h4">A qualification call in disguise</h3>
        <ul class="tick-list mt-5">
          <li>No slide deck about our process</li>
          <li>No second call with "the specialist"</li>
          <li>No contract to see the numbers</li>
          <li>No retainer minimum to start</li>
          <li>No follow-up sequence if you say no</li>
        </ul>
      </article>
    </div>
    <div class="btn-row mt-7" style="justify-content:center">
      {book_primary}
      {book_second}
    </div>
  </div>
</section>

<!-- ============ THE OTHER FREE OFFERS ============ -->
<section class="section" id="free-offers">
  <div class="wrap">
    <div class="center mx-auto" style="max-width:800px">
      <span class="eyebrow" style="justify-content:center">While you wait</span>
      <h2 class="h2 balance">You claimed one. The other six are free as well.</h2>
      <p class="lede mx-auto">Every discipline here leads with a real deliverable rather than a discovery call — and they stack. Ask for a second one on your walkthrough and it costs you nothing but the time to answer a few questions.</p>
    </div>
    <div class="grid grid-3 mt-7" data-offer-grid>{cards}
    </div>
    <p class="small muted center mt-6" style="max-width:60ch;margin-inline:auto">Genuinely free, genuinely useful, and yours whether or not you hire us. We would rather be judged on the work than on a proposal.</p>
  </div>
</section>

<!-- ============ NUMBERS ============ -->
<section class="section section--tight section--alt section--line" aria-label="Key numbers">
  <div class="wrap">
    <div class="stat-band">
      <div class="stat"><b><span data-count="48" data-suffix="h">48h</span></b><span>From this form to a written plan</span></div>
      <div class="stat"><b><span data-count="20" data-suffix=" min">20 min</span></b><span>The only meeting we ask for</span></div>
      <div class="stat"><b><span data-count="7" data-suffix="">7</span></b><span>Free deliverables on the table</span></div>
      <div class="stat"><b><span data-count="0" data-suffix="">0</span></b><span>Contracts before you see the work</span></div>
    </div>
  </div>
</section>

<!-- ============ FINAL CTA ============ -->
<section class="section cta-band">
  <div class="wrap center mx-auto" style="max-width:820px">
    <span class="eyebrow" style="justify-content:center">Next step</span>
    <h2 class="h1 balance">Put the twenty minutes in the diary and skip the wait.</h2>
    <p class="lede mx-auto">Your plan is being written either way. Booking now just means you read it with us rather than on your own — and you can add any of the other six deliverables while we are talking.</p>
    <div class="btn-row mt-6" style="justify-content:center">
      {book_primary}
      {book_second}
    </div>
    <p class="small muted mt-5">No obligation · No contracts to start · Your data is never resold</p>
  </div>
</section>
'''
    page("thank-you.html", "Thank You | Forward Framework",
         "Your request has been received. A strategist will send your written plan within two business days — and the other six deliverables are free too.",
         body, noindex=True)


def render_404():
    body = """
<section class="section" style="padding-block:clamp(5rem,12vw,9rem)">
  <div class="wrap center mx-auto" style="max-width:680px">
    <span class="eyebrow" style="justify-content:center">404</span>
    <h1 class="h1 balance">That page has moved forward without us.</h1>
    <p class="lede mx-auto">The link is broken or the page has been retired. Here is everything worth finding.</p>
    <div class="btn-row mt-6" style="justify-content:center">
      <a class="btn btn--primary" href="/">Back to home</a>
      <a class="btn btn--ghost" href="/services/">All services</a>
      <a class="btn btn--ghost" href="/contact.html">Contact</a>
    </div>
  </div>
</section>"""
    page("404.html", "Page Not Found | Forward Framework",
         "That page has moved or been retired. Here are the services, results and free deliverables worth finding instead — or call (412) 463-2126.", body, noindex=True)


LEGAL_INTRO = ("This page is a starting template drafted for a US-based agency. "
               "Have counsel review and adapt it before launch.")


def legal_schema(path, name, trail):
    url = f"{SITE}/{path}"
    return {"@context": "https://schema.org", "@graph": [
        crumb_schema(trail),
        {"@type": "WebPage", "@id": f"{url}#webpage", "url": url, "name": name,
         "isPartOf": {"@id": f"{SITE}/#website"},
         "publisher": {"@id": f"{SITE}/#organization"},
         "inLanguage": "en-US", "dateModified": TODAY},
    ]}


def render_privacy():
    body = f"""
{crumbs([("Home", "/"), ("Privacy", None)])}
<section class="section">
  <div class="wrap prose">
    <span class="eyebrow">Legal</span>
    <h1 class="h1">Privacy policy</h1>
    <p class="muted small">Last updated <span data-year>2026</span>. <!-- TEMPLATE: {LEGAL_INTRO} --></p>
    <h2>What we collect</h2>
    <p>When you submit a form we collect the details you provide — typically your name, company, email address, phone number and website — together with basic technical information such as the page you arrived on, your referring source and any campaign parameters in the URL. We use analytics cookies to understand how the site is used.</p>
    <h2>How we use it</h2>
    <p>We use your information solely to prepare and deliver the material you requested, to respond to your enquiry, and to provide services if you become a client. We do not sell, rent or share your personal information with third parties for their own marketing.</p>
    <h2>Who processes it</h2>
    <p>Your data may be processed by service providers acting on our behalf — website hosting, analytics, email delivery and customer relationship management. Each is bound by contract to protect your information and to process it only on our instructions.</p>
    <h2>How long we keep it</h2>
    <p>Enquiry records are retained for up to 24 months from your last interaction unless you ask us to remove them sooner. Client records are retained for as long as required for contractual and tax purposes.</p>
    <h2>Your rights</h2>
    <p>You can request access to, correction of, or deletion of the personal information we hold about you, and you can opt out of marketing communication at any time. Residents of states with applicable privacy laws, including California, have additional rights over the sale or sharing of personal information — we do not sell or share it. Email <a href="mailto:hello@forward-framework.com">hello@forward-framework.com</a> and we will respond within 30 days.</p>
    <h2>Cookies</h2>
    <p>We use essential cookies to make the site work and analytics cookies to measure performance. You can block cookies in your browser settings; essential functionality will continue to work.</p>
    <h2>Contact</h2>
    <p>Questions about this policy: <a href="mailto:hello@forward-framework.com">hello@forward-framework.com</a> or (412) 463-2126.</p>
  </div>
</section>"""
    page("privacy.html", "Privacy Policy | Forward Framework",
         "How Forward Framework collects, uses, stores and protects your personal information — what we keep, who we share it with, and how to have it deleted.", body,
         schema=legal_schema("privacy.html", "Privacy Policy | Forward Framework",
                             [("Home", "/"), ("Privacy", None)]))


def render_terms():
    body = f"""
{crumbs([("Home", "/"), ("Terms", None)])}
<section class="section">
  <div class="wrap prose">
    <span class="eyebrow">Legal</span>
    <h1 class="h1">Terms of service</h1>
    <p class="muted small">Last updated <span data-year>2026</span>. <!-- TEMPLATE: {LEGAL_INTRO} --></p>
    <h2>Using this website</h2>
    <p>This website and its contents are provided for information. Prices shown are genuine starting points and are confirmed in a written scope before any engagement begins. Nothing on this site constitutes a binding offer.</p>
    <h2>Engagements</h2>
    <p>All work is governed by a signed statement of work that sets out scope, deliverables, timeline and fees. Project work is billed 50% at kickoff and 50% at launch. Retainers run on an initial 90-day term and continue month to month thereafter, cancellable with 30 days' written notice.</p>
    <h2>Ownership</h2>
    <p>On final payment, you own the deliverables produced for you: code, designs, automations, documentation and content. Advertising accounts, analytics properties and domains are established in your name and remain yours throughout. We retain ownership of our internal methods, templates and tooling.</p>
    <h2>Performance commitments</h2>
    <p>Where an engagement includes a stated 90-day performance target, that target is defined in writing at the start. If we miss it, we continue working at no charge the following month until it is met. This does not apply where agreed access, content, budget or approvals were not provided.</p>
    <h2>Confidentiality</h2>
    <p>Each party will keep the other's non-public information confidential and use it only to perform the engagement.</p>
    <h2>Limitation of liability</h2>
    <p>To the extent permitted by law, our aggregate liability arising from an engagement is limited to the fees paid for the services giving rise to the claim in the preceding three months. Neither party is liable for indirect or consequential loss.</p>
    <h2>Contact</h2>
    <p>Questions about these terms: <a href="mailto:hello@forward-framework.com">hello@forward-framework.com</a>.</p>
  </div>
</section>"""
    page("terms.html", "Terms of Service | Forward Framework",
         "The terms governing use of this website and our client engagements: scope, payment, ownership of work, confidentiality and how either side ends an agreement.", body,
         schema=legal_schema("terms.html", "Terms of Service | Forward Framework",
                             [("Home", "/"), ("Terms", None)]))


# --------------------------------------------------------------------------
# robots.txt / sitemap.xml / llms.txt / manifest
# --------------------------------------------------------------------------
# --------------------------------------------------------------------------
# Discovery questionnaire
#
# One source for two outputs: the fillable page at /discovery and the printable
# PDF built by tools/build_discovery_pdf.py. They cannot drift, which matters
# because a client may answer one and be walked through the other.
#
# Field types: text, email, tel, url, number, textarea, radio, check, select.
# Almost nothing is required — a half-finished questionnaire is worth far more
# than an abandoned one, and the gaps are themselves diagnostic.
# --------------------------------------------------------------------------

DISCOVERY = [
    {
        "n": "01",
        "title": "The business",
        "lede": "Enough context that nothing we suggest later is generic.",
        "why": "Everything downstream is priced against what a customer is worth to you. Without this section the rest is opinion.",
        "questions": [
            {"id": "name", "label": "Your name", "type": "text", "required": True,
             "placeholder": "Jordan Reyes", "autocomplete": "name", "half": True},
            {"id": "role", "label": "Your role", "type": "text",
             "placeholder": "Owner, VP Marketing…", "half": True},
            {"id": "company", "label": "Company", "type": "text", "required": True,
             "placeholder": "Company name", "autocomplete": "organization", "half": True},
            {"id": "email", "label": "Work email", "type": "email", "required": True,
             "placeholder": "you@company.com", "autocomplete": "email", "half": True},
            {"id": "phone", "label": "Phone", "type": "tel",
             "placeholder": "(412) 555-0134", "autocomplete": "tel", "half": True},
            {"id": "website", "label": "Website", "type": "url",
             "placeholder": "yourcompany.com", "autocomplete": "url", "half": True},
            {"id": "what_you_sell", "label": "In a sentence or two, what do you sell and to whom?",
             "type": "textarea", "placeholder": "We install and service commercial HVAC for property managers across western Pennsylvania…"},
            {"id": "best_customer", "label": "Describe your best customer. What makes them better than an average one?",
             "type": "textarea", "hint": "Where you make money is usually narrower than where you make revenue.",
             "placeholder": "Multi-site property managers on a maintenance contract — they call us first and they never haggle…"},
            {"id": "team_size", "label": "How many people work in the business?", "type": "radio",
             "options": ["Just me", "2–10", "11–50", "51–200", "200+"]},
            {"id": "revenue_band", "label": "Annual revenue", "type": "radio",
             "options": ["Under $500K", "$500K – $2M", "$2M – $10M", "$10M – $50M", "$50M+", "Rather not say"]},
            {"id": "biggest_constraint", "label": "What is actually holding the business back right now?",
             "type": "radio",
             "options": ["Not enough leads", "Leads don't convert", "We can't deliver any more than we do",
                         "Margins are too thin", "Everything depends on me", "Something else"]},
            {"id": "constraint_detail", "label": "Say more about that",
             "type": "textarea", "hint": "This is the single most useful answer on the form.",
             "placeholder": "Be blunt. We would rather read something uncomfortable than something polished."},
        ],
    },
    {
        "n": "02",
        "title": "How customers find you now",
        "lede": "Where demand comes from today, and what it is worth when it arrives.",
        "why": "These five numbers — leads, close rate, customer value, spend, repeat rate — decide which service earns you the most, and in what order. Estimates are fine.",
        "questions": [
            {"id": "lead_sources", "label": "Where do enquiries come from today?", "type": "check",
             "options": ["Referrals and word of mouth", "Google search", "Google Ads", "Meta ads",
                         "LinkedIn", "Social content", "Email list", "Cold outreach",
                         "Events and trade shows", "Directories and marketplaces", "Walk-in or phone",
                         "Honestly, we're not sure"]},
            {"id": "leads_per_month", "label": "Enquiries in a typical month", "type": "number",
             "placeholder": "40", "half": True},
            {"id": "close_rate", "label": "Roughly what percent do you win?", "type": "number",
             "placeholder": "25", "suffix": "%", "half": True},
            {"id": "avg_customer_value", "label": "What is an average new customer worth, first purchase?",
             "type": "number", "placeholder": "4500", "prefix": "$", "half": True},
            {"id": "lifetime_value", "label": "And over the whole relationship?", "type": "number",
             "placeholder": "18000", "prefix": "$", "half": True},
            {"id": "repeat_rate", "label": "How much of your revenue is repeat?", "type": "radio",
             "options": ["One-and-done", "Some repeat", "Mostly repeat", "Subscription or contract"]},
            {"id": "ad_spend", "label": "Monthly advertising spend", "type": "number",
             "placeholder": "3000", "prefix": "$", "half": True},
            {"id": "ads_who", "label": "Who runs the ads?", "type": "select",
             "options": ["Nobody — we don't advertise", "Me personally", "Someone in-house",
                         "A freelancer", "An agency"], "half": True},
            {"id": "tracking", "label": "Can you trace a sale back to what caused it?", "type": "radio",
             "options": ["Every lead, reliably", "Roughly, for most", "We guess", "No idea"]},
            {"id": "ai_search", "label": "Have you asked ChatGPT or Perplexity to recommend a company like yours?",
             "type": "radio", "hint": "Worth doing before you answer. It takes thirty seconds and it is often the most uncomfortable thing on this page.",
             "options": ["Yes — we get named", "Yes — we don't get named", "No, never tried it"]},
            {"id": "competitors", "label": "Name two or three competitors you lose to", "type": "textarea",
             "placeholder": "Names or URLs are both fine."},
            {"id": "why_you_lose", "label": "When you lose one, why?", "type": "textarea",
             "placeholder": "Price, timing, they'd never heard of us, we were slow to reply…"},
        ],
    },
    {
        "n": "03",
        "title": "Your website and your tools",
        "lede": "What the site is supposed to do, and what it actually does.",
        "why": "A site that loads slowly, hides its offer, or cannot be updated without a developer is a tax on every other channel you pay for.",
        "questions": [
            {"id": "platform", "label": "What is the site built on?", "type": "select",
             "options": ["WordPress", "Shopify", "Squarespace", "Wix", "Webflow", "Custom build",
                         "I don't know", "We don't have a website"], "half": True},
            {"id": "site_age", "label": "When was it last rebuilt?", "type": "select",
             "options": ["Within a year", "1–3 years ago", "3–5 years ago", "More than 5 years ago",
                         "Never — it's the original"], "half": True},
            {"id": "site_job", "label": "What is the site's job?", "type": "check",
             "options": ["Generate enquiries", "Sell directly", "Explain what we do",
                         "Book appointments", "Recruit staff", "It's a brochure", "Not sure"]},
            {"id": "site_complaints", "label": "What do people complain about, or what makes you wince?",
             "type": "textarea", "placeholder": "Nobody can find pricing, it looks dated on a phone, the form goes nowhere…"},
            {"id": "who_updates", "label": "Who changes the site when something needs changing?", "type": "radio",
             "options": ["Anyone on the team", "One person in-house", "An outside developer",
                         "Me, reluctantly", "Nobody — it hasn't changed in years"]},
            {"id": "tools_stack", "label": "What software does the business run on?", "type": "textarea",
             "hint": "CRM, quoting, scheduling, field service, accounting, email, phones, spreadsheets that should not be load-bearing.",
             "placeholder": "HubSpot, ServiceTitan, QuickBooks, Google Workspace, three spreadsheets and a group chat…"},
            {"id": "tools_talk", "label": "Do those tools talk to each other?", "type": "radio",
             "options": ["Everything is connected", "Some of it", "Nothing talks to anything",
                         "I don't know"]},
        ],
    },
    {
        "n": "04",
        "hours": True,
        "title": "Where the hours go",
        "lede": "The part most owners have never added up.",
        "why": "Every hour below is a real cost that repeats every week, forever, until something changes. Rough numbers are fine — the order of magnitude is what matters.",
        "questions": [
            {"id": "speed_to_lead", "label": "When an enquiry arrives, how fast does a human respond?",
             "type": "radio",
             "hint": "MIT and InsideSales studied 15,000 leads: those contacted inside five minutes were 21 times more likely to qualify than those contacted after thirty. This is usually the cheapest money on the table.",
             "options": ["Under 5 minutes", "Within an hour", "Same day", "Next day",
                         "Honestly? Sometimes never"]},
            {"id": "followup", "label": "What happens to an enquiry that doesn't buy straight away?",
             "type": "radio",
             "options": ["An automated sequence follows up", "We follow up manually, consistently",
                         "We follow up when someone remembers", "Nothing happens"]},
            {"id": "hours_admin", "label": "Hours a week spent copying information between systems",
             "type": "number", "placeholder": "8", "suffix": "hrs", "hours": True, "half": True},
            {"id": "hours_quoting", "label": "Hours a week producing quotes, proposals or estimates",
             "type": "number", "placeholder": "6", "suffix": "hrs", "hours": True, "half": True},
            {"id": "hours_scheduling", "label": "Hours a week on scheduling and rescheduling",
             "type": "number", "placeholder": "4", "suffix": "hrs", "hours": True, "half": True},
            {"id": "hours_reporting", "label": "Hours a week assembling reports someone asked for",
             "type": "number", "placeholder": "3", "suffix": "hrs", "hours": True, "half": True},
            {"id": "hours_chasing", "label": "Hours a week chasing customers, suppliers or your own team",
             "type": "number", "placeholder": "5", "suffix": "hrs", "hours": True, "half": True},
            {"id": "loaded_rate", "label": "Roughly what does an hour of that person's time cost you?",
             "type": "number", "hint": "Fully loaded — salary, tax, benefits, the lot.",
             "placeholder": "45", "prefix": "$", "rate": True, "half": True},
            {"id": "worst_task", "label": "If you could delete one recurring task forever, what would it be?",
             "type": "textarea", "placeholder": "Say the one that made you sigh just now."},
            {"id": "dropped_ball", "label": "When something falls through the cracks, where does it usually fall?",
             "type": "textarea", "placeholder": "Between the sale and the schedule. Every time."},
        ],
    },
    {
        "n": "05",
        "title": "The business without you",
        "lede": "What is written down, and what only exists in someone's head.",
        "why": "Undocumented process is the cost you cannot see until the week the person holding it is unavailable — and it is the reason most owners cannot take a real holiday.",
        "questions": [
            {"id": "documented", "label": "Are your processes written down?", "type": "radio",
             "options": ["Written down and actually followed", "Written down but ignored",
                         "They live in people's heads", "What processes?"]},
            {"id": "key_person", "label": "Whose two-week absence would hurt most, and what would break?",
             "type": "textarea", "placeholder": "Name the role, not the person, if you would rather."},
            {"id": "onboarding", "label": "How does a new hire learn the job?", "type": "radio",
             "options": ["A structured programme", "Shadowing a colleague", "Trial by fire",
                         "We haven't hired in years"]},
            {"id": "hiring_next_12", "label": "People you expect to hire in the next 12 months",
             "type": "select", "options": ["None", "1–2", "3–5", "6–10", "More than 10"], "half": True},
            {"id": "sales_process", "label": "Does everyone sell the same way?", "type": "select",
             "options": ["Same process every time", "Loosely the same",
                         "Every rep does their own thing", "One person does all the selling"], "half": True},
            {"id": "vacation_test", "label": "If you vanished for 30 days, what happens?", "type": "radio",
             "options": ["It runs fine", "Bumpy, but it survives", "Revenue stops",
                         "I would rather not think about it"]},
        ],
    },
    {
        "n": "06",
        "title": "What 'worth it' looks like",
        "lede": "So we can price against your definition of success rather than ours.",
        "why": "We quote a fixed price against a written outcome. This section is the outcome.",
        "questions": [
            {"id": "goal_90", "label": "What would have to be true 90 days from now for this to have been worth it?",
             "type": "textarea", "placeholder": "Be specific. \"More leads\" is not a target; \"twenty more booked estimates a month\" is."},
            {"id": "goal_12mo", "label": "And twelve months from now?", "type": "textarea",
             "placeholder": "Revenue, headcount, hours back, a business you could sell…"},
            {"id": "services_interest", "label": "Which of these sound relevant?", "type": "check",
             "hint": "Every one of them starts with something free. Tick as many as you like.",
             "options": ["Web design & development", "AI consulting", "Automation",
                         "Marketing, SEO & AI search", "Ad management", "Social media marketing",
                         "Business systems & SOPs", "Not sure — tell us"]},
            {"id": "budget_band", "label": "What have you got in mind to invest?", "type": "radio",
             "hint": "Not a commitment. It stops us proposing something you would never buy.",
             "options": ["Under $1K", "$1K – $5K", "$5K – $15K", "$15K – $50K", "$50K+",
                         "No idea — advise me"]},
            {"id": "timeline", "label": "When do you want this moving?", "type": "radio",
             "options": ["Immediately", "Within 30 days", "This quarter", "This year", "Just exploring"]},
            {"id": "decision", "label": "Who else signs off?", "type": "select",
             "options": ["Just me", "Me and one other", "A small group", "A board or committee"],
             "half": True},
            {"id": "start_blocker", "label": "What would stop this happening?", "type": "select",
             "options": ["Nothing — we're ready", "Budget approval", "Timing", "Internal capacity",
                         "Trust — we've been burned"], "half": True},
            {"id": "tried_before", "label": "What have you already tried that didn't work?",
             "type": "textarea", "hint": "Blunt saves us both time. We will not be offended by the last agency's name.",
             "placeholder": "We paid someone $2K a month for six months and never saw a report…"},
            {"id": "non_negotiable", "label": "Anything that is non-negotiable?", "type": "textarea",
             "placeholder": "Brand rules, a platform you must keep, a person we must work through, a date you cannot miss."},
            {"id": "anything_else", "label": "Anything we haven't asked that we should have?",
             "type": "textarea", "placeholder": "The floor is yours."},
        ],
    },
]


def _dfield(q, step_idx):
    """One question, rendered for the web form."""
    fid = "dq-" + q["id"]
    req = ' <span class="req">*</span>' if q.get("required") else ""
    hint = f'<span class="field-hint">{q["hint"]}</span>' if q.get("hint") else ""
    err = ('<span class="field-error">This one we do need.</span>'
           if q.get("required") else "")
    attrs = ""
    if q.get("required"):
        attrs += " required"
    if q.get("autocomplete"):
        attrs += f' autocomplete="{q["autocomplete"]}"'
    if q.get("placeholder"):
        attrs += f' placeholder="{q["placeholder"]}"'
    if q.get("hours"):
        attrs += ' data-hours min="0" step="0.5"'
    if q.get("rate"):
        attrs += ' data-rate min="0" step="1"'

    t = q["type"]
    if t in ("text", "email", "tel", "url", "number"):
        itype = {"url": "text", "number": "number"}.get(t, t)
        extra = ' inputmode="url"' if t == "url" else ""
        if t == "number":
            extra += ' inputmode="decimal"'
        control = f'<input type="{itype}" id="{fid}" name="{q["id"]}"{extra}{attrs}>'
        if q.get("prefix") or q.get("suffix"):
            affix = q.get("prefix") or q.get("suffix")
            side = "pre" if q.get("prefix") else "post"
            control = (f'<span class="affix affix--{side}" data-affix="{affix}">{control}</span>')
    elif t == "textarea":
        control = f'<textarea id="{fid}" name="{q["id"]}" rows="3"{attrs}></textarea>'
    elif t == "select":
        opts = "".join(f"<option>{o}</option>" for o in q["options"])
        control = (f'<select id="{fid}" name="{q["id"]}"{attrs}>'
                   f'<option value="">Choose one</option>{opts}</select>')
    elif t in ("radio", "check"):
        kind = "radio" if t == "radio" else "checkbox"
        name = q["id"] if t == "radio" else q["id"] + "[]"
        chips = "".join(
            f'<label class="choice"><input type="{kind}" name="{name}" value="{o}"'
            f'{attrs if (t == "radio" and i == 0) else ""}><span>{o}</span></label>'
            for i, o in enumerate(q["options"]))
        return f"""<div class="field">
              <label id="{fid}-lbl">{q["label"]}{req}</label>
              {hint}
              <div class="choices" role="group" aria-labelledby="{fid}-lbl">{chips}</div>
              {err}
            </div>"""
    else:
        raise ValueError("unknown question type: " + t)

    return f"""<div class="field">
              <label for="{fid}">{q["label"]}{req}</label>
              {hint}
              {control}
              {err}
            </div>"""


def _dsteps(sections, submit_label="Send it over"):
    """Render a list of question sections as multi-step form panels."""
    out = ""
    total = len(sections)
    for i, sec in enumerate(sections):
        fields = ""
        pending_half = []
        for q in sec["questions"]:
            if q.get("half"):
                pending_half.append(q)
                if len(pending_half) == 2:
                    fields += ('<div class="field-row">'
                               + "".join(_dfield(x, i) for x in pending_half)
                               + "</div>")
                    pending_half = []
                continue
            if pending_half:
                fields += "".join(_dfield(x, i) for x in pending_half)
                pending_half = []
            fields += _dfield(q, i)
        if pending_half:
            fields += "".join(_dfield(x, i) for x in pending_half)

        # The running total sits inside the hours section, fed by its own inputs.
        readout = ""
        if sec.get("hours"):
            readout = """
            <div class="calc-out" data-hours-out hidden>
              <span class="eyebrow">Your own numbers, multiplied out</span>
              <div class="calc-metric"><span>Hours a year, at that rate</span><b data-hours-year>—</b></div>
              <div class="calc-metric"><span>What those hours cost you a year</span><b data-hours-cost>—</b></div>
              <p class="small muted mt-0">Nothing here is a promise. It is your figures times fifty weeks — which is usually the first time anyone has written it down.</p>
            </div>"""

        nav = '<button class="btn btn--primary btn--block" type="button" data-next>Continue <span class="btn-arrow" aria-hidden="true">&rarr;</span></button>'
        if i == total - 1:
            nav = ('<button class="btn btn--primary btn--block btn--lg" type="submit">'
                   + submit_label + ' <span class="btn-arrow" aria-hidden="true">&rarr;</span></button>')
        back = '<button class="form-back" type="button" data-back>Back</button>' if i else ""

        out += f"""
          <div class="fstep{' is-active' if i == 0 else ''}">
            <div class="dsec-head">
              <span class="eyebrow">Section {sec['n']} · {sec['title']}</span>
              <p class="small muted mb-0">{sec['lede']}</p>
            </div>
            <p class="dsec-why"><b>Why we ask.</b> {sec['why']}</p>
            {fields}{readout}
            <div class="form-nav">{nav}{back}</div>
          </div>"""
    return out


def render_discovery():
    steps = _dsteps(DISCOVERY)
    total = len(DISCOVERY)
    count = sum(len(s["questions"]) for s in DISCOVERY)

    section_list = "".join(
        f'<li><b>{s["n"]}</b> {s["title"]}<span>{s["lede"]}</span></li>' for s in DISCOVERY)

    trail = [("Home", f"{SITE}/"), ("Discovery questionnaire", f"{SITE}/discovery/")]
    url = f"{SITE}/discovery/"

    body = f"""
{crumbs(trail)}

<section class="section" style="padding-block:clamp(3rem,7vw,5rem) 0">
  <div class="wrap split">
    <div>
      <span class="eyebrow">Discovery</span>
      <h1 class="h1 balance">Twenty minutes here saves us both a month of guessing.</h1>
      <p class="lede">This is the questionnaire we would work through with you on a call — written down, so you can answer it in your own time and we can arrive already knowing your business. Fill in what you know. Skip what you don't; the gaps tell us something too.</p>
      <p>Answer it and you get back a written plan: where the money is leaking, what we would fix first, what it would cost, and what we would leave alone. No obligation, and no call required to receive it.</p>
      <div class="badge-row mt-6" style="justify-content:flex-start">
        <span class="badge">{count} questions, {total} sections</span>
        <span class="badge">~20 minutes</span>
        <span class="badge">3 required fields, the rest optional</span>
      </div>
      <ol class="dsec-list mt-7">{section_list}</ol>
      <p class="small muted mt-6">Prefer a document? <a class="accent" href="/assets/docs/discovery-questionnaire.pdf">Download the fillable PDF</a> — all eight questionnaires, type straight into it, save, and email it back. Or call <a class="accent" href="tel:+14124632126">(412) 463-2126</a> and we will fill it in together.</p>
    </div>

    <div id="discovery">
      <div class="form-panel">
        <form data-ff-form data-multistep data-prefill id="discovery-form" name="discovery" method="POST"
              action="/thank-you.html" data-netlify="true"
              data-netlify-honeypot="company_website_hp" novalidate>
          <input type="hidden" name="form-name" value="discovery">
          <input type="hidden" name="routed_to" value="hello@forward-framework.com">
          <input type="hidden" name="request_type" value="Discovery questionnaire">
          <!-- Netlify only records fields present in the deployed HTML, so the
               attribution captured by main.js needs real inputs to land in. -->
          <input type="hidden" name="utm_source"><input type="hidden" name="utm_medium">
          <input type="hidden" name="utm_campaign"><input type="hidden" name="utm_term">
          <input type="hidden" name="utm_content"><input type="hidden" name="gclid">
          <input type="hidden" name="fbclid"><input type="hidden" name="landing_page">
          <input type="hidden" name="referrer"><input type="hidden" name="submitted_at">
          <div class="form-head">
            <span class="eyebrow">Free · No obligation</span>
            <h2 class="h3" style="margin-bottom:.35rem">Discovery questionnaire</h2>
            <p class="small muted mb-0">Your answers come to one strategist, not a list. You can stop and send at any point.</p>
          </div>
          <div class="steps-bar">
            <span class="count">Step 1 of {total}</span>
            <span class="bar"><i></i></span>
          </div>
{steps}
          <div class="hp" aria-hidden="true"><label>Leave this empty<input type="text" name="company_website_hp" tabindex="-1" autocomplete="off"></label></div>
          <p class="form-legal">We use your answers only to prepare your plan. No lists, no reselling. Read our <a href="/privacy.html">privacy policy</a>.</p>
        </form>
      </div>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="center mx-auto" style="max-width:760px">
      <span class="eyebrow" style="justify-content:center">What you get back</span>
      <h2 class="h2 balance">Answers in. A written plan out, inside two business days.</h2>
      <p class="lede mx-auto">Not a proposal with a signature line at the bottom. A document you could hand to another agency and have them execute — which is exactly why we are comfortable sending it before you have paid us anything.</p>
    </div>
    <div class="grid grid-3 mt-7">
      <article class="card">
        <span class="offer-tag">Where the money is going</span>
        <h3 class="h4">The leaks, in dollars</h3>
        <p class="small">Wasted ad spend, hours lost to work software should be doing, enquiries going cold, and revenue sitting in a database nobody follows up. Each one with a figure beside it.</p>
      </article>
      <article class="card">
        <span class="offer-tag">What we would do first</span>
        <h3 class="h4">One priority, not twelve</h3>
        <p class="small">Ranked by dollars per week of delay, so the first thing we build pays for the second. Plus the honest note on anything we think is not worth doing yet.</p>
      </article>
      <article class="card">
        <span class="offer-tag">What it costs</span>
        <h3 class="h4">A fixed price, before you commit</h3>
        <p class="small">Scope, price and timeline in writing. No hourly billing, no retainer minimum to start, and every account, automation and document owned by you from day one.</p>
      </article>
    </div>
  </div>
</section>

<section class="section section--alt section--line" id="by-service">
  <div class="wrap">
    <div class="center mx-auto" style="max-width:780px">
      <span class="eyebrow" style="justify-content:center">Or go straight to one</span>
      <h2 class="h2 balance">Already know which service you need?</h2>
      <p class="lede mx-auto">Each of these is a shorter questionnaire aimed at one discipline — about ten minutes, and specific enough that we can scope and price the work rather than ask you the same things again on a call. Each one ends with that service's free deliverable.</p>
    </div>
    <div class="grid grid-3 mt-7">{"".join(f'''
      <article class="card card--link reveal">
        <div class="card-icon" aria-hidden="true">{icon(sv['slug'])}</div>
        <span class="offer-tag">Ends with {SERVICE_DISCOVERY[sv['slug']]['hook']}</span>
        <h3 class="h4">{sv['nav']}</h3>
        <p class="small">{SERVICE_DISCOVERY[sv['slug']]['lede']}</p>
        <div class="card-foot card-foot--split">
          <span class="small muted">{sum(len(x["questions"]) for x in SERVICE_DISCOVERY[sv['slug']]['sections']) + len(DISCOVERY_ABOUT_YOU['questions'])} questions</span>
          <a class="link-arrow" href="/discovery/{sv['slug']}.html">Start it <span aria-hidden="true">&rarr;</span></a>
        </div>
      </article>''' for sv in SERVICES)}
    </div>
  </div>
</section>

{cta_band("Rather just talk it through?",
          "Some people would sooner say all this out loud than type it. Call and a senior strategist will work through the same questions with you — it takes about twenty minutes.",
          cta_href="/contact.html", cta="Get my written plan")}
"""
    schema = {"@context": "https://schema.org", "@graph": [
        crumb_schema(trail),
        {"@type": "WebPage", "@id": f"{url}#webpage", "url": url,
         "name": "Discovery Questionnaire | Forward Framework",
         "description": f"A {count}-question discovery questionnaire covering demand, website, automation, systems and goals. Answer it and receive a written plan within two business days.",
         "isPartOf": {"@id": f"{SITE}/#website"}, "about": {"@id": f"{SITE}/#organization"},
         "inLanguage": "en-US", "dateModified": TODAY},
    ]}
    page("discovery/index.html",
         "Discovery Questionnaire | Forward Framework",
         f"Answer {count} questions about your demand, website, hours and goals. Get back a written plan: where money leaks, what to fix first, what it costs.",
         body, schema=schema)


# --------------------------------------------------------------------------
# Per-service questionnaires
#
# The master questionnaire finds out which service is worth doing. These find
# out enough to scope and price the one they picked, so the first call can be
# about the plan rather than about the facts.
#
# Same question data shape and same renderer, so they inherit every fix made
# to the main one.
# --------------------------------------------------------------------------

# Asked at the end of every service questionnaire.
DISCOVERY_ABOUT_YOU = {
    "n": "You",
    "title": "Where to send it",
    "lede": "Last section. Then it comes straight to a strategist.",
    "why": "Your answers go to one person, not a list. We reply with the deliverable, not a calendar link.",
    "questions": [
        {"id": "name", "label": "Your name", "type": "text", "required": True,
         "placeholder": "Jordan Reyes", "autocomplete": "name", "half": True},
        {"id": "company", "label": "Company", "type": "text", "required": True,
         "placeholder": "Company name", "autocomplete": "organization", "half": True},
        {"id": "email", "label": "Work email", "type": "email", "required": True,
         "placeholder": "you@company.com", "autocomplete": "email", "half": True},
        {"id": "phone", "label": "Phone", "type": "tel", "placeholder": "(412) 555-0134",
         "autocomplete": "tel", "half": True},
        {"id": "website", "label": "Website", "type": "url", "placeholder": "yourcompany.com",
         "autocomplete": "url", "half": True},
        {"id": "timeline", "label": "When do you want this moving?", "type": "select",
         "options": ["Immediately", "Within 30 days", "This quarter", "This year", "Just exploring"],
         "half": True},
        {"id": "budget_band", "label": "What have you got in mind to invest?", "type": "radio",
         "hint": "Not a commitment — it stops us proposing something you would never buy.",
         "options": ["Under $1K", "$1K – $5K", "$5K – $15K", "$15K – $50K", "$50K+",
                     "No idea — advise me"]},
        {"id": "anything_else", "label": "Anything we haven't asked that we should have?",
         "type": "textarea", "placeholder": "The floor is yours."},
    ],
}

SERVICE_DISCOVERY = {
    "web-design": {
        "hook": "a free homepage concept",
        "lede": "Enough to design a real concept rather than a template, and to quote a build without a discovery call first.",
        "sections": [
            {"n": "01", "title": "The site you have",
             "lede": "What exists today, and what has to survive.",
             "why": "Half of a redesign is deciding what not to throw away. Rankings, content and integrations are expensive to rebuild by accident.",
             "questions": [
                 {"id": "current_url", "label": "The site we should be looking at", "type": "url",
                  "placeholder": "yourcompany.com", "half": True},
                 {"id": "platform", "label": "What is it built on?", "type": "select",
                  "options": ["WordPress", "Shopify", "Squarespace", "Wix", "Webflow",
                              "Custom build", "I don't know", "We don't have one yet"], "half": True},
                 {"id": "built_by", "label": "Who built it, and can you still reach them?", "type": "text",
                  "placeholder": "An agency in 2019, no longer trading", "half": True},
                 {"id": "page_count", "label": "Roughly how many pages?", "type": "select",
                  "options": ["Under 10", "10–30", "30–100", "100–500", "500+"], "half": True},
                 {"id": "monthly_visitors", "label": "Monthly visitors", "type": "number",
                  "placeholder": "2500", "half": True},
                 {"id": "site_conversion", "label": "What percent turn into an enquiry?", "type": "number",
                  "placeholder": "1.5", "suffix": "%", "half": True},
                 {"id": "analytics_access", "label": "Do you have analytics we could look at?", "type": "radio",
                  "options": ["Yes — GA4", "Yes — something else", "It's installed but nobody looks",
                              "No analytics at all"]},
                 {"id": "must_keep", "label": "Anything on the current site that must survive the rebuild?",
                  "type": "textarea",
                  "placeholder": "A blog that ranks, a customer portal, a booking system, 400 product pages…"},
                 {"id": "site_hates", "label": "What do you dislike most about it?", "type": "textarea",
                  "placeholder": "Say the thing you would say to a friend, not to a vendor."},
             ]},
            {"n": "02", "title": "What the new one has to do",
             "lede": "The job, the audience, and the proof we have to work with.",
             "why": "A homepage can do one thing well. Deciding which one, before design starts, is most of the conversion work.",
             "questions": [
                 {"id": "primary_action", "label": "What is the single most valuable thing a visitor can do?",
                  "type": "radio",
                  "options": ["Call us", "Fill in a form", "Book an appointment", "Buy online",
                              "Apply or submit documents", "Download something", "Not sure"]},
                 {"id": "audiences", "label": "Who is it for? List every distinct audience.", "type": "textarea",
                  "placeholder": "Homeowners, property managers, and the trades who refer us…"},
                 {"id": "proof_assets", "label": "What proof do you already have?", "type": "check",
                  "options": ["Written reviews", "Video testimonials", "Case studies with numbers",
                              "Photos of real work", "Certifications or licences", "Awards",
                              "Recognisable client logos", "Nothing yet"]},
                 {"id": "brand_assets", "label": "Where is the brand?", "type": "radio",
                  "options": ["Full brand guide exists", "Logo and colours only",
                              "Nothing consistent", "It needs a rebrand"]},
                 {"id": "content_ready", "label": "What about the words?", "type": "radio",
                  "options": ["Written and approved", "Rough drafts exist",
                              "We need it written for us", "Reuse what's on the site now"]},
                 {"id": "photography", "label": "And photography?", "type": "radio",
                  "options": ["Professional shots, current", "Professional but dated",
                              "Phone photos of real work", "Stock only", "Nothing"]},
                 {"id": "integrations", "label": "What does the site need to connect to?", "type": "check",
                  "options": ["CRM", "Booking or scheduling", "Payments", "Live chat",
                              "Inventory or ERP", "Email marketing", "A customer portal",
                              "Nothing"]},
                 {"id": "sites_liked", "label": "Two or three sites you admire — and what you admire about them",
                  "type": "textarea", "hint": "Competitors or not. \"I like how obvious the next step is\" is more useful than \"I like the blue\".",
                  "placeholder": "URL — what works about it"},
                 {"id": "deadline_reason", "label": "Is there a date this has to be live by, and why?",
                  "type": "text", "placeholder": "Trade show in March, busy season starts in April…"},
             ]},
        ],
    },
    "ai-consulting": {
        "hook": "a free AI Opportunity Audit",
        "lede": "Enough to rank real use cases by value and risk, instead of handing you a list of tools.",
        "sections": [
            {"n": "01", "title": "Where judgement lives",
             "lede": "The decisions and the data behind them.",
             "why": "AI is worth money where a human currently applies judgement to information, repeatedly. Finding those spots is the whole audit.",
             "questions": [
                 {"id": "where_judgement", "label": "Which decisions get made by feel rather than by rule?",
                  "type": "textarea",
                  "placeholder": "Which jobs to quote, which leads to chase, what to charge, who to schedule where…"},
                 {"id": "volume_task", "label": "What repetitive judgement call happens most often, and how many times a day?",
                  "type": "textarea", "placeholder": "Reading inbound emails and deciding who they go to — maybe 60 a day."},
                 {"id": "data_where", "label": "Where does the information those decisions need actually live?",
                  "type": "check",
                  "options": ["A CRM", "Spreadsheets", "Email inboxes", "A database", "Paper or PDFs",
                              "An ERP or field system", "Recorded calls", "People's heads"]},
                 {"id": "data_quality", "label": "If you had to grade that data, honestly", "type": "radio",
                  "options": ["Clean and current", "Mostly fine", "Messy but salvageable",
                              "A disaster", "I genuinely don't know"]},
                 {"id": "ai_tried", "label": "What have you tried already?", "type": "check",
                  "options": ["ChatGPT or Claude, ad hoc", "Copilot in Microsoft 365",
                              "An AI feature inside a tool we pay for", "A custom build",
                              "A vendor pilot that went nowhere", "Nothing yet"]},
                 {"id": "ai_result", "label": "How did that go?", "type": "textarea",
                  "placeholder": "Including the parts that did not work — those are the useful bits."},
             ]},
            {"n": "02", "title": "Constraints and ownership",
             "lede": "What we have to design around.",
             "why": "Most AI projects fail on governance, not on models. Better to know the rules before we propose anything.",
             "questions": [
                 {"id": "regulated", "label": "Are you in a regulated space?", "type": "check",
                  "options": ["HIPAA / healthcare", "Financial services", "Legal",
                              "Government or defence", "Education", "GDPR-relevant EU data",
                              "None of these"]},
                 {"id": "ai_fears", "label": "What worries you about it?", "type": "check",
                  "options": ["Accuracy and hallucination", "Customer data privacy",
                              "How clients would react", "Staff resistance", "Ongoing cost",
                              "Regulation changing", "Being locked into a vendor",
                              "Nothing — I'm impatient"]},
                 {"id": "staff_reaction", "label": "How would your team react to this?", "type": "radio",
                  "options": ["Enthusiastic", "Curious but cautious", "Quietly resistant",
                              "Openly hostile", "Mixed"]},
                 {"id": "who_owns_it", "label": "Who inside would own an AI system once it exists?",
                  "type": "text", "placeholder": "A role is fine — \"our ops manager\"."},
                 {"id": "buy_or_build", "label": "Any preference between buying a tool and building one?",
                  "type": "radio",
                  "options": ["Buy — we don't want to maintain anything",
                              "Build — we want it to fit us exactly", "Whichever pays back faster",
                              "No view"]},
                 {"id": "success_ai", "label": "What would make this obviously worth it?",
                  "type": "textarea", "placeholder": "Hours back, errors gone, a role you no longer need to fill, a decision made faster…"},
             ]},
        ],
    },
    "automation": {
        "hook": "a free automation blueprint",
        "lede": "Enough to map one process end to end and put hours and dollars against automating it.",
        "sections": [
            {"n": "01", "title": "The process itself",
             "lede": "Pick the one that annoys you most and walk us through it.",
             "why": "Automation is priced per workflow. One process described properly is worth more than ten described vaguely.",
             "questions": [
                 {"id": "process_name", "label": "Which process are we talking about?", "type": "text",
                  "placeholder": "Turning an accepted quote into a scheduled job"},
                 {"id": "manual_handoffs", "label": "Walk it through, step by step. Name every place a human retypes something.",
                  "type": "textarea",
                  "hint": "The retyping is where the money is. Be tediously literal.",
                  "placeholder": "1. Customer replies yes by email. 2. Sam copies the details into the CRM. 3. Sam messages Dana. 4. Dana opens the scheduler and types it again…"},
                 {"id": "volume_per_month", "label": "How many times a month does it run?", "type": "number",
                  "placeholder": "120", "half": True},
                 {"id": "minutes_each", "label": "Minutes it takes, each time", "type": "number",
                  "placeholder": "25", "suffix": "min", "half": True},
                 {"id": "people_involved", "label": "How many people touch it?", "type": "number",
                  "placeholder": "3", "half": True},
                 {"id": "loaded_rate", "label": "Roughly, cost of an hour of their time", "type": "number",
                  "placeholder": "45", "prefix": "$", "half": True},
                 {"id": "error_cost", "label": "What happens when it goes wrong?", "type": "textarea",
                  "placeholder": "A job gets double-booked and we eat the callout, about twice a month."},
                 {"id": "other_processes", "label": "What else is on the list after this one?",
                  "type": "textarea", "placeholder": "Anything that made you think \"and that too\" while reading."},
             ]},
            {"n": "02", "title": "The systems it runs on",
             "lede": "What we would be connecting.",
             "why": "Whether a workflow takes days or weeks comes down to whether the tools involved have decent APIs and who holds the logins.",
             "questions": [
                 {"id": "systems_list", "label": "Every piece of software this touches", "type": "textarea",
                  "placeholder": "Gmail, HubSpot, ServiceTitan, QuickBooks, a shared spreadsheet, Slack"},
                 {"id": "trigger_events", "label": "Which moments should set something off automatically?",
                  "type": "check",
                  "options": ["A new enquiry arrives", "A quote is accepted", "A job is scheduled",
                              "A job is completed", "An invoice is raised", "A payment lands",
                              "A customer goes quiet", "A review is due", "A reorder is due"]},
                 {"id": "existing_automation", "label": "Is anything automated today?", "type": "radio",
                  "options": ["Zapier or Make is running", "Native integrations between tools",
                              "Custom code someone wrote", "Nothing at all", "I don't know"]},
                 {"id": "api_access", "label": "Do those tools have APIs, and do you have admin access?",
                  "type": "radio",
                  "options": ["Yes to both", "Admin yes, APIs unknown", "Some tools, not all",
                              "No idea — find out for us"]},
                 {"id": "speed_to_lead", "label": "How fast does a human currently reply to a new enquiry?",
                  "type": "radio",
                  "options": ["Under 5 minutes", "Within an hour", "Same day", "Next day",
                              "Sometimes never"]},
                 {"id": "who_maintains", "label": "Who would look after these automations afterwards?",
                  "type": "radio",
                  "options": ["Someone technical in-house", "Me, with documentation",
                              "Nobody — we'd want you to hold it", "Not thought about it"]},
             ]},
        ],
    },
    "marketing": {
        "hook": "a free AI Search Visibility Report",
        "lede": "Enough to run your category's real buying prompts and tell you why you are or are not in the answer.",
        "sections": [
            {"n": "01", "title": "Demand and geography",
             "lede": "What people search — or ask — right before they need you.",
             "why": "The prompts we test have to be the ones your buyers actually use. Yours will be better than ours.",
             "questions": [
                 {"id": "target_terms", "label": "What would someone type, or ask an AI, moments before they need you?",
                  "type": "textarea",
                  "hint": "Write them as real sentences. \"Who's the best commercial roofer in Pittsburgh\" beats \"roofing\".",
                  "placeholder": "One per line."},
                 {"id": "geography", "label": "Where do you serve?", "type": "text",
                  "placeholder": "Allegheny County, or nationwide, or 40 miles from the shop"},
                 {"id": "service_areas", "label": "Do you need to rank in more than one town or region?",
                  "type": "radio",
                  "options": ["One location", "A handful of towns", "Whole state or region",
                              "Nationwide", "International"]},
                 {"id": "competitors", "label": "Who currently comes up when you search?", "type": "textarea",
                  "placeholder": "Names or URLs."},
                 {"id": "ai_answers_seen", "label": "Have you asked an AI to recommend someone in your category?",
                  "type": "radio",
                  "options": ["Yes — we get named", "Yes — a competitor gets named",
                              "Yes — nobody local gets named", "No, never tried"]},
                 {"id": "ai_answer_paste", "label": "If you tried it, paste what it said", "type": "textarea",
                  "placeholder": "Straight copy-paste is perfect."},
             ]},
            {"n": "02", "title": "What is already in place",
             "lede": "Content, reputation and history.",
             "why": "AI answers are assembled from what already exists about you elsewhere. Reviews and citations often move the needle faster than anything on your own site.",
             "questions": [
                 {"id": "content_who", "label": "Who writes anything that goes on the site?", "type": "radio",
                  "options": ["Someone in-house", "A freelancer", "An agency", "Me", "Nobody"]},
                 {"id": "content_volume", "label": "How often does something new go up?", "type": "select",
                  "options": ["Weekly", "Monthly", "A few times a year", "It hasn't changed in years"],
                  "half": True},
                 {"id": "gbp", "label": "Google Business Profile", "type": "select",
                  "options": ["Claimed and active", "Claimed but neglected", "Not claimed",
                              "Doesn't apply to us", "I don't know"], "half": True},
                 {"id": "reviews_count", "label": "Roughly how many reviews do you have?", "type": "number",
                  "placeholder": "40", "half": True},
                 {"id": "reviews_rating", "label": "Average rating", "type": "number",
                  "placeholder": "4.7", "half": True},
                 {"id": "reviews_where", "label": "Where are they?", "type": "check",
                  "options": ["Google", "Facebook", "Yelp", "Industry directory", "Our own site",
                              "Trustpilot or similar", "Nowhere yet"]},
                 {"id": "press_mentions", "label": "Has anyone written about you — press, directories, associations?",
                  "type": "textarea", "placeholder": "Links if you have them. This is what AI assistants read."},
                 {"id": "seo_history", "label": "Has anyone done SEO for you before? What happened?",
                  "type": "textarea", "hint": "Including the bad experiences. Especially those.",
                  "placeholder": "We paid $1,500 a month for a year and got a monthly PDF nobody read."},
             ]},
        ],
    },
    "ad-management": {
        "hook": "a free ad account audit",
        "lede": "Enough to tell you where the budget is leaking before you hire anyone — including us.",
        "sections": [
            {"n": "01", "title": "What is running now",
             "lede": "Platforms, spend and who holds the keys.",
             "why": "Account ownership and tracking decide whether an audit is possible at all, and whether you can leave any agency cleanly.",
             "questions": [
                 {"id": "platforms_running", "label": "Where are you spending?", "type": "check",
                  "options": ["Google Search", "Google Performance Max", "Google Display", "YouTube",
                              "Meta (Facebook/Instagram)", "LinkedIn", "TikTok", "Microsoft/Bing",
                              "Local Services Ads", "Nowhere yet"]},
                 {"id": "spend_by_platform", "label": "Roughly how is the monthly budget split?",
                  "type": "textarea", "placeholder": "Google $4K, Meta $1.5K, LSA $600"},
                 {"id": "account_access", "label": "Who owns the ad accounts?", "type": "radio",
                  "hint": "If an agency owns them, you cannot take your history with you. Worth checking today.",
                  "options": ["We do", "An agency does", "A freelancer does",
                              "I genuinely don't know"]},
                 {"id": "ads_who", "label": "Who manages them day to day?", "type": "radio",
                  "options": ["Nobody, really", "Me", "Someone in-house", "A freelancer",
                              "An agency"]},
                 {"id": "current_cpl", "label": "What does a lead cost you now?", "type": "number",
                  "placeholder": "85", "prefix": "$", "half": True},
                 {"id": "target_cpl", "label": "What would it need to be?", "type": "number",
                  "placeholder": "50", "prefix": "$", "half": True},
             ]},
            {"n": "02", "title": "Tracking, creative and offers",
             "lede": "The three things that decide whether spend works.",
             "why": "Most wasted budget is not bad bidding. It is a platform optimising towards the wrong event because nobody told it what a good customer looks like.",
             "questions": [
                 {"id": "conversion_tracking", "label": "What counts as a conversion today?", "type": "radio",
                  "options": ["Qualified leads only", "Any form fill or call", "Page views or clicks",
                              "Nothing is tracked", "I don't know"]},
                 {"id": "offline_conversions", "label": "Do closed deals get sent back into the ad platforms?",
                  "type": "radio",
                  "hint": "This is usually the single biggest lever in a lead-gen account.",
                  "options": ["Yes, automatically", "Yes, manually", "No", "What does that mean?"]},
                 {"id": "crm_link", "label": "Is your CRM connected to the ad platforms?", "type": "radio",
                  "options": ["Yes", "Partially", "No", "We don't have a CRM"]},
                 {"id": "landing_pages", "label": "Where does the traffic land?", "type": "radio",
                  "options": ["Dedicated landing pages", "Relevant site pages", "The homepage",
                              "A mix"]},
                 {"id": "creative_who", "label": "Who makes the ads?", "type": "radio",
                  "options": ["An agency", "In-house", "A freelancer", "Platform auto-generated",
                              "Whatever was there last year"]},
                 {"id": "offer_used", "label": "What is the offer in the ad right now?", "type": "textarea",
                  "placeholder": "\"Free estimate\" is an answer. So is \"we don't really have one\"."},
                 {"id": "seasonality", "label": "Does demand swing through the year?", "type": "textarea",
                  "placeholder": "Dead in January, chaos from May."},
                 {"id": "best_worst", "label": "Best and worst campaign you have ever run — and why",
                  "type": "textarea", "placeholder": "Guesses welcome."},
             ]},
        ],
    },
    "social-media-marketing": {
        "hook": "a free 30-day content plan",
        "lede": "Enough to script ten posts in your voice, about things only you could say.",
        "sections": [
            {"n": "01", "title": "Where you are now",
             "lede": "Channels, cadence and who is actually doing it.",
             "why": "A content plan nobody can execute is worthless. What you can realistically film and post decides the plan's shape.",
             "questions": [
                 {"id": "channels", "label": "Which channels matter to you?", "type": "check",
                  "options": ["Instagram", "Facebook", "TikTok", "LinkedIn", "YouTube",
                              "X / Twitter", "Pinterest", "Nextdoor", "None yet"]},
                 {"id": "handles", "label": "Your handles or profile links", "type": "textarea",
                  "placeholder": "So we can look before we suggest anything."},
                 {"id": "posting_cadence", "label": "How often does something go out?", "type": "select",
                  "options": ["Daily", "A few times a week", "Weekly", "Monthly",
                              "When we remember", "Never"], "half": True},
                 {"id": "who_creates", "label": "Who makes the content?", "type": "select",
                  "options": ["Me", "Someone in-house", "A freelancer", "An agency", "Nobody"],
                  "half": True},
                 {"id": "on_camera", "label": "Is anyone willing to be on camera?", "type": "radio",
                  "hint": "There is a plan either way. It is just a different plan.",
                  "options": ["Yes, happily", "Yes, reluctantly", "Someone else on the team will",
                              "Absolutely nobody"]},
                 {"id": "filming_capacity", "label": "Realistically, how much filming can you do?",
                  "type": "radio",
                  "options": ["A day a month", "A few hours a month", "Grab clips as we work",
                              "None — use what we already have"]},
                 {"id": "asset_library", "label": "What do you already have sitting on a phone or drive?",
                  "type": "check",
                  "options": ["Job site photos", "Before and afters", "Video clips",
                              "Customer testimonials", "Team photos", "Product shots", "Nothing"]},
             ]},
            {"n": "02", "title": "What you actually know",
             "lede": "The raw material nobody else has.",
             "why": "The posts that work are the ones only you could write. Generic advice is what everyone else is already posting.",
             "questions": [
                 {"id": "content_pillars", "label": "What do you know that your customers don't?",
                  "type": "textarea",
                  "hint": "The things you explain over and over. Those are your best posts.",
                  "placeholder": "Why the cheap quote costs more. What we find behind the drywall. How to tell if you actually need this."},
                 {"id": "faq_asked", "label": "What do customers ask you every single time?", "type": "textarea",
                  "placeholder": "List as many as you can. Each one is a post."},
                 {"id": "best_post", "label": "Best-performing thing you have ever posted — and why you think it worked",
                  "type": "textarea", "placeholder": "A link is fine."},
                 {"id": "goal_social", "label": "What is social actually for, here?", "type": "radio",
                  "options": ["Getting known locally", "Generating enquiries",
                              "Recruiting staff", "Proof for people already considering us",
                              "Building an audience we own"]},
                 {"id": "brand_limits", "label": "Anything that is off limits?", "type": "textarea",
                  "placeholder": "Clients we can't name, sites we can't film, topics we avoid, a competitor we won't mention."},
                 {"id": "paid_social", "label": "Would you put money behind what works?", "type": "radio",
                  "options": ["Yes", "Maybe, once it proves out", "Organic only"]},
             ]},
        ],
    },
    "business-systems": {
        "hook": "a free Key-Person Risk Map",
        "lede": "Enough to name every process living in someone's head and rank it by what it costs you.",
        "sections": [
            {"n": "01", "title": "How the work gets done",
             "lede": "Who does what, and whether any of it is written down.",
             "why": "Risk sits wherever a process exists in exactly one person. Naming those is the whole exercise.",
             "questions": [
                 {"id": "org_shape", "label": "Who does what? Roles rather than names is fine.",
                  "type": "textarea",
                  "placeholder": "Me — sales and everything nobody else does. Sam — ops and scheduling. Two techs. A bookkeeper one day a week."},
                 {"id": "documented_areas", "label": "Which parts are written down anywhere?", "type": "check",
                  "options": ["Sales", "Delivery and operations", "Finance and billing",
                              "Hiring and onboarding", "Marketing", "Customer service",
                              "Safety and compliance", "None of it"]},
                 {"id": "sops_where", "label": "Where would someone look for a written process?",
                  "type": "radio",
                  "options": ["A proper system everyone uses", "Google Drive or SharePoint",
                              "Someone's laptop", "A binder in the office", "Nowhere"]},
                 {"id": "key_person", "label": "Whose two-week absence would hurt most, and what would break?",
                  "type": "textarea", "placeholder": "Be honest. It is usually you."},
                 {"id": "quality_variance", "label": "Where does the customer's experience change depending on who is working?",
                  "type": "textarea", "placeholder": "The bit that makes you check up on people."},
                 {"id": "vacation_test", "label": "If you disappeared for 30 days, what happens?",
                  "type": "radio",
                  "options": ["It runs fine", "Bumpy, but it survives", "Revenue stops",
                              "I would rather not think about it"]},
             ]},
            {"n": "02", "title": "People and direction",
             "lede": "Hiring, training and where this is all heading.",
             "why": "Documentation is worth building only against what you are trying to become — a business you can hand over, sell, or simply stop carrying.",
             "questions": [
                 {"id": "hiring_next_12", "label": "People you expect to hire in the next 12 months",
                  "type": "select", "options": ["None", "1–2", "3–5", "6–10", "More than 10"],
                  "half": True},
                 {"id": "training_time", "label": "Weeks until a new hire is genuinely productive",
                  "type": "number", "placeholder": "12", "suffix": "wks", "half": True},
                 {"id": "hiring_pain", "label": "Where does hiring hurt most?", "type": "radio",
                  "options": ["Finding candidates", "Telling good from bad", "Onboarding them",
                              "Keeping them", "All of it"]},
                 {"id": "turnover", "label": "How is staff turnover?", "type": "select",
                  "options": ["Very low", "Normal for our industry", "Higher than we'd like",
                              "A revolving door"], "half": True},
                 {"id": "meeting_rhythm", "label": "What regular meetings exist?", "type": "select",
                  "options": ["Daily huddle and weekly leadership", "Weekly team meeting",
                              "Monthly, roughly", "None"], "half": True},
                 {"id": "metrics_tracked", "label": "What numbers does leadership look at every week?",
                  "type": "textarea", "hint": "\"None\" is a completely normal answer and a useful one.",
                  "placeholder": "Revenue, jobs booked, and a gut feeling."},
                 {"id": "exit_intent", "label": "What are you building towards?", "type": "radio",
                  "options": ["A business I could sell", "A business that runs without me",
                              "Handing it to family or staff", "Just growing it, no exit in mind",
                              "Haven't decided"]},
                 {"id": "sops_first", "label": "If one process were documented tomorrow, which would you pick?",
                  "type": "text", "placeholder": "The one you explain most often."},
             ]},
        ],
    },
}

def render_service_discovery(svc):
    """One questionnaire per service, scoped to what that build actually needs."""
    slug = svc["slug"]
    cfg = SERVICE_DISCOVERY[slug]
    sections = cfg["sections"] + [DISCOVERY_ABOUT_YOU]
    total = len(sections)
    count = sum(len(s["questions"]) for s in sections)
    form_id = "d-" + slug
    steps = _dsteps(sections, submit_label="Send it and claim " + cfg["hook"])

    path = f"discovery/{slug}.html"
    url = f"{SITE}/{path}"
    trail = [("Home", f"{SITE}/"),
             ("Discovery", f"{SITE}/discovery/"),
             (svc["nav"], url)]

    others = "".join(
        f'<li><a href="/discovery/{o["slug"]}.html">{o["nav"]}</a></li>'
        for o in SERVICES if o["slug"] != slug)

    body = f"""
{crumbs(trail)}

<section class="section" style="padding-block:clamp(3rem,7vw,5rem) 0">
  <div class="wrap split">
    <div>
      <span class="eyebrow">Discovery · {svc['eyebrow']}</span>
      <h1 class="h1 balance">{svc['nav']}: the questions we need answered.</h1>
      <p class="lede">{cfg['lede']}</p>
      <p>Answer it and we produce {cfg['hook']} — free, yours to keep, and no call required to receive it. Skip anything you don't know; a blank is information too.</p>
      <div class="badge-row mt-6" style="justify-content:flex-start">
        <span class="badge">{count} questions</span>
        <span class="badge">About 10 minutes</span>
        <span class="badge">Ends with {cfg['hook']}</span>
      </div>
      <div class="dsec-why mt-7" style="border-left-color:var(--taupe)">
        <b>Not sure this is the right one?</b> The <a class="accent" href="/discovery/">full discovery questionnaire</a> covers every service at once and tells us which is worth doing first. It takes about twenty minutes.
      </div>
      <h2 class="h4 mt-7">Questionnaires for the other services</h2>
      <ul class="tick-list mt-5">{others}</ul>
      <p class="small muted mt-6">Prefer a document? <a class="accent" href="/assets/docs/discovery-questionnaire.pdf">Download the fillable PDF</a> — every questionnaire in one file, typed into and emailed back. Or call <a class="accent" href="tel:+14124632126">(412) 463-2126</a> and we will work through it together.</p>
    </div>

    <div id="questionnaire">
      <div class="form-panel">
        <form data-ff-form data-multistep data-prefill id="{form_id}-form" name="{form_id}" method="POST"
              action="/thank-you.html" data-netlify="true"
              data-netlify-honeypot="company_website_hp" novalidate>
          <input type="hidden" name="form-name" value="{form_id}">
          <input type="hidden" name="routed_to" value="hello@forward-framework.com">
          <input type="hidden" name="request_type" value="{svc['nav']} questionnaire">
          <!-- Netlify only records fields present in the deployed HTML, so the
               attribution captured by main.js needs real inputs to land in. -->
          <input type="hidden" name="utm_source"><input type="hidden" name="utm_medium">
          <input type="hidden" name="utm_campaign"><input type="hidden" name="utm_term">
          <input type="hidden" name="utm_content"><input type="hidden" name="gclid">
          <input type="hidden" name="fbclid"><input type="hidden" name="landing_page">
          <input type="hidden" name="referrer"><input type="hidden" name="submitted_at">
          <div class="form-head">
            <span class="eyebrow">Free · No obligation</span>
            <h2 class="h3" style="margin-bottom:.35rem">{svc['nav']} questionnaire</h2>
            <p class="small muted mb-0">Goes to one strategist, not a list. You can stop and send at any point.</p>
          </div>
          <div class="steps-bar">
            <span class="count">Step 1 of {total}</span>
            <span class="bar"><i></i></span>
          </div>
{steps}
          <div class="hp" aria-hidden="true"><label>Leave this empty<input type="text" name="company_website_hp" tabindex="-1" autocomplete="off"></label></div>
          <p class="form-legal">We use your answers only to prepare your deliverable. No lists, no reselling. Read our <a href="/privacy.html">privacy policy</a>.</p>
        </form>
      </div>
    </div>
  </div>
</section>

{cta_band("Answers in, deliverable out — inside two business days.",
          "Nothing here obliges you to anything. Read what we send, keep it either way, and decide afterwards whether a twenty-minute walkthrough is worth your time.",
          cta_href=f"/services/{slug}.html", cta="Read about this service")}
"""
    schema = {"@context": "https://schema.org", "@graph": [
        crumb_schema(trail),
        {"@type": "WebPage", "@id": f"{url}#webpage", "url": url,
         "name": f"{svc['nav']} Questionnaire | Forward Framework",
         "description": f"A {count}-question intake questionnaire for {svc['nav'].lower()}. Answer it and receive {cfg['hook']} within two business days.",
         "isPartOf": {"@id": f"{SITE}/#website"}, "about": {"@id": f"{SITE}/#organization"},
         "inLanguage": "en-US", "dateModified": TODAY},
    ]}
    # "Scaffold — Business Systems" overshoots once the suffix is added, and the
    # em-dash half is branding rather than the term anyone searches for.
    short = svc["nav"].split("—")[-1].strip()
    page(path,
         f"{short} Questionnaire | Forward Framework",
         f"Answer {count} questions and get {cfg['hook']} back within two business days. Free, yours to keep, and no call required to receive it.",
         body, schema=schema)


def render_google_business():
    path = "google-business-optimization.html"
    url = f"{SITE}/{path}"
    trail = [("Home", "/"), ("Google Business optimization", None)]

    cases = "".join(f"""
      <article class="result-card reveal">
        <span class="result-industry">{ind}</span>
        <h3 class="h4">{title}</h3>
        <div class="result-metrics">{''.join(f'<div><b>{v}</b><span>{l}</span></div>' for v, l in mets)}</div>
        <p class="small">{story}</p>
        <div class="card-foot">{ticks(work)}</div>
      </article>""" for ind, title, mets, story, work in GBP_CASES)

    pending = "" if GBP_CASES_VERIFIED else """
    <p class="small muted center mt-6" style="max-width:62ch;margin-inline:auto">
      Figures for these engagements are being verified with each client before we publish them.
      We do not put a percentage on this page until we can show you where it came from inside
      the client's own dashboard.
    </p>"""

    pillars = [
        ("Reviews, collected on a system",
         "Not a reminder to ask. A request that fires automatically after every completed job or "
         "appointment, by text and email, at the moment satisfaction is highest. We write the "
         "sequence, handle the responses, and keep reviews arriving every week — because Google "
         "reads velocity and recency, not just the total.",
         ['<path d="M12 2l2.9 6.3 6.8.8-5 4.6 1.3 6.8L12 17.2 5.9 20.5 7.2 13.7 2.2 9.1l6.8-.8z"/>']),
        ("Your profile, worked every week",
         "Most profiles are filled in once and abandoned. We rebuild the categories, the full "
         "services list, service areas, attributes and hours, seed the Q&amp;A with what your front "
         "desk actually gets asked, then keep posts and photos going weekly. An active profile "
         "outranks a complete one.",
         ['<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M8 12h8M8 16h5M8 8h8"/>']),
        ("The local-search work on your website",
         "Service pages and location pages that match what people search, LocalBusiness schema so "
         "the entity resolves cleanly, name-address-phone consistency, an embedded map, and a "
         "booking path that takes one tap on a phone rather than four.",
         ['<path d="M12 21s-7-5.3-7-11a7 7 0 1 1 14 0c0 5.7-7 11-7 11z"/><circle cx="12" cy="10" r="2.6"/>']),
        ("Social assets that feed the signal",
         "A consistent stream of posts and images sized for your profile and your channels. Off-site "
         "activity is part of how Google reads whether a business is operating and trusted, and it "
         "is the piece almost everyone drops by month two.",
         ['<path d="M21 11.5a8.4 8.4 0 0 1-9 8.4L3 21l1.1-9A8.4 8.4 0 1 1 21 11.5z"/>']),
    ]
    pillar_cards = "".join(f"""
      <article class="card reveal">
        <div class="card-icon" aria-hidden="true"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">{''.join(svg)}</svg></div>
        <h3 class="h4">{h}</h3>
        <p class="small">{p}</p>
      </article>""" for h, p, svg in pillars)

    body = f"""
{crumbs(trail)}

<section class="hero" style="padding-block:clamp(2.5rem,5vw,4rem) clamp(2rem,4vw,3rem)">
  <div class="wrap hero-grid">
    <div>
      <span class="eyebrow">Google Business optimization · {GBP_PRICE}/month</span>
      <h1 class="h-hero balance">First page of Google, earned rather than rented.</h1>
      <div class="answer">
        <span class="eyebrow">Quick answer</span>
        <p>Google Business Profile optimization is the work of ranking a local business in the map
        pack — the three results Google shows above everything else. It is earned through review
        velocity, a complete and actively worked profile, local signals on your website, and
        consistent off-site activity. No advertising spend is required, and the position keeps
        working after you stop paying for it, which is the part ads never do.</p>
      </div>
      <p>Ads stop the moment the card declines. A map pack position is an asset: it compounds while
      you sleep, it costs the same whether you get ten calls or a hundred, and your competitors
      cannot outbid you for it. This programme builds that position and then keeps it.</p>
      <div class="btn-row mt-6">
        <a class="btn btn--primary btn--lg" href="#map-pack">Check if we can rank you <span class="btn-arrow" aria-hidden="true">&rarr;</span></a>
        <a class="btn btn--ghost btn--lg" href="#included">What's included</a>
      </div>
      <div class="hero-proof">
        <div class="proof-item"><b>{GBP_PRICE}</b><span>Per month, to start</span></div>
        <div class="proof-item"><b>$0</b><span>Ad spend required</span></div>
        <div class="proof-item"><b>3</b><span>Month commitment, then monthly</span></div>
        <div class="proof-item"><b>4.5&#9733;</b><span>Minimum rating to qualify</span></div>
      </div>
    </div>
    <div>{lead_form("map-pack", "See if you qualify",
         "Send your Google Business Profile and we will tell you where you currently rank, what is "
         "holding the profile back, and whether this programme can move it. Free, and we will say "
         "no if the answer is no.",
         "Check my visibility", "Free profile audit · Reply within two business days",
         "google-business")}</div>
  </div>
</section>

<section class="section section--alt section--line" id="why">
  <div class="wrap split">
    <div>
      <span class="eyebrow">Why organic</span>
      <h2 class="h2 balance">Rented attention versus owned attention.</h2>
      <p class="lede">Most local marketing budgets buy the first option and never build the second.
      Both have a place — but only one of them is still yours next quarter.</p>
      <p>The map pack takes the majority of clicks on a local search, sits above the organic results,
      and is the only part of the page a competitor cannot buy their way into ahead of you. Getting
      there is slower than switching on ads. It is also the difference between a business that pays
      for every customer forever and one that owns its own demand.</p>
    </div>
    <div>
      <div class="grid grid-2">
        <article class="card">
          <span class="offer-tag">Rented</span>
          <h3 class="h4">Paid ads</h3>
          <ul class="tick-list mt-5">
            <li>Visible the day you switch them on</li>
            <li>Stops the day you switch them off</li>
            <li>Cost rises as competitors bid</li>
            <li>You own the account, not the position</li>
          </ul>
        </article>
        <article class="card">
          <span class="offer-tag">Owned</span>
          <h3 class="h4">Map pack position</h3>
          <ul class="tick-list mt-5">
            <li>Takes weeks, not hours</li>
            <li>Keeps working after you stop paying us</li>
            <li>Same cost at ten calls or a hundred</li>
            <li>Cannot be outbid, only out-earned</li>
          </ul>
        </article>
      </div>
    </div>
  </div>
</section>

<section class="section" id="included">
  <div class="wrap">
    <div class="center mx-auto" style="max-width:780px">
      <span class="eyebrow" style="justify-content:center">What the subscription does</span>
      <h2 class="h2 balance">Four things, every week, for as long as you are on it.</h2>
      <p class="lede mx-auto">Local ranking is not one clever fix. It is four ordinary things done
      consistently for longer than your competitors are willing to do them.</p>
    </div>
    <div class="grid grid-2 mt-7" style="grid-template-columns:repeat(auto-fit,minmax(min(430px,100%),1fr))">{pillar_cards}</div>
  </div>
</section>

<section class="section section--bone" id="process">
  <div class="wrap split">
    <div>
      <span class="eyebrow">The first ninety days</span>
      <h2 class="h2 balance">What actually happens, and when.</h2>
      <p class="lede">No part of this requires you to do anything beyond approving the profile
      changes and letting the review requests go out.</p>
      <div class="btn-row mt-6">
        <a class="btn btn--dark" href="#map-pack">Start with the free audit <span class="btn-arrow" aria-hidden="true">&rarr;</span></a>
      </div>
    </div>
    <div>
      <div class="process">
        <div class="step">
          <span class="step-num">01</span>
          <div>
            <h3 class="h4">Audit and rebuild</h3>
            <p>We benchmark where you currently rank across your service area, then rebuild the
            profile — categories, services, areas, attributes, hours, photos, Q&amp;A. This is where
            most of the quick movement comes from.</p>
          </div>
          <div class="step-meta">Weeks 1–2</div>
        </div>
        <div class="step">
          <span class="step-num">02</span>
          <div>
            <h3 class="h4">Review engine live, website fixed</h3>
            <p>Automated review requests start going out after every completed job. Service and
            location pages go up, schema goes in, the mobile booking path gets rebuilt.</p>
          </div>
          <div class="step-meta">Weeks 2–4</div>
        </div>
        <div class="step">
          <span class="step-num">03</span>
          <div>
            <h3 class="h4">Cadence and first movement</h3>
            <p>Weekly posts, photos and social assets running. Profile views and calls are usually
            the first numbers to move, ahead of position.</p>
          </div>
          <div class="step-meta">Month 2</div>
        </div>
        <div class="step">
          <span class="step-num">04</span>
          <div>
            <h3 class="h4">Position, and a decision</h3>
            <p>Rankings on your main terms have had long enough to read. We show you the before and
            after, and you decide whether to carry on month to month.</p>
          </div>
          <div class="step-meta">Month 3</div>
        </div>
      </div>
    </div>
  </div>
</section>

<section class="section section--alt section--line" id="ads">
  <div class="wrap split">
    <div>
      <span class="eyebrow">Optional add-on</span>
      <h2 class="h2 balance">And if you do want to advertise, we run those too.</h2>
      <p class="lede">Google Local Services Ads sit above everything on the page — above the map
      pack, above the paid results — and they are charged per lead rather than per click.</p>
      <p>We handle the Google Guaranteed verification, the budget and service areas, and the dispute
      process for junk leads, which is where most of the wasted spend in these accounts goes. The
      ad budget is paid by you directly to Google and is never marked up.</p>
      <p><b>We also apply a Google Ads credit to your account when you start.</b> It is a genuine
      head start on the first month of spend rather than a discount on our fee.</p>
    </div>
    <div>
      <article class="card">
        <span class="offer-tag">Why this order</span>
        <h3 class="h4">Organic first, ads second</h3>
        <p class="small">Running ads into a weak profile is the most expensive mistake in local
        marketing. Every click lands on the same reviews, the same photos and the same booking path
        that are already costing you organic customers — you simply pay for the privilege. Fix the
        profile, then buy traffic for it.</p>
        <ul class="tick-list mt-5">
          <li>Ads amplify whatever the profile already does</li>
          <li>Local Services Ads bill per lead, not per click</li>
          <li>Junk leads disputed on your behalf</li>
          <li>Spend goes to Google, never through us</li>
        </ul>
      </article>
    </div>
  </div>
</section>

<section class="section" id="eligibility">
  <div class="wrap">
    <div class="center mx-auto" style="max-width:760px">
      <span class="eyebrow" style="justify-content:center">Who this is for</span>
      <h2 class="h2 balance">We turn down more of these than we take.</h2>
      <p class="lede mx-auto">Three conditions, and the third one costs us business every month.</p>
    </div>
    <div class="grid grid-3 mt-7">
      <article class="card">
        <span class="card-num">01</span>
        <h3 class="h4">Service-based</h3>
        <p class="small">Home services and the trades, medical and dental, med spas, legal,
        accounting, veterinary, fitness, automotive — anywhere customers search locally and then
        call. Ecommerce and businesses with no service area do not rank in the map pack, so this
        is not for them.</p>
      </article>
      <article class="card">
        <span class="card-num">02</span>
        <h3 class="h4">United States</h3>
        <p class="small">Anywhere in the US, single location or multi-location. Multi-location
        businesses are quoted per profile, because each one is a separate ranking problem with its
        own reviews and its own competitors.</p>
      </article>
      <article class="card">
        <span class="card-num">03</span>
        <h3 class="h4">4.5 stars or better</h3>
        <p class="small">A hard requirement. Visibility multiplies whatever is already there, so
        sending more people to a 3.8-rated profile produces more customers for your competitors,
        not for you. Below 4.5 we will tell you what to fix first, for free, and you are welcome
        back when it is fixed.</p>
      </article>
    </div>
  </div>
</section>

<section class="section section--alt section--line" id="terms">
  <div class="wrap split">
    <div>
      <span class="eyebrow">Price and terms</span>
      <h2 class="h2 balance">{GBP_PRICE} a month, and a reason for every condition.</h2>
      <p class="lede">One subscription, one monthly report, nothing billed hourly.</p>
      <p class="small muted">Multi-location businesses and accounts needing Local Services Ads
      management are quoted on top of the base subscription. Ad spend is always paid by you,
      directly to Google.</p>
    </div>
    <div>
      <div class="grid grid-2">
        <article class="card">
          <h3 class="h4">{GBP_PRICE}<span class="small muted"> / month</span></h3>
          <p class="small">Everything in the four pillars above: review collection, the profile
          worked weekly, the local-search work on your website, and the social assets.</p>
        </article>
        <article class="card">
          <h3 class="h4">3 months<span class="small muted">, then monthly</span></h3>
          <p class="small">Local ranking takes roughly that long to read honestly. After it,
          month to month — cancel any month with thirty days' notice, no penalty, no exit fee.</p>
        </article>
      </div>
      <article class="card mt-5">
        <h3 class="h4">What you keep if you leave</h3>
        <p class="small">The profile, the reviews, the website changes, the photos and the service
        pages. All of it is in your accounts from day one and none of it comes with us.</p>
      </article>
    </div>
  </div>
</section>

<!-- CASE STUDY FIGURES ARE PLACEHOLDERS. These are named, identifiable clients —
     do not publish a number here that cannot be evidenced from their own
     dashboard. Fill in GBP_CASES and set GBP_CASES_VERIFIED = True. -->
<section class="section" id="results" aria-labelledby="gbp-cases-h">
  <div class="wrap">
    <div class="center mx-auto" style="max-width:760px">
      <span class="eyebrow" style="justify-content:center">Client work</span>
      <h2 class="h2 balance" id="gbp-cases-h">Three businesses, three different reasons they were invisible.</h2>
      <p class="lede mx-auto">Same programme, same four pillars — but what was broken was different
      every time, which is why the audit comes before the subscription.</p>
    </div>
    <div class="grid grid-3 mt-7">{cases}</div>{pending}
  </div>
</section>

<section class="section section--bone" id="faq">
  <div class="wrap">
    <div class="center mx-auto" style="max-width:720px">
      <span class="eyebrow" style="justify-content:center">Questions</span>
      <h2 class="h2 balance">What owners ask before they start.</h2>
    </div>
    <div class="mt-7">{faq_block(GBP_FAQS)}</div>
  </div>
</section>

{cta_band("Find out where you rank before you spend anything.",
          "Send us your Google Business Profile and we will tell you where you currently show up "
          "across your service area, what is holding the profile back, and whether this programme "
          "can move it. If it cannot, we will say so.",
          cta_href="#map-pack", cta="Check my visibility")}
"""

    schema = {"@context": "https://schema.org", "@graph": [
        crumb_schema(trail),
        {"@type": "WebPage", "@id": f"{url}#webpage", "url": url,
         "name": "Google Business Profile Optimization | Forward Framework",
         "description": (f"Organic Google Business Profile optimization for US service businesses. "
                         f"Reviews, profile management, local website work and social assets from "
                         f"{GBP_PRICE} a month. No ad spend required."),
         "isPartOf": {"@id": f"{SITE}/#website"}, "about": {"@id": f"{SITE}/#organization"},
         "inLanguage": "en-US", "dateModified": TODAY,
         "mainEntity": {"@id": f"{url}#faq"},
         "speakable": {"@type": "SpeakableSpecification",
                       "cssSelector": [".answer", ".faq-body"]}},
        {"@type": "Service", "@id": f"{url}#service",
         "name": "Google Business Profile Optimization",
         "alternateName": "Local map pack visibility programme",
         "serviceType": "Local search optimization",
         "description": ("Monthly programme that ranks service-based businesses in the Google map "
                         "pack organically: automated review collection, active Google Business "
                         "Profile management, local search optimization of the website, and social "
                         "media assets. Google Local Services Ads management available as an "
                         "add-on."),
         "provider": {"@id": f"{SITE}/#organization"},
         "areaServed": {"@type": "Country", "name": "United States"},
         "audience": {"@type": "BusinessAudience",
                      "audienceType": "Service-based businesses in the United States"},
         "url": url,
         # Priced deliberately. The rest of the site withholds pricing behind
         # SHOW_PRICING; this programme is sold on its number, so it carries one.
         "offers": {"@type": "Offer",
                    "price": GBP_PRICE.lstrip("$"),
                    "priceCurrency": "USD",
                    "url": url,
                    "availability": "https://schema.org/InStock",
                    "priceSpecification": {
                        "@type": "UnitPriceSpecification",
                        "price": GBP_PRICE.lstrip("$"),
                        "priceCurrency": "USD",
                        "unitText": "month",
                        "billingDuration": 1,
                        "billingIncrement": 1}}},
        faq_schema(GBP_FAQS, url),
    ]}

    page(path,
         "Google Business Profile Optimization | Forward Framework",
         (f"Rank in the Google map pack without ads. Reviews, profile management, local website "
          f"work and social assets from {GBP_PRICE}/month. US service businesses, 4.5 stars and up."),
         body, schema=schema)


def all_urls():
    urls = [("/", "1.0", "weekly"), ("/services/", "0.9", "monthly")]
    urls += [(f"/services/{s['slug']}.html", "0.9", "monthly") for s in SERVICES]
    urls += [("/results.html", "0.8", "monthly"),
             ("/about.html", "0.7", "monthly"), ("/contact.html", "0.8", "monthly"),
             ("/google-business-optimization.html", "0.9", "monthly"),
             ("/discovery/", "0.6", "monthly")]
    urls += [(f"/discovery/{s['slug']}.html", "0.5", "monthly") for s in SERVICES]
    urls += [
             ("/privacy.html", "0.2", "yearly"), ("/terms.html", "0.2", "yearly")]
    return urls


def render_meta_files():
    # robots.txt — explicitly welcome AI crawlers (GEO/AEO requirement)
    robots = f"""# Forward Framework — robots.txt
#
# Everything is allowed on purpose. Two families of crawler matter now:
# training crawlers (GPTBot, ClaudeBot, Google-Extended, CCBot) which feed
# model weights, and retrieval crawlers (OAI-SearchBot, Claude-SearchBot,
# PerplexityBot, ChatGPT-User) which fetch pages to answer a live question.
# Blocking the first group also costs citations from the second on several
# platforms, and being quoted is the entire point of this site.
#
# Traditional search crawlers
User-agent: Googlebot
Allow: /

User-agent: Bingbot
Allow: /

User-agent: DuckDuckBot
Allow: /

# AI / answer-engine crawlers — explicitly allowed so we can be cited
User-agent: GPTBot
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: Claude-Web
Allow: /

User-agent: Claude-SearchBot
Allow: /

User-agent: Claude-User
Allow: /

User-agent: anthropic-ai
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Perplexity-User
Allow: /

User-agent: Google-Extended
Allow: /

User-agent: Applebot
Allow: /

User-agent: Applebot-Extended
Allow: /

User-agent: Amazonbot
Allow: /

User-agent: Bytespider
Allow: /

User-agent: CCBot
Allow: /

User-agent: meta-externalagent
Allow: /

User-agent: Meta-ExternalAgent
Allow: /

User-agent: FacebookBot
Allow: /

User-agent: YouBot
Allow: /

User-agent: iaskspider
Allow: /

User-agent: cohere-ai
Allow: /

User-agent: Diffbot
Allow: /

User-agent: Timpibot
Allow: /

# Everyone else
User-agent: *
Allow: /
Disallow: /thank-you.html

Sitemap: {SITE}/sitemap.xml
"""
    open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8").write(robots)
    print("  wrote robots.txt")

    entries = "".join(
        f"""  <url>
    <loc>{SITE}{u}</loc>
    <lastmod>{TODAY}</lastmod>
    <changefreq>{freq}</changefreq>
    <priority>{pri}</priority>
  </url>
""" for u, pri, freq in all_urls())
    sitemap = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{entries}</urlset>
"""
    open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write(sitemap)
    print("  wrote sitemap.xml")

    svc_lines = "\n".join(
        f"- [{s['nav']}]({SITE}/services/{s['slug']}.html): {strip_tags(s['answer'])}"
        for s in SERVICES)
    llms = f"""# Forward Framework

> Forward Framework is a United States digital agency that builds websites, AI systems, automations and marketing campaigns as one connected growth engine. Companies hire one accountable team instead of seven separate vendors, and report on a single revenue number.

Forward Framework serves owner-led and mid-market companies across the United States, typically between $1M and $50M in revenue, across home and trade services, professional services, healthcare, ecommerce and B2B. Every service begins with a free, genuinely useful deliverable rather than a sales call, and every engagement is quoted as a fixed price before work starts.

## Services

{svc_lines}

## Key pages

- [Home]({SITE}/): overview, method and the free Growth Plan offer
- [Services]({SITE}/services/): all seven services with their free deliverables
- [Results]({SITE}/results.html): case studies with baselines and methods
- [About]({SITE}/about.html): operating principles and the five-phase method
- [Google Business optimization]({SITE}/google-business-optimization.html): organic map-pack programme for US service businesses, from {GBP_PRICE}/month, no ad spend required
- [Contact]({SITE}/contact.html): request a written Growth Plan in 48 hours
- [Discovery questionnaire]({SITE}/discovery/): the full intake questions we work through, answerable online

## Method — The Forward Framework

1. Frame — establish customer economics and what the funnel does today
2. Focus — rank one priority by dollars per week of delay, then scope and price it
3. Forge — build in visible weekly increments against a single plan
4. Fuel — turn on demand with offline revenue fed back into every platform
5. Forward — compound through monthly tests and quarterly re-forecasts

## Terms of engagement

- Free deliverable before any paid work, no call required to receive it
- Every engagement quoted as a fixed price after that deliverable
- 90-day initial runway on retainers, month to month thereafter
- Clients own all accounts, code, automations, data and documentation
- Media spend paid directly to platforms, never marked up
- Named senior strategist runs the work they scoped

## Contact

- Email: hello@forward-framework.com
- Phone: +1-412-463-2126
- Area served: United States (remote-first)
"""
    open(os.path.join(ROOT, "llms.txt"), "w", encoding="utf-8").write(llms)
    print("  wrote llms.txt")

    manifest = {
        "name": "Forward Framework",
        "short_name": "Forward",
        "description": "Web design, AI consulting, automation and marketing built as one growth engine.",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#0A0A0A",
        "theme_color": "#0A0A0A",
        "icons": [{"src": "/assets/img/favicon.svg", "sizes": "any", "type": "image/svg+xml"}],
    }
    open(os.path.join(ROOT, "site.webmanifest"), "w", encoding="utf-8").write(
        json.dumps(manifest, indent=2))
    print("  wrote site.webmanifest")


# --------------------------------------------------------------------------
def refresh_index_dates():
    """index.html is hand-authored, so its JSON-LD dateModified would otherwise
    freeze on the day it was written while every generated page moves with the
    build. Freshness is a real retrieval signal for both search and AI answers,
    and a homepage claiming it has not changed since launch is simply wrong.

    Only dateModified moves. datePublished is history and stays put.
    """
    path = os.path.join(ROOT, "index.html")
    src = open(path, encoding="utf-8").read()
    new = re.sub(r'("dateModified":\s*")\d{4}-\d{2}-\d{2}(")', rf'\g<1>{TODAY}\g<2>', src)
    if new != src:
        open(path, "w", encoding="utf-8").write(new)
        print(f"  refreshed index.html dateModified -> {TODAY}")
    return new


def main():
    print("Building Forward Framework…")
    refresh_index_dates()
    for s in SERVICES:
        render_service(s)
    render_services_index()
    if SHOW_PRICING:
        render_pricing()
    render_results()
    render_about()
    render_contact()
    render_google_business()
    render_discovery()
    for s in SERVICES:
        render_service_discovery(s)
    render_thank_you()
    render_404()
    render_privacy()
    render_terms()
    render_meta_files()
    print("Done.")


if __name__ == "__main__":
    main()
