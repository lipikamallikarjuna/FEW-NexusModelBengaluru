"""Batch 2026-12-10: what it takes to deliver each guide, and what things should cost against what they are costing.

Every guide (playbook) gets a `delivery` block, shown on its page as "What it takes":
  - stages from survey to upkeep, with typical months for each, and the usual causes of delay;
  - where the money goes: the cost built up from materials, labour and machines, the contractor's overheads and profit,
    tax, design and supervision, and a contingency;
  - the contract (how the work is bought and paid for, the defect period) and who usually pays;
  - resources (materials, equipment and worker-days) per unit;
  - "should cost against is costing": the guide's indicative unit cost next to what Bengaluru and other cities have paid.
Projects on the Promises timeline also get a cost per unit (per km, per MLD, per MW, per tonne) with comparisons.

Rules (the project's "no invented numbers" rule applies):
  - Rates with a published source carry it (MoRTH Standard Data Book for overheads and profit; GST notifications; the Karnataka
    minimum wage; reported tender and project costs).
  - Splits of the direct cost (materials, labour, machines), stage lengths and quantities that are not in a source are marked
    "assumption" (typical values, to check against a rate analysis or a tender) or "derived" (worked out from a stated
    specification). Nothing here is an estimate for a real tender.
  - Costs are rupees of the year reported, not adjusted for inflation.
"""
import os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b2026_12_08b_roads_commute_links import E as _E
import b2026_12_09_project_timeline as TL

BATCH = "2026-12-10-delivery"
GOV, MF, RD, TR, W, SW, EN, FL = ("governance_data", "municipal_finance", "roads_infrastructure", "transport_traffic", "water_supply",
                                  "solid_waste", "energy_power", "flooding_drainage")
SUMMARY = "Read from a search summary of the source; to verify against the original."


def E(*a):
    d = _E(*a)
    d["batch"] = BATCH
    return d


EVIDENCE = [
 E("morth_sdb_2019", "Standard Data Book for Analysis of Rates, Second Revision (Ministry of Road Transport and Highways / IRC, 2019)", "MoRTH; Indian Roads Congress", 2019,
   "report", False, "descriptive",
   "The rate for a road item is built from the cost of materials, labour and machines, plus overheads of 10% (large projects), 12% (medium) or 15% (small) for road works and 25% for bridges, plus a contractor's profit of 10%. Some project analyses still use 8% overheads. " + SUMMARY,
   "Overheads 10-15% (roads), 25% (bridges); profit 10%", "Cost build-up of works in the 'What it takes' section.",
   "https://law.resource.org/pub/in/bis/irc/mort.sdb.02.2019.pdf", [RD, MF], "India"),
 E("gst_works_2025", "GST on works contracts for government from 22 September 2025 (GST Council, 56th meeting, FAQ)", "GST Council", 2025,
   "report", False, "descriptive",
   "From 22 September 2025 the concessional 12% rate for works contracts supplied to governments and local authorities was withdrawn, so most such contracts carry 18% GST with input tax credit (SAC 9954). Secondary summaries disagree on a few items. " + SUMMARY,
   "18% GST on most government works contracts (was 12%)", "Tax line in the cost build-up of works.",
   "https://gstcouncil.gov.in/sites/default/files/2025-09/faq.pdf", [MF], "India"),
 E("kar_minwage_construction_2025", "Karnataka minimum wages, building and other construction work, 1 April 2025 to 31 March 2026 (WageIndicator summary of the state notification)", "Government of Karnataka, Labour Department (via WageIndicator)", 2025,
   "website", False, "descriptive",
   "Unskilled construction workers: Rs 692.51 a day in Zone 1 (Bengaluru), Rs 637.91 in Zone 2 and Rs 588.28 in Zone 3, total of basic and dearness allowance. A 2026 revision raised minimum wages across 81 employments; its construction rate was not found. To verify against the gazette.",
   "Rs 692.51 a day, unskilled, Bengaluru (2025-26)", "Labour cost per worker-day in 'What it takes'.",
   "https://wageindicator.org/en-in/work-in-india/minimum-wage31024-karnataka/32069-building-and-other-construction-works", [MF], "Karnataka"),
 E("dh_whitetopping_vs_asphalt_2025", "Decoding Bengaluru's white-topping vs asphalt debate (Deccan Herald, 2025)", "Deccan Herald", 2025,
   "news", False, "news",
   "White-topping started at about Rs 9-10 crore per km and rose to Rs 12-16 crore per km; one package was Rs 11.59 crore per km including lane widening and footpaths; reports put it at about four times asphalt, which costs about Rs 0.75-1 crore per km. " + SUMMARY,
   "White-topping Rs 9-16 crore/km; asphalt Rs 0.75-1 crore/km", "Should cost against is costing, roads.",
   "https://www.deccanherald.com/india/karnataka/bengaluru/decoding-bengaluru-s-white-topping-vs-asphalt-debate-3372145", [RD, MF], "Bengaluru"),
 E("swarajya_whitetopping_2026", "Karnataka approves Rs 2,321 crore plan to white-top 88 Bengaluru roads (Swarajya, November 2026)", "Swarajya", 2026,
   "news", False, "news",
   "A Rs 2,321 crore plan to white-top 88 roads, to be run by Bengaluru Smart Infrastructure (B-SMILE), at an average of Rs 17.7 crore per km; tenders within three months. " + SUMMARY,
   "Rs 17.7 crore per km (average, 2026)", "Should cost against is costing, roads.",
   "https://swarajyamag.com/news-brief/karnataka-approves-rs-2321-crore-plan-to-white-top-88-bengaluru-roads-tenders-in-three-months", [RD, MF], "Bengaluru"),
 E("dh_tendersure_cbd", "23 CBD roads to be spruced up under TenderSURE (Deccan Herald)", "Deccan Herald", 2018,
   "news", False, "news",
   "Smart City TenderSURE stretches of 20.19 km at an estimated Rs 255 crore (about Rs 12.6 crore per km, this project's division). " + SUMMARY,
   "20.19 km, Rs 255 crore", "Should cost against is costing, complete streets.",
   "https://www.deccanherald.com/india/karnataka/bengaluru/23-cbd-roads-be-spruced-under-676626.html", [RD, TR], "Bengaluru"),
 E("mnre_rts_benchmark_2024", "MNRE benchmark cost for residential rooftop solar, from 13 February 2024 (pv magazine India)", "Ministry of New and Renewable Energy (via pv magazine India)", 2024,
   "news", False, "news",
   "Benchmark cost Rs 50,000 per kW for the first 2 kW and Rs 45,000 per kW for each further kW (Rs 55,000 and Rs 49,500 in special-category states); a 3 kW system is about Rs 1.45 lakh. Vendor quotes are often higher. The central subsidy is separate. " + SUMMARY,
   "Rs 50,000/kW (first 2 kW), Rs 45,000/kW after", "Should cost against is costing, rooftop solar.",
   "https://www.pv-magazine.com/?p=252438", [EN], "India"),
 E("bwssb_nine_stps_2026", "BWSSB calls tenders for nine STPs in Bengaluru with 535 MLD treatment capacity (Bioenergy Times, July 2026)", "Bioenergy Times", 2026,
   "news", False, "news",
   "Nine new sewage treatment plants totalling 535 MLD for Rs 2,071.21 crore (about Rs 3.9 crore per MLD, this project's division); the state and BWSSB each pay 25% and loans the rest. " + SUMMARY,
   "535 MLD for Rs 2,071.21 crore", "Should cost against is costing, sewage treatment.",
   "https://bioenergytimes.com/bwssb-calls-tenders-for-nine-stps-in-bengaluru-with-535-mld-treatment-capacity/", [W, SW], "Bengaluru"),
 E("dh_swd_cost_triples", "Cost of remodelling Bengaluru's drains jumps three times (Deccan Herald, 2022)", "Deccan Herald", 2022,
   "news", False, "news",
   "Remodelling the city's 842 km of storm-water drains was estimated at Rs 6,328 crore (about Rs 7.5 crore per km, this project's division). " + SUMMARY,
   "842 km for Rs 6,328 crore", "Should cost against is costing, drains.",
   "https://www.deccanherald.com/india/karnataka/bengaluru/cost-of-remodelling-bengalurus-drains-jumps-three-times-1065065.html", [FL, MF], "Bengaluru"),
 E("dtnext_chennai_swd", "88% of storm-water drain works finished, claims Greater Chennai Corporation (DT Next)", "DT Next", 2024,
   "news", False, "news",
   "Rs 6,475 crore spent across schemes since 2022 on 1,398 km of storm-water drains in Chennai, 1,235 km completed (a rough Rs 4.6 crore per km; scopes differ). " + SUMMARY,
   "1,398 km, Rs 6,475 crore", "Comparison for drain costs (rough).",
   "https://www.dtnext.in/amp/story/news/chennai/88-of-swd-works-finished-claims-gcc-denizens-flag-inconsistencies", [FL], "Chennai"),
 E("nk_metro_cost_per_km_2026", "Bengaluru Pink Line underground cost tops Rs 1,000 crore per km (News Karnataka, October 2026)", "News Karnataka", 2026,
   "news", False, "news",
   "Metro Phase 2 revised to about Rs 541 crore per km for 75.06 km; the Pink Line's underground section about Rs 1,008 crore per km; Phase 3A about Rs 776 crore per km; an elevated corridor elsewhere put at Rs 150-200 crore per km. " + SUMMARY,
   "Phase 2 Rs 541 crore/km; underground Rs 1,008 crore/km", "Metro cost per km.",
   "https://newskarnataka.com/bengaluru/bengaluru-pink-line-underground-cost-tops-rs-1000-crore-km/19102026/", [TR, MF], "Bengaluru"),
 E("pib_chennai_metro_ph2", "Chennai Metro Rail Phase 2 approved: 118.9 km at Rs 63,246 crore (PIB, 2024)", "Press Information Bureau", 2024,
   "report", False, "descriptive",
   "The Union Cabinet approved Chennai Metro Phase 2, 118.9 km at an estimated Rs 63,246 crore (about Rs 532 crore per km, this project's division). " + SUMMARY,
   "118.9 km, Rs 63,246 crore", "Metro comparison.",
   "https://static.pib.gov.in/WriteReadData/specificdocs/documents/2024/dec/doc20241210468401.pdf", [TR], "Chennai"),
 E("ppp_indore_biocng", "Gobardhan bio-CNG plant, Indore: PPP best practice (PPP in India, Ministry of Finance)", "Department of Economic Affairs, Ministry of Finance", 2022,
   "report", False, "descriptive",
   "A 550 t/day bio-CNG plant built in 15 months for about Rs 150 crore under public-private partnership; the operator pays the city a premium of about Rs 2.5 crore a year and the city buys at least half of the gas. " + SUMMARY,
   "Rs 150 crore for 550 t/day (about Rs 27 lakh per t/day)", "Should cost against is costing, biogas; contract model.",
   "https://www.pppinindia.gov.in/bestpractices/best-practice-detail/gobardhan-bio-cng-plant", [SW, EN], "Indore"),
 E("awbi_abc_rate_2025", "AMC to pay Rs 1,650 per stray dog for sterilisation (Gujarat Samachar, July 2025)", "Gujarat Samachar", 2025,
   "news", False, "news",
   "The Animal Welfare Board of India approved Rs 1,650 per dog for recognised organisations under the Animal Birth Control Rules 2023 (Rs 976 in 2021, sterilisation and feeding). Central assistance is reported as up to Rs 800 per dog. " + SUMMARY,
   "Rs 1,650 per dog (2025); Rs 976 (2021)", "Should cost against is costing, dog birth control.",
   "https://english.gujaratsamachar.com/news/gujarat/amc-to-pay-rs-1650-per-stray-dog-for-sterilisation", ["animals_wildlife"], "Ahmedabad"),
]

S = lambda status, source="", note="": dict(status=status, source=source, note=note)

# ---------------------------------------------------------------------------------------------------------------------------
# Shared rates. Sourced where possible; the rest are typical values marked "assumption".
RATES = dict(
    overheads=dict(low=10, high=15, **S("sourced", "morth_sdb_2019", "Road works: 10% large, 12% medium, 15% small projects; used as a guide for other civil works")),
    profit=dict(low=10, high=10, **S("sourced", "morth_sdb_2019", "Contractor's profit on cost plus overheads")),
    gst=dict(low=18, high=18, **S("to verify", "gst_works_2025", "Works contracts for government, from 22 September 2025")),
    design=dict(low=2, high=5, **S("assumption", "", "Survey, design (DPR) and supervision, as a share of the contract; typical")),
    contingency=dict(low=3, high=5, **S("assumption", "", "Provision in the estimate for the unforeseen; typical")),
    wage=dict(value=692.51, unit="Rs a day", **S("to verify", "kar_minwage_construction_2025", "Minimum wage, unskilled construction worker, Bengaluru (Zone 1), 2025-26; skilled workers earn more")),
)

# ---------------------------------------------------------------------------------------------------------------------------
# Kinds of work: stages, contract, cost structure. Months and splits are typical ("assumption") unless a source is given.
ST = lambda stage, lo, hi, what: dict(stage=stage, months=[lo, hi], what=what)
KINDS = dict(
 road=dict(label="Road and street works", build="works",
   direct=[("Materials (bitumen, stone, concrete, kerbs, paint)", 55, 70), ("Machines (pavers, rollers, milling, trucks)", 15, 25), ("Labour", 10, 20)],
   stages=[ST("Survey and design", 1, 3, "Measure the road, test the base, check the drains and the utilities underneath"),
           ST("Approval and money", 1, 6, "Estimate approved, money set aside in the budget or a scheme"),
           ST("Tender and contract", 2, 4, "Bids invited on the state portal, evaluated, work order given"),
           ST("Utilities and drains first", 1, 6, "Water, sewer, power and telecom lines moved or repaired before the surface is laid"),
           ST("Build", 1, 12, "Dig out or mill, lay the base and surface, kerbs, markings"),
           ST("Defect period", 12, 36, "The contractor must repair failures at no cost; part of the payment is held back until it ends")],
   contract=dict(model="Item-rate contract (paid per measured quantity at quoted rates); larger roads as design-and-build (EPC) or hybrid annuity",
                 paid="Monthly running bills after an engineer measures the work; a share held back as security until the defect period ends",
                 defects="Usually 1 to 5 years for roads; performance contracts can run 5 to 7 years",
                 who_pays=["City corporation budget", "State grants to the city", "Central schemes", "Loans for big corridors"]),
   risks=["Utilities dug up after the road is laid", "Monsoon stops surfacing work", "Weak base or poor drainage makes new surfaces fail", "Traffic diversion permissions"],
   watch=["Thickness and layers (ask for the test reports)", "Whether drains and ducts were done first", "Defect period and who repairs failures"]),
 street=dict(label="Street redesign with utilities (footpaths, ducts, drains)", build="works",
   direct=[("Materials (concrete, pavers, kerbs, ducts, drains)", 50, 60), ("Utility shifting and ducts", 10, 20), ("Machines", 10, 15), ("Labour", 15, 20)],
   stages=[ST("Survey and design", 2, 6, "Measure the street, map every utility, design footpaths, crossings, ducts and drains with residents"),
           ST("Approval and money", 2, 6, "Estimate and design approved; money from the city, the state or a smart-city fund"),
           ST("Tender and contract", 2, 4, "One contractor for the whole street, so utilities are not dug up again"),
           ST("Utilities moved into ducts", 2, 8, "Water, sewer, power and telecom lines moved into shared ducts"),
           ST("Build", 4, 12, "Drains, footpaths, crossings, road surface, trees and lights, one block at a time"),
           ST("Defect period", 12, 36, "The contractor repairs failures at no cost")],
   contract=dict(model="Item-rate or design-and-build (EPC) contract for the whole street, with a single owner for all the utilities",
                 paid="Monthly running bills after measurement; security held back until the defect period ends",
                 defects="Usually 2 to 5 years",
                 who_pays=["City corporation budget", "Smart-city and state grants", "Utility agencies for their own lines"]),
   risks=["Utility agencies not ready to move their lines", "Shops and residents' access during work", "Design changed midway"],
   watch=["Footpath width and kerb height as built", "Whether all utilities went into the ducts", "Cost per km against similar streets"]),
 water_civil=dict(label="Earthworks for water: lakes, drains, recharge", build="works",
   direct=[("Machines (excavators, trucks for silt)", 30, 40), ("Materials (stone, concrete, pipes, plants)", 35, 45), ("Labour", 20, 30)],
   stages=[ST("Survey and design", 2, 6, "Map the catchment, levels, inflows and encroachments; design with the community"),
           ST("Approval and money", 2, 9, "Estimate approved; money from the city, state lake funds or CSR"),
           ST("Tender and contract", 2, 4, "Bids invited and evaluated"),
           ST("Clear and divert", 2, 12, "Stop sewage inflows, remove encroachments where ordered, desilt in the dry season"),
           ST("Build", 3, 18, "Bunds, inlets and outlets, wetlands, recharge wells, planting"),
           ST("Care and monitoring", 12, 60, "Water tests, weeding, desilting traps, fencing; a lake needs a keeper every year")],
   contract=dict(model="Item-rate contract for civil works; community groups or trusts for upkeep",
                 paid="Running bills after measurement; upkeep paid each year",
                 defects="Usually 1 to 2 years for civil works",
                 who_pays=["City corporation budget", "State lake and drain funds", "CSR and citizen groups", "Central schemes (AMRUT 2.0)"]),
   risks=["Sewage keeps flowing in", "Encroachment cases in court", "Work only in the dry season", "Silt with nowhere to go"],
   watch=["Is sewage still entering?", "Water test results before and after", "Who looks after it once the contract ends?"]),
 building=dict(label="Small buildings and public spaces", build="works",
   direct=[("Materials (cement, steel, blocks, roofing, fittings)", 55, 65), ("Labour", 25, 35), ("Machines and transport", 5, 10)],
   stages=[ST("Site and design", 1, 3, "Find land, check ownership, design with the people who will use it"),
           ST("Approval and money", 1, 6, "Land allotted, estimate approved, money set aside"),
           ST("Tender and contract", 2, 3, "Bids invited and evaluated"),
           ST("Build", 2, 8, "Foundations, structure, roof, services"),
           ST("Handover and running", 1, 3, "Handed to the group that will run it, with staff and an upkeep budget"),
           ST("Defect period", 12, 24, "The contractor repairs failures at no cost")],
   contract=dict(model="Item-rate contract; operation handed to a community group, cooperative or agency",
                 paid="Running bills after measurement; operating grant each year",
                 defects="Usually 1 to 2 years",
                 who_pays=["City corporation budget", "State and central schemes", "CSR"]),
   risks=["No land or disputed land", "Built but never run: no staff or upkeep money", "Neighbours object"],
   watch=["Is it open and used?", "Who runs it, and with what budget?"]),
 plant=dict(label="Treatment and recovery plants", build="works",
   direct=[("Equipment (pumps, digesters, blowers, screens, controls)", 45, 60), ("Civil works (tanks, sheds, roads)", 25, 35), ("Erection, testing and commissioning", 5, 15)],
   stages=[ST("Feasibility and project report", 3, 9, "Measure the feed (sewage, waste), choose the technology, cost it"),
           ST("Land and permits", 3, 18, "Land allotted; pollution-board consent to establish; neighbours consulted"),
           ST("Tender and contract", 3, 6, "Usually design-build-operate, so one firm is responsible for performance"),
           ST("Build and commission", 12, 30, "Civil works, equipment, trial runs until it meets the discharge or output standard"),
           ST("Operate", 60, 240, "Paid each month for treating or processing to standard; consent to operate renewed")],
   contract=dict(model="Design-build-operate (DBO) for 5 to 15 years, or public-private partnership where the operator sells the product (gas, compost, power)",
                 paid="Milestone payments for building; a fee per MLD or per tonne for operating, cut when standards are missed",
                 defects="Covered by the operating period",
                 who_pays=["Utility or city budget", "Central schemes (AMRUT 2.0, Swachh Bharat Mission)", "Loans", "Private partner (recovered from sales)"]),
   risks=["Feed not as designed (mixed waste, low sewage)", "Plant built but not run to standard", "Land and neighbour objections", "Power cost of running"],
   watch=["Monthly output and discharge tests (should be public)", "Days the plant ran", "Penalties applied for missing standards"]),
 electrical=dict(label="Electrical equipment and lighting", build="works",
   direct=[("Equipment (lights, panels, chargers, controllers)", 60, 75), ("Cabling, poles and civil works", 10, 25), ("Installation labour", 10, 15)],
   stages=[ST("Survey and design", 1, 3, "Count poles or sites, check the power supply and the load"),
           ST("Approval and money", 1, 6, "Estimate approved; scheme or budget money"),
           ST("Tender and contract", 2, 4, "Supply-and-install, or energy-saving contracts paid from savings"),
           ST("Install and connect", 1, 6, "Install, connect to the grid, test"),
           ST("Maintain", 12, 84, "Replace failures within a set time; warranty on equipment")],
   contract=dict(model="Supply, install and maintain contract; or an energy-service contract paid from the electricity saved",
                 paid="Part on supply, part on commissioning, the rest over the maintenance period",
                 defects="Equipment warranty usually 5 to 7 years for LED lights and 5 to 25 years for solar panels",
                 who_pays=["City corporation budget", "BESCOM and central schemes", "Energy-service companies (paid from savings)"]),
   risks=["Grid connection and load approval delays", "Cheap equipment that fails early", "Theft of cables"],
   watch=["How many installed and working (a public list)", "Replacement time for failures"]),
 digital=dict(label="Data, software and sensors", build="services",
   direct=[("Software and data work", 30, 50), ("Hardware (sensors, cameras, servers)", 10, 40), ("People: staff, training, support", 20, 40)],
   stages=[ST("Define what to measure and publish", 1, 3, "Decide the questions, the data and who uses it"),
           ST("Procure", 2, 4, "Buy hardware and services; check open-source options first"),
           ST("Build and test", 2, 6, "Install, connect, check the data against ground truth"),
           ST("Publish and train", 1, 3, "Open dashboard, staff trained, data released openly"),
           ST("Run and update", 12, 60, "Data kept current; sensors recalibrated; software maintained")],
   contract=dict(model="Fixed-price build plus a yearly support contract; prefer open data and open-source code so the city is not locked in",
                 paid="Milestones for building; yearly fee for support and data",
                 defects="Support and bug fixes for 1 to 3 years",
                 who_pays=["City corporation budget", "Smart-city and e-governance funds", "Research and CSR partners"]),
   risks=["Data not kept up to date", "Locked to one vendor", "Built but not used in decisions"],
   watch=["Is the data public and current?", "Is it used in decisions (meeting minutes)?"]),
 household=dict(label="Work at home or on a farm", build="household",
   direct=[("Materials and equipment", 60, 75), ("Installer or plumber labour", 15, 30), ("Transport and vendor margin", 5, 15)],
   stages=[ST("Check and plan", 0, 1, "Measure the roof, tap, plot or bill; get two or three quotes"),
           ST("Buy and install", 0, 1, "Buy the parts; a vendor or local worker installs"),
           ST("Use and maintain", 12, 120, "Clean, check and repair; keep the receipt and warranty")],
   contract=dict(model="Direct purchase from a vendor or empanelled installer; subsidy claimed where a scheme applies",
                 paid="Paid by the household, often part in advance and the rest on completion; subsidy credited later",
                 defects="Vendor warranty (ask for it in writing)",
                 who_pays=["Household or residents' association", "Subsidy schemes where available"]),
   risks=["Poor installation", "No after-sales service", "Subsidy paperwork delays"],
   watch=["Written quote and warranty", "Does it still work after a year?"]),
 green=dict(label="Planting and green spaces", build="works",
   direct=[("Labour (digging, planting, watering)", 40, 50), ("Plants, soil, compost and guards", 30, 40), ("Water and upkeep for three years", 15, 25)],
   stages=[ST("Survey", 1, 2, "Count existing trees, find space, choose native species"),
           ST("Approval and money", 1, 4, "Plan approved; budget or CSR money"),
           ST("Prepare and plant", 1, 3, "Large pits, good soil, plant at the start of the monsoon"),
           ST("Care", 24, 36, "Water, weed and replace losses for at least three years")],
   contract=dict(model="Planting and three-year maintenance contract paid by survival, or community groups with a grant",
                 paid="Part on planting, the rest each year on trees alive",
                 defects="Replacement of dead plants during the care period",
                 who_pays=["City forest cell budget", "Compensatory planting funds", "CSR"]),
   risks=["Planted in the dry season and lost", "No watering after the photo", "Wrong species"],
   watch=["Survival count after one and three years"]),
 equipment=dict(label="Vehicles and equipment", build="goods",
   direct=[("Vehicle or equipment", 70, 85), ("Fit-out and accessories", 10, 20), ("Training", 2, 10)],
   stages=[ST("Specify", 1, 2, "Decide numbers and where they go (from crash or demand maps)"),
           ST("Procure", 2, 6, "Tender or government e-marketplace (GeM)"),
           ST("Deliver and fit out", 1, 4, "Delivery, fitting, registration"),
           ST("Train and deploy", 1, 2, "Crews trained, placed, response times tracked"),
           ST("Run", 12, 96, "Fuel, crew, repairs and replacement each year")],
   contract=dict(model="Purchase through a tender or the government e-marketplace; running by the agency or a service contractor",
                 paid="On delivery and acceptance",
                 defects="Manufacturer's warranty",
                 who_pays=["State or city budget", "Central schemes", "CSR"]),
   risks=["Bought but not staffed", "No budget for fuel and repairs"],
   watch=["Response times and use, published monthly"]),
 programme=dict(label="Programme or service run by people", build="services",
   direct=[("Staff (field workers, coordinators)", 45, 70), ("Supplies and consumables", 15, 35), ("Vehicles, equipment and premises", 5, 20), ("Monitoring and administration", 5, 10)],
   stages=[ST("Design with the people it serves", 1, 3, "Who, where, how much; baseline numbers"),
           ST("Approval and money", 1, 6, "Budget line or scheme approved"),
           ST("Partner or staff selection", 1, 4, "Select NGOs, cooperatives or contractors; hire and train"),
           ST("Pilot in a few wards", 3, 12, "Run, measure, fix"),
           ST("Scale and run", 12, 60, "Every year: same budget line, same measures, published results")],
   contract=dict(model="Yearly service contract or grant to a partner (NGO, cooperative, contractor), paid against results where possible",
                 paid="Monthly or quarterly against delivered numbers (meals, dogs, households, tests)",
                 defects="Not applicable; performance reviewed each year",
                 who_pays=["City corporation budget", "State departments", "Central schemes", "CSR and philanthropy"]),
   risks=["Budget cut or released late each year", "Numbers reported but not checked", "Partner changed often"],
   watch=["Monthly numbers delivered, checked by someone independent", "Whether the money is released on time"]),
 rule=dict(label="Rules, prices and fees", build="services",
   direct=[("Staff to design, consult and enforce", 40, 60), ("Meters, IT and records", 25, 45), ("Public information", 5, 15)],
   stages=[ST("Study and draft", 2, 6, "Who pays what now; options; effect on the lowest-income households"),
           ST("Consult and approve", 2, 12, "Public consultation, regulator or council approval, notification"),
           ST("Set up systems", 3, 12, "Meters, billing, registry, enforcement teams"),
           ST("Start and review", 12, 36, "Start, publish results, review each year")],
   contract=dict(model="Done by the agency itself; meters and IT bought by tender",
                 paid="From the agency's budget; fees collected are ring-fenced where the rule says so",
                 defects="Meter warranty",
                 who_pays=["Agency budget", "Fees collected"]),
   risks=["Political reversal", "Weak enforcement", "Burdens the lowest-income households if badly designed"],
   watch=["Money collected and where it went", "Effect on the lowest-income households"]),
)

# ---------------------------------------------------------------------------------------------------------------------------
# Per guide: kind, resources per unit, labour, comparisons ("is costing"), and any contract notes.
R = lambda item, qty, status="assumption", source="", note="": dict(item=item, qty=qty, status=status, source=source, note=note)
C = lambda label, value, source, status="to verify", note="": dict(label=label, value=value, source=source, status=status, note=note)
WD = lambda text, status="assumption", source="": dict(text=text, status=status, source=source)

G = {
 # water
 "rwh_home": dict(kind="household", res=[R("Roof area served", "about 100 m² for a typical house", "assumption"), R("Sump or tank", "5,000-10,000 litres, or a recharge well 1 m wide and 3-6 m deep"), R("Pipes and filter", "gutters, 75-110 mm downpipes, first-flush diverter, sand or mesh filter")],
     labour=WD("A plumber and a helper for 1 to 3 days")),
 "rwh_apartment_campus": dict(kind="building", res=[R("Recharge wells", "one per 500-1,000 m² of paved area, 1 m wide, 6-9 m deep"), R("Sumps and pipes", "roof downpipes to existing sumps, overflow to recharge"), R("Meter and level logger", "one per block")],
     labour=WD("A well-digging team of 3-4 for about a week per well; a plumber for the pipes")),
 "recharge_wells_community": dict(kind="water_civil", res=[R("Recharge wells", "about 20 per km², 1 m wide, 6-9 m deep, with concrete rings", "derived", "", "From the guide's basis: about 20 wells per km²"), R("Silt traps", "one per well inlet")],
     labour=WD("Mannu Vaddar well-diggers: a team of 3-4 digs one well in 3 to 5 days")),
 "lake_restoration_wetland": dict(kind="water_civil", res=[R("Silt removed", "thousands of m³ per lake; trucked out or used for bunds"), R("Sewage diversion", "a channel or pipe around the lake to a treatment plant"), R("Constructed wetland", "about 5-10% of the lake area at the inlet"), R("Fencing and paths", "the lake perimeter")],
     labour=WD("Excavators and trucks in the dry season; a lake keeper and cleaning staff every year")),
 "decentralised_stp_reuse": dict(kind="plant", res=[R("Treatment tanks and equipment", "for 1 MLD: screens, biological reactor (SBR or MBBR), clarifier, filters, disinfection"), R("Land", "roughly 0.1-0.25 acre per MLD for compact plants"), R("Reuse lines", "a separate (purple) pipe network for flushing and gardens"), R("Power", "about 0.2-0.5 kWh per m³ treated")],
     labour=WD("Operator and helper on every shift; a chemist for weekly tests"),
     compare=[C("BWSSB, nine new STPs (2026)", "about Rs 3.9 crore per MLD (535 MLD for Rs 2,071 crore)", "bwssb_nine_stps_2026")]),
 "nrw_reduction": dict(kind="water_civil", res=[R("District meters", "one per zone of 1,000-3,000 connections"), R("Customer meters", "one per connection"), R("Leak detection kit", "acoustic loggers and correlators"), R("Pipe repairs", "depends on leaks found")],
     labour=WD("Leak detection crews work at night; repair crews by day"),
     contract_note="Performance-based contracts paid for litres of water saved are common for leak reduction (as in Manila and Kolkata pilots)."),
 "water_quality_testing": dict(kind="programme", res=[R("Samples", "200-500 a year per ward", "derived", "", "From the guide's basis"), R("Tests", "bacteria, nitrate, hardness, TDS; heavy metals where there is industry"), R("Lab", "an NABL-accredited laboratory")],
     labour=WD("One sampler for a few days each month; lab staff")),
 "traditional_water_revival": dict(kind="water_civil", res=[R("Silt removed", "hundreds of m³ per kalyani or tank"), R("Stone repair", "steps and walls, using the original stone where possible"), R("Inlet repair", "clear the channels that fed it")],
     labour=WD("Local masons and labourers, often with community volunteers")),
 "sponge_neighbourhood": dict(kind="water_civil", res=[R("Detention ponds", "small ponds in parks and open land"), R("Bioswales and rain gardens", "along streets and parking"), R("Permeable paving", "parking and footpath edges"), R("Recharge wells", "in parks and along drains")],
     labour=WD("Earthwork crews and landscapers; ward engineers for supervision"),
     compare=[C("Storm-drain remodelling, 158 km (2022)", "about Rs 9.5 crore per km (Rs 1,500 crore)", "swd_remodelling_reporting"), C("City drain master plan, 842 km", "about Rs 7.5 crore per km (Rs 6,328 crore)", "dh_swd_cost_triples"), C("Chennai drains since 2022, 1,398 km", "about Rs 4.6 crore per km (rough; scopes differ)", "dtnext_chennai_swd")]),
 "fair_water_tariff": dict(kind="rule", res=[R("Meters", "one working meter per connection"), R("Billing system", "slab-wise bills with a lifeline block"), R("Enrolment", "income or ration-card linked caps")],
     labour=WD("Meter readers and billing staff (existing); a team to enrol eligible households")),
 "borewell_registration_fee": dict(kind="rule", res=[R("Meters", "one per apartment or commercial borewell"), R("Registry", "online registry with location and depth")],
     labour=WD("Inspectors to register and read meters")),
 "household_water_safety": dict(kind="household", res=[R("Test", "a kit or one lab test"), R("Treatment", "boiling, chlorine, a filter or an RO unit only where needed"), R("Storage", "a covered container with a tap")],
     labour=WD("The household; a plumber only for filters")),
 "water_quality_testing_city": None,
 # waste
 "source_segregation_ward": dict(kind="programme", res=[R("Bins", "two or three per home plus sanitary bags"), R("Vehicles", "compartmented autos, about one per 1,000-1,500 homes"), R("Dry waste centre", "one per ward")],
     labour=WD("Pourakarmikas and drivers on every route; ward-level coordinators for awareness")),
 "home_composting": dict(kind="household", res=[R("Composter", "a two- or three-bin set or a pot stack"), R("Browns", "dry leaves or cocopeat")], labour=WD("The household; 10 minutes a day")),
 "biogas_wet_waste": dict(kind="plant", res=[R("Digester volume", "sized to the tonnes per day of clean wet waste"), R("Land", "about 2-3 acres per corporation-scale plant (Deccan Herald, 2026)", "to verify", "dh_gba_biogas_2026"), R("Gas upgrading", "to bio-CNG for vehicles or piped gas")],
     labour=WD("Plant operators on shifts; drivers for collection"),
     compare=[C("Indore Gobardhan bio-CNG (2022)", "about Rs 27 lakh per t/day (Rs 150 crore for 550 t/day), PPP", "ppp_indore_biocng")]),
 "wte_incineration": dict(kind="plant", res=[R("Feed", "residual (non-recyclable, non-wet) waste only"), R("Emission control", "flue-gas cleaning and continuous monitoring"), R("Ash", "a lined landfill for fly ash")],
     labour=WD("Plant operators on shifts"),
     compare=[C("Bidadi plant (11.5 MW)", "Rs 314.74 crore (about Rs 27 crore per MW)", "dh_bidadi_wte")]),
 "dry_waste_centres": dict(kind="building", res=[R("Shed", "a covered shed with a sorting floor"), R("Baler and scale", "one each"), R("Storage", "for bales until sold")],
     labour=WD("Waste-picker cooperative staff, 5-15 people per centre")),
 "legacy_landfill_biomining": dict(kind="plant", res=[R("Trommels and screens", "to sort old waste into soil, recyclables and refuse-derived fuel"), R("Leachate treatment", "for the liquid draining from the mound")],
     labour=WD("Machine operators; sorters"),
     contract_note="Usually a rate per tonne processed, paid on weighbridge records.",
     compare=[C("Mandur (2022 tender)", "about Rs 475 per tonne (Rs 95 crore for about 20 lakh tonnes; reports differ on the tonnage)", "dh_mandur_biomining"), C("Kolkata (NGT filing)", "Rs 660 per tonne", "ngt_kolkata_biomining")]),
 "landfill_neighbours": dict(kind="programme", res=[R("Health camps and water tests", "every year in the affected villages"), R("Compensation fund", "per affected household")], labour=WD("Health staff and testing labs")),
 "cnd_waste_recycling": dict(kind="plant", res=[R("Crushers and screens", "to make sand, aggregate and blocks"), R("Collection points", "one per zone")], labour=WD("Plant operators; drivers")),
 "compost_to_farms": dict(kind="programme", res=[R("Compost", "tested for metals and glass"), R("Transport", "trucks to farmer groups")], labour=WD("Drivers and a marketing coordinator")),
 "stop_open_burning": dict(kind="programme", res=[R("Leaf and dry-waste collection", "extra rounds in the dry season")], labour=WD("Ward marshals and pourakarmikas")),
 "solar_battery_recycling": dict(kind="building", res=[R("Collection centre", "a covered, fire-safe store"), R("Safety gear", "for handling batteries")], labour=WD("Trained handlers")),
 # transport and roads
 "bus_priority": dict(kind="road", res=[R("Lane marking and bollards", "both directions of the corridor"), R("Cameras", "for enforcement at intervals"), R("Stops", "upgraded where the lane runs")],
     labour=WD("Marking crews; traffic police for enforcement")),
 "adaptive_signals_junctions": dict(kind="electrical", res=[R("Junctions", "about 3 per km²", "derived", "", "From the guide's basis"), R("Detectors and controller", "per junction")],
     labour=WD("Signal technicians")),
 "complete_streets": dict(kind="street", res=[R("Footpath", "both sides, 1.8 m clear width or more", "assumption", "", "A width often cited from Indian Roads Congress footpath guidance (IRC:103); to verify"), R("Utility ducts", "under the footpath, for all agencies"), R("Drains", "rebuilt along the street"), R("Trees and lights", "along the street")],
     labour=WD("Masons, labourers and machine crews; utility agency staff"),
     compare=[C("TenderSURE, Smart City streets (20.19 km)", "about Rs 12.6 crore per km (Rs 255 crore)", "dh_tendersure_cbd"), C("TenderSURE, 2018 report", "about Rs 10 crore per km, against Rs 2.5 crore for a normal rebuild", "dh_tendersure_2018")]),
 "road_maintenance_performance": dict(kind="road", res=[R("Resurfacing (40 mm bituminous concrete, 7 m wide)", "about 660 t of mix and 36 t of bitumen per km", "derived", "morth_sdb_2019", "7,000 m² x 0.04 m x 2.35 t/m³; bitumen about 5.4% of the mix (MoRTH specification); to verify"), R("White-topping (concrete overlay)", "about 1,000-1,400 m³ of concrete per km for 7 m at 150-200 mm thickness", "derived", "", "7,000 m² x 0.15-0.20 m; thickness from IRC:SP:76; to verify")],
     labour=WD("Paver and roller crews; for concrete, curing for 14-28 days before traffic"),
     compare_note="This guide's figure is upkeep each year; the prices below are one-time costs to rebuild a km of road. A few lakh a year to keep a road good is small next to crores to rebuild it.",
     contract_note="Performance-based maintenance: the contractor is paid for keeping the road to a standard (no potholes over a set size, repaired within a set time) for 5 to 7 years.",
     compare=[C("White-topping, 94.5 km (2016)", "about Rs 10.4 crore per km (Rs 986.64 crore)", "whitetopping_reporting"), C("White-topping, later packages", "Rs 9-16 crore per km; one package Rs 11.59 crore per km with footpaths", "dh_whitetopping_vs_asphalt_2025"), C("White-topping, 88 roads (2026)", "Rs 17.7 crore per km on average", "swarajya_whitetopping_2026"), C("Asphalt road", "about Rs 0.75-1 crore per km", "dh_whitetopping_vs_asphalt_2025")]),
 "potholes_start_with_water": dict(kind="road", res=[R("Drainage", "clear side drains and road camber first"), R("Patching", "cut square, clean, tack coat, hot or cold mix, compact")],
     labour=WD("Patching crews of 4-6 with a small roller")),
 "dashcam_road_condition": dict(kind="digital", res=[R("Dashcams", "on buses and garbage trucks that already cover the city"), R("Model", "pothole detection, checked against site visits"), R("Public map", "with repair status")],
     labour=WD("A small data team; engineers to verify")),
 "dust_control": dict(kind="programme", res=[R("Sweepers", "mechanical sweepers for main roads at night"), R("Edges", "paved or planted shoulders")], labour=WD("Drivers and operators")),
 "congestion_pricing_parking": dict(kind="rule", res=[R("Signs and meters", "per parking zone"), R("Enforcement", "staff and towing")], labour=WD("Parking attendants and enforcement staff")),
 "electrification_readiness": dict(kind="electrical", res=[R("Chargers", "slow chargers at markets and stations"), R("Grid upgrade", "transformer capacity checked first")], labour=WD("Electricians; BESCOM engineers")),
 "speed_management": dict(kind="road", res=[R("Raised crossings and humps", "every 100-150 m", "derived", "", "From the guide's basis"), R("Signs and markings", "30 km/h zones")], labour=WD("Small civil crews")),
 "safe_crossings_footpaths": dict(kind="street", res=[R("Footpath", "kerbs, paving, drainage"), R("Crossings", "raised or at-grade, every 100-250 m"), R("Bollards", "to keep vehicles off")], labour=WD("Masons and labourers"),
     compare=[C("TenderSURE, Smart City streets", "about Rs 12.6 crore per km for the whole street", "dh_tendersure_cbd")]),
 "black_spot_fixes": dict(kind="road", res=[R("Raised crossings and refuges", "at the crash points"), R("Signs, lights, rumble strips", "along the 500 m stretch")], labour=WD("Small civil crews")),
 "safe_streets_lighting": dict(kind="electrical", res=[R("Poles and LED lights", "about 34 per km (one every 30 m)", "derived", "", "From the guide's basis"), R("Cabling", "underground where possible")], labour=WD("Electricians")),
 "safe_transport_women": dict(kind="building", res=[R("Stops", "lit shelters with help points, about 10 per ward"), R("CCTV and panic buttons", "on buses")], labour=WD("Civil and electrical crews; bus crew training")),
 "trauma_care_response": dict(kind="equipment", res=[R("Ambulance", "equipped for basic or advanced life support"), R("Crew", "driver and emergency technician per shift")], labour=WD("Three shifts of crew per ambulance")),
 "wildlife_crossings": dict(kind="road", res=[R("Underpass or overpass", "sized for the animals using the corridor"), R("Fencing", "to guide animals to the crossing")], labour=WD("Bridge and civil crews")),
 # energy
 "rooftop_solar_home": dict(kind="household", res=[R("Roof space", "about 10 m² per kW", "derived", "", "From the guide's basis"), R("Panels", "two 540 W panels per kW"), R("Inverter and net meter", "one each")],
     labour=WD("An installer team of 2-3 for one day"),
     compare=[C("MNRE benchmark (2024)", "Rs 50,000 per kW for the first 2 kW, Rs 45,000 per kW after", "mnre_rts_benchmark_2024")]),
 "rooftop_first_solar": dict(kind="electrical", res=[R("Roof space", "about 10 m² per kW", "derived", "", "From the guide's basis"), R("Public roofs", "schools, offices, bus depots first")], labour=WD("Installer teams"),
     compare=[C("MNRE benchmark (2024)", "Rs 50,000 per kW for the first 2 kW, Rs 45,000 per kW after", "mnre_rts_benchmark_2024")]),
 "home_energy_efficiency": dict(kind="household", res=[R("LED bulbs", "replace every old bulb and tube"), R("BLDC fans", "replace the most-used fans")], labour=WD("The household or an electrician for an hour")),
 "green_ammonia_fertiliser": dict(kind="plant", res=[R("Solar or wind plant", "a few MW"), R("Electrolyser and ammonia unit", "farm or cluster scale"), R("Storage", "safe ammonia storage")], labour=WD("Trained operators")),
 "sewage_energy_nutrients": dict(kind="plant", res=[R("Digesters", "at larger STPs"), R("Nutrient recovery", "struvite or ammonia recovery units")], labour=WD("Plant operators")),
 "vulnerability_first_planning": dict(kind="programme", res=[R("Tanks and backup lights", "at cooling and relief centres"), R("Maps", "who is exposed, ward by ward")], labour=WD("Ward staff and volunteers")),
 # food and farms
 "community_kitchens": dict(kind="programme", res=[R("Kitchens", "central or local"), R("Meals", "breakfast, lunch and dinner")], labour=WD("Cooks and servers per kitchen")),
 "terrace_kitchen_gardens": dict(kind="household", res=[R("Grow bags", "10-20 per home"), R("Compost and seeds", "local varieties")], labour=WD("The household")),
 "food_waste_redistribution": dict(kind="programme", res=[R("Vehicle and cold box", "one per area"), R("Coordinator", "one")], labour=WD("Driver and volunteers")),
 "diverse_school_meals": dict(kind="programme", res=[R("Eggs or alternatives", "per child per meal day"), R("Millets and pulses", "in the menu")], labour=WD("School cooks and helpers")),
 "healthy_food_environment": dict(kind="rule", res=[R("Menus and procurement rules", "for public canteens"), R("Labels", "front-of-pack")], labour=WD("Food safety staff")),
 "digital_farm_advisory": dict(kind="digital", res=[R("Content", "local videos and voice messages"), R("Alerts", "weather and pest")], labour=WD("Extension staff")),
 "drip_mulch_periurban": dict(kind="household", res=[R("Drip lines and filter", "per acre"), R("Mulch", "plastic or organic")], labour=WD("Farm workers for a few days")),
 # animals
 "dog_population_rabies": dict(kind="programme", res=[R("Surgery and care", "per dog: catching, surgery, 3-4 days of care, vaccination, release"), R("Centres", "ABC centres with kennels")],
     labour=WD("Catchers, vets, para-vets and kennel staff"),
     compare=[C("AWBI-approved rate (Ahmedabad, 2025)", "Rs 1,650 per dog (Rs 976 in 2021)", "awbi_abc_rate_2025")]),
 "stray_cattle_management": dict(kind="programme", res=[R("Pound or shelter space", "per animal"), R("Fodder", "per animal per day")], labour=WD("Shelter staff and catching team")),
 "pet_registration_adoption": dict(kind="programme", res=[R("Camps", "registration and adoption")], labour=WD("Vets and volunteers")),
 "humane_animal_handling": dict(kind="equipment", res=[R("Nets and padded poles", "per team"), R("Vehicle fit-out", "padded, ventilated")], labour=WD("Trained catchers")),
 "one_health_surveillance": dict(kind="programme", res=[R("Sewage and lake tests", "regular samples"), R("Joint reporting", "human and animal health")], labour=WD("Lab and field staff")),
 # heat, trees, buildings
 "urban_forest": dict(kind="green", res=[R("Trees", "about 200 per km²", "derived", "", "From the guide's basis"), R("Pits", "large pits (about 1 m³) with good soil"), R("Guards", "per tree")],
     labour=WD("Planting crews; watering for three summers")),
 "heat_action_cool_roofs": dict(kind="household", res=[R("Reflective paint", "per m² of roof"), R("Cooling points", "shade and water at work sites")], labour=WD("Painters for a day per roof")),
 "green_building_large_projects": dict(kind="rule", res=[R("Plan checks", "per large project"), R("Site inspections", "during and after construction")], labour=WD("Plan-approval engineers")),
 "pocket_parks": dict(kind="green", res=[R("Trees and shade", "on leftover plots"), R("Seating and paths", "simple")], labour=WD("Landscapers")),
 "in_situ_upgrading": dict(kind="building", res=[R("Water, toilets, drains", "per home"), R("Housing improvement", "roof, floor, walls")], labour=WD("Local masons; residents' committees")),
 "street_vendor_zones": dict(kind="building", res=[R("Marked zones", "with water, lights and toilets")], labour=WD("Small civil crews")),
 # safety and governance
 "community_safety_policing": dict(kind="programme", res=[R("Support desk", "per station"), R("Meetings", "monthly per ward")], labour=WD("Beat officers")),
 "youth_livelihood_prevention": dict(kind="programme", res=[R("Courses", "per young person"), R("Spaces", "open playgrounds and libraries")], labour=WD("Trainers and mentors")),
 "urban_poor_graduation": dict(kind="programme", res=[R("Asset or skills", "per household"), R("Stipend", "for 18-24 months")], labour=WD("Coaches, one per 50-80 households")),
 "ward_participatory_budget": dict(kind="programme", res=[R("Meetings", "area sabhas and ward committees"), R("Tracker", "online spending list")], labour=WD("Facilitators")),
 "open_budget_dashboard": dict(kind="digital", res=[R("Works list", "every work with location, cost and status"), R("Photos", "before and after")], labour=WD("Data team; engineers to upload")),
 "property_tax_gis": dict(kind="digital", res=[R("GIS survey", "every property"), R("Checks", "self-assessment against the survey")], labour=WD("Survey agency")),
 "weather_early_warning": dict(kind="digital", res=[R("Rain gauges", "working gauges in every ward"), R("Alerts", "SMS, WhatsApp, sirens")], labour=WD("Disaster cell; volunteers")),
 "ward_air_sensors": dict(kind="digital", res=[R("Sensors", "low-cost PM2.5 sensors, calibrated against a reference monitor"), R("Dashboard", "open")], labour=WD("Technician; data team")),
 "one_change_a_week": dict(kind="household", res=[R("Cards", "printed or on a phone")], labour=WD("The household")),
}
G = {k: v for k, v in G.items() if v}


def _build_up(kind):
    """Cost built up as shares of the total (midpoints), with the range for each part. Works: direct + overheads + profit, then GST
    on the contract, then design and contingency (the owner's costs). Services and household purchases have no contractor mark-ups."""
    K = KINDS[kind]
    mid = lambda a, b: (a + b) / 2
    parts = [dict(part=p, lo=a, hi=b, status="assumption", source="", note="Share of the direct cost; typical, to check against a rate analysis or tender") for p, a, b in K["direct"]]
    dsum = sum(mid(p["lo"], p["hi"]) for p in parts)
    for p in parts:  # normalise the direct split to 100
        p["mid"] = mid(p["lo"], p["hi"]) / dsum * 100
    out = [dict(p, group="direct") for p in parts]
    if K["build"] == "works":
        oh = mid(RATES["overheads"]["low"], RATES["overheads"]["high"]); pr = RATES["profit"]["low"]
        contract = 100 * (1 + oh / 100) * (1 + pr / 100)
        out += [dict(part="Contractor's overheads", mid=oh, lo=RATES["overheads"]["low"], hi=RATES["overheads"]["high"], group="contractor", **{k: RATES["overheads"][k] for k in ("status", "source", "note")}),
                dict(part="Contractor's profit", mid=(100 + oh) * pr / 100, lo=pr, hi=pr, group="contractor", **{k: RATES["profit"][k] for k in ("status", "source", "note")}),
                dict(part="GST on the contract", mid=contract * RATES["gst"]["low"] / 100, lo=18, hi=18, group="tax", **{k: RATES["gst"][k] for k in ("status", "source", "note")}),
                dict(part="Design and supervision", mid=contract * mid(RATES["design"]["low"], RATES["design"]["high"]) / 100, lo=2, hi=5, group="owner", **{k: RATES["design"][k] for k in ("status", "source", "note")}),
                dict(part="Contingency", mid=contract * mid(RATES["contingency"]["low"], RATES["contingency"]["high"]) / 100, lo=3, hi=5, group="owner", **{k: RATES["contingency"][k] for k in ("status", "source", "note")})]
    elif K["build"] == "household":
        out += [dict(part="GST on goods", mid=12, lo=5, hi=18, group="tax", status="assumption", source="", note="5% to 18% depending on the item; often included in the price")]
    elif K["build"] == "goods":
        out += [dict(part="GST", mid=18, lo=5, hi=28, group="tax", status="assumption", source="", note="Depends on the item")]
    tot = sum(p["mid"] for p in out)
    for p in out:
        p["share"] = round(p["mid"] / tot * 100, 1)
        p.pop("mid")
    return out


def delivery(pid):
    g = G[pid]; K = KINDS[g["kind"]]
    contract = dict(K["contract"])
    if g.get("contract_note"): contract["note"] = g["contract_note"]
    return dict(kind=g["kind"], kind_label=K["label"], stages=K["stages"], stages_status="assumption",
                stages_note="Typical months for each stage when things go to plan; on the Promises page, 16 of 19 big projects with a deadline ran late, by a median of four years.",
                build_up=_build_up(g["kind"]), build_type=K["build"], contract=contract, contract_status="assumption",
                resources=g["res"], labour=g["labour"], wage=RATES["wage"], compare=g.get("compare", []), compare_note=g.get("compare_note", ""), risks=K["risks"], watch=K["watch"])


# ---------------------------------------------------------------------------------------------------------------------------
# Promises timeline: cost per unit, against comparisons.
U = lambda size, unit, basis, compare=None, note="": dict(size=size, unit=unit, basis=basis, compare=compare or [], note=note)
UNIT = {
 "cauvery_stage_5": U(775, "MLD", "then", [C("Cauvery Stage VI (500 MLD)", "about Rs 13.9 crore per MLD (budget)", "dh_cauvery6_cabinet", "sourced")]),
 "cauvery_stage_6": U(500, "MLD", "now", [C("Cauvery Stage V (775 MLD)", "about Rs 7.2 crore per MLD (budget)", "cauvery5_reporting", "sourced")], "Includes pipelines and pumping from the river, not just treatment."),
 "swd_remodelling": U(158, "km", "then", [C("City drain master plan, 842 km", "about Rs 7.5 crore per km", "dh_swd_cost_triples"), C("Chennai drains since 2022", "about Rs 4.6 crore per km (rough)", "dtnext_chennai_swd")]),
 "mandur_cleanup": U(2000000, "tonne", "now", [C("Kolkata biomining (NGT filing)", "Rs 660 per tonne", "ngt_kolkata_biomining")], "Reports put Mandur at 10 to 20 lakh tonnes; at 10 lakh the cost per tonne doubles."),
 "bidadi_wte": U(11.5, "MW", "now", [], "Waste-to-energy plants cost more per MW than solar or gas, because most of the cost is handling and cleaning the waste."),
 "yelahanka_gas_plant": U(370, "MW", "now"),
 "metro_phase_1": U(42, "km", "now", [C("Phase 2 (revised)", "about Rs 541 crore per km", "nk_metro_cost_per_km_2026"), C("Chennai Phase 2 (approved)", "about Rs 532 crore per km", "pib_chennai_metro_ph2")], "Phase 1 includes 8.8 km underground."),
 "metro_phase_2": U(75.06, "km", "now", [C("Chennai Phase 2 (approved)", "about Rs 532 crore per km", "pib_chennai_metro_ph2"), C("Pink Line underground section", "about Rs 1,008 crore per km", "nk_metro_cost_per_km_2026")]),
 "metro_phase_3": U(44.65, "km", "then", [C("Elevated corridors elsewhere", "about Rs 150-200 crore per km", "nk_metro_cost_per_km_2026")], "Fully elevated."),
 "suburban_rail": U(148, "km", "then", [], "Mostly at grade and elevated on railway land."),
 "steel_flyover": U(6.7, "km", "then", [C("Ejipura elevated corridor", "about Rs 82 crore per km (budget)", "ejipura_flyover_reporting", "sourced")]),
 "ejipura_flyover": U(2.5, "km", "then", [C("Steel flyover (shelved)", "about Rs 267 crore per km (budget)", "dh_steel_flyover_2017", "sourced")]),
 "white_topping": U(94.5, "km", "then", [C("Later packages", "Rs 9-16 crore per km", "dh_whitetopping_vs_asphalt_2025"), C("88 roads (2026)", "Rs 17.7 crore per km", "swarajya_whitetopping_2026"), C("Asphalt road", "Rs 0.75-1 crore per km", "dh_whitetopping_vs_asphalt_2025")]),
}


def _timeline_with_units():
    T = TL.TIMELINE
    for p in T["projects"]:
        u = UNIT.get(p["id"])
        if not u: continue
        cost = p.get("cost_cr_now") if u["basis"] == "now" and p.get("cost_cr_now") else p.get("budget_cr_then")
        if not cost: continue
        per = cost / u["size"]
        if u["unit"] == "tonne": per_txt = f"about Rs {per * 1e7:,.0f} per tonne"
        else: per_txt = f"about Rs {per:,.1f} crore per {u['unit']}"
        p["unit_cost"] = dict(size=u["size"], unit=u["unit"], basis="cost now" if cost == p.get("cost_cr_now") else "budget then",
                              per_unit_cr=round(per, 4), text=per_txt, compare=u["compare"], note=u["note"], status="derived")
    return T


EXTRA_FILES = {"cities/bengaluru/data/projects_timeline.json": _timeline_with_units()}
PLAYBOOK_UPDATES = {pid: {"delivery": delivery(pid)} for pid in G}
