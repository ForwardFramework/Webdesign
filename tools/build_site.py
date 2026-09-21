#!/usr/bin/env python3
"""Generate the static Burleson Welding site into burleson-welding/.

Plain HTML out — Netlify publishes the folder directly, no build step needed
on their side. Re-run this script after editing tools/brand.py or this file.

    python3 tools/build_site.py
"""

import os
import re
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import brand as B          # noqa: E402
import layout as L         # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "burleson-welding")
TODAY = date.today().isoformat()
PAGES = []                 # (url, changefreq, priority) for the sitemap


# =====================================================================  helpers
def picture(base, widths, sizes, alt, *, cls="", w=None, h=None, lazy=True,
            ratio=None):
    """<picture> with WebP first and a JPEG fallback, both srcset-ed."""
    webp = ", ".join("/assets/img/%s-%d.webp %dw" % (base, x, x) for x in widths)
    jpg = ", ".join("/assets/img/%s-%d.jpg %dw" % (base, x, x) for x in widths)
    biggest = max(widths)
    attrs = ' class="%s"' % cls if cls else ""
    dims = ""
    if w and h:
        dims = ' width="%d" height="%d"' % (w, h)
    load = ' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high" decoding="async"'
    style = ' style="aspect-ratio:%s"' % ratio if ratio else ""
    return ('<picture>'
            '<source type="image/webp" srcset="%s" sizes="%s">'
            '<img src="/assets/img/%s-%d.jpg" srcset="%s" sizes="%s" alt="%s"%s%s%s%s>'
            '</picture>' % (webp, sizes, base, biggest, jpg, sizes, alt, attrs,
                            dims, load, style))


def service_cards(exclude=None, heading_level="h3"):
    out = []
    for s in B.SERVICES:
        if s["slug"] == exclude:
            continue
        out.append(
            '<article class="card">'
            '<div class="card__icon">%s</div>'
            '<%s><a href="/services/%s/">%s</a></%s>'
            '<p>%s</p>'
            '<span class="card__more">Learn more %s</span>'
            '</article>' % (B.icon(s["icon"]), heading_level, s["slug"], s["title"],
                            heading_level, s["teaser"], B.icon("arrow")))
    return '<div class="grid grid--3">%s</div>' % "".join(out)


def review_cards(reviews):
    out = []
    for r in reviews:
        date_html = ('<time datetime="%s">%s</time>' % (r["iso"], r["date"])
                     if r["iso"] else r["date"])
        out.append(
            '<article class="review">'
            '<span class="review__badge">%s Recommends on Facebook</span>'
            '<blockquote><p>&ldquo;%s&rdquo;</p></blockquote>'
            '<footer><span class="review__name">%s</span>%s &middot; %s</footer>'
            '</article>' % (B.icon("thumb"), r["text"], r["name"], r["job"], date_html))
    return '<div class="reviews">%s</div>' % "".join(out)


def faq_list(faqs):
    out = []
    for f in faqs:
        out.append('<details><summary>%s</summary><div class="faq__body">%s</div></details>'
                   % (f["q"], f["a"]))
    return '<div class="faq">%s</div>' % "".join(out)


def gallery_grid(items=None):
    items = items or B.GALLERY
    out = []
    for g in items:
        thumb = picture(g["base"], g["widths"],
                        "(min-width: 980px) 360px, (min-width: 640px) 45vw, 92vw",
                        g["alt"])
        out.append(
            '<button class="gallery__item" type="button" data-lightbox '
            'data-full="/assets/img/%s-%d.jpg" data-caption="%s">'
            '%s<span class="gallery__cap">%s</span></button>'
            % (g["base"], max(g["widths"]), g["caption"].replace('"', "&quot;"),
               thumb, g["caption"]))
    return '<div class="gallery">%s</div>' % "".join(out)


def checks(items):
    return ('<ul class="checks">%s</ul>'
            % "".join("<li>%s<span>%s</span></li>" % (B.icon("check"), i) for i in items))


def tags(items):
    return '<ul class="tags">%s</ul>' % "".join("<li>%s</li>" % i for i in items)


def write(url, html, changefreq="monthly", priority="0.7", in_sitemap=True):
    rel = url.strip("/")
    path = os.path.join(ROOT, rel, "index.html") if rel else os.path.join(ROOT, "index.html")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(html)
    if in_sitemap:
        PAGES.append((url, changefreq, priority))
    return path


# ========================================================================  HOME
def build_home():
    url = "/"
    title = "Welding &amp; Metal Fabrication Pittsburgh PA | Burleson Welding"
    desc = ("Custom steel railings, CNC artwork and signs, mobile welding and repairs in "
            "Pittsburgh, PA. Family-run, welded on site. Call (412) 512-1718.")

    hero = """<section class="hero">
  <div class="hero__media">{img}</div>
  <div class="wrap hero__inner">
    <p class="eyebrow">Pittsburgh, Pennsylvania &middot; Est. {founded}</p>
    <h1><span class="chrome">Welding &amp; Metal Fabrication</span><br>
        <span class="amber-text">Built To Fit, Welded On Site</span></h1>
    <p class="hero__sub">Railings indoors and out, CNC plasma artwork and signs, mobile
       welding, repairs and fresh builds &mdash; measured at your property, fabricated in
       the shop and finished where it stands.</p>
    <ul class="hero__badges">
      <li>{c} Family owned &amp; operated</li>
      <li>{c} On-site mobile welding</li>
      <li>{c} Custom design, no catalogue parts</li>
      <li>{c} {n} five-star recommendations</li>
    </ul>
    <div class="btn-row">
      <a class="btn btn--primary" href="tel:{tel}">{p} Call {phone}</a>
      <a class="btn btn--ghost" href="/contact/">Request a quote {a}</a>
    </div>
  </div>
</section>""".format(
        img=picture("hero", (800, 1200, 1500),
                    "100vw",
                    "CNC plasma-cut steel panels fabricated by Burleson Welding "
                    "And Fabrication in Pittsburgh",
                    lazy=False),
        founded=B.FOUNDED, c=B.icon("check"), n=B.REVIEW_COUNT,
        tel=B.PHONE_TEL, phone=B.PHONE_DISPLAY, p=B.icon("phone"), a=B.icon("arrow"))

    trust = """<section class="trust">
  <div class="wrap">
    <div class="trust__grid">
      <div class="trust__item"><span class="trust__num">{n}</span><span class="trust__label">5-star recommendations</span></div>
      <div class="trust__item"><span class="trust__num">{yrs}+</span><span class="trust__label">Years serving Pittsburgh</span></div>
      <div class="trust__item"><span class="trust__num">60&nbsp;ft</span><span class="trust__label">Longest single rail run</span></div>
      <div class="trust__item"><span class="trust__num">100%</span><span class="trust__label">Custom, not off the shelf</span></div>
    </div>
  </div>
</section>""".format(n=B.REVIEW_COUNT, yrs=date.today().year - int(B.FOUNDED))

    services = """<section class="section" id="services">
  <div class="wrap">
    <div class="section-head center">
      <p class="eyebrow">What we do</p>
      <h2 class="chrome">Five things we do, and do properly</h2>
      <p class="lede">Every job starts the same way &mdash; a look at what you actually
         have, not a guess from a catalogue. Here is the work that fills the week.</p>
    </div>
    {cards}
    <p class="center" style="margin-top:2rem">
      <a class="btn btn--ghost" href="/services/">See all services {a}</a>
    </p>
  </div>
</section>""".format(cards=service_cards(), a=B.icon("arrow"))

    why = """<section class="section section--alt">
  <div class="wrap split">
    <div class="split__media">{img}</div>
    <div>
      <p class="eyebrow">Why on-site welding matters</p>
      <h2 class="chrome">Your steps aren&rsquo;t square. Your railing shouldn&rsquo;t pretend they are.</h2>
      <p>Pre-made railing comes in fixed lengths and fixed angles. Pittsburgh houses
         don&rsquo;t. Century-old stoops settle, treads wear unevenly and porch posts lean a
         degree or two you will never notice until a rail is bolted against them.</p>
      <p>We measure the opening you have, build to it, and do the final welding in place so
         the rail follows the steps instead of fighting them. Then it gets ground, primed
         and painted where it stands. One customer put it plainly: custom welding on site
         delivered <strong>a much nicer railing for less money</strong> than the
         contractors quoting pre-fab sections.</p>
      {checks}
      <a class="btn btn--primary" href="/services/mobile-welding/">How mobile welding works {a}</a>
    </div>
  </div>
</section>""".format(
        img=picture("railing-cnc-panel", (480, 640, 960),
                    "(min-width: 900px) 48vw, 92vw",
                    "CNC plasma-cut decorative railing panels installed on an exterior "
                    "retaining wall in Pittsburgh", w=960, h=960),
        checks=checks([
            "Measured on site, so the rail matches the actual rise and run",
            "Final welds done in place &mdash; no gaps packed with filler",
            "Ground, primed and painted at your property",
            "Built to the height and infill spacing your job has to meet",
        ]), a=B.icon("arrow"))

    process = """<section class="section">
  <div class="wrap">
    <div class="section-head center">
      <p class="eyebrow">How it goes</p>
      <h2 class="chrome">From phone call to finished steel</h2>
    </div>
    <ol class="steps">
      <li><h3>Talk it through</h3><p>Call or send photos with a rough measurement. Most
          jobs can be ballparked before anyone drives out.</p></li>
      <li><h3>Look &amp; measure</h3><p>We come out, measure the real opening and talk
          through design, material and finish, then quote it.</p></li>
      <li><h3>Cut &amp; build</h3><p>Steel is cut, CNC work is run and sections are
          assembled in the shop where the equipment lives.</p></li>
      <li><h3>Install &amp; finish</h3><p>Final welding, grinding and painting happen at
          your property. We clean up after ourselves.</p></li>
    </ol>
  </div>
</section>"""

    gallery = """<section class="section section--alt">
  <div class="wrap">
    <div class="section-head center">
      <p class="eyebrow">Recent work</p>
      <h2 class="chrome">Steel we&rsquo;ve put in the ground</h2>
      <p class="lede">A few recent jobs. Plenty more &mdash; including work in progress
         and shots from the shop &mdash; go up on the Facebook page.</p>
    </div>
    {grid}
    <p class="center" style="margin-top:2rem">
      <a class="btn btn--ghost" href="/gallery/">Open the gallery {a}</a>
    </p>
  </div>
</section>""".format(grid=gallery_grid(), a=B.icon("arrow"))

    reviews = """<section class="section">
  <div class="wrap">
    <div class="section-head center">
      <p class="eyebrow">What customers say</p>
      <h2 class="chrome">{n} recommendations, not one complaint</h2>
      <p class="lede">Every public review on the company Facebook page is a
         recommendation. These are a few of them, quoted as written.</p>
    </div>
    {cards}
    <p class="center" style="margin-top:2rem">
      <a class="btn btn--ghost" href="/reviews/">Read all {n} reviews {a}</a>
    </p>
  </div>
</section>""".format(n=B.REVIEW_COUNT, cards=review_cards(B.REVIEWS[:6]), a=B.icon("arrow"))

    areas = """<section class="section section--alt">
  <div class="wrap">
    <div class="section-head">
      <p class="eyebrow">Where we work</p>
      <h2 class="chrome">Serving Pittsburgh and Allegheny County</h2>
      <p class="lede">The shop sits at {street} in Pittsburgh&rsquo;s 15205, so the West
         End, Crafton, Green Tree, Robinson and the South Hills are a short run &mdash; and
         the truck travels well beyond that for bigger jobs.</p>
    </div>
    <ul class="areas">{items}</ul>
    <p style="margin-top:1.8rem"><a class="btn btn--ghost" href="/service-areas/">Full service area {a}</a></p>
  </div>
</section>""".format(
        street=B.STREET,
        items="".join("<li>%s</li>" % a for a in
                      (["Pittsburgh"] + B.SUBURBS[:23])),
        a=B.icon("arrow"))

    faq = """<section class="section">
  <div class="wrap-narrow">
    <div class="section-head center">
      <p class="eyebrow">Straight answers</p>
      <h2 class="chrome">Common questions</h2>
    </div>
    {faqs}
    <p class="center" style="margin-top:2rem">
      <a class="btn btn--ghost" href="/faq/">All questions answered {a}</a>
    </p>
  </div>
</section>""".format(faqs=faq_list(B.FAQS[:5]), a=B.icon("arrow"))

    extra = [L.faq_node(B.FAQS[:5])]
    html = (L.head(url, title, desc,
                   keywords="welding Pittsburgh, metal fabrication Pittsburgh, custom "
                            "railings Pittsburgh, mobile welding, CNC plasma cutting")
            + L.graph(url, title, desc, extra=extra)
            + L.header("/") + hero + trust + services + why + process + gallery
            + reviews + areas + faq + L.cta_band() + L.footer())
    write(url, html, "weekly", "1.0")


# ====================================================================  SERVICES
SERVICE_BODY = {
"railings": {
  "intro": """<p>A railing is the one piece of metal on a house that everybody touches.
     It has to be the right height, it has to be anchored into something solid, and it has
     to still look right in ten years. That is what we build &mdash; indoor and out, from a
     two-step grab rail at a back door to a sixty-foot run across a porch.</p>
     <p>Nothing is pulled from a catalogue. Your steps get measured, the design gets drawn
     around them, and the final welds happen in place so the rail follows the stairs
     instead of hovering over them.</p>""",
  "tags": ["Porch &amp; stoop railings", "Interior stair rails", "Balcony guards",
           "Handrails", "ADA-style grab rails", "Deck railings", "Fence &amp; gate rails",
           "Cable &amp; horizontal-bar infill", "Picket rails", "Wall-mounted rails"],
  "sections": [
    ("Outdoor railings that survive a Pittsburgh winter",
     """<p>Outdoor rail lives a hard life here &mdash; freeze-thaw, road salt tracked up the
     steps, and standing water at every post foot. Most failed railings we are called out
     to look at did not fail in the middle; they failed where the post meets the concrete.</p>
     <p>So that is where the attention goes. Post feet get built to shed water rather than
     hold it, anchors go into sound concrete or stone, and the whole assembly gets cleaned,
     primed and painted after the final welds are ground &mdash; not before, where the heat
     would burn the coating straight back off.</p>
     <p>Typical outdoor work: front stoop rails on row houses, full porch runs, deck and
     balcony guards, basement stairwell rails, retaining-wall guards and garden fencing
     with matching gates.</p>"""),
    ("Interior stair railings and balcony guards",
     """<p>Inside, the railing is furniture as much as it is safety equipment. Horizontal
     bar infill opens up a stairwell and keeps sightlines through a room. Traditional
     pickets suit an older house. Panels cut on the CNC table turn the guard itself into
     the feature.</p>
     <p>Interior work gets fabricated in sections in the shop, carried in, and fitted with
     the minimum of welding indoors &mdash; then finished to whatever you want: flat black,
     satin clear over bare steel, a colour matched to the trim, or a hammered texture.</p>
     <p>We are happy to build around something you already own. One staircase rail here was
     designed around two salvaged balusters the owner wanted to keep, and it took four trips
     back to get the fit exactly right.</p>"""),
    ("Matching, extending and repairing existing rail",
     """<p>If you have a rail you like and need more of it, or one that has rusted at the
     base, replacing the whole thing is often the wrong answer. We regularly match new steel
     to an existing rail, and refinish the old one at the same time so the pair looks like it
     was always one job.</p>
     <p>See <a href="/services/welding-repairs/">welding repairs</a> for railings that are
     cracked, loose, bent or rusted through.</p>"""),
    ("Heights, spacing and passing inspection",
     """<p>Tell us at the estimate if your job has to pass an inspection, because it changes
     the design. As a rule of thumb for residential work under the International Residential
     Code that Pennsylvania follows: guards are required where there is a drop of 30 inches
     or more, guard height is generally 36 inches, and infill has to be tight enough that a
     4-inch sphere will not pass through it. Graspable handrails on stairs have their own
     height and profile rules. Commercial work under the IBC is usually 42 inches.</p>
     <p>We build to the requirement for your application &mdash; and if the design you have
     in mind will not pass, you will hear that before the steel is cut, not after.</p>"""),
  ],
  "faqs": [0, 3, 4, 2, 5],
},

"cnc-plasma-art": {
  "intro": """<p>A CNC plasma table turns a drawing into cut steel. That makes it the
     cheapest way to get something genuinely one-of-a-kind: a monogram over a fireplace, a
     business sign that will not fade, house numbers that match the railing, or decorative
     panels that turn a plain guard rail into the best-looking thing on the street.</p>
     <p>Bring a logo, a photo, a sketch on a napkin or a pattern you saw somewhere. It gets
     converted into a cut file, cut from sheet steel, then deburred, framed, finished and
     &mdash; if it belongs on a wall, a post or a gate &mdash; installed.</p>""",
  "tags": ["Metal wall art", "Business signs", "House numbers", "Monograms &amp; names",
           "Decorative railing panels", "Privacy screens", "Gate infill", "Fire pit panels",
           "Address plaques", "Logos cut from steel", "Memorial signs", "Shop &amp; farm signs"],
  "sections": [
    ("Signs that outlive vinyl",
     """<p>A printed sign fades, peels and looks tired inside three seasons on a
     Pittsburgh street. Steel does not. A plasma-cut sign is the sign &mdash; the letters
     are the material, so there is no film to lift and no print to wash out.</p>
     <p>Common asks: storefront and shop signage, contractor yard signs, farm and property
     entrance signs, business logos cut and mounted on standoffs, and interior signage for
     bars, garages and offices.</p>"""),
    ("Decorative panels and privacy screens",
     """<p>Panels are where CNC work earns its keep. The same cut pattern can go into a
     guard rail, a gate, a fence section, a stair balustrade, a fire pit surround or a
     free-standing privacy screen &mdash; so a house can carry one motif all the way
     through, inside and out.</p>
     <p>Patterns run from mid-century geometrics through botanical and sunburst motifs to
     something built specifically around your house. Panels are cut, framed in welded steel
     and finished before install, so what arrives on site is a finished assembly rather
     than a pile of parts.</p>"""),
    ("What happens to your artwork",
     """<p>Artwork has to become a closed-path cut file before it can be cut, and not every
     image survives that translation unchanged &mdash; very fine detail, thin unsupported
     strands and floating centres (think the middle of a letter O) need small tweaks so the
     piece holds together as one part. That work happens up front and you see the plan
     before anything is cut.</p>
     <p>Steel thickness, overall size, finish and mounting method all get decided at the
     same time, because a sign going on a brick wall and a panel going into a gate frame
     want different answers.</p>"""),
  ],
  "faqs": [6, 2, 9],
},

"mobile-welding": {
  "intro": """<p>Some things cannot come to a shop. A porch railing is attached to a
     porch. A structural post is holding up a house. A gate is hung on a post set in
     concrete, and a piece of equipment that has broken a frame is not going anywhere
     under its own power.</p>
     <p>So the shop comes to you: machines, steel, grinders, cutting gear and the extension
     of a truck bed. Customers describe it as showing up with all the welding equipment and
     the metal parts and putting the railing up the same visit &mdash; which is exactly the
     idea.</p>""",
  "tags": ["On-site railing install", "Structural post &amp; beam welding",
           "Gate &amp; fence repair", "Trailer repair", "Equipment frame repair",
           "Emergency weld repair", "Basement &amp; crawlspace work",
           "Farm &amp; property repairs", "Commercial &amp; rental property work"],
  "sections": [
    ("What mobile welding is good for",
     """<p>Anything bolted down, buried, load-bearing or too heavy to move. The regular
     list: railings and handrails fitted and welded in place, structural steel posts and
     beams welded to existing supports, gates rehung and straightened, fence sections
     repaired, trailer frames and hitches, truck and equipment brackets, dumpster and
     enclosure gates for commercial property, and fabrication work in basements and
     crawlspaces where nothing can be carried out whole.</p>"""),
    ("Fitted on site, not adjusted on site",
     """<p>There is a real difference between welding on site and simply assembling on
     site. Pre-fab sections get forced into an opening they do not match; the gaps get
     hidden. Welding on site means the steel is cut to the measurement in front of us, so
     the rail follows the actual rise of your steps and the gate hangs plumb on the post you
     actually have.</p>
     <p>It usually costs less, too, because the fit-up time that would have gone into
     making a factory part work is spent building the right part instead.</p>"""),
    ("Structural work",
     """<p>Load-bearing work gets treated as load-bearing work. Posts welded into a main
     support carry the house, so material is specified for the load rather than for what
     happens to be on the rack &mdash; on one job the steel used was rated higher than the
     structural plans called for.</p>
     <p>If your job comes with an engineer&rsquo;s drawing, bring it to the estimate.</p>"""),
    ("Coverage and call-outs",
     """<p>Pittsburgh and the surrounding Allegheny County communities are covered as a
     matter of course, and we travel further for bigger jobs &mdash; see the
     <a href="/service-areas/">service area</a> for the full list. For anything urgent, call
     <a href="tel:%s">%s</a> rather than emailing; the phone gets answered faster.</p>"""
     % (B.PHONE_TEL, B.PHONE_DISPLAY)),
  ],
  "faqs": [1, 0, 7, 9],
},

"welding-repairs": {
  "intro": """<p>Most metal that breaks is worth fixing. A cracked frame, a rusted rail
     foot, a snapped bracket or a gate that has been reversed into does not usually need
     replacing &mdash; it needs somebody to cut out the failed section, put sound steel in,
     and weld it properly.</p>
     <p>Repairs are a large part of every week here, and no job is too small to be worth the
     call.</p>""",
  "tags": ["Railing repair", "Structural steel posts", "Beam reinforcement",
           "Trailer &amp; hitch repair", "Equipment frame repair", "Gate &amp; hinge repair",
           "Fence repair", "Rust-out repair", "Crack repair", "Bracket fabrication",
           "Stair stringer repair", "Column repair"],
  "sections": [
    ("Structural repairs",
     """<p>Posts, beams, columns, lintels and stair stringers &mdash; the steel that is
     actually holding something up. This work gets specified for the load it carries, and we
     would rather over-build it than meet the minimum. A homeowner here had two load-bearing
     steel posts welded into the main support of the house using material rated above what
     the structural plans specified, because the difference in cost was small and the
     difference in margin was not.</p>
     <p>Bring any drawings or engineer&rsquo;s notes to the estimate.</p>"""),
    ("Railing and ironwork repair",
     """<p>The classic Pittsburgh repair: a porch rail that has rusted through at the base
     where water sat against the concrete for forty years. The fix is to cut back to sound
     metal, fabricate and weld in new feet or a new lower section, then grind, prime and
     paint.</p>
     <p>Also routine: loose posts re-anchored, cracked welds re-run, bent sections
     straightened or replaced, missing pickets matched, and old rail sanded and repainted so
     a repair does not stand out against the rest.</p>"""),
    ("Trailers, equipment and vehicles",
     """<p>Cracked trailer frames, broken hitches and couplers, ramp and gate repairs,
     bent tongues, mower decks, plow frames, ATV and side-by-side frames, and brackets that
     have vibrated themselves apart. Where a frame has cracked, the crack gets stopped and
     the area reinforced rather than simply filled &mdash; a bead over a crack is a repair
     that comes back.</p>"""),
    ("Fresh builds, too",
     """<p>Repair work and new work come out of the same shop. If what you have is past
     saving, or you want something better than what was there, see
     <a href="/services/custom-fabrication/">custom fabrication</a> and
     <a href="/services/railings/">railings</a>.</p>"""),
  ],
  "faqs": [4, 7, 2, 0],
},

"custom-fabrication": {
  "intro": """<p>This is the catch-all, and it is the most interesting part of the job:
     the things nobody sells. A gate for an archway inside a house. A security door that
     does not look like a security door. A table base built to a specific height. A
     bracket that has to fit between two things that were never meant to meet.</p>
     <p>Bring a sketch, a photo, a screenshot or a dimension scribbled on an envelope. If it
     can be cut, bent and welded from steel, it can be built.</p>""",
  "tags": ["Custom gates", "Security doors &amp; window guards", "Fire pits",
           "Table &amp; furniture bases", "Shelving &amp; brackets", "Frames &amp; stands",
           "Planters", "Fireplace screens", "Truck &amp; trailer accessories",
           "Machine guards", "Handrail brackets", "Shop fixtures"],
  "sections": [
    ("Design help is part of the job",
     """<p>Most people arrive with a rough idea rather than a drawing, and that is fine
     &mdash; working out the design is part of the work. Customers mention the design
     knowledge and the back-and-forth as much as the welding: an idea gets collaborated on,
     then made real.</p>
     <p>Practical things get decided in the same conversation: what thickness the steel
     needs to be, how it mounts, how it will be finished, whether it wants to come apart
     for moving, and where the compromises are between the look you want and the budget you
     have.</p>"""),
    ("Gates, doors and security",
     """<p>Driveway and garden gates, pedestrian gates, interior gates for archways and
     stair tops, security doors, basement hatches and window guards. Gate work is fussy
     &mdash; hinge placement, drop rods, latch reach and how the gate behaves when the post
     moves a little in frost all get thought about before anything is welded.</p>
     <p>Pair a gate with a <a href="/services/cnc-plasma-art/">CNC-cut infill panel</a> and
     it becomes the feature of the property rather than just the way in.</p>"""),
    ("Around the house and shop",
     """<p>Fire pits, grill surrounds, log holders, fireplace screens, planters, stair
     nosings, shelf brackets, industrial furniture bases, workbench frames, equipment
     stands, machine guards, ramps and racking. Small one-off pieces are welcome &mdash;
     plenty of the best jobs started as somebody&rsquo;s odd idea.</p>"""),
  ],
  "faqs": [2, 7, 9, 0],
},
}


def build_service(s):
    url = "/services/%s/" % s["slug"]
    body = SERVICE_BODY[s["slug"]]
    title = s["seo_title"]
    desc = L._plain(s["meta"])

    sections = "".join('<h2>%s</h2>%s' % (h, b) for h, b in body["sections"])
    faqs = [B.FAQS[i] for i in body["faqs"]]

    hero_img = {
        "railings": ("railing-interior", (480, 699), 699, 524),
        "cnc-plasma-art": ("cnc-sun-panels", (480, 640, 960, 1400), 1400, 1050),
        "mobile-welding": ("railing-cnc-panel", (480, 640, 960), 960, 960),
        "welding-repairs": ("railing-cnc-panel", (480, 640, 960), 960, 960),
        "custom-fabrication": ("cnc-sun-panels", (480, 640, 960, 1400), 1400, 1050),
    }[s["slug"]]

    main = """<section class="section">
  <div class="wrap split">
    <div>
      <p class="eyebrow">{navname}</p>
      <h1>{h1}</h1>
      <p class="lede">{teaser}</p>
      <div class="btn-row" style="margin-top:1.4rem">
        <a class="btn btn--primary" href="tel:{tel}">{p} Call {phone}</a>
        <a class="btn btn--ghost" href="/contact/?service={slug}">Request a quote</a>
      </div>
    </div>
    <div class="split__media">{img}</div>
  </div>
</section>

<section class="section section--alt">
  <div class="wrap-narrow prose">
    {intro}
    {tags}
    {sections}
  </div>
</section>

<section class="section">
  <div class="wrap-narrow">
    <div class="section-head center">
      <p class="eyebrow">Questions</p>
      <h2 class="chrome">About {navlower}</h2>
    </div>
    {faqhtml}
  </div>
</section>

<section class="section section--alt">
  <div class="wrap">
    <div class="section-head center">
      <p class="eyebrow">Also from the shop</p>
      <h2 class="chrome">Other services</h2>
    </div>
    {others}
  </div>
</section>""".format(
        navname=s["nav"], h1=s["h1"], teaser=s["teaser"],
        tel=B.PHONE_TEL, phone=B.PHONE_DISPLAY, p=B.icon("phone"), slug=s["slug"],
        img=picture(hero_img[0], hero_img[1], "(min-width: 900px) 48vw, 92vw",
                    s["title"] + " by Burleson Welding And Fabrication in "
                    "Pittsburgh, Pennsylvania",
                    w=hero_img[2], h=hero_img[3], lazy=False),
        intro=body["intro"], tags=tags(body["tags"]), sections=sections,
        navlower=s["nav"], faqhtml=faq_list(faqs),
        others=service_cards(exclude=s["slug"]))

    service_ld = {
        "@type": "Service",
        "@id": B.SITE_URL + url + "#service",
        "name": L._plain(s["title"]),
        "serviceType": L._plain(s["title"]),
        "description": desc,
        "url": B.SITE_URL + url,
        "provider": {"@id": L.BUSINESS_ID},
        "areaServed": L.area_served(),
        "audience": {"@type": "Audience",
                     "audienceType": "Homeowners, contractors and property managers"},
        "hasOfferCatalog": {
            "@type": "OfferCatalog",
            "name": L._plain(s["title"]) + " options",
            "itemListElement": [
                {"@type": "Offer",
                 "itemOffered": {"@type": "Service", "name": L._plain(t)}}
                for t in body["tags"]
            ],
        },
    }

    trail = [("Services", "/services/"), (s["title"], None)]
    html = (L.head(url, title, desc, keywords=s["keywords"])
            + L.graph(url, title, desc, extra=[service_ld, L.faq_node(faqs)],
                      trail=trail)
            + L.header("/services/")
            + L.crumbs(trail)
            + main + L.cta_band() + L.footer())
    write(url, html, "monthly", "0.9")


def build_services_index():
    url = "/services/"
    title = "Welding &amp; Fabrication Services | Pittsburgh, PA"
    desc = ("Custom railings, CNC plasma artwork and signs, mobile welding, repairs and "
            "custom metal fabrication in Pittsburgh, PA. Call (412) 512-1718.")
    trail = [("Services", None)]

    detail = "".join("""<section class="section{alt}">
  <div class="wrap split{flip}">
    <div class="split__media">{img}</div>
    <div>
      <p class="eyebrow">{n:02d} &mdash; {nav}</p>
      <h2>{h1}</h2>
      <p>{teaser}</p>
      {checks}
      <a class="btn btn--primary" href="/services/{slug}/">{title} {a}</a>
    </div>
  </div>
</section>""".format(
        alt=" section--alt" if i % 2 else "",
        flip=" split--flip" if i % 2 else "",
        n=i + 1, nav=s["nav"], h1=s["h1"], teaser=s["teaser"],
        checks=checks(SERVICE_BODY[s["slug"]]["tags"][:5]),
        slug=s["slug"], title=s["title"], a=B.icon("arrow"),
        img=picture(*{
            "railings": ("railing-interior", (480, 699)),
            "cnc-plasma-art": ("cnc-sun-panels", (480, 640, 960)),
            "mobile-welding": ("railing-cnc-panel", (480, 640, 960)),
            "welding-repairs": ("railing-cnc-panel", (480, 640, 960)),
            "custom-fabrication": ("cnc-sun-panels", (480, 640, 960)),
        }[s["slug"]], sizes="(min-width: 900px) 48vw, 92vw",
            alt=s["title"] + " &mdash; Burleson Welding And Fabrication, Pittsburgh PA"),
    ) for i, s in enumerate(B.SERVICES))

    intro = """<section class="section">
  <div class="wrap">
    <div class="section-head center">
      <p class="eyebrow">Services</p>
      <h1 class="chrome">Welding &amp; metal fabrication services</h1>
      <p class="lede">Five lines of work out of one shop in Pittsburgh&rsquo;s West End.
         Most jobs touch more than one of them &mdash; a gate is fabrication plus CNC plus
         an on-site install &mdash; so start wherever fits and we will sort the rest out on
         the phone.</p>
      <div class="btn-row center" style="justify-content:center;margin-top:1.5rem">
        <a class="btn btn--primary" href="tel:{tel}">{p} Call {phone}</a>
        <a class="btn btn--ghost" href="/contact/">Request a quote</a>
      </div>
    </div>
    {cards}
  </div>
</section>""".format(tel=B.PHONE_TEL, phone=B.PHONE_DISPLAY, p=B.icon("phone"),
                     cards=service_cards(heading_level="h2"))

    item_list = {
        "@type": "ItemList",
        "name": "Services offered by Burleson Welding And Fabrication LLC",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1,
             "name": L._plain(s["title"]),
             "url": "%s/services/%s/" % (B.SITE_URL, s["slug"])}
            for i, s in enumerate(B.SERVICES)
        ],
    }

    html = (L.head(url, title, desc)
            + L.graph(url, title, desc, extra=[item_list], trail=trail,
                      page_type="CollectionPage")
            + L.header("/services/") + L.crumbs(trail)
            + intro + detail + L.cta_band() + L.footer())
    write(url, html, "monthly", "0.9")


def build_gallery():
    url = "/gallery/"
    title = "Project Gallery | Burleson Welding, Pittsburgh PA"
    desc = ("Photos of custom steel railings, CNC plasma-cut panels and metal fabrication "
            "built by Burleson Welding And Fabrication in Pittsburgh, PA.")
    trail = [("Gallery", None)]

    body = """<section class="section">
  <div class="wrap">
    <div class="section-head center">
      <p class="eyebrow">Recent work</p>
      <h1 class="chrome">Project gallery</h1>
      <p class="lede">Railings, CNC-cut panels and shop work from around Pittsburgh. Click
         any photo to see it full size.</p>
    </div>
    {grid}

    <div class="note" style="margin-top:2.5rem">
      <p><strong>More photos, updated regularly.</strong> Work-in-progress shots, shop
         photos and finished installs go up on the
         <a href="{fb}" rel="noopener" target="_blank">Burleson Welding And Fabrication
         Facebook page</a> as jobs are completed.</p>
    </div>
  </div>
</section>

<section class="section section--alt">
  <div class="wrap">
    <div class="section-head center">
      <p class="eyebrow">What you&rsquo;re looking at</p>
      <h2 class="chrome">How these were built</h2>
    </div>
    <div class="grid grid--3">
      <article class="card">
        <div class="card__icon">{i1}</div>
        <h3>Measured on site</h3>
        <p>Every one of these started with a tape measure at the property, not a catalogue
           part number. That is why the fits are tight.</p>
      </article>
      <article class="card">
        <div class="card__icon">{i2}</div>
        <h3>Cut in the shop</h3>
        <p>Plasma cutting, sub-assembly and framing happen where the equipment is, so what
           arrives on site is a finished assembly.</p>
      </article>
      <article class="card">
        <div class="card__icon">{i3}</div>
        <h3>Welded &amp; finished in place</h3>
        <p>Final welds get ground, primed and painted at your property once everything is
           plumb, level and where it belongs.</p>
      </article>
    </div>
    <p class="center" style="margin-top:2rem">
      <a class="btn btn--ghost" href="/services/">See all services {a}</a>
    </p>
  </div>
</section>""".format(grid=gallery_grid(), fb=B.FACEBOOK, i1=B.icon("ruler"),
                     i2=B.icon("cnc"), i3=B.icon("spark"), a=B.icon("arrow"))

    images = [{
        "@type": "ImageObject",
        "contentUrl": "%s/assets/img/%s-%d.jpg" % (B.SITE_URL, g["base"],
                                                   max(g["widths"])),
        "name": L._plain(g["caption"]),
        "description": L._plain(g["alt"]),
        "creator": {"@id": L.BUSINESS_ID},
        "creditText": B.NAME,
        "representativeOfPage": i == 0,
    } for i, g in enumerate(B.GALLERY)]
    gal = {"@type": "ImageGallery",
           "@id": B.SITE_URL + url + "#gallery",
           "name": "Burleson Welding And Fabrication project gallery",
           "associatedMedia": images}

    html = (L.head(url, title, desc)
            + L.graph(url, title, desc, extra=[gal] + images, trail=trail,
                      page_type="CollectionPage")
            + L.header("/gallery/") + L.crumbs(trail)
            + body + L.cta_band() + L.footer())
    write(url, html, "weekly", "0.8")


def build_reviews():
    url = "/reviews/"
    title = "Customer Reviews | Burleson Welding, Pittsburgh PA"
    desc = ("All %d customer recommendations for Burleson Welding And Fabrication LLC in "
            "Pittsburgh, PA &mdash; railings, structural welding, repairs and custom "
            "metal work." % B.REVIEW_COUNT)
    trail = [("Reviews", None)]

    body = """<section class="section">
  <div class="wrap">
    <div class="section-head center">
      <p class="eyebrow">Customer reviews</p>
      <h1 class="chrome">{n} recommendations from Pittsburgh customers</h1>
      <p class="lede">Every review below is a public recommendation from the company&rsquo;s
         Facebook page, quoted as it was written. There are no negative reviews to leave
         out.</p>
    </div>

    <div class="rating-summary">
      <span class="rating-summary__big">5.0</span>
      <div>
        <p style="margin:0"><strong>{n} of {n} customers recommend Burleson Welding And
           Fabrication.</strong></p>
        <p style="margin:0;font-size:.92rem;color:var(--steel-500)">Facebook recommendations
           are a yes-or-no rating; all {n} public recommendations are positive, from
           {first} to {last}. <a href="{fb}" rel="noopener" target="_blank">Verify on
           Facebook</a>.</p>
      </div>
    </div>

    {cards}
  </div>
</section>

<section class="section section--alt">
  <div class="wrap-narrow center">
    <p class="eyebrow" style="justify-content:center">Your turn</p>
    <h2 class="chrome">Worked with us?</h2>
    <p class="lede">Recommendations on Facebook are how most of our customers found us in
       the first place. If we built something for you, a few words there makes a real
       difference to a small shop.</p>
    <div class="btn-row" style="justify-content:center">
      <a class="btn btn--primary" href="{fb}" rel="noopener" target="_blank">{fbi} Leave a recommendation</a>
      <a class="btn btn--ghost" href="/gallery/">See the work {a}</a>
    </div>
  </div>
</section>""".format(n=B.REVIEW_COUNT, fb=B.FACEBOOK, fbi=B.icon("facebook"),
                     first="2017", last="2025", cards=review_cards(B.REVIEWS),
                     a=B.icon("arrow"))

    html = (L.head(url, title, desc)
            + L.graph(url, title, desc, extra=L.review_nodes(), trail=trail,
                      page_type="CollectionPage")
            + L.header("/reviews/") + L.crumbs(trail)
            + body + L.cta_band() + L.footer())
    write(url, html, "monthly", "0.8")


def build_service_areas():
    url = "/service-areas/"
    title = "Service Area | Welding in Pittsburgh &amp; Allegheny County"
    desc = ("Mobile welding and metal fabrication across Pittsburgh and Allegheny County "
            "&mdash; Crafton, Green Tree, Robinson, Mt. Lebanon, Carnegie and more.")
    trail = [("Service areas", None)]

    body = """<section class="section">
  <div class="wrap">
    <div class="section-head">
      <p class="eyebrow">Where we work</p>
      <h1 class="chrome">Welding &amp; fabrication across Pittsburgh and Allegheny County</h1>
      <p class="lede">The shop is at {street}, {city}, {region} {postal} &mdash; in the West
         End, a few minutes from the Parkway West. That puts most of Allegheny County within
         easy reach, and the truck travels further for larger jobs.</p>
      <div class="btn-row" style="margin-top:1.4rem">
        <a class="btn btn--primary" href="tel:{tel}">{p} Call {phone}</a>
        <a class="btn btn--ghost" href="/contact/">Check your address</a>
      </div>
    </div>
  </div>
</section>

<section class="section section--alt">
  <div class="wrap">
    <h2>Pittsburgh neighborhoods</h2>
    <p>City work is the bread and butter &mdash; row-house stoop rails, porch runs,
       basement stairwell guards and interior stair railings in houses where nothing is
       square any more.</p>
    <ul class="areas">{hoods}</ul>

    <h2 style="margin-top:3rem">Allegheny County &amp; surrounding boroughs</h2>
    <p>Suburban and township work: deck and balcony guards, driveway gates, fence panels,
       trailer and equipment repair, and structural work on homes and rental property.</p>
    <ul class="areas">{burbs}</ul>

    <h2 style="margin-top:3rem">Counties covered</h2>
    <ul class="areas">{counties}</ul>

    <div class="note" style="margin-top:2.2rem">
      <p><strong>Not on the list?</strong> It is not an exhaustive list &mdash; it is the
         places we go most often. Call <a href="tel:{tel}">{phone}</a> with your address and
         we will tell you straight away whether the job makes sense from here.</p>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head center">
      <p class="eyebrow">Wherever you are</p>
      <h2 class="chrome">Same five services, same standard</h2>
    </div>
    {cards}
  </div>
</section>""".format(
        street=B.STREET, city=B.CITY, region=B.REGION, postal=B.POSTAL,
        tel=B.PHONE_TEL, phone=B.PHONE_DISPLAY, p=B.icon("phone"),
        hoods="".join("<li>%s</li>" % a for a in B.NEIGHBORHOODS),
        burbs="".join("<li>%s</li>" % a for a in B.SUBURBS),
        counties="".join("<li>%s, PA</li>" % a for a in B.COUNTIES),
        cards=service_cards())

    place_list = {
        "@type": "ItemList",
        "name": "Areas served by Burleson Welding And Fabrication LLC",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1,
             "item": {"@type": "Place", "name": n + ", Pennsylvania"}}
            for i, n in enumerate(["Pittsburgh"] + B.SUBURBS)
        ],
    }

    html = (L.head(url, title, desc)
            + L.graph(url, title, desc, extra=[place_list], trail=trail)
            + L.header("/service-areas/") + L.crumbs(trail)
            + body + L.cta_band() + L.footer())
    write(url, html, "monthly", "0.7")


def build_about():
    url = "/about/"
    title = "About Us | Burleson Welding, Pittsburgh PA"
    desc = ("Burleson Welding And Fabrication LLC is a family-run welding and metal "
            "fabrication shop in Pittsburgh, PA, owned by David Burleson. Building since "
            "2017.")
    trail = [("About", None)]

    body = """<section class="section">
  <div class="wrap split">
    <div>
      <p class="eyebrow">About the shop</p>
      <h1 class="chrome">A small Pittsburgh shop that builds what you ask for</h1>
      <p class="lede">&ldquo;{tagline}&rdquo; is on the logo for a reason. Most of what
         leaves here does not exist anywhere else.</p>
    </div>
    <div class="split__media">{img}</div>
  </div>
</section>

<section class="section section--alt">
  <div class="wrap-narrow prose">
    <p>Burleson Welding And Fabrication LLC is a family-run welding and metal fabrication
       business based at {street} in Pittsburgh&rsquo;s West End, owned and run by
       {owner}. The work is what a good small shop should be: railings, CNC plasma artwork
       and signs, mobile welding, repairs and fresh builds &mdash; measured at the property,
       built in the shop, finished where it stands.</p>

    <h2>How the work gets done</h2>
    <p>There is no showroom and no catalogue. A job starts with a look at the actual
       opening, the actual staircase, the actual cracked frame. That matters more in this
       city than in most: Pittsburgh houses are old, the ground moves, and stoops that were
       poured a century ago have settled into shapes no standard part fits.</p>
    <p>So steel gets cut to the measurement in front of us and welded in place. It takes
       longer than bolting together pre-fab sections, and it produces a rail that follows
       your steps instead of hovering over them. More than one customer has pointed out that
       it also came in cheaper than the pre-fab quotes they were holding.</p>

    <h2>What customers keep saying</h2>
    <p>Reading through {n} public recommendations, the same handful of things come up
       again and again &mdash; and they are worth more than anything we could claim here:</p>
    {checks}
    <p><a href="/reviews/">Read all {n} reviews &rarr;</a></p>

    <h2>Doing it right rather than fast</h2>
    <p>When a homeowner needed two load-bearing steel posts welded into the main support
       of their house, the material used was rated higher than the structural plans called
       for. When a staircase rail had to be designed around two salvaged balusters the owner
       wanted to keep, it took four trips back to get the fit exactly right. When somebody
       needed a new handrail that coordinated with the original one by the front door, the
       old rail got sanded and repainted so the pair matched.</p>
    <p>None of that is remarkable. It is just what the job is.</p>

    <h2>Get in touch</h2>
    <p>Call <a href="tel:{tel}">{phone}</a>, email
       <a href="mailto:{email}">{email}</a>, or use the
       <a href="/contact/">quote form</a>. Photos and a rough measurement get you an answer
       faster than anything else.</p>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head center">
      <p class="eyebrow">The work</p>
      <h2 class="chrome">What comes out of the shop</h2>
    </div>
    {cards}
  </div>
</section>""".format(
        tagline=B.TAGLINE, street=B.STREET, owner=B.OWNER, n=B.REVIEW_COUNT,
        tel=B.PHONE_TEL, phone=B.PHONE_DISPLAY, email=B.EMAIL, cards=service_cards(),
        img=picture("cnc-sun-panels", (480, 640, 960), "(min-width: 900px) 48vw, 92vw",
                    "CNC plasma-cut steel gate panels in the Burleson Welding And "
                    "Fabrication shop in Pittsburgh", w=960, h=720, lazy=False),
        checks=checks([
            "&ldquo;Great craftsmanship&rdquo; &mdash; and a willingness to take on the odd job",
            "Design help, not just welding &mdash; ideas get collaborated on",
            "Shows up when they said they would, and communicates in between",
            "Cleans up afterwards &mdash; customers mention this unprompted",
            "Fair pricing, often under pre-fab quotes for better work",
        ]))

    person = {
        "@type": "Person",
        "@id": B.SITE_URL + "/#owner",
        "name": B.OWNER,
        "jobTitle": "Owner and welder",
        "worksFor": {"@id": L.BUSINESS_ID},
        "knowsAbout": ["Welding", "Metal fabrication", "Ornamental ironwork",
                       "Structural steel"],
    }

    html = (L.head(url, title, desc)
            + L.graph(url, title, desc, extra=[person], trail=trail, page_type="AboutPage")
            + L.header("/about/") + L.crumbs(trail)
            + body + L.cta_band() + L.footer())
    write(url, html, "yearly", "0.6")


def build_faq():
    url = "/faq/"
    title = "Welding &amp; Railing FAQ | Pittsburgh, PA"
    desc = ("Answers about custom railings, mobile welding, CNC metal artwork, repairs, "
            "pricing, railing code requirements and service areas in Pittsburgh, PA.")
    trail = [("FAQ", None)]

    body = """<section class="section">
  <div class="wrap-narrow">
    <div class="section-head center">
      <p class="eyebrow">Straight answers</p>
      <h1 class="chrome">Frequently asked questions</h1>
      <p class="lede">Everything people ask on the phone before they book a job. If your
         question is not here, call <a href="tel:{tel}">{phone}</a> &mdash; it gets
         answered faster than email.</p>
    </div>
    {faqs}

    <div class="note" style="margin-top:2.5rem">
      <p><strong>Still not sure?</strong> Send a photo of the area with a rough measurement
         through the <a href="/contact/">quote form</a>. Most jobs can be ballparked from a
         picture before anybody drives out.</p>
    </div>
  </div>
</section>""".format(tel=B.PHONE_TEL, phone=B.PHONE_DISPLAY, faqs=faq_list(B.FAQS))

    # the page node IS the FAQPage — one FAQ node per page, never two
    html = (L.head(url, title, desc)
            + L.graph(url, title, desc, trail=trail, page_type="FAQPage",
                      page_extra={"mainEntity": L.faq_node(B.FAQS)["mainEntity"]})
            + L.header("/faq/") + L.crumbs(trail)
            + body + L.cta_band() + L.footer())
    write(url, html, "monthly", "0.7")


def build_contact():
    url = "/contact/"
    title = "Contact &amp; Quote | Burleson Welding, Pittsburgh PA"
    desc = ("Get a quote from Burleson Welding And Fabrication LLC in Pittsburgh, PA. "
            "Call (412) 512-1718 or send photos and measurements through the form.")
    trail = [("Contact", None)]

    options = "".join('<option value="%s">%s</option>' % (s["slug"], s["title"])
                      for s in B.SERVICES)

    body = """<section class="section">
  <div class="wrap split">
    <div>
      <p class="eyebrow">Get in touch</p>
      <h1 class="chrome">Tell us what you need built</h1>
      <p class="lede">The fastest route to a real number: a couple of photos of the area
         and a rough measurement. Most jobs can be ballparked from that before anyone drives
         out.</p>

      <ul class="contact-list" style="margin-top:2rem">
        <li>{pi}<div><span class="label">Phone &mdash; fastest</span>
          <a class="value" href="tel:{tel}">{phone}</a></div></li>
        <li>{mi}<div><span class="label">Email</span>
          <a class="value" href="mailto:{email}" style="font-size:1rem;word-break:break-all">{email}</a></div></li>
        <li>{loc}<div><span class="label">Shop</span>
          <a class="value" href="{map}" rel="noopener" target="_blank">{street}<br>{city}, {region} {postal}</a></div></li>
        <li>{fbi}<div><span class="label">Facebook</span>
          <a class="value" href="{fb}" rel="noopener" target="_blank">Burleson Welding And Fabrication LLC</a></div></li>
      </ul>

      <div class="note" style="margin-top:2rem">
        <p>Urgent repair or something structural? Call rather than emailing &mdash; the
           phone gets picked up on the job site.</p>
      </div>
    </div>

    <div>
      <div class="card" style="padding:clamp(1.4rem,1rem+2vw,2.4rem)">
        <h2 style="font-size:var(--step-2)">Request a quote</h2>
        <p style="color:var(--steel-400)">Fields marked <span class="req">*</span> are
           required. You will get a reply as soon as we are off the tools.</p>

        <form class="form" name="quote" method="POST" action="/thank-you/"
              data-netlify="true" netlify-honeypot="bot-field">
          <input type="hidden" name="form-name" value="quote">
          <p class="hp">
            <label>Leave this field empty if you are human:
              <input name="bot-field" tabindex="-1" autocomplete="off"></label>
          </p>

          <div class="form__row">
            <div class="field">
              <label for="name">Name <span class="req">*</span></label>
              <input id="name" name="name" type="text" autocomplete="name" required>
            </div>
            <div class="field">
              <label for="phone">Phone <span class="req">*</span></label>
              <input id="phone" name="phone" type="tel" autocomplete="tel" required>
            </div>
          </div>

          <div class="form__row">
            <div class="field">
              <label for="email">Email</label>
              <input id="email" name="email" type="email" autocomplete="email">
            </div>
            <div class="field">
              <label for="location">Town or ZIP <span class="req">*</span></label>
              <input id="location" name="location" type="text" autocomplete="postal-code"
                     placeholder="e.g. Crafton, 15205" required>
            </div>
          </div>

          <div class="field">
            <label for="service">What do you need?</label>
            <select id="service" name="service">
              <option value="">Choose a service&hellip;</option>
              {options}
              <option value="other">Something else / not sure</option>
            </select>
          </div>

          <div class="field">
            <label for="message">Details <span class="req">*</span></label>
            <textarea id="message" name="message" required
              placeholder="What is it, roughly how big, indoor or outdoor, and when do you need it? Measurements help a lot."></textarea>
            <span class="field__hint">Got photos? Email them to {email} and mention your
              name &mdash; it speeds up the estimate more than anything else.</span>
          </div>

          <button class="btn btn--primary btn--block" type="submit">Send my request {a}</button>
          <p style="font-size:.82rem;color:var(--steel-500);margin:0">Your details are used
             only to quote and schedule your job. Nothing is sold or shared.</p>
        </form>
      </div>
    </div>
  </div>
</section>

<section class="section section--alt">
  <div class="wrap">
    <div class="section-head center">
      <p class="eyebrow">Before you call</p>
      <h2 class="chrome">Quick answers</h2>
    </div>
    <div class="wrap-narrow" style="padding:0">{faqs}</div>
  </div>
</section>""".format(
        pi=B.icon("phone"), mi=B.icon("mail"), loc=B.icon("pin"), fbi=B.icon("facebook"),
        tel=B.PHONE_TEL, phone=B.PHONE_DISPLAY, email=B.EMAIL, fb=B.FACEBOOK,
        street=B.STREET, city=B.CITY, region=B.REGION, postal=B.POSTAL,
        map="https://www.google.com/maps/search/?api=1&amp;query=88+Linshaw+Ave+Pittsburgh+PA+15205",
        options=options, a=B.icon("arrow"),
        faqs=faq_list([B.FAQS[i] for i in (0, 2, 9, 1)]))

    contact_ld = {
        "@type": "ContactPage",
        "@id": B.SITE_URL + url + "#contactpage",
        "url": B.SITE_URL + url,
        "mainEntity": {"@id": L.BUSINESS_ID},
    }

    html = (L.head(url, title, desc)
            + L.graph(url, title, desc,
                      extra=[contact_ld, L.faq_node([B.FAQS[i] for i in (0, 2, 9, 1)])],
                      trail=trail)
            + L.header("/contact/") + L.crumbs(trail)
            + body + L.cta_band(
                title="Prefer to just talk it through?",
                text="Call the shop and describe what you are looking at. No form, no "
                     "waiting for a reply.")
            + L.footer())
    write(url, html, "yearly", "0.9")


def build_thanks():
    url = "/thank-you/"
    title = "Thanks &mdash; your request is in | Burleson Welding"
    desc = ("Your quote request has been received by Burleson Welding And Fabrication LLC "
            "in Pittsburgh, PA. We will reply as soon as we are off the tools.")
    body = """<section class="section">
  <div class="wrap-narrow center">
    <div class="card__icon" style="margin-inline:auto;width:64px;height:64px">{c}</div>
    <h1 class="chrome">Got it &mdash; thanks</h1>
    <p class="lede">Your request is in. You will get a reply as soon as we are off the
       tools &mdash; usually the same or next working day.</p>
    <div class="note" style="text-align:left;margin-top:2rem">
      <p><strong>Want to speed it up?</strong> Email photos of the area to
         <a href="mailto:{email}">{email}</a> with your name in the subject line. A picture
         and a rough measurement is often all it takes to give you a number.</p>
    </div>
    <div class="btn-row" style="justify-content:center;margin-top:2rem">
      <a class="btn btn--primary" href="tel:{tel}">{p} Call {phone}</a>
      <a class="btn btn--ghost" href="/gallery/">See recent work {a}</a>
    </div>
  </div>
</section>""".format(c=B.icon("check"), email=B.EMAIL, tel=B.PHONE_TEL,
                     phone=B.PHONE_DISPLAY, p=B.icon("phone"), a=B.icon("arrow"))
    html = (L.head(url, title, desc, robots="noindex, follow")
            + L.header("/contact/") + body + L.footer())
    write(url, html, in_sitemap=False)


def build_404():
    url = "/404.html"
    title = "Page not found | Burleson Welding, Pittsburgh PA"
    desc = ("That page does not exist. Find custom railings, CNC metal artwork, mobile "
            "welding, repairs and fabrication from Burleson Welding in Pittsburgh, PA.")
    body = """<section class="section">
  <div class="wrap-narrow center">
    <p class="eyebrow" style="justify-content:center">Error 404</p>
    <h1 class="chrome">That page isn&rsquo;t here</h1>
    <p class="lede">The link may be old, or it may have been mistyped. Here is where
       everything lives:</p>
    <div class="btn-row" style="justify-content:center;margin-bottom:2.5rem">
      <a class="btn btn--primary" href="/">Back to the home page</a>
      <a class="btn btn--ghost" href="tel:{tel}">{p} Call {phone}</a>
    </div>
    {cards}
  </div>
</section>""".format(tel=B.PHONE_TEL, phone=B.PHONE_DISPLAY, p=B.icon("phone"),
                     cards=service_cards())
    html = (L.head(url, title, desc, robots="noindex, follow")
            + L.header("/") + body + L.footer())
    path = os.path.join(ROOT, "404.html")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(html)


# ==================================================================  SEO FILES
def build_sitemap():
    entries = "".join(
        "\n  <url>\n    <loc>%s%s</loc>\n    <lastmod>%s</lastmod>"
        "\n    <changefreq>%s</changefreq>\n    <priority>%s</priority>\n  </url>"
        % (B.SITE_URL, url, TODAY, freq, pri)
        for url, freq, pri in PAGES)
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">%s\n</urlset>\n'
           % entries)
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as fh:
        fh.write(xml)


def build_robots():
    txt = """# robots.txt — Burleson Welding And Fabrication LLC
User-agent: *
Allow: /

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
User-agent: Bingbot
Allow: /

Disallow: /thank-you/

Sitemap: {site}/sitemap.xml
""".format(site=B.SITE_URL)
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as fh:
        fh.write(txt)


def build_llms():
    """llms.txt — a plain-language brief for answer engines (AEO)."""
    services = "\n".join(
        "- [%s](%s/services/%s/): %s"
        % (L._plain(s["title"]), B.SITE_URL, s["slug"], L._plain(s["teaser"]))
        for s in B.SERVICES)
    faqs = "\n\n".join(
        "**%s**\n%s" % (L._plain(f["q"]), re.sub(r"<[^>]+>", "", L._plain(f["a"])).strip())
        for f in B.FAQS)
    txt = """# {name}

> Family-run welding and metal fabrication shop in Pittsburgh, Pennsylvania. Custom indoor
> and outdoor railings, CNC plasma-cut artwork and signs, mobile welding, welding repairs
> and one-off custom fabrication. Operating since {founded}. Motto: "{tagline}".

## Key facts

- **Business name**: {name}
- **Owner**: {owner}
- **Phone**: {phone}
- **Email**: {email}
- **Address**: {street}, {city}, {region} {postal}, USA
- **Website**: {site}
- **Facebook**: {fb}
- **Service area**: Pittsburgh and Allegheny County, PA, plus Washington, Beaver, Butler
  and Westmoreland counties for larger jobs.
- **Customer rating**: {n} public Facebook recommendations, all positive, dating from
  2017 to 2025.
- **Distinguishing detail**: railings and structural work are measured, welded and
  painted on site rather than assembled from pre-fabricated sections, which customers
  report produces a better fit at a lower price than pre-fab quotes.

## Services

{services}

## Pages

- [Home]({site}/)
- [All services]({site}/services/)
- [Project gallery]({site}/gallery/)
- [Customer reviews]({site}/reviews/)
- [Service areas]({site}/service-areas/)
- [About]({site}/about/)
- [FAQ]({site}/faq/)
- [Contact and quote request]({site}/contact/)

## Frequently asked questions

{faqs}
""".format(name=B.NAME, founded=B.FOUNDED, tagline=B.TAGLINE, owner=B.OWNER,
           phone=B.PHONE_DISPLAY, email=B.EMAIL, street=B.STREET, city=B.CITY,
           region=B.REGION, postal=B.POSTAL, site=B.SITE_URL, fb=B.FACEBOOK,
           n=B.REVIEW_COUNT, services=services, faqs=faqs)
    with open(os.path.join(ROOT, "llms.txt"), "w", encoding="utf-8") as fh:
        fh.write(txt)


def build_manifest():
    data = {
        "name": B.NAME,
        "short_name": "Burleson Welding",
        "description": "Custom welding and metal fabrication in Pittsburgh, PA.",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#0a0b0c",
        "theme_color": "#0a0b0c",
        "icons": [
            {"src": "/assets/img/icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "/assets/img/icon-512.png", "sizes": "512x512", "type": "image/png"},
            {"src": "/assets/img/icon-maskable-512.png", "sizes": "512x512",
             "type": "image/png", "purpose": "maskable"},
        ],
    }
    import json as _json
    with open(os.path.join(ROOT, "site.webmanifest"), "w", encoding="utf-8") as fh:
        fh.write(_json.dumps(data, indent=2) + "\n")


# =======================================================================  MAIN
def main():
    build_home()
    build_services_index()
    for s in B.SERVICES:
        build_service(s)
    build_gallery()
    build_reviews()
    build_service_areas()
    build_about()
    build_faq()
    build_contact()
    build_thanks()
    build_404()

    build_sitemap()
    build_robots()
    build_llms()
    build_manifest()

    print("Built %d pages into %s" % (len(PAGES) + 2, ROOT))
    for url, _, _ in PAGES:
        print("  ", url)


if __name__ == "__main__":
    main()
