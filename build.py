#!/usr/bin/env python3
"""
Static site builder for Degenhardt Home Improvement Co., Inc.

    python3 build.py

Writes every page (index.html, /roofing/index.html, /areas/<city>/index.html, ...)
plus sitemap.xml and robots.txt into this folder. Edit content here, never in the
generated HTML files: they are overwritten on every build.

Business facts live in the CONFIG block below. Anything marked REPLACE must be
filled in before launch.
"""
import json
import re
from datetime import date
from html import escape
from pathlib import Path

ROOT = Path(__file__).parent

# ---------------------------------------------------------------------------
# CONFIG: one place for the facts every page uses
# ---------------------------------------------------------------------------
SITE = "https://www.REPLACE-DOMAIN.com"          # REPLACE: live domain, no trailing slash
NAME = "Degenhardt Home Improvement Co., Inc."
SHORT = "Degenhardt Home Improvement"
PHONE = "(608) 274-4092"
PHONE_E164 = "+16082744092"
STREET, CITY, REGION, ZIP = "3000 Syene Road", "Madison", "WI", "53713"
GEO = (43.0306, -89.3925)                         # REPLACE: verify against Google Maps
# REPLACE: hours must match the Google Business Profile exactly
HOURS_ROWS = [("Monday to Friday", "8:00 am – 5:00 pm"), ("Saturday", "By appointment"), ("Sunday", "Closed")]
HOURS_SCHEMA = [{"@type": "OpeningHoursSpecification",
                 "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
                 "opens": "08:00", "closes": "17:00"}]
SAME_AS = ["https://www.google.com/maps?cid=REPLACE", "https://www.facebook.com/REPLACE"]  # REPLACE
REVIEW_URL = "https://g.page/r/REPLACE/review"    # REPLACE: GBP "write a review" link
MAPS_URL = "https://www.google.com/maps/search/?api=1&query=3000+Syene+Road+Madison+WI+53713"
# Form: works as-is on Netlify (data-netlify). On other hosts set FORM_ACTION to your handler.
FORM_ACTION = "/thank-you/"
YEAR = date.today().year

# ---------------------------------------------------------------------------
# Icons
# ---------------------------------------------------------------------------
def svg(paths, sw="2", fill="none"):
    return (f'<svg viewBox="0 0 24 24" fill="{fill}" stroke="currentColor" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths}</svg>')

I = {
    "phone": '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "pin": '<path d="M12 21s-7-5.5-7-11a7 7 0 0 1 14 0c0 5.5-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/>',
    "card": '<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20M6 15h4"/>',
    "check": '<path d="m5 12 5 5L20 7"/>',
    "roofing": '<path d="M2 12 12 4l10 8"/><path d="M5 10v10h14V10"/><path d="M8 14h8M8 17h8"/>',
    "siding": '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 7.5h18M3 12h18M3 16.5h18"/>',
    "windows": '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M12 3v18M4 12h16"/>',
    "gutters": '<path d="M3 6h18l-2 4H5z"/><path d="M17 10v8a2 2 0 0 1-2 2h-1"/>',
    "soffit-fascia": '<path d="M2 12 12 4l10 8"/><path d="M4 11v3h16v-3"/><path d="M8 14v2M12 14v2M16 14v2"/>',
    "decks": '<path d="M2 11h20M3 7h18M5 11v9M19 11v9M12 11v9"/>',
}

# ---------------------------------------------------------------------------
# Content: services
# Copy describes typical work. Have the owners confirm materials and specifics.
# ---------------------------------------------------------------------------
SERVICES = [
  dict(slug="roofing", name="Roofing", short="Roof replacement & repair",
    title="Roof Replacement & Repair Madison WI | Degenhardt",
    desc="Roof replacement and repair in Madison, WI from a family-run roofer since 1978. Shingle, metal and flat roofs. Call (608) 274-4092 for a free estimate.",
    h1="Roof replacement & repair in Madison, WI",
    lede="Tear-offs, re-roofs and repairs on every kind of roof, built for Wisconsin freeze-thaw, ice dams and summer storms.",
    card="Tear-offs, re-roofs and repairs on every roof type, with ice and water shield and ventilation sized for Wisconsin winters.",
    alt="Degenhardt crew installing a new architectural shingle roof on a Madison, WI home",
    intro=["A roof in Dane County has a hard job. It goes from summer heat to below-zero nights, carries snow for months, and takes the occasional hailstorm. When it starts to fail, you see it inside first: a stain on the ceiling, a damp spot in the attic, ice building along the eaves.",
           "Degenhardt has replaced and repaired roofs around Madison since 1978. We start with a free inspection, show you photos of what we find, and tell you honestly whether you need a repair or a full replacement."],
    includes_h="What a Degenhardt roof replacement includes",
    includes=["Full tear-off down to the roof deck", "Inspection and replacement of damaged decking", "Ice and water shield at eaves, valleys and penetrations", "Synthetic underlayment across the roof", "New drip edge, flashing and pipe boots", "Ridge and intake ventilation balanced for your attic", "Daily cleanup and a magnetic sweep for nails", "Manufacturer warranty plus our workmanship warranty"],
    opts_h="Roofing types we install",
    opts=[("Asphalt shingle", "The most common roof in Madison. Architectural shingles add depth and stand up well to wind."),
          ("Metal roofing", "Long-lasting and sheds snow well. A good fit for homes you plan to stay in for decades."),
          ("Flat & low-slope", "Membrane roofing for porches, additions, garages and light commercial buildings."),
          ("Repairs & storm damage", "Missing shingles, leaks, flashing failures and hail or wind damage, inspected and fixed.")],
    signs_h="Signs your roof needs attention",
    signs=["Curling, cracked or missing shingles", "Granules collecting in your gutters", "Water stains on ceilings or in the attic", "Ice dams forming along the eaves each winter", "Daylight or damp insulation in the attic", "A roof that's 20 years old or more"],
    callout="Not sure if it's a repair or a replacement? We'll tell you straight. If a repair will do the job, that's what we'll recommend.",
    faqs=[("How much does a roof replacement cost in Madison, WI?", "It depends on the size and pitch of your roof, how many layers of old roofing must come off, the condition of the decking, and the material you choose. Every roof is different, so we inspect it for free and give you a clear, written quote with no pressure."),
          ("How long does a roof replacement take?", "Most homes are done in one to three days once work starts, depending on size, weather and whether any decking needs replacing. We'll give you a realistic schedule with your quote."),
          ("Can you replace a roof in the winter?", "Often, yes. Shingles need certain temperatures to seal properly, so we plan cold-weather work carefully and will tell you if waiting for warmer weather is the better choice.")]),
  dict(slug="siding", name="Siding", short="Siding",
    title="Siding Contractor Madison WI | Degenhardt Home Improvement",
    desc="Siding contractor in Madison, WI since 1978. Siding replacement and installation for Dane County homes. Free estimates: call (608) 274-4092.",
    h1="Siding installation & replacement in Madison, WI",
    lede="New siding that tightens up your home, cuts down on upkeep and makes the house look cared for again.",
    card="Vinyl, fiber cement and engineered wood siding over a tight weather barrier.",
    alt="New siding installed by Degenhardt on a Madison, WI house",
    intro=["Siding is your home's raincoat. When it cracks, warps or fades, water and drafts find their way into the walls, and the house starts to look older than it is.",
           "We remove the old siding, check and repair the sheathing underneath, add a proper weather barrier, and install new siding with trim and flashing done right around every window and door."],
    includes_h="What's included with new siding",
    includes=["Removal and disposal of old siding", "Inspection and repair of damaged sheathing", "House wrap or weather-resistant barrier", "Flashing around windows, doors and penetrations", "New trim, corners and J-channel", "Cleanup of nails and debris every day"],
    opts_h="Siding options",
    opts=[("Vinyl siding", "Low maintenance and budget-friendly, with many colors and profiles."),
          ("Fiber cement", "Durable, fire-resistant and holds paint well. A good fit for older homes."),
          ("Engineered wood", "The look of real wood with better resistance to moisture and pests."),
          ("Trim & accents", "Shakes, board-and-batten and trim details to finish the look.")],
    signs_h="Signs it's time for new siding",
    signs=["Warped, cracked or loose panels", "Peeling paint inside, or soft spots in the walls", "Rising heating bills and drafty rooms", "Mold, mildew or rot along the bottom courses", "Fading that cleaning won't fix"],
    callout="Pairing siding with new windows or gutters? Doing them together means the flashing and trim tie in properly, and you only have one crew at your house.",
    faqs=[("Do you remove the old siding?", "Yes. We tear off the old siding so we can inspect the sheathing and install a proper weather barrier. Covering over old siding can trap moisture."),
          ("How long does siding installation take?", "A typical home takes several days to a couple of weeks depending on size, the siding material and the amount of trim work."),
          ("Can new siding lower my energy bills?", "New siding with a good weather barrier reduces drafts and air leaks. Adding insulated siding or upgrading windows at the same time can help further.")]),
  dict(slug="windows", name="Windows & Doors", short="Windows & doors",
    title="Window Replacement Madison WI | Degenhardt Home Improvement",
    desc="Window and door replacement in Madison, WI. Energy-efficient windows, entry, patio and storm doors from a local company since 1978. Call (608) 274-4092.",
    h1="Window & door replacement in Madison, WI",
    lede="Energy-efficient replacement windows and new entry, patio and storm doors, measured and installed by our own crew.",
    card="Energy-efficient replacement windows plus entry, patio and storm doors.",
    alt="Energy-efficient replacement windows installed on a Madison, WI home",
    intro=["Old windows are one of the biggest sources of drafts in a Wisconsin house. Frost on the inside of the glass, sashes that won't stay open, and cold spots near the window are all signs it's time.",
           "We measure every opening, help you choose styles that suit your home, and install with careful flashing and insulation so the new windows perform the way they're rated to."],
    includes_h="Every installation includes",
    includes=["In-home measurement of each opening", "Removal and disposal of old windows or doors", "Flashing and sealing against water", "Low-expansion foam insulation around the frame", "Interior and exterior trim finishing", "Cleanup and a walkthrough when we're done"],
    opts_h="Windows and doors we install",
    opts=[("Double-hung & sliding", "Classic styles that tilt in for easy cleaning."),
          ("Casement & awning", "Crank-out windows that seal tightly against wind."),
          ("Picture & bay windows", "Large glass for more light and better views."),
          ("Entry, patio & storm doors", "Secure, efficient doors that look right on your home.")],
    signs_h="Signs you need new windows",
    signs=["Drafts or cold spots near windows", "Condensation or frost between panes", "Sashes that stick, rattle or won't stay open", "Rotting or soft frames", "Noise from the street coming straight through"],
    callout="Replacing siding too? Doing windows first, or at the same time, lets us flash and trim them into the new siding properly.",
    faqs=[("Will new windows lower my heating bills?", "Replacing old, drafty windows with energy-efficient units reduces heat loss and drafts. How much you save depends on your current windows and your home."),
          ("How long does window replacement take?", "Most windows are installed in a few hours each, so many homes are finished in one to two days once the windows arrive."),
          ("Do you replace exterior doors too?", "Yes. We install entry doors, patio doors and storm doors.")]),
  dict(slug="gutters", name="Gutters & Gutter Covers", short="Gutters & covers",
    title="Gutter Installation Madison WI | Seamless Gutters & Covers",
    desc="Seamless gutter installation and gutter covers in Madison, WI. Keep water away from your roof and foundation. Free estimates: (608) 274-4092.",
    h1="Gutter installation & gutter covers in Madison, WI",
    lede="Seamless gutters and covers that keep leaves out and move rain and meltwater away from your house.",
    card="Seamless gutters and covers that keep leaves out and water away from your foundation.",
    alt="Seamless gutters with gutter covers installed on a Madison, WI home",
    intro=["Gutters do quiet, important work. When they clog, sag or leak, water spills over the edge, soaks the fascia, pools by the foundation and feeds ice dams in winter.",
           "We install seamless gutters formed to fit your house, pitched properly toward downspouts that send water well away from the foundation. Gutter covers keep leaves and seeds out so you're not up on a ladder every fall."],
    includes_h="Gutter installation includes",
    includes=["Removal of old gutters and downspouts", "Seamless gutters formed on site to fit", "Correct pitch toward each downspout", "Hidden hangers spaced for snow loads", "Downspout extensions away from the foundation", "Optional gutter covers"],
    opts_h="Gutter options",
    opts=[("Seamless gutters", "Fewer joints means fewer leaks. Made to length for your home."),
          ("Oversized gutters", "Larger gutters and downspouts for big or steep roofs."),
          ("Gutter covers", "Keep leaves, needles and seeds out while letting water in."),
          ("Repairs & re-pitching", "Fix sagging runs, leaking corners and loose downspouts.")],
    signs_h="Signs your gutters need replacing",
    signs=["Water spilling over the edge in heavy rain", "Sagging runs or gutters pulling away", "Leaking seams and corners", "Peeling paint or rot on the fascia behind", "Water pooling near the foundation", "Large icicles and ice dams along the eaves"],
    callout="Getting a new roof? It's the best time to replace gutters, so the drip edge and gutters work together.",
    faqs=[("Are gutter covers worth it?", "For homes near trees, gutter covers save a lot of cleaning and reduce clogs that cause overflows and ice buildup. We can tell you whether they make sense for your house."),
          ("Why seamless gutters?", "Seamless gutters are made to length on site, so the only joints are at corners and downspouts. Fewer seams means fewer places to leak."),
          ("Can gutters help with ice dams?", "Gutters don't cause or cure ice dams on their own. Ventilation and insulation matter most, but clean, well-pitched gutters help meltwater drain instead of refreezing.")]),
  dict(slug="soffit-fascia", name="Soffit & Fascia", short="Soffit & fascia",
    title="Soffit & Fascia Repair Madison WI | Degenhardt",
    desc="Soffit and fascia replacement in Madison, WI. Low-maintenance roof edges that vent your attic and keep out pests. Free estimates: (608) 274-4092.",
    h1="Soffit & fascia replacement in Madison, WI",
    lede="Low-maintenance roof edges that protect your rafters, vent the attic and keep birds, bees and moisture out.",
    card="Low-maintenance roof edges that vent the attic and keep out pests and moisture.",
    alt="New soffit and fascia installed on a Madison, WI home",
    intro=["Soffit and fascia close in the edge of your roof. The fascia carries your gutters; the soffit underneath lets air into the attic. When the wood rots or the soffit is blocked, you get pests, moisture and an attic that can't breathe.",
           "We replace damaged wood, install vented soffit and wrapped or new fascia, and make sure intake ventilation works with your roof vents."],
    includes_h="What's included",
    includes=["Removal of rotted or damaged soffit and fascia", "Repair of rafter tails and sub-fascia as needed", "Vented soffit panels for attic intake air", "Aluminum fascia wrap or new fascia board", "Coordination with gutters and drip edge", "Cleanup every day"],
    opts_h="Options",
    opts=[("Vented soffit", "Lets your attic pull in fresh air, which helps prevent ice dams and moisture."),
          ("Solid soffit", "For areas that don't need ventilation, such as porches."),
          ("Fascia wrap", "Aluminum covers the fascia so it never needs painting."),
          ("Wood repairs", "Rotted rafter tails and boards replaced before covering.")],
    signs_h="Signs of soffit & fascia problems",
    signs=["Peeling paint or soft, rotting wood", "Birds, bats, squirrels or bees getting in", "Sagging gutters pulling the fascia down", "Stains or mildew under the eaves", "A hot, stuffy or damp attic"],
    callout="Soffit is half of your attic's ventilation. If you're getting a new roof, we'll check that intake and exhaust vents are balanced.",
    faqs=[("What's the difference between soffit and fascia?", "Fascia is the vertical board along the roof edge that the gutters attach to. Soffit is the panel underneath the overhang, usually vented to let air into the attic."),
          ("Does soffit affect ice dams?", "Yes. Vented soffit provides intake air for the attic. Good airflow keeps the roof deck colder, which helps reduce ice dams."),
          ("Can you just cover rotten wood?", "No. We replace rotted wood first. Wrapping over rot hides the problem and lets it spread.")]),
  dict(slug="decks", name="Decks", short="Decks",
    title="Deck Builder Madison WI | Wood & Composite Decks",
    desc="Custom wood and composite decks in Madison, WI, built to handle Wisconsin winters. Family-run since 1978. Call (608) 274-4092 for a free estimate.",
    h1="Deck building & replacement in Madison, WI",
    lede="Wood and composite decks designed for Wisconsin summers and built to handle the winters in between.",
    card="Wood and composite decks built for Wisconsin summers, and the winters in between.",
    alt="New composite deck built by Degenhardt at a Madison, WI home",
    intro=["A good deck makes the most of a short Wisconsin summer. A tired one, with soft boards, wobbly railings or rusted hardware, is something you avoid.",
           "We design decks around how you'll use them, build on solid footings below the frost line, and use hardware and materials made for our freeze-thaw seasons."],
    includes_h="Every deck includes",
    includes=["Design and layout around your yard and house", "Footings set below the frost line", "Code-compliant framing and ledger flashing", "Corrosion-resistant fasteners and hardware", "Railings and stairs built to code", "Removal of your old deck if needed"],
    opts_h="Deck options",
    opts=[("Pressure-treated wood", "Classic and affordable, with regular staining to keep it looking good."),
          ("Composite decking", "Low maintenance, no staining, and resists splinters and rot."),
          ("Railings & stairs", "Wood, composite or metal railings, and stairs built to code."),
          ("Deck replacement", "Tear out an old deck and rebuild, reusing sound framing where it's safe.")],
    signs_h="Signs your deck needs replacing",
    signs=["Soft, spongy or cracked boards", "Wobbly railings or stairs", "Rusted or loose fasteners and hangers", "Rot where the deck meets the house", "Posts or footings that have shifted"],
    callout="Thinking about a deck and new siding or a patio door? Planning them together keeps the flashing and trim right where the deck meets the house.",
    faqs=[("Wood or composite?", "Pressure-treated wood costs less up front but needs regular staining. Composite costs more but needs little upkeep. We'll walk you through both."),
          ("Do you handle permits?", "We'll let you know what your municipality requires for your deck and how permits will be handled before work starts."),
          ("Can you replace just the boards?", "Sometimes. If the framing and footings are sound, we can replace decking and railings. We'll inspect and tell you honestly.")]),
]

# ---------------------------------------------------------------------------
# Content: service areas. Directions from the Syene Road shop.
# ---------------------------------------------------------------------------
AREAS = [
  dict(slug="madison-wi", name="Madison", dir="Home base",
    intro="Our shop is on Syene Road on Madison's south side, and we've worked on homes all over the city since 1978: older houses near the isthmus with steep roofs and dormers, post-war ranches on the east and west sides, and newer homes on the edges of town.",
    local="Madison's lakes bring heavy snow bands and wind, and older homes often have attic ventilation that wasn't designed for modern insulation. Both lead to ice dams. We look at ventilation and insulation on every roof we quote, not just the shingles."),
  dict(slug="fitchburg-wi", name="Fitchburg", dir="Next door, just south of our shop",
    intro="Fitchburg is right next door to our Syene Road shop, so we're often working on a Fitchburg roof within minutes of leaving the yard. We work in established neighborhoods and newer subdivisions alike.",
    local="Newer Fitchburg homes are reaching the age where original builder-grade shingles and gutters start to wear out. We can tell you whether yours has years left or is ready for replacement."),
  dict(slug="verona-wi", name="Verona", dir="West of our shop",
    intro="Verona sits west of our shop, and its fast growth means a mix of established homes and newer construction. We replace roofs, siding and windows on both, and work with builders on new homes.",
    local="Open land around Verona means wind takes a toll on shingles and siding. We pay attention to proper nailing patterns and starter strips at the edges, where wind damage usually starts."),
  dict(slug="middleton-wi", name="Middleton", dir="Northwest, past the west end of Lake Mendota",
    intro="Middleton lies northwest of our shop near the west end of Lake Mendota. We handle roofing, siding, windows and gutters for homeowners throughout the city.",
    local="Mature trees in many Middleton neighborhoods mean full gutters and moss-prone shady roofs. Gutter covers and good roof ventilation make a real difference here."),
  dict(slug="sun-prairie-wi", name="Sun Prairie", dir="Northeast of Madison",
    intro="Sun Prairie is northeast of Madison and one of the largest cities in Dane County. We regularly replace roofs, siding and windows on Sun Prairie homes of every age.",
    local="Storms that roll across the open land east of Madison can bring hail. If a storm comes through, we'll inspect your roof and document any damage, and we'll tell you if there isn't any."),
  dict(slug="monona-wi", name="Monona", dir="East, on Lake Monona",
    intro="Monona sits just east of our shop on the shore of Lake Monona. Many Monona homes are mid-century houses with low-slope sections, porches and additions, which we handle regularly.",
    local="Low-slope roofs on porches and additions need membrane roofing, not shingles. We'll make sure every section of your roof gets the right material."),
  dict(slug="mcfarland-wi", name="McFarland", dir="Southeast, on Lake Waubesa",
    intro="McFarland lies southeast of our shop along Lake Waubesa. We work on lake homes and neighborhood homes alike, from full roof replacements to new gutters and siding.",
    local="Homes near the water see more wind and moisture. Good flashing, a proper weather barrier under siding and well-sealed windows matter even more here."),
  dict(slug="oregon-wi", name="Oregon", dir="South of Fitchburg",
    intro="Oregon is just south of Fitchburg, a short drive from our shop. We serve Oregon homeowners for roofing, siding, windows, gutters and decks.",
    local="With its mix of older homes downtown and newer subdivisions, Oregon roofs range widely in age. We'll give you an honest read on how much life yours has left."),
  dict(slug="stoughton-wi", name="Stoughton", dir="Southeast, on the Yahara River",
    intro="Stoughton sits southeast of Madison on the Yahara River. We work on its historic homes and its newer neighborhoods, from roofs and siding to windows and decks.",
    local="Older Stoughton homes often have multiple layers of old roofing and original trim. We tear off down to the deck and repair what's underneath before installing anything new."),
  dict(slug="waunakee-wi", name="Waunakee", dir="North of Lake Mendota",
    intro="Waunakee lies north of Lake Mendota. We serve Waunakee homeowners with roofing, siding, windows, gutters and decks, and work with builders on new construction.",
    local="Waunakee's newer homes are now old enough for their first roof replacement. We'll check ventilation and decking, not just the shingles, so the next roof lasts longer."),
]

HOME_FAQS = [
  ("How much does a roof replacement cost in Madison, WI?", "Roof replacement cost in Madison depends on the size and pitch of your roof, how many layers of old roofing must be removed, the condition of the decking underneath, and the material you choose (asphalt shingle, metal or flat roofing). Because every roof is different, we inspect it for free and give you a clear, written quote with no pressure and no surprises."),
  ("Do you repair hail and storm damage?", "Yes. After hail or a wind storm we inspect your roof, siding, gutters and windows, photograph any damage we find, and recommend a repair or replacement. If there is no real damage, we will tell you so."),
  ("Can you help with my homeowner's insurance claim?", "We can document storm damage with photos and a written scope of work you can share with your insurance company, and answer questions about the repair. Your coverage and claim decisions are always between you and your insurer."),
  ("How long does a roof last in Wisconsin?", "With Wisconsin freeze-thaw cycles, ice dams and summer storms, a standard asphalt shingle roof typically lasts about 20 to 30 years, and a metal roof can last 40 years or more. Proper attic ventilation, ice and water shield, and good gutters all help a roof reach its full life."),
  ("Do you offer financing?", "Yes, financing is available for qualified homeowners so you can take care of a roof, siding or window project now and pay over time. Ask about current options during your free estimate."),
]

# ---------------------------------------------------------------------------
# Schema helpers
# ---------------------------------------------------------------------------
BIZ_ID = f"{SITE}/#business"

def business_schema():
    return {
        "@type": ["RoofingContractor", "HomeAndConstructionBusiness"], "@id": BIZ_ID,
        "name": NAME, "url": f"{SITE}/", "telephone": "+1-608-274-4092",
        "image": f"{SITE}/images/og-madison-roofing.jpg", "logo": f"{SITE}/images/logo.png",
        "description": "Family-run roofing and exterior contractor in Madison, Wisconsin since 1978. Roofing, siding, windows and doors, gutters and gutter covers, soffit and fascia, and decks for residential, new construction and light commercial projects.",
        "foundingDate": "1978",
        "founder": [{"@type": "Person", "name": "Paul Vosen"}, {"@type": "Person", "name": "Gayle Vosen"}],
        "priceRange": "$$",
        "address": {"@type": "PostalAddress", "streetAddress": STREET, "addressLocality": CITY,
                    "addressRegion": REGION, "postalCode": ZIP, "addressCountry": "US"},
        "geo": {"@type": "GeoCoordinates", "latitude": GEO[0], "longitude": GEO[1]},
        "openingHoursSpecification": HOURS_SCHEMA,
        "areaServed": [{"@type": "City", "name": f"{a['name']}, WI"} for a in AREAS] + [{"@type": "AdministrativeArea", "name": "Dane County, WI"}],
        "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Exterior home improvement services",
            "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": s["short"], "url": f"{SITE}/{s['slug']}/"}} for s in SERVICES]},
        "sameAs": SAME_AS,
    }

def breadcrumb_schema(crumbs):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": f"{SITE}{u}"} for i, (n, u) in enumerate(crumbs)]}

def faq_schema(faqs):
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}

def ld(*objs):
    graph = {"@context": "https://schema.org", "@graph": list(objs)}
    return '<script type="application/ld+json">\n' + json.dumps(graph, indent=1, ensure_ascii=False) + "\n</script>"

# ---------------------------------------------------------------------------
# Shared templates
# ---------------------------------------------------------------------------
NAV = [("Roofing", "/roofing/"), ("Siding", "/siding/"), ("Windows", "/windows/"), ("Gutters", "/gutters/"),
       ("Areas", "/areas/"), ("About", "/about/"), ("Contact", "/contact/")]
MENU = [("Roofing", "/roofing/"), ("Siding", "/siding/"), ("Windows & Doors", "/windows/"), ("Gutters & Covers", "/gutters/"),
        ("Soffit & Fascia", "/soffit-fascia/"), ("Decks", "/decks/"), ("Service Areas", "/areas/"), ("About Us", "/about/"),
        ("Contact", "/contact/"), ("Free Estimate", "/contact/#estimate")]

def cur(href, path):
    return ' aria-current="page"' if href == path else ""

def head(title, desc, path, schema, noindex=False, og_title=None):
    assert len(title) <= 65, f"title too long ({len(title)}): {title}"
    robots = "noindex, follow" if noindex else "index, follow, max-image-preview:large"
    url = f"{SITE}{path}"
    return f"""<!DOCTYPE html>
<html lang="en-US">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="{robots}">
<meta name="geo.region" content="US-WI">
<meta name="geo.placename" content="Madison">
<meta name="theme-color" content="#16233a">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{escape(NAME)}">
<meta property="og:title" content="{escape(og_title or title)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/images/og-madison-roofing.jpg">
<meta property="og:locale" content="en_US">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Source+Serif+4:opsz,wght@8..60,600;8..60,700&amp;family=Manrope:wght@400;500;600;700;800&amp;display=swap">
<link rel="stylesheet" href="/css/site.css">
{schema}
</head>
"""

LOGO = '<svg viewBox="0 0 40 40" aria-hidden="true"><rect width="40" height="40" rx="11" fill="#e3a45c"/><path d="M8 21 20 11l12 10" fill="none" stroke="#16233a" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/><path d="M12.5 19.5V30h15V19.5" fill="none" stroke="#16233a" stroke-width="3.2" stroke-linejoin="round"/></svg>'

def header(path):
    nav = "\n      ".join(f'<a href="{h}"{cur(h, path)}>{n}</a>' for n, h in NAV)
    menu = "\n        ".join(f'<a href="{h}"{cur(h, path)}>{n}</a>' for n, h in MENU)
    return f"""<body>
<a class="skip-link" href="#main">Skip to main content</a>
<header class="site-header">
  <div class="wrap bar">
    <a class="brand" href="/" aria-label="{SHORT}, home">
      {LOGO}
      <span class="brand-name">Degenhardt<small>Home Improvement Co.</small></span>
    </a>
    <nav class="nav" aria-label="Primary">
      {nav}
    </nav>
    <a class="phone" href="tel:{PHONE_E164}" aria-label="Call {PHONE}">{svg(I['phone'], '2.2')} {PHONE}</a>
    <a class="btn btn-amber header-est" href="{'#estimate' if path in ('/', '/contact/') else '/contact/#estimate'}">Free Estimate</a>
    <details class="menu">
      <summary aria-label="Menu">{svg('<path d="M4 7h16M4 12h16M4 17h10"/>')}</summary>
      <nav class="menu-panel" aria-label="Mobile">
        {menu}
      </nav>
    </details>
  </div>
</header>
"""

def hours_table(cls="hours"):
    rows = "".join(f'<tr><th scope="row">{d}</th><td>{h}</td></tr>' for d, h in HOURS_ROWS)
    return f'<table class="{cls}"><caption class="visually-hidden">Business hours</caption><tbody>{rows}</tbody></table>'

def footer():
    svc = "".join(f'<li><a href="/{s["slug"]}/">{s["name"]}</a></li>' for s in SERVICES)
    areas = "".join(f'<li><a href="/areas/{a["slug"]}/">{a["name"]}</a></li>' for a in AREAS)
    return f"""<footer class="site-footer">
  <div class="wrap foot-grid">
    <div>
      <h2>Contact</h2>
      <!-- NAP: keep character-for-character identical to the Google Business Profile -->
      <address class="nap">
        <strong>{NAME}</strong><br>
        {STREET}<br>
        {CITY}, {REGION} {ZIP}<br>
        <a class="tel" href="tel:{PHONE_E164}">{PHONE}</a>
      </address>
      {hours_table()}
    </div>
    <nav aria-label="Services">
      <h2>Services</h2>
      <ul class="foot-links">{svc}</ul>
    </nav>
    <nav aria-label="Service areas">
      <h2>Service areas</h2>
      <ul class="foot-links">{areas}</ul>
    </nav>
    <div>
      <h2>Company</h2>
      <ul class="foot-links">
        <li><a href="/about/">About us</a></li>
        <li><a href="/contact/">Contact &amp; directions</a></li>
        <li><a href="/contact/#estimate">Free estimate</a></li>
        <li><a href="{REVIEW_URL}" target="_blank" rel="noopener">Leave a Google review<span class="visually-hidden"> (opens in a new tab)</span></a></li>
      </ul>
    </div>
  </div>
  <div class="wrap foot-bottom">
    <p>© 1978–{YEAR} {NAME} Licensed &amp; insured roofing contractor in Madison, WI.</p>
    <p><a href="/privacy/">Privacy</a>&emsp;<a href="/sitemap.xml">Sitemap</a></p>
  </div>
</footer>
</body>
</html>
"""

def crumbs_html(crumbs):
    items = []
    for i, (n, u) in enumerate(crumbs):
        if i == len(crumbs) - 1:
            items.append(f'<li><span aria-current="page">{n}</span></li>')
        else:
            items.append(f'<li><a href="{u}">{n}</a></li>')
    return f'<nav class="crumbs" aria-label="Breadcrumb"><ol>{"".join(items)}</ol></nav>'

def faq_html(faqs):
    return "\n".join(f"""      <details>
        <summary>{escape(q)}<span class="pm" aria-hidden="true"></span></summary>
        <div class="answer"><p>{escape(a)}</p></div>
      </details>""" for q, a in faqs)

def service_options(selected=None):
    opts = ["Roof replacement", "Roof repair / storm damage", "Siding", "Windows &amp; doors", "Gutters &amp; gutter covers",
            "Soffit &amp; fascia", "Decks", "New construction / commercial", "Not sure yet"]
    out = ['<option value="">Choose a service</option>']
    for o in opts:
        sel = " selected" if selected and o.startswith(selected) else ""
        out.append(f"<option{sel}>{o}</option>")
    return "\n            ".join(out)

def form(selected=None, city=""):
    return f"""    <!-- Netlify Forms works with no setup. On another host, point FORM_ACTION in build.py at your form handler. -->
    <form class="form" name="estimate" action="{FORM_ACTION}" method="post" data-netlify="true" netlify-honeypot="website" aria-labelledby="form-title">
      <input type="hidden" name="form-name" value="estimate">
      <h3 id="form-title">Request your free estimate</h3>
      <p>It takes about a minute. All fields except the last are required.</p>
      <div class="fields">
        <div class="field"><label for="f-name">Full name</label><input id="f-name" name="name" type="text" autocomplete="name" required></div>
        <div class="field"><label for="f-phone">Phone</label><input id="f-phone" name="phone" type="tel" autocomplete="tel" required></div>
        <div class="field"><label for="f-email">Email</label><input id="f-email" name="email" type="email" autocomplete="email" required></div>
        <div class="field">
          <label for="f-service">Service</label>
          <select id="f-service" name="service" required>
            {service_options(selected)}
          </select>
        </div>
        <div class="field full"><label for="f-address">Project address</label><input id="f-address" name="address" type="text" autocomplete="street-address" required{f' placeholder="Street address, {city}"' if city else ''}></div>
        <div class="field full"><label for="f-message">About the project <span class="optional">(optional)</span></label><textarea id="f-message" name="message" placeholder="For example: missing shingles after last week's storm, two-story house"></textarea></div>
        <div class="hp" aria-hidden="true"><label for="f-website">Leave this field empty</label><input id="f-website" name="website" type="text" tabindex="-1" autocomplete="off"></div>
      </div>
      <div class="form-foot">
        <button class="btn btn-amber btn-lg" type="submit">Request my free estimate</button>
        <small>We only use your details to reply about this project. <a href="/privacy/">Privacy</a></small>
      </div>
    </form>"""

def estimate_section(title="Get a free estimate", lede="Tell us about the project and we'll call to set up a free inspection. Prefer to talk now? Call the shop.", selected=None, city=""):
    return f"""<section class="block estimate" id="estimate" aria-labelledby="estimate-title">
  <div class="wrap est-grid">
    <div>
      <h2 id="estimate-title">{title}</h2>
      <p class="lede">{lede}</p>
      <ul class="contact-list">
        <li><i>{svg(I['phone'])}</i><div><span>Phone</span><a href="tel:{PHONE_E164}">{PHONE}</a></div></li>
        <li><i>{svg(I['pin'])}</i><div><span>Shop</span><b>{STREET}, {CITY}, {REGION} {ZIP}</b></div></li>
        <li><i>{svg(I['card'])}</i><div><span>Financing</span><b>Available for qualified homeowners</b></div></li>
      </ul>
    </div>
{form(selected, city)}
  </div>
</section>"""

def closing(h="Ready for a roof you can stop worrying about?", p="Free estimates, written quotes and financing from Madison's family-run roofer since 1978."):
    return f"""<section class="closing" aria-labelledby="cta-title">
  <div class="wrap closing-card">
    <div>
      <h2 id="cta-title">{h}</h2>
      <p>{p}</p>
    </div>
    <div class="actions">
      <a class="btn btn-amber btn-lg" href="#estimate">Get a free estimate</a>
      <a class="btn btn-glass btn-lg" href="tel:{PHONE_E164}">Call {PHONE}</a>
    </div>
  </div>
</section>"""

def hero_ctas():
    return f"""<div class="hero-ctas">
        <a class="btn btn-amber btn-lg" href="#estimate">Get a free estimate</a>
        <a class="btn btn-glass btn-lg" href="tel:{PHONE_E164}">{svg(I['phone'])} {PHONE}</a>
      </div>"""

def ph_img(alt, w=1200, h=900, label="Photo", eager=False):
    load = 'fetchpriority="high" decoding="async"' if eager else 'loading="lazy" decoding="async"'
    return (f'<div class="ph" data-label="{label}"><img src="data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 {w} {h}\'/%3E" '
            f'alt="{escape(alt)}" width="{w}" height="{h}" {load}></div>')

def aside(path, service_name=None):
    links = "".join(f'<li><a href="/{s["slug"]}/"{cur("/" + s["slug"] + "/", path)}>{s["name"]}</a></li>' for s in SERVICES)
    return f"""<aside class="aside" aria-label="Get in touch">
      <div class="aside-card">
        <h2>Free {escape(service_name.lower()) if service_name else ''} estimate</h2>
        <p>Talk to our Madison office or request an inspection online.</p>
        <a class="tel" href="tel:{PHONE_E164}">{PHONE}</a>
        <a class="btn btn-amber" href="#estimate">Request an estimate</a>
        <ul><li>Family-owned since 1978</li><li>Licensed &amp; insured</li><li>Written quotes</li><li>Financing available</li></ul>
      </div>
      <nav class="aside-links" aria-label="Our services">
        <h2>Our services</h2>
        <ul>{links}</ul>
      </nav>
    </aside>"""

def tile(s):
    return f"""<li class="tile">
        <span class="ic">{svg(I[s['slug']], '1.8')}</span>
        <h3><a href="/{s['slug']}/">{s['short']}</a></h3>
        <p>{s['card']}</p>
        <span class="more" aria-hidden="true">{svg(I['arrow'], '2.2')}</span>
      </li>"""

def page(path, title, desc, schema, body, noindex=False, og_title=None):
    return head(title, desc, path, schema, noindex, og_title) + header(path) + '<main id="main">\n' + body + "\n</main>\n" + footer()

def write(path, html):
    out = ROOT / path.strip("/") / "index.html" if path != "/" else ROOT / "index.html"
    if path.endswith(".html"):
        out = ROOT / path.strip("/")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html)
    return out

# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------
PAGES = []  # (path, priority) for the sitemap

def build_home():
    main = (ROOT / "src" / "home-main.html").read_text()
    main = main.replace("{{HOME_FAQ}}", faq_html(HOME_FAQS)).replace("{{FORM}}", form())
    main = main.replace("https://g.page/r/REPLACE/review", REVIEW_URL)
    schema = ld(business_schema(),
                {"@type": "WebSite", "@id": f"{SITE}/#website", "url": f"{SITE}/", "name": SHORT, "publisher": {"@id": BIZ_ID}},
                faq_schema(HOME_FAQS))
    write("/", page("/", "Roofing Contractor Madison WI | Degenhardt Since 1978",
                    "Madison WI roofing contractor since 1978. Family-run roof replacement, siding, windows & gutters across Dane County. Call (608) 274-4092 for a free estimate.",
                    schema, main, og_title="Madison WI Roofing & Exteriors Since 1978 | Degenhardt"))
    PAGES.append(("/", "1.0"))

def build_service(s):
    path = f"/{s['slug']}/"
    crumbs = [("Home", "/"), (s["name"], path)]
    opts = "".join(f'<div class="opt"><h3>{n}</h3><p>{t}</p></div>' for n, t in s["opts"])
    inc = "".join(f"<li>{x}</li>" for x in s["includes"])
    signs = "".join(f"<li>{x}</li>" for x in s["signs"])
    others = [o for o in SERVICES if o["slug"] != s["slug"]][:3]
    area_links = " ".join(f'<li><a href="/areas/{a["slug"]}/">{svg(I["pin"], "2.2")}{a["name"]}</a></li>' for a in AREAS)
    body = f"""
<section class="page-hero" aria-labelledby="page-title">
  <div class="wrap">
    <div>
      {crumbs_html(crumbs)}
      <h1 id="page-title">{s['h1']}</h1>
      <p class="hero-lede">{s['lede']}</p>
      {hero_ctas()}
    </div>
    {ph_img(s['alt'], 1200, 900, s['name'] + ' photo', eager=True)}
  </div>
</section>

<section class="block" aria-label="{s['name']} details">
  <div class="wrap content-grid">
    <article class="prose">
      <p class="lede">{s['intro'][0]}</p>
      <p>{s['intro'][1]}</p>

      <h2>{s['includes_h']}</h2>
      <ul class="checklist two">{inc}</ul>

      <h2>{s['opts_h']}</h2>
      <div class="opts">{opts}</div>

      <div class="callout"><p><strong>Straight answers.</strong> {s['callout']}</p></div>

      <h2>{s['signs_h']}</h2>
      <ul class="checklist">{signs}</ul>

      <h2>How it works</h2>
      <ol class="checklist">
        <li><b>Free inspection.</b> We look over your home and take photos so you see what we see.</li>
        <li><b>Clear written quote.</b> Materials, scope and price on paper, with financing available.</li>
        <li><b>Clean install.</b> Our crew does the work, protects your property and cleans up daily.</li>
      </ol>

      <h2>{s['name']} questions</h2>
      <div class="faq-list">
{faq_html(s['faqs'])}
      </div>

      <h2>{s['name']} across Dane County</h2>
      <p>From our shop at {STREET} we serve Madison and nearby communities:</p>
      <ul class="cities">{area_links}</ul>
    </article>
    {aside(path, s['name'])}
  </div>
</section>

<section class="block section-alt" aria-labelledby="more-title" style="padding-top:clamp(3.5rem,7vw,5rem);padding-bottom:clamp(3.5rem,7vw,5rem)">
  <div class="wrap">
    <h2 id="more-title">More from the same crew</h2>
    <ul class="tiles-3" style="margin-top:2rem">{''.join(tile(o) for o in others)}</ul>
  </div>
</section>

{estimate_section(f"Get a free {s['name'].lower()} estimate", selected=s['short'].split(' ')[0] if s['slug']!='roofing' else 'Roof replacement')}

{closing()}
"""
    svc_schema = {"@type": "Service", "@id": f"{SITE}{path}#service", "name": s["h1"].replace(" in Madison, WI", ""),
                  "serviceType": s["name"], "url": f"{SITE}{path}", "provider": {"@id": BIZ_ID},
                  "areaServed": [{"@type": "City", "name": f"{a['name']}, WI"} for a in AREAS],
                  "description": s["desc"]}
    schema = ld(business_schema(), svc_schema, breadcrumb_schema(crumbs), faq_schema(s["faqs"]))
    write(path, page(path, s["title"], s["desc"], schema, body))
    PAGES.append((path, "0.9"))

def build_areas_index():
    path = "/areas/"
    crumbs = [("Home", "/"), ("Service areas", path)]
    cards = "".join(f"""<li class="area-card"><h3><a href="/areas/{a['slug']}/">{a['name']}, WI</a></h3><p>{a['dir']}</p></li>""" for a in AREAS)
    body = f"""
<section class="page-hero compact" aria-labelledby="page-title">
  <div class="wrap">
    <div>
      {crumbs_html(crumbs)}
      <h1 id="page-title">Roofing &amp; exteriors across Madison and Dane County</h1>
      <p class="hero-lede">From our shop at {STREET}, our crews cover Madison and the surrounding communities. Choose your town to see what we do there.</p>
      {hero_ctas()}
    </div>
  </div>
</section>
<section class="block" aria-label="Towns we serve">
  <div class="wrap">
    <ul class="area-cards">{cards}</ul>
    <p style="margin-top:2rem">Don't see your town? Call <a href="tel:{PHONE_E164}">{PHONE}</a> and ask. We often work in nearby Dane County communities too.</p>
  </div>
</section>
{estimate_section()}
{closing()}
"""
    schema = ld(business_schema(), breadcrumb_schema(crumbs))
    write(path, page(path, "Service Areas | Madison & Dane County Roofing | Degenhardt",
                     "Degenhardt Home Improvement serves Madison, Fitchburg, Verona, Middleton, Sun Prairie, Monona, McFarland, Oregon, Stoughton and Waunakee. Free estimates.",
                     schema, body))
    PAGES.append((path, "0.7"))

def build_area(a):
    path = f"/areas/{a['slug']}/"
    crumbs = [("Home", "/"), ("Service areas", "/areas/"), (a["name"], path)]
    tiles = "".join(tile(s) for s in SERVICES)
    nearby = [x for x in AREAS if x["slug"] != a["slug"]]
    near = "".join(f'<li><a href="/areas/{x["slug"]}/">{svg(I["pin"], "2.2")}{x["name"]}</a></li>' for x in nearby)
    title = f"Roofing Contractor {a['name']} WI | Degenhardt"
    body = f"""
<section class="page-hero" aria-labelledby="page-title">
  <div class="wrap">
    <div>
      {crumbs_html(crumbs)}
      <h1 id="page-title">Roofing &amp; exteriors in {a['name']}, WI</h1>
      <p class="hero-lede">Roof replacement, siding, windows, gutters and decks for {a['name']} homes, from a family-run Madison company working in Dane County since 1978.</p>
      {hero_ctas()}
    </div>
    {ph_img(f"Degenhardt roofing project on a {a['name']}, WI home", 1200, 900, a['name'] + ' project photo', eager=True)}
  </div>
</section>

<section class="block" aria-label="About our work in {a['name']}">
  <div class="wrap content-grid">
    <article class="prose">
      <p class="lede">{a['intro']}</p>
      <h2>What we see on {a['name']} homes</h2>
      <p>{a['local']}</p>
      <h2>Why {a['name']} homeowners call Degenhardt</h2>
      <ul class="checklist">
        <li><b>Local and family-owned.</b> Paul &amp; Gayle Vosen are long-time Madison residents, and the company has been here since 1978.</li>
        <li><b>Free inspections and written quotes.</b> You see photos of what we find and get the price on paper.</li>
        <li><b>Warranties that last.</b> Manufacturer warranties plus our workmanship warranty.</li>
        <li><b>Clean job sites.</b> We protect landscaping and clean up every day.</li>
        <li><b>Financing available</b> for qualified homeowners.</li>
      </ul>
      <!-- Add real {a['name']} projects and verbatim Google reviews from {a['name']} customers here. Local proof is what makes this page rank. -->
      <h2>Nearby areas we serve</h2>
      <ul class="cities">{near}</ul>
    </article>
    {aside(path)}
  </div>
</section>

<section class="block section-alt" aria-labelledby="svc-title" style="padding-top:clamp(3.5rem,7vw,5rem);padding-bottom:clamp(3.5rem,7vw,5rem)">
  <div class="wrap">
    <h2 id="svc-title">Our services in {a['name']}</h2>
    <ul class="tiles-3" style="margin-top:2rem">{tiles}</ul>
  </div>
</section>

{estimate_section(f"Get a free estimate in {a['name']}", city=f"{a['name']}, WI")}
{closing(f"Need a roofer in {a['name']}?", f"Call {PHONE} or request a free estimate online. We'll come out, take a look and give you a written quote.")}
"""
    svc = {"@type": "Service", "name": f"Roofing and exterior remodeling in {a['name']}, WI", "serviceType": "Roofing contractor",
           "provider": {"@id": BIZ_ID}, "areaServed": {"@type": "City", "name": f"{a['name']}, WI"}, "url": f"{SITE}{path}"}
    schema = ld(business_schema(), svc, breadcrumb_schema(crumbs))
    desc = f"Roofing contractor serving {a['name']}, WI. Roof replacement, siding, windows & gutters from a family-run Madison company since 1978. Call {PHONE}."
    write(path, page(path, title, desc, schema, body))
    PAGES.append((path, "0.7"))

def build_about():
    path = "/about/"
    crumbs = [("Home", "/"), ("About", path)]
    body = f"""
<section class="page-hero" aria-labelledby="page-title">
  <div class="wrap">
    <div>
      {crumbs_html(crumbs)}
      <h1 id="page-title">A Madison family business since 1978</h1>
      <p class="hero-lede">Degenhardt Home Improvement is owned by Paul &amp; Gayle Vosen, long-time Madison residents who run the company from our shop on Syene Road.</p>
      {hero_ctas()}
    </div>
    {ph_img("Paul and Gayle Vosen, owners of Degenhardt Home Improvement in Madison, WI", 1000, 800, "Owners photo", eager=True)}
  </div>
</section>

<section class="block" aria-label="Our story">
  <div class="wrap content-grid">
    <article class="prose">
      <p class="lede">Degenhardt Home Improvement Co., Inc. has been fixing and replacing roofs in Madison since 1978. More than 45 years later, we're still a local, family-run company, and the owners still live here.</p>
      <!-- REPLACE / EXPAND: add the company's real history in the owners' words (how it started, when the Vosens took over, milestones). Do not invent details. -->
      <p>We do roofing of all types, siding, windows and doors, gutters and gutter covers, soffit and fascia, and decks. Most of our work is on homes, and we also work with builders on new construction and handle light commercial projects.</p>

      <h2>How we work</h2>
      <ul class="checklist">
        <li><b>Honest inspections.</b> We show you photos and tell you what you actually need, including when a repair will do.</li>
        <li><b>Clear written quotes.</b> Materials, scope and price on paper before any work starts.</li>
        <li><b>Our own crew.</b> The people who quote your job stand behind the work.</li>
        <li><b>Clean job sites.</b> We protect your yard and clean up every day.</li>
        <li><b>Warranties.</b> Manufacturer warranties plus our own workmanship warranty.</li>
      </ul>

      <h2>Licensed, insured and local</h2>
      <p>We're fully licensed and insured, and we've built our reputation one Dane County home at a time. Free estimates and financing are available.</p>
      <!-- REPLACE: add license number(s), insurance details, manufacturer certifications and memberships if applicable. -->

      <h2>Where we work</h2>
      <p>Madison, Fitchburg, Verona, Middleton, Sun Prairie, Monona, McFarland, Oregon, Stoughton and Waunakee. <a href="/areas/">See all service areas</a>.</p>
    </article>
    {aside(path)}
  </div>
</section>
{estimate_section()}
{closing()}
"""
    schema = ld(business_schema(), {"@type": "AboutPage", "url": f"{SITE}{path}", "about": {"@id": BIZ_ID}}, breadcrumb_schema(crumbs))
    write(path, page(path, "About Degenhardt Home Improvement | Madison WI Since 1978",
                     "Family-owned by Paul & Gayle Vosen, Degenhardt Home Improvement has served Madison and Dane County since 1978. Licensed, insured, local.",
                     schema, body))
    PAGES.append((path, "0.6"))

def build_contact():
    path = "/contact/"
    crumbs = [("Home", "/"), ("Contact", path)]
    body = f"""
<section class="page-hero compact" aria-labelledby="page-title">
  <div class="wrap">
    <div>
      {crumbs_html(crumbs)}
      <h1 id="page-title">Contact us for a free estimate</h1>
      <p class="hero-lede">Call the shop, stop by on Syene Road, or send the form and we'll call you to set up a free inspection.</p>
      {hero_ctas()}
    </div>
  </div>
</section>

<section class="block" aria-label="Contact details" style="padding-bottom:clamp(3rem,6vw,4.5rem)">
  <div class="wrap info-grid" style="grid-template-columns:repeat(auto-fit,minmax(240px,1fr))">
    <div class="info"><h2>Call</h2><a class="big" href="tel:{PHONE_E164}">{PHONE}</a></div>
    <div class="info"><h2>Visit the shop</h2><address>{NAME}<br>{STREET}<br>{CITY}, {REGION} {ZIP}</address><p style="margin-top:.5rem"><a href="{MAPS_URL}" target="_blank" rel="noopener">Get directions<span class="visually-hidden"> (opens in a new tab)</span></a></p></div>
    <div class="info"><h2>Hours</h2>{hours_table()}</div>
  </div>
</section>

{estimate_section("Tell us about your project", "Send the details. We'll call to schedule a free inspection and give you a written quote.")}

<section class="block section-alt" aria-labelledby="map-title" style="padding-top:0">
  <div class="wrap">
    <h2 id="map-title" class="visually-hidden">Map</h2>
    <!-- REPLACE: Google Maps embed for the Business Profile listing:
         <iframe src="https://www.google.com/maps/embed?pb=..." title="Map to {SHORT}, {STREET}, {CITY}, WI" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe> -->
    <div class="map-box"><p>Map embed goes here<br><a href="{MAPS_URL}" target="_blank" rel="noopener">Open {STREET} in Google Maps<span class="visually-hidden"> (opens in a new tab)</span></a></p></div>
  </div>
</section>
"""
    schema = ld(business_schema(), {"@type": "ContactPage", "url": f"{SITE}{path}", "about": {"@id": BIZ_ID}}, breadcrumb_schema(crumbs))
    write(path, page(path, "Contact Degenhardt | Free Roofing Estimate Madison WI",
                     f"Contact Degenhardt Home Improvement at {STREET}, Madison, WI. Call {PHONE} or request a free roofing, siding or window estimate online.",
                     schema, body))
    PAGES.append((path, "0.8"))

def simple_page(path, title, desc, h1, inner, noindex=False, compact=True, sitemap=True, prio="0.3"):
    crumbs = [("Home", "/"), (h1, path)]
    body = f"""
<section class="page-hero compact" aria-labelledby="page-title">
  <div class="wrap"><div>{crumbs_html(crumbs)}<h1 id="page-title">{h1}</h1></div></div>
</section>
<section class="block"><div class="wrap">{inner}</div></section>
"""
    write(path, page(path, title, desc, ld(business_schema(), breadcrumb_schema(crumbs)), body, noindex=noindex))
    if sitemap:
        PAGES.append((path, prio))

def build_misc():
    simple_page("/privacy/", "Privacy Policy | Degenhardt Home Improvement", "How Degenhardt Home Improvement handles information you send through this website.",
        "Privacy policy", f"""<div class="prose legal">
      <!-- REPLACE: have this reviewed for your business and any analytics or form tools you add. -->
      <p class="lede">This page explains what information we collect through this website and how we use it.</p>
      <h2>Information you send us</h2>
      <p>When you request an estimate, we collect the details you enter: your name, phone number, email, project address, the service you're interested in and any message. We use this only to respond to your request, schedule an inspection and provide a quote.</p>
      <h2>How we share it</h2>
      <p>We don't sell your information. We share it only with service providers that help us run this website and receive form submissions, or when required by law.</p>
      <h2>Cookies and analytics</h2>
      <p>This website does not set advertising cookies. If we add analytics in the future, we'll update this page.</p>
      <h2>Contact</h2>
      <p>Questions about your information? Call <a href="tel:{PHONE_E164}">{PHONE}</a> or write to us at {NAME}, {STREET}, {CITY}, {REGION} {ZIP}.</p>
      <p><small>Last updated {date.today():%B %Y}.</small></p>
    </div>""")
    simple_page("/thank-you/", "Thanks, We Got Your Request | Degenhardt", "Thanks for requesting a free estimate from Degenhardt Home Improvement.",
        "Thanks, we got your request", f"""<div class="center-page"><div>
      <p class="lede">We'll call you within one business day to set up your free inspection. If it's urgent, call the shop now.</p>
      <div class="hero-ctas" style="margin-top:1.5rem"><a class="btn btn-amber btn-lg" href="tel:{PHONE_E164}">Call {PHONE}</a><a class="btn btn-dark btn-lg" href="/">Back to the homepage</a></div>
    </div></div>""", noindex=True, sitemap=False)
    # 404 (served by most static hosts from /404.html)
    crumbs = [("Home", "/"), ("Page not found", "/404.html")]
    body = f"""
<section class="page-hero compact" aria-labelledby="page-title">
  <div class="wrap"><div><h1 id="page-title">We couldn't find that page</h1>
  <p class="hero-lede">The link may be old, or the page may have moved. Try one of these instead, or call us.</p>
  <div class="hero-ctas"><a class="btn btn-amber btn-lg" href="/">Go to the homepage</a><a class="btn btn-glass btn-lg" href="tel:{PHONE_E164}">{svg(I['phone'])} {PHONE}</a></div></div></div>
</section>
<section class="block"><div class="wrap"><ul class="tiles-3">{''.join(tile(s) for s in SERVICES)}</ul></div></section>
"""
    out = head("Page Not Found | Degenhardt Home Improvement", "The page you're looking for couldn't be found.", "/404.html", ld(business_schema()), noindex=True)
    (ROOT / "404.html").write_text(out + header("/404.html") + '<main id="main">\n' + body + "\n</main>\n" + footer())

def build_meta_files():
    today = date.today().isoformat()
    urls = "\n".join(f"  <url><loc>{SITE}{p}</loc><lastmod>{today}</lastmod><priority>{pr}</priority></url>" for p, pr in PAGES)
    (ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n')
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nDisallow: /thank-you/\n\nSitemap: {SITE}/sitemap.xml\n")
    (ROOT / "favicon.svg").write_text(LOGO.replace(' aria-hidden="true"', ' xmlns="http://www.w3.org/2000/svg"'))

def main():
    build_home()
    for s in SERVICES:
        build_service(s)
    build_areas_index()
    for a in AREAS:
        build_area(a)
    build_about()
    build_contact()
    build_misc()
    build_meta_files()
    print(f"Built {len(PAGES)} indexed pages + thank-you + 404")

if __name__ == "__main__":
    main()
