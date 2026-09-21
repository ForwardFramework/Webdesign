"""Single source of truth for Burleson Welding And Fabrication LLC.

Everything the site says about the business lives here so the copy, the
navigation, the sitemap and the structured data can never drift apart.
"""

# --------------------------------------------------------------- business
SITE_URL = "https://burlesonweldingpgh.com"   # <- swap for the live domain
NAME = "Burleson Welding And Fabrication LLC"
SHORT_NAME = "Burleson Welding &amp; Fabrication"
PLAIN_SHORT = "Burleson Welding & Fabrication"
TAGLINE = "You Dream It, We Build It"
OWNER = "David Burleson"
FOUNDED = "2017"          # earliest public customer recommendation

PHONE_DISPLAY = "(412) 512-1718"
PHONE_TEL = "+14125121718"
EMAIL = "burlesonweldingandfabrication@gmail.com"

STREET = "88 Linshaw Ave."
CITY = "Pittsburgh"
REGION = "PA"
REGION_LONG = "Pennsylvania"
POSTAL = "15205"
COUNTRY = "US"
# Approximate centroid of the 15205 service base — verify against Google
# Business Profile before launch.
LAT = "40.4423"
LON = "-80.0574"

FACEBOOK = "https://www.facebook.com/Burlesonwelding"

# ---------------------------------------------------------------- icons
ICONS = {
    "railing": '<path d="M3 4v16M21 4v16M3 8h18M3 16h18M9 8v12M15 8v12"/>',
    "cnc": '<path d="m12 3 1.9 4.6L18.5 9.5l-4.6 1.9L12 16l-1.9-4.6L5.5 9.5l4.6-1.9Z"/>'
           '<path d="m19 14.5.75 1.75L21.5 17l-1.75.75L19 19.5l-.75-1.75L16.5 17l1.75-.75Z"/>',
    "truck": '<path d="M14 17V6a1 1 0 0 0-1-1H3a1 1 0 0 0-1 1v10a1 1 0 0 0 1 1h1"/>'
             '<path d="M14 9h4l3 3.2V16a1 1 0 0 1-1 1h-1"/>'
             '<circle cx="7" cy="17" r="2"/><circle cx="17" cy="17" r="2"/><path d="M9 17h6"/>',
    "wrench": '<path d="M14.6 6.3a1 1 0 0 0 0 1.4l1.7 1.7a1 1 0 0 0 1.4 0l3.8-3.8a6 6 0 0 1-7.9 7.9l-6.9 6.9a2.1 2.1 0 1 1-3-3l6.9-6.9a6 6 0 0 1 7.9-7.9Z"/>',
    "hammer": '<path d="m15 12-8.5 8.5a2.1 2.1 0 1 1-3-3L12 9"/>'
              '<path d="M17.6 15 22 10.6"/>'
              '<path d="M20.9 11.7 19.7 10.5a3.2 3.2 0 0 1-.9-2.3v-.8L16 4.6A5.6 5.6 0 0 0 12.1 3H9l.9.8A6.2 6.2 0 0 1 12 8.4V10l2 2h2.5l2.3 1.9"/>',
    "phone": '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2 4.2 2 2 0 0 1 4 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8.1 9.9a16 16 0 0 0 6 6l1.3-1.1a2 2 0 0 1 2.1-.5c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2Z"/>',
    "mail": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m2.5 6 9.5 7 9.5-7"/>',
    "pin": '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/>',
    "check": '<path d="m20 6-11 11-5-5"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "chev": '<path d="m6 9 6 6 6-6"/>',
    "menu": '<path d="M3 6h18M3 12h18M3 18h18"/>',
    "thumb": '<path d="M7 11v9H4a1 1 0 0 1-1-1v-7a1 1 0 0 1 1-1Z"/>'
             '<path d="M7 11l4.2-8.1a2 2 0 0 1 3.7 1.3L14 9h4.9a2 2 0 0 1 2 2.4l-1.4 7A2 2 0 0 1 17.5 20H7"/>',
    "facebook": '<path d="M17 2h-3a5 5 0 0 0-5 5v3H6v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3Z"/>',
    "spark": '<path d="M12 2v5M12 17v5M4.2 4.2l3.6 3.6M16.2 16.2l3.6 3.6M2 12h5M17 12h5M4.2 19.8l3.6-3.6M16.2 7.8l3.6-3.6"/>',
    "shield": '<path d="M12 22s8-3.5 8-9.5V5.5l-8-3-8 3v7C4 18.5 12 22 12 22Z"/><path d="m9 12 2 2 4-4"/>',
    "ruler": '<path d="M3.5 13.4 13.4 3.5a1.6 1.6 0 0 1 2.3 0l4.8 4.8a1.6 1.6 0 0 1 0 2.3l-9.9 9.9a1.6 1.6 0 0 1-2.3 0l-4.8-4.8a1.6 1.6 0 0 1 0-2.3Z"/><path d="m8 10 2 2M11 7l2 2M14.5 10.5l2 2M5 13l2 2"/>',
}


def icon(name, cls=""):
    """Inline SVG — no icon-font download, no layout shift."""
    c = ' class="%s"' % cls if cls else ""
    return ('<svg%s viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" '
            'aria-hidden="true">%s</svg>' % (c, ICONS[name]))


# -------------------------------------------------------------- services
SERVICES = [
    {
        "slug": "railings",
        "seo_title": 'Custom Steel Railings Pittsburgh PA | Burleson Welding',
        "nav": "Railings",
        "title": "Custom Steel Railings",
        "h1": "Custom Steel Railings in Pittsburgh",
        "icon": "railing",
        "teaser": "Porch rails, stoop rails, interior stair rails and balcony guards — "
                  "built to fit your opening, welded on site and finished in place.",
        "meta": 'Custom indoor and outdoor steel railings in Pittsburgh, PA. Porch, stoop, stair and balcony rails welded on site and painted in place. Call (412) 512-1718.',
        "keywords": "custom railings, handrail, porch railing, stair railing, iron railing",
    },
    {
        "slug": "cnc-plasma-art",
        "seo_title": 'CNC Metal Artwork &amp; Signs | Pittsburgh, PA',
        "nav": "CNC Artwork &amp; Signs",
        "title": "CNC Plasma Artwork &amp; Metal Signs",
        "h1": "CNC Metal Artwork &amp; Signs",
        "icon": "cnc",
        "teaser": "CNC plasma-cut panels, monograms, business signs and decorative screens "
                  "cut from your artwork or ours.",
        "meta": 'CNC plasma-cut metal artwork, signs and panels made in Pittsburgh, PA. Monograms, house numbers, business signage and screens. Call (412) 512-1718.',
        "keywords": "CNC plasma cutting, metal signs, metal wall art, decorative panels",
    },
    {
        "slug": "mobile-welding",
        "seo_title": 'Mobile Welding Pittsburgh PA | Burleson Welding',
        "nav": "Mobile Welding",
        "title": "Mobile Welding Service",
        "h1": "Mobile Welding in Pittsburgh &amp; Allegheny County",
        "icon": "truck",
        "teaser": "The truck comes to you with the machines, the steel and the grinder — "
                  "for jobs that cannot be unbolted and carried to a shop.",
        "meta": 'Mobile welding in Pittsburgh, PA. On-site welding for railings, gates, structural steel, trailers and equipment. Call (412) 512-1718.',
        "keywords": "mobile welding, on-site welding, portable welder, welder near me",
    },
    {
        "slug": "welding-repairs",
        "seo_title": 'Welding Repairs &amp; Structural Steel | Pittsburgh PA',
        "nav": "Welding Repairs",
        "title": "Welding Repairs &amp; Structural Work",
        "h1": "Welding Repairs &amp; Structural Steel",
        "icon": "wrench",
        "teaser": "Cracked frames, rusted rail feet, sagging beams, broken gates and bent "
                  "equipment — repaired properly instead of replaced.",
        "meta": 'Welding repairs in Pittsburgh, PA. Structural steel posts and beams, railing repair, trailer and equipment frames, gates and fences. Call (412) 512-1718.',
        "keywords": "welding repair, structural welding, steel post, trailer repair",
    },
    {
        "slug": "custom-fabrication",
        "seo_title": 'Custom Metal Fabrication | Pittsburgh, PA',
        "nav": "Custom Fabrication",
        "title": "Custom Metal Fabrication",
        "h1": "Custom Metal Fabrication",
        "icon": "hammer",
        "teaser": "Gates, security doors, table bases, fire pits, brackets, frames — "
                  "one-off steel built from a sketch, a photo or a drawing.",
        "meta": 'Custom metal fabrication in Pittsburgh, PA. Gates, security doors, furniture frames, brackets and fire pits built from your sketch. Call (412) 512-1718.',
        "keywords": "custom metal fabrication, steel fabrication, custom gates, metal work",
    },
]

SERVICE_BY_SLUG = {s["slug"]: s for s in SERVICES}


# ---------------------------------------------------------- service area
PRIMARY_AREA = "Pittsburgh"

NEIGHBORHOODS = [
    "Crafton Heights", "West End", "Sheraden", "Elliott", "Esplen", "Duquesne Heights",
    "Mount Washington", "Brookline", "Beechview", "Banksville", "Bon Air",
    "South Side", "Squirrel Hill", "Shadyside", "Point Breeze", "Greenfield",
    "Lawrenceville", "Bloomfield", "Highland Park", "North Side", "Brighton Heights",
    "Observatory Hill", "Stanton Heights", "Regent Square", "Hazelwood", "Overbrook",
]

SUBURBS = [
    "Crafton", "Ingram", "Carnegie", "Green Tree", "Rosslyn Farms", "Thornburg",
    "Robinson Township", "Kennedy Township", "McKees Rocks", "Stowe Township",
    "Moon Township", "Coraopolis", "Bridgeville", "Heidelberg", "Scott Township",
    "Mt. Lebanon", "Dormont", "Castle Shannon", "Whitehall", "Baldwin",
    "Bethel Park", "Upper St. Clair", "Peters Township", "McMurray", "Canonsburg",
    "Sewickley", "Bellevue", "Avalon", "Ross Township", "Shaler", "McCandless",
    "Wexford", "Cranberry Township", "Penn Hills", "Monroeville", "Wilkinsburg",
    "Swissvale", "Forest Hills", "Plum", "Oakmont", "Verona", "West Mifflin",
    "Munhall", "Homestead", "Pleasant Hills", "Jefferson Hills", "Clairton",
]

COUNTIES = ["Allegheny County", "Washington County", "Beaver County", "Butler County",
            "Westmoreland County"]


# ------------------------------------------------------- customer voices
# Verbatim public recommendations from the company's Facebook page.
# `iso` is None where Facebook displayed the date without a year.
REVIEWS = [
    {
        "name": "Thomas Elder", "date": "February 15", "iso": None,
        "job": "Interior archway gate &amp; side-by-side frame repair",
        "text": "I hired Burleson welding and fabrication for two separate jobs. One was "
                "make a gate for my archway inside my house amazing work great "
                "craftsmanship and two was to fix the crack frame on my side-by-side. He "
                "brought the appropriate materials and reinforce the frame. Highly "
                "recommended.",
    },
    {
        "name": "Chris Mamakos", "date": "February 21, 2025", "iso": "2025-02-21",
        "job": "Load-bearing structural steel posts",
        "text": "Dave is a true professional and a master at his craft. He welded two load "
                "bearing steel posts to the main support to my house. He really went above "
                "and beyond, using materials even higher rated when compared to the "
                "structural plans. Will be working with Burleson Welding &amp; Fabrication "
                "again!",
    },
    {
        "name": "Nikia Ricciuti", "date": "March 7, 2024", "iso": "2024-03-07",
        "job": "Stair railings",
        "text": "We had our stair railings done and these guys did a top notch job! I "
                "couldn&rsquo;t be happier! Thanks so much for all your hard work and design "
                "knowledge!",
    },
    {
        "name": "Joyce Gutkowski", "date": "August 1, 2023", "iso": "2023-08-01",
        "job": "Row-house stoop railing",
        "text": "I asked my neighborhood Facebook page for a recommendation for someone to "
                "replace my railing on my row house stoop. David Burleson came highly "
                "recommended from the group. After meeting with him and getting an "
                "estimate, I looked no further and am extremely happy with the results. "
                "David&rsquo;s crew custom made my railing, installed it, and painted it "
                "onsite.",
    },
    {
        "name": "Rob Walsh", "date": "June 8, 2021", "iso": "2021-06-08",
        "job": "60-foot railing run",
        "text": "Dave put in a monster 60 foot railing for us and we couldn&rsquo;t be "
                "happier with it. By custom welding it on-site he was able to deliver a much "
                "nicer railing for less money than what other contractors were proposing. He "
                "was also expedient with communication and on-time with the job.",
    },
    {
        "name": "Jeffrey Martin", "date": "March 24, 2021", "iso": "2021-03-24",
        "job": "Front porch railings",
        "text": "Dave and his crew did a fantastic job on our new front porch railings! He "
                "collaborated with us on the design and then made it a reality. It was easy "
                "to work with them. They were efficient and very affordable. I highly "
                "recommend Burleson Welding and Fabricating!",
    },
    {
        "name": "Springer Joy", "date": "June 14, 2020", "iso": "2020-06-14",
        "job": "Staircase railing around salvaged balusters",
        "text": "Burleson fabricated a [railing] for my staircase. He designed it around two "
                "salvaged balusters and it turned out great. He was very patient with me and "
                "even came back 4 times to ensure proper fit. I&rsquo;m very satisfied. "
                "Thank you!!",
    },
    {
        "name": "Kristy Berrott", "date": "November 23, 2019", "iso": "2019-11-23",
        "job": "Handrail matched to an existing rail",
        "text": "We had a great experience with Dave. He was very professional and created a "
                "great handrail for our new steps to coordinate with our existing one by the "
                "front door! He even sanded and repainted our old one to match too! I feel "
                "great to finally have a safe entry for my father to visit our home and it "
                "look so nice too! Well done!",
    },
    {
        "name": "Lynn Burnell", "date": "February 16, 2020", "iso": "2020-02-16",
        "job": "Front porch railings, welded on site",
        "text": "They came to my house with all the welding equipment and the metal parts "
                "for railings and put them up on my front porch. They were excellent!",
    },
    {
        "name": "Sarah Hearn", "date": "January 26, 2025", "iso": "2025-01-26",
        "job": "General fabrication",
        "text": "Great work, great price, cleaned up after themselves, true to their word. "
                "Definitely recommend!",
    },
    {
        "name": "Christina Catola Corey", "date": "November 1, 2023", "iso": "2023-11-01",
        "job": "Custom one-off piece",
        "text": "Great work on a custom piece, very responsive and easy to work with.",
    },
    {
        "name": "Valerie Miller Romanovich", "date": "May 22, 2022", "iso": "2022-05-22",
        "job": "Quality metal work",
        "text": "Dave was professional and did quality work. I would recommend his company.",
    },
    {
        "name": "Gail Anderson", "date": "June 7, 2020", "iso": "2020-06-07",
        "job": "Railing repair",
        "text": "I had a railing repaired by David he did a great job would definitely "
                "recommend him also a very nice young man!!",
    },
    {
        "name": "Jimmy Green", "date": "August 14, 2018", "iso": "2018-08-14",
        "job": "Creative custom work",
        "text": "They do a fantastic job and are very creative!",
    },
    {
        "name": "William Durandetto", "date": "December 26, 2017", "iso": "2017-12-26",
        "job": "Five-star recommendation",
        "text": "Five stars.",
    },
]

REVIEW_COUNT = len(REVIEWS)


# ------------------------------------------------------------- galleries
GALLERY = [
    {
        "base": "railing-interior", "w": 699, "h": 524, "widths": (480, 699),
        "alt": "Interior steel stair railing with horizontal bar infill on a "
               "carpeted staircase",
        "caption": "Interior stair railing — horizontal-bar steel guard fabricated and "
                   "fitted to an open staircase.",
    },
    {
        "base": "railing-cnc-panel", "w": 960, "h": 960, "widths": (480, 640, 960),
        "alt": "Tan powder-finished CNC plasma-cut decorative railing panels on a stone "
               "retaining wall",
        "caption": "Exterior guard rail — CNC plasma-cut mid-century pattern panels set in "
                   "a welded steel frame on a retaining wall.",
    },
    {
        "base": "cnc-sun-panels", "w": 1400, "h": 1050, "widths": (480, 640, 960, 1400),
        "alt": "Charcoal grey CNC plasma-cut steel panels with a sunburst pattern standing "
               "in the fabrication shop",
        "caption": "CNC artwork panels — sunburst gate and fence sections cut, framed and "
                   "finished in the shop before install.",
    },
]


# ------------------------------------------------------------------ FAQ
FAQS = [
    {
        "q": "What areas do you serve?",
        "a": "<p>We work throughout Pittsburgh and the surrounding Allegheny County "
             "communities, and we travel into Washington, Beaver, Butler and Westmoreland "
             "counties for larger jobs. The shop is on Linshaw Avenue in Pittsburgh&rsquo;s "
             "15205 ZIP code, so the West End, Crafton, Green Tree, Robinson and the South "
             "Hills are all a short run. If you are not sure whether you are in range, "
             "call <a href=\"tel:+14125121718\">(412) 512-1718</a> and ask.</p>",
    },
    {
        "q": "Do you come to my house, or does the work happen in a shop?",
        "a": "<p>Both, and most jobs use both. Measuring, fitting and final welding happen "
             "at your property so the steel matches the opening you actually have &mdash; "
             "not the one on a drawing. Cutting, CNC work and sub-assembly happen in the "
             "shop where the equipment is. Customers regularly point out that the railing "
             "was custom welded and painted on site.</p>",
    },
    {
        "q": "How much does a custom railing cost?",
        "a": "<p>There is no flat price, because a four-foot stoop rail and a sixty-foot "
             "porch run are not the same job. The cost depends on the total length, the "
             "design and picket spacing, the material, how the rail anchors to your steps, "
             "and how easy the site is to work on. The fastest way to a real number is a "
             "look at the job: send photos and rough measurements through the "
             "<a href=\"/contact/\">contact form</a>, or call for a site visit.</p>",
    },
    {
        "q": "Will my railing meet code?",
        "a": "<p>Yes &mdash; tell us up front if your job has to pass inspection. "
             "Residential guards and handrails in Pennsylvania follow the International "
             "Residential Code, which generally calls for guards at least 36 inches high "
             "where there is a drop of 30 inches or more, and infill close enough that a "
             "4-inch sphere cannot pass through. Commercial work follows the IBC and is "
             "usually 42 inches. We build to the requirement for your application, and we "
             "will tell you before we start if what you have asked for will not pass.</p>",
    },
    {
        "q": "Can you match or repair the railing I already have?",
        "a": "<p>Usually, yes. Matching an existing rail is routine work &mdash; we have "
             "built new handrails to coordinate with an original rail by the front door and "
             "sanded and repainted the old one so the pair matched. Repairs are just as "
             "common: rusted-out feet, cracked welds, loose posts and rails that have been "
             "hit are all repairable, and repairing is normally cheaper than replacing.</p>",
    },
    {
        "q": "Do you paint or finish the metal?",
        "a": "<p>Yes. Steel gets cleaned, primed and painted as part of the job, and on "
             "site work that finishing happens at your property after the final welds are "
             "ground. If you want a specific colour, tell us during the estimate.</p>",
    },
    {
        "q": "What can you cut on the CNC table?",
        "a": "<p>Plasma-cut steel panels, house numbers, monograms, business signs, "
             "decorative screens, gate infill and one-off wall art. Bring a logo, a photo, "
             "a sketch or a pattern you saw and liked &mdash; artwork is converted to a "
             "cut file, cut from sheet, then framed, finished and, if you want, "
             "installed.</p>",
    },
    {
        "q": "Do you take small jobs?",
        "a": "<p>Yes. A single cracked bracket, one bent gate hinge or a two-step "
             "grab rail is worth the call. Small repairs are a large part of the "
             "week&rsquo;s work.</p>",
    },
    {
        "q": "How long will my job take?",
        "a": "<p>Schedule depends on the backlog and on the size of the job, and weather "
             "affects outdoor work. Small repairs are often handled quickly; fabricated "
             "railings and CNC work need shop time before install. You will get a realistic "
             "timeline with your estimate rather than an optimistic one &mdash; being "
             "on time is something customers mention in their reviews.</p>",
    },
    {
        "q": "How do I get an estimate?",
        "a": "<p>Call <a href=\"tel:+14125121718\">(412) 512-1718</a>, email "
             "<a href=\"mailto:burlesonweldingandfabrication@gmail.com\">"
             "burlesonweldingandfabrication@gmail.com</a>, or fill in the "
             "<a href=\"/contact/\">quote form</a>. Photos of the area and a rough "
             "measurement speed things up enormously &mdash; often enough for a ballpark "
             "before anyone drives out.</p>",
    },
]
