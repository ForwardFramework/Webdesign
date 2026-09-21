# -*- coding: utf-8 -*-
"""Single source of truth for everything on the site.

Edit this file (not the generated HTML), then run:

    python3 tools/build.py
"""

# ---------------------------------------------------------------------------
# Business details (NAP — keep identical to Google Business Profile, Facebook,
# Yelp and every other listing; inconsistent NAP data hurts local ranking).
# ---------------------------------------------------------------------------
BUSINESS = {
    "name": "Fullers Renovations & Contracting",
    "short_name": "Fullers Renovations",
    "legal_name": "Fullers Renovations & Contracting",
    "tagline": "Kitchens, baths, tile, decks and patios done right",
    "phone_display": "(352) 587-1376",
    "phone_e164": "+13525871376",
    "email": "fullersreno1224@gmail.com",
    "city": "Pittsburgh",
    "region": "PA",
    "region_name": "Pennsylvania",
    "postal_code": "15201",
    "country": "US",
    # Service-area business: no walk-in showroom, so no street address is
    # published. Add "street" here if you want the full address in the schema.
    "street": "",
    "latitude": 40.4406,
    "longitude": -79.9959,
    "service_radius_m": 64000,  # ~40 miles
    "founded": "2005",
    "years_experience": "20",
    "price_range": "$$",
    "facebook": "https://www.facebook.com/profile.php?id=100093136222283",
    "hours": [
        {"days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "open": "07:00", "close": "18:00"},
        {"days": ["Saturday"], "open": "08:00", "close": "14:00"},
    ],
    "hours_display": [
        ("Monday – Friday", "7:00 AM – 6:00 PM"),
        ("Saturday", "8:00 AM – 2:00 PM"),
        ("Sunday", "Closed (emergency calls answered)"),
    ],
}

# Change this to the live domain before launch, or run:
#   python3 tools/build.py --domain https://your-domain.com
SITE_URL = "https://fullersrenovations.com"

# ---------------------------------------------------------------------------
# Services
# ---------------------------------------------------------------------------
SERVICES = [
    {
        "slug": "kitchen-remodeling",
        "name": "Kitchen Remodeling",
        "nav": "Kitchen Remodeling",
        "icon": "kitchen",
        "blurb": "Full kitchen renovations — cabinets, countertops, backsplash, flooring, lighting and layout changes handled by one crew from demo to final walkthrough.",
        "title": "Kitchen Remodeling in Pittsburgh, PA | Fullers Renovations",
        "description": "Kitchen remodeling in Pittsburgh, PA. Cabinets, countertops, tile backsplash, flooring and layout changes by one crew. Free estimates — (352) 587-1376.",
        "h1": "Kitchen Remodeling in Pittsburgh, PA",
        "lede": "From a cabinet-and-counter refresh to taking a wall down and starting over, we build kitchens that work the way your family actually cooks — on a schedule you can plan around.",
        "intro": [
            "A kitchen remodel touches almost every trade in the house: demolition, framing, plumbing, electrical, drywall, tile, flooring, cabinetry and finish carpentry. When those trades are scheduled by different people, you get the gaps that turn a four-week job into a four-month one. Fullers Renovations & Contracting runs the whole project with one crew and one point of contact, so nothing waits on a subcontractor who never got the call.",
            "We work throughout the Pittsburgh area — city neighborhoods, the Alle-Kiski Valley and the eastern suburbs — on everything from 1920s foursquares with plaster walls and knob-and-tube leftovers to 1990s split-levels that need an island and better light. You get a written scope, a fixed price and a start date before anyone picks up a hammer.",
        ],
        "features": [
            ("Cabinetry and storage", "New cabinet installs, refacing, soft-close upgrades, pantry builds, custom pull-outs and toe-kick drawers, plus trim and crown to finish the run."),
            ("Countertops and backsplash", "Quartz, granite, butcher block and solid surface, templated and installed, with a tile backsplash cut and grouted to match."),
            ("Layout and structural changes", "Removing a wall between the kitchen and dining room, relocating a sink or range, adding an island or peninsula, and the framing and headers that go with it."),
            ("Flooring", "Tile, luxury vinyl plank and hardwood, including subfloor repair and leveling so the new floor stays flat and quiet."),
            ("Lighting and electrical", "Recessed cans, under-cabinet lighting, pendants over an island, dedicated appliance circuits and updated outlets to current code."),
            ("Plumbing and appliances", "Sink and faucet installs, disposal and dishwasher hookups, gas or electric range connections, and relocating supply and drain lines when the layout moves."),
        ],
        "faqs": [
            ("How long does a kitchen remodel take in Pittsburgh?",
             "Most full kitchen remodels take three to six weeks on site. A cabinet-and-countertop refresh is usually one to two weeks; a gut renovation with a wall removal, moved plumbing and new flooring runs six to eight weeks. Cabinet lead times — not labor — are the most common cause of delay, so we order them as soon as the layout is approved."),
            ("How much does a kitchen remodel cost?",
             "In the Pittsburgh market, a mid-range kitchen remodel typically lands between $18,000 and $45,000 depending on cabinet grade, countertop material and whether the layout changes. Cosmetic updates — new counters, backsplash, paint and hardware — often come in under $10,000. We give a written, itemized estimate at no charge so you can see exactly where the money goes."),
            ("Can we stay in the house during the remodel?",
             "Yes, almost always. We set up a temporary prep area, seal off the work zone with plastic and zipper doors to keep dust out of the rest of the house, and keep at least one working sink and the refrigerator available wherever possible. We clean up the site at the end of every workday."),
            ("Do you handle permits for kitchen work?",
             "Yes. When a job involves moving plumbing or electrical, structural changes or added circuits, we pull the permits with your municipality and schedule the inspections. Cosmetic work — cabinets, counters, backsplash, flooring — normally does not require a permit."),
            ("Do you install cabinets and countertops we already bought?",
             "We do. Plenty of homeowners buy their own cabinets or appliances and hire us for the installation, plumbing, electrical and finish work. Tell us what you already have on order and we will price the labor and the remaining materials separately."),
        ],
        "related": ["tile-installation", "interior-renovations", "bathroom-remodeling"],
    },
    {
        "slug": "bathroom-remodeling",
        "name": "Bathroom Remodeling",
        "nav": "Bathroom Remodeling",
        "icon": "bath",
        "blurb": "Tub-to-shower conversions, custom tile showers, vanities, flooring and full gut renovations — waterproofed correctly so the work lasts.",
        "title": "Bathroom Remodeling in Pittsburgh, PA | Fullers Renovations",
        "description": "Bathroom remodeling and tub-to-shower conversions in Pittsburgh, PA. Waterproofed tile showers, vanities and flooring. Free estimate — (352) 587-1376.",
        "h1": "Bathroom Remodeling in Pittsburgh, PA",
        "lede": "Tile showers that are waterproofed properly, vanities that fit the room, and a finished bathroom that still looks right in ten years.",
        "intro": [
            "Bathrooms are the least forgiving room in the house. Everything happens in a small footprint, the plumbing is usually older than the fixtures, and a shower that was not waterproofed correctly will find the ceiling below it within a couple of years. We build bathrooms the way they should be built: proper substrate, a real waterproofing membrane, the right slope to the drain, and tile set so the layout lines up where your eye lands.",
            "Whether you want to swap a cramped tub for a walk-in shower, update a powder room, or gut a hall bath down to the studs, you get one crew, a written scope and a firm price.",
        ],
        "features": [
            ("Tub-to-shower conversions", "Removing an old alcove tub and building a curbed or low-threshold walk-in shower with a properly sloped pan, niche and glass."),
            ("Custom tile showers", "Waterproofed backer and membrane systems, sloped mud beds, built-in niches and benches, and tile set to a planned layout — not cut to fit at the end."),
            ("Vanities and fixtures", "Single and double vanities, tops, mirrors, lighting, toilets, tubs and faucets, installed and sealed."),
            ("Flooring", "Porcelain and ceramic tile, luxury vinyl and heated floor systems over a subfloor we have checked and repaired first."),
            ("Plumbing and ventilation", "Relocating supply and drain lines, replacing shower valves, running new vent fans to the exterior so moisture leaves the room."),
            ("Accessibility upgrades", "Curbless showers, grab bar blocking in the walls, comfort-height toilets and wider door openings for aging in place."),
        ],
        "faqs": [
            ("How long does a bathroom remodel take?",
             "A typical full bathroom remodel takes two to three weeks on site. A powder room refresh can be done in three to five days. Tile showers add time because waterproofing, mortar and grout each need to cure before the next step — rushing those stages is what causes leaks later."),
            ("How much does a bathroom remodel cost in Pittsburgh?",
             "Most full bathroom remodels in this area run $9,000 to $25,000. A tub-to-shower conversion with a custom tile shower typically falls between $7,500 and $15,000. Powder rooms and cosmetic updates are usually $3,000 to $6,000. You get an itemized written estimate before any work starts."),
            ("Do you waterproof behind the tile?",
             "Always. We install cement board or a foam backer and a bonded waterproofing membrane over the shower walls and pan, with corners and the curb detailed and sealed. Tile and grout are not waterproof on their own — the membrane behind them is what keeps water out of the framing."),
            ("Can you convert a tub to a walk-in shower in a small bathroom?",
             "Yes. A standard 60-inch tub alcove converts directly into a 60-inch shower without moving a single wall, and it usually makes the room feel larger. If you want a curbless or barrier-free entry, we look at the floor framing first to see whether the pan can be recessed."),
            ("Will you replace the subfloor if it is soft?",
             "If we find rot or flex around a toilet or tub, we cut it out and replace it. Setting tile over a soft or bouncy subfloor guarantees cracked grout lines, so it gets fixed before tile goes down. We tell you what we find and what it costs before we proceed."),
        ],
        "related": ["tile-installation", "kitchen-remodeling", "interior-renovations"],
    },
    {
        "slug": "tile-installation",
        "name": "Tile Installation",
        "nav": "Tile Installation",
        "icon": "tile",
        "blurb": "Floors, showers, backsplashes and entryways — porcelain, ceramic, natural stone and mosaic, set flat, level and laid out to line up.",
        "title": "Tile Installation & Flooring in Pittsburgh, PA | Fullers",
        "description": "Tile installation in Pittsburgh, PA — shower tile, floor tile, backsplashes and natural stone, set over properly prepped substrates. (352) 587-1376.",
        "h1": "Tile Installation in Pittsburgh, PA",
        "lede": "Tile is the one finish where the prep work decides how long it lasts. We do the prep, then set the tile so the layout lands where it should.",
        "intro": [
            "Good tile work is mostly invisible. It is the flat, stiff substrate under the floor, the membrane behind the shower wall, the movement joint at the perimeter and the layout planned so the cuts fall in the corners instead of the middle of the room. Do those right and the tile stays put. Skip them and you get hollow spots, cracked grout and loose tiles inside a couple of winters.",
            "We tile kitchens, bathrooms, mudrooms, basements, entryways, fireplace surrounds and porches all over the Pittsburgh area, in porcelain, ceramic, natural stone, glass mosaic and large-format panels.",
        ],
        "features": [
            ("Shower and tub surrounds", "Waterproofed walls and pans, niches and benches, curbless entries and a layout planned before the first tile goes up."),
            ("Floor tile", "Porcelain and ceramic in any size, including large-format, with uncoupling membranes over concrete or plywood where movement is a risk."),
            ("Backsplashes", "Subway, mosaic, picket and slab backsplashes cut around outlets and under cabinets so the lines stay clean."),
            ("Natural stone", "Marble, travertine, slate and quartzite, set with the right mortar and sealed so it does not stain or spall."),
            ("Heated floors", "Electric radiant mat and cable systems installed under tile, tested before and after the mortar goes down."),
            ("Repairs and regrouting", "Replacing cracked tiles, rebuilding failed shower pans, removing and replacing failed grout and caulk joints."),
        ],
        "faqs": [
            ("How much does tile installation cost per square foot?",
             "In the Pittsburgh area, tile installation labor generally runs $8 to $18 per square foot depending on tile size, pattern and how much prep the substrate needs. Mosaics, herringbone and natural stone sit at the high end; straight-lay porcelain on a sound floor sits at the low end. Material is quoted separately so you can choose the tile yourself."),
            ("Do you tile over existing tile?",
             "Sometimes, but only when the existing tile is fully bonded, flat and the added height will not create a problem at doors, thresholds or the toilet flange. More often we remove it — it is the only way to check what is underneath and to keep the new floor at the right height."),
            ("How long before we can walk on a new tile floor?",
             "Stay off the floor for 24 hours after setting, and wait another 24 hours after grouting before heavy use. Showers need about 72 hours after grout before they are used. We schedule those cure times into the job so you know exactly when the room comes back."),
            ("Why does grout crack, and can you fix it?",
             "Grout cracks when the substrate moves — a bouncy floor, a missing movement joint, or tile set directly over a seam without an uncoupling membrane. We can regrout, but if the underlying cause is movement it will crack again, so we find the cause first and tell you honestly what it takes to fix it properly."),
            ("Can you match tile in a repair?",
             "Often yes, if the tile is still in production or you have spares. Bring us a loose piece and we will try to source a match. If it is discontinued, we can usually pull tile from an inconspicuous area — inside a closet or under an appliance — to patch the visible spot."),
        ],
        "related": ["bathroom-remodeling", "kitchen-remodeling", "interior-renovations"],
    },
    {
        "slug": "decks",
        "name": "Deck Building",
        "nav": "Decks",
        "icon": "deck",
        "blurb": "New decks, rebuilds and repairs in pressure-treated lumber and composite — framed to code, flashed at the ledger and built to hold up to Pittsburgh winters.",
        "title": "Deck Builders in Pittsburgh, PA | New Decks & Repairs",
        "description": "Deck building and deck repair in Pittsburgh, PA. Composite and pressure-treated decks, railings, stairs and rebuilds, framed to code. Free estimate — (352) 587-1376.",
        "h1": "Deck Building & Repair in Pittsburgh, PA",
        "lede": "New builds, tear-off rebuilds and structural repairs — framed properly, flashed at the house and finished so it still feels solid in year fifteen.",
        "intro": [
            "Western Pennsylvania is hard on decks. Freeze-thaw cycles work at the footings, snow load sits on the frame for months, and the ledger board against the house is the single most common failure point on decks built in the 1990s and 2000s. Most of the deck repairs we get called for trace back to a ledger that was never flashed or was fastened with nails instead of structural screws or bolts.",
            "We build new decks and rebuild old ones on properly sized footings below the frost line, with a flashed and correctly fastened ledger, joist spacing matched to the decking material, and railings that pass an inspection because they were built to pass one.",
        ],
        "features": [
            ("New deck construction", "Ground-level, raised and multi-level decks in pressure-treated lumber, cedar or composite, sized and laid out to the yard and the house."),
            ("Composite and PVC decking", "Trex, TimberTech and similar systems installed with hidden fasteners over joists spaced to the manufacturer's spec so the warranty holds."),
            ("Railings and stairs", "Wood, composite, aluminum and cable railing systems, plus stairs and landings built to code rise and run."),
            ("Deck repair and rebuilds", "Replacing rotted joists, boards and posts, correcting unflashed ledgers, adding proper footings and re-decking an existing sound frame."),
            ("Framing and footings", "Concrete footings below the frost line, properly sized beams and posts, joist hangers and hardware rated for treated lumber."),
            ("Finishing touches", "Skirting, built-in benches and planters, privacy walls, pergolas and lighting."),
        ],
        "faqs": [
            ("How much does a new deck cost in Pittsburgh?",
             "A pressure-treated deck generally runs $30 to $50 per square foot installed; composite decking runs $55 to $90 per square foot depending on the system and railing. A 12x16 treated deck with stairs and railing typically lands between $7,000 and $11,000. Height above grade and footing depth affect the price more than square footage alone."),
            ("Do I need a permit to build a deck?",
             "In most Allegheny and Westmoreland County municipalities, yes — decks over a certain height or attached to the house require a building permit and at least a footing inspection. We handle the permit application and meet the inspector on site as part of the job."),
            ("Composite or pressure-treated — which should I choose?",
             "Pressure-treated costs roughly half as much up front but needs cleaning and sealing every couple of years. Composite costs more initially and never needs to be stained; it just gets washed. If you plan to stay in the house more than about eight years, composite usually wins on total cost and hassle."),
            ("Can you repair my deck instead of replacing it?",
             "Often, yes. If the footings, posts and beams are sound, we can replace rotted joists and decking and re-flash the ledger for far less than a full rebuild. We will tell you straight if the frame is too far gone to be worth repairing — putting new boards over bad framing is money wasted."),
            ("How long does it take to build a deck?",
             "Most residential decks take three to seven working days on site once the footings have passed inspection, plus a few days for permits and footing cure time. Weather is the main variable — we do not pour footings into standing water or frozen ground."),
        ],
        "related": ["patios", "interior-renovations", "tile-installation"],
    },
    {
        "slug": "patios",
        "name": "Patios & Hardscapes",
        "nav": "Patios & Hardscapes",
        "icon": "patio",
        "blurb": "Paver and concrete patios, walkways, steps and retaining walls built on a compacted base that keeps them flat instead of sinking.",
        "title": "Patio Installation & Hardscaping in Pittsburgh, PA",
        "description": "Paver and concrete patios, walkways, steps and retaining walls in Pittsburgh, PA. Properly compacted base, graded for drainage. Free estimate — (352) 587-1376.",
        "h1": "Patios & Hardscaping in Pittsburgh, PA",
        "lede": "Paver and concrete patios built on a base that was actually compacted, graded to move water away from the house instead of toward it.",
        "intro": [
            "Nearly every sunken, wavy patio we are asked to fix failed for the same reason: not enough base, or a base that was never compacted in lifts. The pavers were fine. What was under them was not. On our jobs, excavation depth, base material and compaction are the parts of the estimate we do not cut.",
            "We build patios, walkways, steps, sitting walls and retaining walls across the Pittsburgh area, and we grade every one of them to carry water away from your foundation — which matters more here than in most places, given the clay soil and the hillsides.",
        ],
        "features": [
            ("Paver patios", "Concrete paver and natural stone patios on a compacted base with edge restraint and polymeric sand joints."),
            ("Concrete patios and slabs", "Poured, reinforced and finished slabs with control joints cut where the concrete wants to crack anyway."),
            ("Walkways and steps", "Front walks, side paths, paver and block steps, and landings sized for comfortable rise and run."),
            ("Retaining and sitting walls", "Segmental block walls with proper drainage stone, base and geogrid where the height calls for it."),
            ("Drainage and grading", "Positive slope away from the house, downspout extensions, French drains and dry wells where the water has nowhere else to go."),
            ("Fire pits and seating areas", "Built-in block fire pits, sitting walls, pillars and lighting to make the space usable after dark."),
        ],
        "faqs": [
            ("How much does a paver patio cost?",
             "In the Pittsburgh market, paver patios typically run $18 to $32 per square foot installed, depending on paver style, cuts and how much excavation the grade requires. A poured concrete patio is usually $10 to $18 per square foot. Retaining walls, steps and fire pits are priced separately."),
            ("How deep should the base under a patio be?",
             "For a patio on our region's clay soils, we excavate 6 to 10 inches below finished grade and compact crushed stone in lifts, plus a bedding layer of sand or stone dust. Driveways and anything a vehicle touches need more. Skimping here is the single biggest cause of patios that settle and heave."),
            ("Will a new patio cause water problems near my foundation?",
             "It should do the opposite. Every patio we build is pitched away from the house — roughly a quarter inch of fall per foot — and we tie in downspouts or add drainage where needed so the new surface pulls water away from the foundation rather than trapping it against the wall."),
            ("Pavers or poured concrete?",
             "Pavers cost more up front but flex with freeze-thaw movement instead of cracking, and an individual paver can be lifted and reset. Poured concrete costs less and gives a clean, continuous surface, but it will eventually crack somewhere — control joints just decide where. Both work well here when the base is right."),
            ("Can you fix a patio that has already sunk?",
             "Usually. With pavers we can lift the affected section, rebuild and re-compact the base, and reset the same pavers — that repair is far cheaper than a new patio. Sunken or heaved concrete generally needs to be removed and repoured, or lifted by a specialty foam contractor."),
        ],
        "related": ["decks", "interior-renovations", "tile-installation"],
    },
    {
        "slug": "interior-renovations",
        "name": "Interior Renovations",
        "nav": "Interior Renovations",
        "icon": "interior",
        "blurb": "Basement finishing, flooring, drywall, trim and carpentry, doors and whole-room remodels — most of what needs doing inside the house.",
        "title": "Interior Renovations & Remodeling in Pittsburgh, PA",
        "description": "Interior renovation contractor in Pittsburgh, PA. Basement finishing, drywall, flooring, trim carpentry and whole-room remodels. (352) 587-1376.",
        "h1": "Interior Renovations in Pittsburgh, PA",
        "lede": "If it is inside the house and it needs building, patching, replacing or finishing, it is probably something we do.",
        "intro": [
            "Most of our work outside of kitchens and bathrooms falls under one heading: making the rest of the house work better. That is basements turned into living space, walls opened up between cramped rooms, floors replaced, ceilings patched after a leak, trim and doors upgraded, and closets that finally hold what they are supposed to hold.",
            "Because we self-perform carpentry, drywall, flooring, tile and painting, a multi-room project moves as one job rather than five separate contractor visits scheduled a month apart.",
        ],
        "features": [
            ("Basement finishing", "Framing, insulation, moisture management, drywall, egress considerations, flooring, lighting and a finished space that does not smell like a basement."),
            ("Drywall and plaster repair", "Hanging, taping, skim coating and texture matching, plus repairing plaster and lath in older Pittsburgh homes without tearing out the whole wall."),
            ("Flooring", "Hardwood, engineered wood, luxury vinyl plank, laminate and tile, including subfloor repair, leveling and transitions."),
            ("Trim and finish carpentry", "Baseboard, casing, crown molding, chair rail, wainscoting, built-ins, shelving, mantels and stair trim."),
            ("Doors and windows", "Interior door replacement, barn doors, pocket doors, re-casing openings and interior window trim and sills."),
            ("Whole-room remodels", "Bedrooms, living rooms, laundry rooms, mudrooms, home offices and attic conversions handled start to finish."),
        ],
        "faqs": [
            ("What does it cost to finish a basement in Pittsburgh?",
             "Finished basements in this area generally run $35 to $70 per square foot depending on whether you add a bathroom, a wet bar or egress work. A straightforward 700-square-foot finish with framing, insulation, drywall, flooring, lighting and trim usually lands between $28,000 and $45,000. We address moisture and drainage before framing — always."),
            ("Do you do small jobs, or only full renovations?",
             "We do both. Plenty of our work is a single room, a drywall repair, a floor replacement or a door and trim package. If it is a half-day job, say so when you call and we will tell you honestly whether we are the right fit or point you to someone who is."),
            ("Can you match the trim and plaster in an older home?",
             "Usually. Older Pittsburgh homes have profiles you cannot buy off the shelf, so we either source the closest stock match or have a knife made, and we feather plaster repairs into the surrounding wall rather than cutting a patch that telegraphs through the paint."),
            ("Do you remove walls between rooms?",
             "Yes, and the first thing we determine is whether the wall is load bearing. If it is, we size and install a proper header or beam with the right posts and bearing below, pull a permit and have it inspected. Opening a wall is routine work when it is engineered correctly."),
            ("How much disruption should we expect?",
             "We seal off the work area with plastic and zipper doors, run air filtration on dusty phases, cover floors along the path in and out, and clean up at the end of every day. You will hear us, but you should not be finding drywall dust in the next room."),
        ],
        "related": ["kitchen-remodeling", "interior-painting", "bathroom-remodeling"],
    },
    {
        "slug": "interior-painting",
        "name": "Interior Painting",
        "nav": "Interior Painting",
        "icon": "paint",
        "blurb": "Walls, ceilings, trim and cabinets prepped properly, cut in clean and rolled with quality paint — with your house protected and left clean each night.",
        "title": "Interior Painting in Pittsburgh, PA | Fullers Renovations",
        "description": "Interior painting in Pittsburgh, PA. Walls, ceilings, trim, doors and cabinets with full prep and protection. Neat crews — (352) 587-1376.",
        "h1": "Interior Painting in Pittsburgh, PA",
        "lede": "The paint is the easy part. The prep, the protection and the clean lines are what make the difference — and what our customers keep mentioning.",
        "intro": [
            "A paint job is judged on the details: whether the nail holes and cracks were filled, whether the trim lines are sharp, whether the second coat actually went on, and whether your furniture and floors came through untouched. We prep first, protect everything, and leave the house clean at the end of every day.",
            "We paint whole interiors, single rooms, ceilings, trim packages, doors and cabinets, and we can fold painting into a larger renovation so the room is finished in one pass instead of waiting on another contractor.",
        ],
        "features": [
            ("Walls and ceilings", "Patching, caulking, priming where needed and two finish coats cut in clean at every edge."),
            ("Trim, doors and railings", "Baseboard, casing, crown, doors and stair parts sanded, filled and finished in a durable enamel."),
            ("Cabinet painting", "Degreasing, sanding, priming and spraying kitchen and bath cabinets for a hard, factory-like finish at a fraction of replacement cost."),
            ("Drywall and plaster prep", "Repairing cracks, holes, water damage and failed tape before any paint goes on, so the repair does not show through."),
            ("Color consultation", "Help narrowing down sheens and colors, including sample areas on your own walls in your own light."),
            ("Protection and cleanup", "Floors covered, furniture moved and wrapped, edges taped, and a full cleanup at the end of each day."),
        ],
        "faqs": [
            ("How much does it cost to paint a room?",
             "A standard 12x12 bedroom with walls only typically runs $450 to $800 in the Pittsburgh area, depending on ceiling height, wall condition and how many coats the color change needs. Adding the ceiling, trim and doors raises it. Whole-interior pricing is generally more favorable per room than a single-room job."),
            ("Do you move furniture and cover floors?",
             "Yes. We move what can be moved, center and wrap the rest, and cover floors and any remaining furniture before we open a can. Protection is part of the price, not an add-on."),
            ("How many coats of paint do you apply?",
             "Two finish coats as standard, plus spot or full primer where we are covering repairs, stains, bare drywall or a significant color change. A single coat over a dark color never covers evenly, no matter what the label claims."),
            ("Can you paint kitchen cabinets instead of replacing them?",
             "Yes, and when the boxes are solid it is one of the highest-value updates in the house. We remove the doors and drawers, clean and degrease, sand, prime with a bonding primer and spray a durable enamel. Expect the kitchen to be partly out of service for about a week."),
            ("What kind of paint do you use?",
             "Quality, low-VOC products from the major manufacturers, matched to the room — washable finishes in kitchens, baths and hallways, and hard enamels on trim and doors. If you have a brand or line you prefer, we will use it."),
        ],
        "related": ["interior-renovations", "kitchen-remodeling", "bathroom-remodeling"],
    },
]

SERVICES_BY_SLUG = {s["slug"]: s for s in SERVICES}

# ---------------------------------------------------------------------------
# Service area
# ---------------------------------------------------------------------------
AREAS = [
    "Pittsburgh", "New Kensington", "Lower Burrell", "Arnold", "Plum", "Monroeville",
    "Murrysville", "Penn Hills", "Verona", "Oakmont", "Blawnox", "Sharpsburg",
    "Aspinwall", "Fox Chapel", "Cheswick", "Springdale", "Tarentum", "Brackenridge",
    "Natrona Heights", "Harrison Township", "Creighton", "Vandergrift", "Export",
    "Delmont", "Greensburg", "Irwin", "North Huntingdon", "Wilkinsburg", "Forest Hills",
    "Churchill", "Swissvale", "Edgewood", "Regent Square", "Shaler", "Etna", "Millvale",
    "Ross Township", "McCandless", "Gibsonia", "Allison Park", "Hampton Township",
    "West Mifflin", "Squirrel Hill", "Shadyside", "Lawrenceville", "Bloomfield",
    "Highland Park", "Point Breeze", "Morningside", "Stanton Heights", "Brookline",
    "Mt. Lebanon", "Bethel Park", "Upper St. Clair", "Whitehall", "Baldwin",
]

# Fuller local landing pages
AREA_PAGES = [
    {
        "slug": "pittsburgh",
        "name": "Pittsburgh",
        "title": "Renovation Contractor in Pittsburgh, PA | Fullers Renovations",
        "description": "Kitchen, bathroom, tile, deck, patio and interior renovations across Pittsburgh, PA and the East End. Free written estimates — call (352) 587-1376.",
        "h1": "Renovation Contractor in Pittsburgh, PA",
        "lede": "Kitchens, bathrooms, tile, decks, patios and interior renovations across the City of Pittsburgh and the East End.",
        "intro": [
            "Pittsburgh housing stock is old, and that is mostly a good thing — solid framing, real plaster, hardwood under the carpet. It also means renovations here come with surprises that newer suburbs do not have: knob-and-tube leftovers in the walls, galvanized supply lines, plaster and lath that does not take a modern patch the way drywall does, and kitchens laid out for a 1928 household rather than a 2026 one.",
            "We renovate all over the city — Lawrenceville, Bloomfield, Squirrel Hill, Shadyside, Highland Park, Point Breeze, Morningside, Brookline and the South Hills — and we plan for what old houses do instead of being surprised by it.",
        ],
        "local_points": [
            ("Century-old homes", "Plaster repair, non-standard trim profiles, out-of-square rooms and floors that need leveling before tile or LVP goes down."),
            ("Tight city lots", "Row houses and narrow lots with limited access, street parking and shared walls — we plan material staging and dumpster placement before day one."),
            ("Steep sites", "Hillside properties where deck footings, retaining walls and patio drainage need more engineering than a flat suburban yard."),
            ("City permits", "We pull permits through the City of Pittsburgh and schedule inspections for structural, electrical and plumbing work."),
        ],
        "neighborhoods": [
            "Lawrenceville", "Bloomfield", "Squirrel Hill", "Shadyside", "Highland Park",
            "Point Breeze", "Morningside", "Stanton Heights", "Regent Square", "Greenfield",
            "Brookline", "Mt. Washington", "South Side", "Polish Hill", "Friendship",
            "East Liberty", "Garfield", "Observatory Hill", "Brighton Heights", "Beechview",
        ],
    },
    {
        "slug": "new-kensington",
        "name": "New Kensington",
        "title": "Remodeling Contractor in New Kensington, PA | Fullers",
        "description": "Kitchen, bath, tile, deck and patio contractor serving New Kensington, PA and the Alle-Kiski Valley. Local crew, free written estimates — (352) 587-1376.",
        "h1": "Remodeling Contractor in New Kensington, PA",
        "lede": "Home base for our crews, and where a large share of our work happens — the Alle-Kiski Valley from Arnold to Tarentum.",
        "intro": [
            "New Kensington and the surrounding valley towns are full of mid-century homes on solid bones: brick ranches, capes, two-stories and bungalows from the 1940s through the 1970s. Most of them have never had the kitchen or bathroom touched beyond a fixture swap, and most of them have far more potential than their current layout suggests.",
            "This is our home territory. Being close means faster site visits, quicker punch-list turnaround and no travel surcharge added to the estimate.",
        ],
        "local_points": [
            ("Mid-century homes", "Small, closed-off kitchens that open up dramatically when the right wall comes down, and original bathrooms ready for a full rebuild."),
            ("Hillside yards", "Sloped lots where a raised deck or tiered patio makes the back yard usable for the first time."),
            ("Fast response", "Our crews are based in the valley, so estimates and follow-ups do not have to be scheduled around a long drive."),
            ("Westmoreland permits", "We handle permit applications and inspection scheduling with the municipality the property sits in."),
        ],
        "neighborhoods": [
            "New Kensington", "Arnold", "Lower Burrell", "Upper Burrell", "Parnassus",
            "Tarentum", "Brackenridge", "Natrona Heights", "Creighton", "Cheswick",
            "Springdale", "Harrison Township", "Vandergrift", "Apollo",
        ],
    },
    {
        "slug": "monroeville",
        "name": "Monroeville",
        "title": "Remodeling Contractor in Monroeville, PA | Fullers Renovations",
        "description": "Kitchen, bathroom, tile, deck and patio renovations in Monroeville, PA and the eastern suburbs. Free written estimates — call (352) 587-1376.",
        "h1": "Remodeling Contractor in Monroeville, PA",
        "lede": "Kitchens, baths, decks, patios and basement finishes throughout Monroeville and the eastern suburbs.",
        "intro": [
            "Monroeville grew fast between the 1950s and the 1980s, which means a lot of split-levels, colonials and ranches now hitting the age where the original kitchen, bathrooms and deck all come due at once. The framing is usually sound and the footprints are generous — these houses take well to opening up a kitchen wall or finishing a basement.",
            "We work throughout Monroeville, Plum, Penn Hills, Murrysville, Forest Hills and Churchill on projects from a single bathroom to a whole-floor renovation.",
        ],
        "local_points": [
            ("Split-levels and colonials", "Closed kitchens that open to the dining or family room with a header, and dated hall baths rebuilt from the studs out."),
            ("Aging decks", "1980s and 1990s decks with unflashed ledgers and undersized footings — repaired properly or rebuilt in composite."),
            ("Basement space", "Generous suburban basements finished into family rooms, offices and guest suites, with moisture handled first."),
            ("Municipal permits", "Permits and inspections coordinated with Monroeville and the neighboring boroughs and townships."),
        ],
        "neighborhoods": [
            "Monroeville", "Plum", "Penn Hills", "Murrysville", "Forest Hills", "Churchill",
            "Wilkins Township", "Pitcairn", "Trafford", "Wilmerding", "East Pittsburgh",
            "Turtle Creek", "Export", "Delmont",
        ],
    },
    {
        "slug": "plum",
        "name": "Plum",
        "title": "Remodeling Contractor in Plum, PA | Fullers Renovations",
        "description": "Kitchen, bath, tile, deck and patio contractor serving Plum Borough, PA. Free written estimates and one crew from start to finish — (352) 587-1376.",
        "h1": "Remodeling Contractor in Plum, PA",
        "lede": "Serving Plum Borough, Holiday Park, Renton and Unity — kitchens, baths, decks, patios and interior work.",
        "intro": [
            "Plum sits between the river valley and the eastern suburbs, and its housing reflects both: post-war ranches and capes in the older sections, larger 1970s-through-1990s homes in Holiday Park and the newer plans. Both groups are at the point where kitchens, bathrooms and decks need real work rather than another coat of paint.",
            "We are close enough to Plum that scheduling a site visit is easy, and we handle everything from a single tile shower to a full first-floor renovation.",
        ],
        "local_points": [
            ("Wooded, sloped lots", "Raised decks, multi-level decks and tiered patios built for yards that drop away from the house."),
            ("1970s–1990s homes", "Original oak kitchens updated or replaced, and builder-grade bathrooms rebuilt with proper waterproofing."),
            ("Drainage first", "Clay soil and hillside runoff mean patios and walls get graded and drained before anything decorative goes in."),
            ("Local permitting", "Plum Borough permits pulled and inspections scheduled as part of the project."),
        ],
        "neighborhoods": [
            "Plum Borough", "Holiday Park", "Renton", "Unity", "New Texas", "Logans Ferry",
            "Oakmont", "Verona", "Penn Hills", "Murrysville", "Export",
        ],
    },
    {
        "slug": "lower-burrell",
        "name": "Lower Burrell",
        "title": "Remodeling Contractor in Lower Burrell, PA | Fullers",
        "description": "Kitchen, bathroom, tile, deck and patio renovations in Lower Burrell, PA and Westmoreland County. Free written estimates — (352) 587-1376.",
        "h1": "Remodeling Contractor in Lower Burrell, PA",
        "lede": "Kitchens, bathrooms, tile, decks and patios throughout Lower Burrell and the surrounding Westmoreland County communities.",
        "intro": [
            "Lower Burrell is largely a post-war suburb — ranches, split-levels and two-stories built from the 1950s through the 1970s on decent-sized lots. Kitchens in these homes are typically closed off from the living space, and the original bathrooms are small and tiled to the shoulder. Both respond extremely well to renovation.",
            "It is a short drive from our base, so site visits, estimates and punch-list work happen quickly.",
        ],
        "local_points": [
            ("Post-war ranches", "Opening the kitchen to the living or dining room, adding an island and bringing in light."),
            ("Original bathrooms", "Full gut renovations with waterproofed tile showers, new vanities, ventilation and flooring."),
            ("Outdoor living", "Paver patios, fire pits and decks that turn a big suburban back yard into usable space."),
            ("Straightforward permitting", "We file with Lower Burrell and coordinate inspections so you do not have to."),
        ],
        "neighborhoods": [
            "Lower Burrell", "Upper Burrell", "New Kensington", "Arnold", "Allegheny Township",
            "Vandergrift", "Hyde Park", "West Leechburg", "Leechburg", "Apollo", "Export",
        ],
    },
]

# ---------------------------------------------------------------------------
# Reviews
# ---------------------------------------------------------------------------
REVIEWS = [
    {
        "author": "Anthony Patrick Nolan",
        "source": "Facebook",
        "date": "2026-05-13",
        "date_display": "May 13",
        "rating": 5,
        "service": "Interior Painting",
        "body": "Fullers Renovations & Contracting exceeded our expectations with their interior painting "
                "service. The crew was friendly, professional, and kept everything neat throughout the "
                "project. Their attention to detail and quality workmanship really stood out. Very "
                "reasonable pricing for such excellent results.",
    },
]

# ---------------------------------------------------------------------------
# Site-wide FAQs (home page + answer-engine surface)
# ---------------------------------------------------------------------------
GENERAL_FAQS = [
    ("What areas does Fullers Renovations & Contracting serve?",
     "We serve Pittsburgh and the surrounding communities within roughly 40 miles, including New Kensington, "
     "Lower Burrell, Arnold, Plum, Monroeville, Murrysville, Penn Hills, Oakmont, Verona, Tarentum, "
     "Natrona Heights, Fox Chapel, Shaler, Greensburg and the East End city neighborhoods."),
    ("What services does Fullers Renovations & Contracting offer?",
     "We handle kitchen remodeling, bathroom remodeling, tile installation, deck building and repair, "
     "patios and hardscaping, interior renovations such as basement finishing, drywall, flooring and trim "
     "carpentry, and interior painting."),
    ("Do you give free estimates?",
     "Yes. Estimates are free and come in writing, itemized by scope so you can see what each part of the "
     "job costs. Call (352) 587-1376 or send a message through the site and we will schedule a walkthrough, "
     "usually within a few days."),
    ("How soon can you start?",
     "It depends on the season and the size of the job. Smaller projects — a bathroom, a tile floor, an "
     "interior paint job — can usually start within one to three weeks. Larger kitchen and addition-scale "
     "work is typically scheduled four to eight weeks out, and we will give you a firm start date in writing."),
    ("Do you pull permits?",
     "Yes. When a project involves structural changes, new electrical circuits, moved plumbing or a deck, we "
     "apply for the permit with your municipality and schedule the required inspections as part of the job."),
    ("How do you handle payment?",
     "We take a deposit to schedule the work and order materials, then bill progress payments at agreed "
     "milestones, with the final payment due after your walkthrough and punch list are complete. Everything "
     "is spelled out in the written contract before work begins — no surprise charges."),
    ("Do you clean up at the end of the job?",
     "Every day, not just at the end. Work areas get sealed off from the rest of the house, floors and "
     "furniture get covered, debris goes out daily, and the final clean happens before we ask you to walk "
     "the job. Customers mention it often, and it is deliberate."),
]

# ---------------------------------------------------------------------------
# Why-choose-us points
# ---------------------------------------------------------------------------
DIFFERENTIATORS = [
    ("One crew, start to finish",
     "The same people who demo your kitchen install the cabinets and set the tile. No handoffs between five "
     "subcontractors, no week-long gaps waiting for someone else's schedule to clear."),
    ("Written, itemized pricing",
     "You get a written scope and a fixed price before anything starts, broken out by phase, so you know "
     "what you are paying for and what is not included."),
    ("We respect the house",
     "Dust barriers, floor protection, furniture covered, and the site cleaned at the end of every day. "
     "You should be able to live in the rest of the house while we work."),
    ("Prep work is not optional",
     "Waterproofing behind tile, compacted base under pavers, flashed deck ledgers, repaired subfloors. "
     "The parts you never see are the parts that decide whether the work lasts."),
    ("Straight answers",
     "If a repair is smarter than a replacement, we will say so. If we are not the right contractor for "
     "the job, we will tell you that too."),
    ("Local and reachable",
     "We are based in the Pittsburgh area, we answer the phone, and we come back to fix punch-list items "
     "without being chased."),
]

PROCESS = [
    ("Call or send a message",
     "Tell us what you are thinking about. We will ask a few questions to make sure we are the right fit "
     "before anyone drives out."),
    ("On-site walkthrough",
     "We measure, look at what is behind the finishes where we can, talk through options and materials, and "
     "flag anything likely to turn into a surprise."),
    ("Written estimate",
     "You get an itemized scope and a fixed price, usually within a few days — plus a realistic timeline and "
     "start date. No pressure and no expiring discounts."),
    ("Build and walkthrough",
     "We protect the house, work the schedule, keep you updated, then walk the finished job with you and "
     "handle the punch list before we ask for the final payment."),
]
