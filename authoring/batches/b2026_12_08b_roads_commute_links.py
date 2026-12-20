"""Batch 2026-12-08b: potholes, the daily commute, traffic AI, and four missing nexus links.

  roads     pothole counts and repairs (news, to verify), AI pothole surveys, dashcam mapping
  commute   how long trips take at rush hour (TomTom, traffic police), hours lost a year
  links     a cleaner grid by 2030 (CEA) for the 2050 pathway
  hinterland  alternate wetting and drying raises nitrous oxide from rice fields
  risks     KC Valley water quality, antibiotics in milk (One Health); described, not modelled

News figures are marked "to verify" in their notes: several reports disagree, and the city's own pothole data is not published.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from contexts import ctx
from b2026_11_28c_playbooks import PB as _PB

BATCH = "2026-12-08b-roads-commute-links"


def E(id, title, authors, year, typ, pr, grade, kp, numbers, use, url, topics, place):
    return dict(id=id, title=title, authors=authors, year=year, type=typ, peer_reviewed=pr, evidence_grade=grade, key_points=kp, numbers=numbers,
                use_note=use, url=url, topics=topics, place=place, batch=BATCH)


R, T = "roads_infrastructure", "transport_traffic"
EVIDENCE = [
 E("dh_potholes_rise_2025", "BBMP spends Rs 12 crore but Bengaluru sees 63% rise in potholes (Deccan Herald, 2025)", "Deccan Herald", 2025, "news", False, "news",
   "Potholes rose by 63% even after about Rs 12 crore was spent on filling them. Figures from a news report; to verify against city records.",
   "Rs 12 crore spent; potholes +63%", "Roads: why potholes come back.",
   "https://www.deccanherald.com/india/karnataka/bengaluru/bbmp-spends-rs-12-cr-but-bengaluru-sees-63-rise-in-potholes-3696898", [R], "Bengaluru"),
 E("dh_potholes_dataset_2025", "Outer Bengaluru in worst shape, as dataset shows reality of pothole conditions (Deccan Herald, 2025)", "Deccan Herald", 2025, "news", False,
   "news", "A dataset built from citizen complaints and traffic police inputs: about 9,973 potholes on ward roads and 4,400 on arterial and sub-arterial roads. "
   "West Corporation had the most potholes (3,639) and the lowest repair rate; North Corporation fixed 3,057 of 4,870 (62.8%). Read from a search summary; "
   "the article could not be opened, so the figures are to verify.", "Ward roads 9,973; main roads 4,400; West 3,639; North 3,057 of 4,870 fixed",
   "Roads: where potholes are most numerous.",
   "https://www.deccanherald.com/india/karnataka/bengaluru/outer-bengaluru-in-worst-shape-as-dataset-showsreality-of-pothole-conditions-3739487", [R], "Bengaluru"),
 E("theweek_potholes_2025", "'City of potholes'? Why Bengaluru's road crisis persists (The Week, 27 September 2025)", "The Week", 2025, "news", False, "news",
   "Municipal data in September 2025: 14,795 potholes identified, 8,046 still to be repaired. Attribution to verify.", "14,795 identified; 8,046 unrepaired",
   "Roads: the size of the backlog.", "https://www.theweek.in/news/india/2025/09/27/city-of-potholes-why-bengaluru-s-road-crisis-persists-despite-political-corruption-claims.html",
   [R], "Bengaluru"),
 E("dh_gba_potholes_2025", "GBA makes big claim over Bengaluru potholes (Deccan Herald, December 2025)", "Deccan Herald", 2025, "news", False, "news",
   "The GBA Chief Commissioner said 22,539 potholes had been filled since April 2025 (7 December 2025), up from about 18,000 in early November; a new app "
   "will collect feedback after repairs. Earlier citizen reporting app: Raste Gundi Gamana. To verify.", "22,539 filled April-December 2025",
   "Roads: repairs claimed.", "https://www.deccanherald.com/india/karnataka/bengaluru/gba-makes-big-claim-over-bengaluru-potholes-3790779", [R], "Bengaluru"),
 E("yourstory_ai_potholes_2025", "Bengaluru East deploys AI to detect potholes (YourStory)", "YourStory", 2025, "news", False, "news",
   "Bengaluru East City Corporation uses vehicle-mounted cameras and AI to find potholes and road damage. Year to verify.", "",
   "Roads: AI surveys already used in the city.", "https://yourstory.com/ai-story/bengaluru-ai-pothole-detection-road-monitoring", [R, "governance_data"], "Bengaluru"),
 E("swarajya_ai_potholes_north", "AI survey detects over 14,000 potholes on North Bengaluru roads (Swarajya)", "Swarajya", 2025, "news", False, "news",
   "An AI-based road survey found more than 14,000 potholes in North Bengaluru. Year and method to verify.", "Over 14,000 potholes (North)",
   "Roads: AI surveys find more than complaints do.", "https://swarajyamag.com/news-brief/ai-survey-detects-over-14000-potholes-on-north-bengaluru-roads",
   [R, "governance_data"], "Bengaluru"),
 E("iwatchroad_2025", "iWatchRoad v2: pothole detection, geospatial mapping and intelligent road governance (arXiv, 2025)", "NISER Bhubaneswar team", 2025, "paper",
   False, "descriptive", "Dashcam video, a YOLO detector trained on over 7,000 Indian road frames, GPS tags and OpenStreetMap; later uploads check whether repairs "
   "held. Licence is non-commercial (to check before reuse).", "7,000+ annotated frames", "Roads: how dashcam pothole mapping works.",
   "https://arxiv.org/abs/2510.16375", [R, "governance_data"], "India"),
 E("dc_tomtom_2025", "Bengaluru named world's second most congested city in 2025 (Deccan Chronicle)", "Deccan Chronicle", 2026, "news", False, "news",
   "TomTom Traffic Index 2025: second most congested city in the world; 168 hours a year lost per commuter; rush-hour speed 13.9 km/h, down from about 18 km/h "
   "in 2024.", "168 hours a year lost; 13.9 km/h at rush hour", "Commute: hours lost.",
   "https://www.deccanchronicle.com/nation/bengaluru-named-worlds-second-most-congested-city-in-2025-1931959", [T], "Bengaluru"),
 E("scroll_traffic_cost", "Why Bengaluru has among the worst traffic in India (Scroll)", "Scroll", 2025, "news", False, "news",
   "A 2023 study puts the cost of congestion at about Rs 20,000 crore a year; another estimate is Rs 19,725 crore. Older and narrower estimates differ and "
   "should not be added together. Year of article to verify.", "About Rs 20,000 crore a year", "Commute: cost to the city.",
   "https://scroll.in/article/1085588/why-bengaluru-has-among-the-worst-traffic-in-india", [T], "Bengaluru"),
 E("arcadis_astram", "Transforming Bengaluru traffic with the ASTraM initiative (Arcadis)", "Arcadis", 2024, "website", False, "expert_opinion",
   "ASTraM predicts congestion hot spots and simulates event disruptions using Google, Bing and TomTom data. Claims of up to 20% less congestion on "
   "critical corridors and 30% faster emergency response come from the firm that built it.", "Up to -20% congestion (vendor claim)",
   "Traffic: AI already used by the traffic police.", "https://www.arcadis.com/en/projects/asia/india/transforming-bengaluru-traffic-with-the-astram-initiative/", [T],
   "Bengaluru"),
 E("hans_btp_google", "Bengaluru becomes first city to collaborate with Google to ease traffic congestion (The Hans India)", "The Hans India", 2024, "news", False,
   "news", "Traffic police and Google pilot signal-timing changes to cut waiting at signals, and show speed limits on Google Maps.", "",
   "Traffic: signal timing from navigation data.", "https://thehansindia.com/karnataka/bengaluru-becomes-first-city-to-collaborate-with-google-to-ease-traffic-congestion-755530",
   [T], "Bengaluru"),
 E("dh_signal_countdown_2025", "How Bengaluru rewired its traffic signals to beat gridlock (Deccan Herald, December 2025)", "Deccan Herald", 2025, "news", False, "news",
   "Drivers using navigation apps or in-car systems can see the time left on red and green lights; linked with ASTraM for incidents.", "",
   "Traffic: signal countdowns in navigation apps.", "https://www.deccanherald.com/opinion/how-bengaluru-rewired-its-traffic-signals-to-beat-gridlock-3832080", [T],
   "Bengaluru"),
 E("cea_optimal_mix_2023", "Report on optimal generation capacity mix for 2029-30, version 2.0 (CEA, 2023; summary by Power Line)", "Central Electricity Authority",
   2023, "report", False, "modelled", "India's average grid emission factor is projected to fall to about 0.477 kg CO2 per kWh (net) by 2029-30, as coal's share "
   "of generation falls to about 55%. Read from a trade-press summary; to verify against section 10 of the CEA report.", "0.477 kg CO2/kWh in 2029-30",
   "Cleaner-grid option on the 2050 page.", "https://powerline.net.in/2023/06/06/demand-projections-key-highlights-of-the-ceas-revised-report-on-the-optimal-generation-mix/",
   ["energy_power", "climate_risk"], "India"),
 E("fssai_nmqs_2019", "National Milk Safety and Quality Survey 2018 (FSSAI, final report October 2019)", "Food Safety and Standards Authority of India", 2019, "report",
   False, "descriptive", "77 of 6,432 milk samples (1.2%) had antibiotic residues above the permitted limits; Madhya Pradesh had the most (23 of 335). Aflatoxin "
   "M1 and antibiotics were a bigger problem than adulteration. Karnataka's figures are in the state tables (to read).", "1.2% of samples above antibiotic limits",
   "Dairy: antibiotics in milk (One Health).", "https://mail.fssai.gov.in/upload/uploadfiles/files/Report_Milk_Survey_NMQS_Final_18_10_2019.pdf",
   ["stray_animals_onehealth", "public_health", "food_security"], "India"),
 E("dh_iisc_kolar_metals", "IISc warns of heavy metals in Kolar lakes (Deccan Herald)", "Deccan Herald", 2018, "news", False, "news",
   "An IISc report to the High Court found heavy metals in water from two KC Valley treatment outlets and two Kolar lakes (Lakshmisagara and Narasapura). "
   "The state says the water meets norms; a later IISc study (2023) reports better groundwater. Year to verify.", "",
   "KC Valley: water-quality risk.", "https://www.deccanherald.com/india/karnataka/bengaluru/iisc-warns-of-heavy-metals-in-kolar-lakes-695344.html",
   ["wastewater_reuse", "water_quality", "farmer_welfare"], "Kolar"),
 E("cm_kc_monitoring", "KC Valley project: monitoring lapses, data gaps raise doubts over treated water quality (Citizen Matters)", "Citizen Matters", 2024, "news",
   False, "news", "Neither IISc nor KSPCB has released its water-quality reports or data for KC Valley; only news reports describe them. Year to verify.", "",
   "KC Valley: the data is not public.", "https://citizenmatters.in/kc-valley-project-paani-earth-bwssb-kspcb-iisc/", ["wastewater_reuse", "water_quality", "governance_data"],
   "Kolar"),
]


def P_(module, id, label, value, unit, status, low=None, high=None, source="", notes=""):
    d = dict(id=id, module=module, label=label, value=value, unit=unit, status=status, source=source, notes=notes)
    if low is not None: d.update(low=low, high=high)
    return d


NEW_PARAMETERS = [
 P_("commute", "tomtom_10km_min", "Time for 10 km on an average day (TomTom)", 36, "min", "sourced", source="tomtom_index_2025", notes="2025"),
 P_("commute", "tomtom_10km_rush_min", "Time for 10 km in the evening rush (TomTom)", 45, "min", "sourced", source="tomtom_index_2025", notes="2025"),
 P_("commute", "police_rush_kmh", "Average rush-hour speed (traffic police)", 18.2, "km/h", "sourced", source="dh_btp_speed_2025", notes="2025; TomTom gives 13.9-15.8"),
 P_("commute", "hours_lost_yr", "Hours a year lost to traffic per commuter (TomTom)", 168, "hours", "sourced", source="dc_tomtom_2025"),
 P_("commute", "work_days_yr", "Days a year with a commute", 240, "days", "assumption", 200, 300, notes="About 5 days a week, 48 weeks"),
 P_("hinterland", "awd_n2o_rise_pct", "Rise in nitrous oxide from rice fields under alternate wetting and drying", 105, "%", "sourced", source="jiang2019_awd_ghg",
    notes="From a small base"),
 P_("hinterland", "rice_n2o_share", "Share of rice's carbon footprint that is field nitrous oxide under flooding", 0.08, "fraction", "assumption", 0.03, 0.15,
    notes="Small under continuous flooding; replace with a field study for Karnataka"),
 P_("links", "grid_2030_kg_per_kwh", "Grid carbon per unit in 2029-30 (CEA plan)", 0.477, "kg CO2/kWh", "sourced", source="cea_optimal_mix_2023",
    notes="Net, all-India; to verify against the CEA report. Held flat after 2030 (no source for later years)"),
]


def C(id, title, place, ctxname, period, topics, itype, desc, status, summary, pre, lessons, ev, grade="news", cost="medium"):
    return dict(id=id, title=title, place=place, period=period, topics=topics, intervention_type=itype, description=desc,
                outcome=dict(status=status, summary=summary, metrics=[]), context=ctx(ctxname), preconditions=pre, mechanism="", lessons=lessons,
                cost_class=cost, levers=[], evidence_grade=grade, sources=[], verification="to_verify", evidence_ids=ev, batch=BATCH)


CASES = [
 C("bengaluru_ai_pothole_survey", "AI pothole surveys in Bengaluru East and North", dict(city="Bengaluru", country="India", level="city"), "karnataka", "2025-",
   [R, "governance_data"], "technology", "Vehicle-mounted cameras and AI map potholes and road damage street by street", "new",
   "North's survey found over 14,000 potholes, about as many as the whole city's complaint list; whether repairs follow is not yet reported",
   ["gis_base_maps", "open_data", "enforcement_capacity"], "A survey finds more than complaints do; publish it and check the repairs",
   ["yourstory_ai_potholes_2025", "swarajya_ai_potholes_north"]),
 C("bengaluru_pothole_drives", "Bengaluru's pothole-filling drives (2025)", dict(city="Bengaluru", country="India", level="city"), "karnataka", "2025",
   [R], "programme", "Deadline-driven drives to fill reported potholes across the five corporations", "mixed",
   "Over 22,000 filled by December 2025, but potholes rose 63% after an earlier ₹12 crore round: patches fail where water stands and roads are dug up again",
   ["enforcement_capacity", "open_data"], "Fix the drainage and the digging, not only the hole",
   ["dh_potholes_rise_2025", "dh_gba_potholes_2025", "theweek_potholes_2025"]),
]


def PB(*a, **k):
    d = _PB(*a, **k); d["batch"] = BATCH; d["economic"] = []
    return d


PLAYBOOKS = [
 PB("dashcam_road_condition", "Map road damage from bus and truck dashcams", [R, "governance_data"],
    "Potholes are found only when people complain, and nobody checks whether a repair held. Buses and garbage trucks already drive most roads every day.",
    ["ward", "city"], ["BMTC", "GBA roads and engineering", "Traffic police", "A college or start-up"],
    [("Cameras on vehicles that already go everywhere", "Dashcams with GPS on buses and waste trucks"),
     ("Detection model", "An open or licensed model trained on Indian roads finds potholes and cracks"),
     ("Public map", "Every pothole on an open map with the date found, the date fixed and whether it came back"),
     ("Repair check", "Later drives show whether the patch held")],
    [("Pilot one corporation", "Fit cameras on 50-100 buses for a monsoon season; compare with complaints.", "BMTC, GBA"),
     ("Check the model", "Engineers check a sample of detections on the ground; fix false alarms.", "GBA engineering, a college"),
     ("Publish and assign", "Put detections on an open map and send each to the ward engineer with a deadline.", "GBA"),
     ("Pay for results", "Tie maintenance contracts to the share of the network free of potholes.", "GBA")],
    ["Cameras record people and number plates: blur faces and plates and keep only road data",
     "False alarms waste crews' time unless the model is checked", "A map with no repair budget only shows the problem"],
    cost="Indicative only: dashcams cost a few thousand rupees each; the model, data and checking cost more (to verify)", time="One monsoon for a pilot",
    upkeep="Model updates and data hosting every year", benefits=["Potholes found before crashes", "Repairs that can be checked", "Data for paying contractors by results"],
    examples=["bengaluru_ai_pothole_survey", "chile_crema", "fixmystreet"], methods=["pothole_ml", "pci"], ev=["iwatchroad_2025", "swarajya_ai_potholes_north"]),
 PB("potholes_start_with_water", "Stop potholes coming back: water and digging first", [R, "flooding_drainage"],
    "Water standing on a road softens it and traffic breaks it up; trenches dug for pipes and cables are often patched badly. Filling holes alone does not last.",
    ["ward", "city"], ["GBA roads and engineering", "BWSSB", "BESCOM and telecom firms", "Ward committee"],
    [("Drain the road", "Camber, side drains and clear inlets so water runs off"), ("One dig, then restore", "Utilities dig together and restore to the same standard"),
     ("Proper patching", "Cut square, clean, tack coat and compact, not loose fill")],
    [("Map where holes return", "Overlay pothole reports with flood-prone spots and recent digging.", "GBA"),
     ("Fix the water", "Clear or add side drains where water stands on the road.", "GBA, BWSSB"),
     ("Coordinate digging", "One permit calendar for all utilities on a road; deposit refunded only after a proper restoration.", "GBA"),
     ("Patch properly", "Use the standard patching method and record each repair.", "Contractors, ward engineer")],
    ["Takes longer than a quick fill before a deadline", "Utilities resist sharing a calendar and paying deposits"],
    cost="Indicative only (to verify)", time="One or two monsoons", upkeep="Drain cleaning before each monsoon",
    benefits=["Fewer potholes coming back", "Less flooding on roads", "Fewer crashes from swerving"], examples=["bengaluru_pothole_drives", "tender_sure"],
    methods=["pci"], ev=["dh_potholes_rise_2025", "dh_gba_potholes_2025"]),
]
