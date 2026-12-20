"""Batch 2026-11-28e: methods and cases for the new topics (water quality, buildings and large projects, weather and climate),
and food: the current state of Indira Canteens plus playbooks for community kitchens, kitchen gardens and food redistribution."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from methods import M
from contexts import ctx
BATCH = "2026-11-28e-new-topics-food"

WQ, BE, WC = "water_quality", "built_environment", "weather_climate"
METHOD_UPDATES = {}
for mid, add in {"epanet": [WQ], "qmra": [WQ], "lake_wq": [WQ], "remote_sensing": [], "energyplus": [BE], "envimet": [BE], "rooftop_potential": [BE], "sam": [BE],
                 "lcz": [BE, WC], "utci": [BE, WC], "tod_standard": [BE], "idf_curves": [WC], "wrf_chem": [WC], "lst": [WC], "crva": [WC], "heat_action_plan": [WC],
                 "rwh_design": [BE], "green_grey_portfolio": [BE], "aedes_models": [WC]}.items():
    METHOD_UPDATES[mid] = add  # merged into topics below


def _m(*a, **k):
    d = M(*a, **k); d["batch"] = BATCH; return d


METHODS = [
 _m("is10500_testing", "Drinking-water testing to IS 10500:2012", "health", "standard", "Bureau of Indian Standards", "Physical, chemical and bacteriological parameters with acceptable and permissible limits", [WQ, "public_health"]),
 _m("wqi", "Water Quality Index (WQI)", "statistics", "index", "Horton (1965); NSF; CCME", "Combines several parameters into one score for mapping and communication", [WQ, "groundwater_lakes"]),
 _m("kriging_contamination", "Geostatistical mapping of contamination (kriging)", "spatial", "method", "Matheron; applied to nitrate and fluoride mapping", "Interpolates point samples into risk maps with uncertainty", [WQ, "groundwater_lakes"]),
 _m("microbial_source_tracking", "Microbial source tracking", "health", "method", "US EPA and others", "Genetic markers to tell human sewage from animal faecal contamination", [WQ, "wastewater_reuse", "public_health"]),
 _m("sanitary_inspection", "Sanitary inspection of water sources", "health", "method", "WHO Guidelines for Drinking-water Quality", "Checklist scoring of contamination risks at wells, tanks and pipes", [WQ, "public_health"]),
 _m("water_safety_plan", "Water Safety Plans", "governance", "framework", "WHO (2004 onwards)", "Risk management from catchment to tap with monitoring and corrective actions", [WQ, "water_supply"]),
 _m("field_test_kits", "Field test kits and community testing", "participatory", "tool", "Jal Jeevan Mission guidelines", "Trained local testers screen water with kits; positives go to labs", [WQ, "governance_data"]),
 _m("chlorine_residual", "Chlorine residual monitoring", "engineering", "method", "WHO", "Checks disinfectant at taps to detect contamination in networks", [WQ, "water_supply"]),
 _m("bioclimatic_chart", "Bioclimatic design charts (Givoni, Olgyay)", "engineering", "method", "Olgyay (1963); Givoni (1976)", "Matches passive strategies to local temperature and humidity", [BE, "heat_greening"]),
 _m("ecsbc", "Energy Conservation and Sustainable Building Code", "accounting_standards", "standard", "Bureau of Energy Efficiency (2024)", "Mandatory energy and sustainability provisions for commercial buildings", [BE, "energy_power"]),
 _m("green_rating", "Green building ratings (IGBC, GRIHA, LEED)", "accounting_standards", "standard", "IGBC; TERI-MNRE; USGBC", "Rating systems for site, water, energy, materials and comfort", [BE, "energy_power", "water_supply"]),
 _m("green_roof_hydrology", "Green roof and blue roof hydrology", "hydrology", "model", "FLL guidelines; SWMM LID module", "Estimates runoff retention and cooling from vegetated and storage roofs", [BE, "flooding_drainage", "heat_greening"]),
 _m("pdec_design", "Passive downdraught evaporative cooling design", "engineering", "method", "Ford, Givoni and others", "Sizing towers that cool air by evaporation for buildings in dry climates", [BE, "energy_power"]),
 _m("bird_safe_glass", "Bird-safe glazing and dark-sky lighting guidelines", "ecology", "standard", "American Bird Conservancy; DarkSky International", "Patterned glass and shielded lighting to cut bird strikes and light pollution", [BE]),
 _m("wii_linear_infra", "Eco-friendly measures for linear infrastructure", "ecology", "standard", "Wildlife Institute of India (2016)", "Guidelines for underpasses, overpasses and alignment near wildlife habitat", [BE, "roads_infrastructure"]),
 _m("lca_buildings", "Building life-cycle assessment and embodied carbon", "engineering", "method", "EN 15978; One Click LCA; India GHG Program", "Counts emissions from materials, construction, use and demolition", [BE, "climate_risk"]),
 _m("radar_nowcasting", "Radar and satellite nowcasting", "data_ai", "method", "IMD Doppler radar; INSAT", "Short-range (0-6 h) rainfall forecasts for flood alerts", [WC, "flooding_drainage"]),
 _m("cmip6_downscaling", "Climate projection downscaling (CMIP6)", "systems", "method", "IPCC AR6; NEX-GDDP-CMIP6", "Local temperature and rainfall projections for planning", [WC, "climate_risk"]),
 _m("spi_drought", "Standardised Precipitation Index (SPI)", "statistics", "index", "McKee et al. (1993)", "Drought and wet-spell severity from rainfall records", [WC, "water_supply", "farmer_welfare"]),
 _m("imd_gridded", "IMD gridded rainfall and temperature analysis", "statistics", "method", "India Meteorological Department (0.25° rainfall, 1° temperature)", "Long-term trends and extremes from gridded station data", [WC]),
 _m("impact_forecasting", "Impact-based forecasting and early warning", "governance", "framework", "WMO; IFRC", "Forecasts expressed as expected impacts with pre-agreed actions", [WC, "climate_risk", "flooding_drainage"]),
 _m("open_meteo", "Open weather APIs (Open-Meteo)", "data_ai", "tool", "Open-Meteo (CC-BY 4.0)", "Free forecasts and reanalysis for dashboards", [WC, "governance_data"], twin="in_twin"),
]


def C(id, title, place, ctxk, period, topics, itype, desc, status, summary, lessons, level="city"):
    return dict(id=id, title=title, place=dict(city=place[0], country=place[1], level=level), period=period, topics=topics, intervention_type=itype, description=desc,
                outcome=dict(status=status, summary=summary, metrics=[]), context=ctx(ctxk), preconditions=[], mechanism="", lessons=lessons, cost_class="medium",
                levers=[], evidence_grade="descriptive", sources=[], verification="to_verify", evidence_ids=[], batch=BATCH)


CASES = [
 C("jjm_women_testers", "Jal Jeevan Mission village water testers", ("India", "India"), "india", "2019-", [WQ, "governance_data"], "programme",
   "Five women per village trained to test water with field kits; positive samples sent to labs", "mixed", "Large-scale testing capacity created; follow-up treatment and lab confirmation uneven",
   "Testing only helps if results lead to action", level="national"),
 C("flint_water_crisis", "Flint water crisis", ("Flint", "USA"), "detroit", "2014-2019", [WQ, "public_health", "governance_data"], "policy",
   "Switch of water source without corrosion control; lead leached from pipes", "failed", "Lead exposure of children and a Legionnaires' outbreak; years of litigation and pipe replacement",
   "Cost-cutting on treatment and ignoring residents' complaints turned a utility decision into a public-health disaster"),
 C("odisha_cyclone_warning", "Odisha cyclone early warning and evacuation", ("Odisha", "India"), "odisha", "1999-", [WC, "climate_risk"], "institution",
   "After the 1999 super cyclone, a disaster authority, shelters, village volunteers and impact-focused warnings", "worked",
   "Cyclone deaths fell sharply in later storms (e.g. Phailin 2013) as large evacuations were completed in time", "Warnings save lives only with shelters, drills and trusted local volunteers", level="state"),
]

PROJECTS = [
 dict(id="indira_canteens_now", name="Indira Canteens (subsidised meals)", topics=["food_security", "poverty_livelihoods"], agency="GBA and corporations", status="operational", start_year=2017, end_year=None,
      cost_crore=None, funding="Corporation and state subsidy", description="About 198 canteens selling breakfast at Rs 5 and lunch and dinner at Rs 10, with the rest of the cost subsidised.",
      progress="Complaints about quality and falling footfall; food safety notices at three kitchens (Aug 2026); GBA considering Nandini outlets in canteen premises.",
      concerns=["Food quality and hygiene", "Under-funding of the per-meal subsidy", "Canteens active only 2-3 hours a day"], related_cases=["indira_canteens", "amma_canteens"],
      related_playbooks=["community_kitchens"], sources=["https://www.deccanherald.com/amp/story/india%2Fkarnataka%2Fbengaluru%2Fgba-mulls-running-nandini-outlets-at-indira-canteens-3825832",
      "https://thelogicalindian.com/indira-canteens-bengaluru-fda-notice-121951/"], verification="verified", as_of="2026-11-28", batch=BATCH),
]

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b2026_11_28c_playbooks import PB  # noqa: E402  (same helper)
PLAYBOOKS = [
 PB("community_kitchens", "Running subsidised community kitchens that people keep using", ["food_security", "poverty_livelihoods", "nutrition_health"],
    "Subsidised canteens lose quality and footfall when the per-meal subsidy is not indexed and kitchens are not inspected.", ["ward", "city"], ["GBA", "Caterers", "FSSAI/FDA", "Ward committees"],
    [("Indexed subsidy", "Per-meal support that rises with food prices"), ("Quality contract", "Menu, nutrition and hygiene standards with penalties"),
     ("Digital tokens", "Count meals served to pay caterers accurately"), ("Feedback", "QR ratings at each canteen, published"), ("Location", "Near markets, hospitals, construction sites and bus hubs")],
    [("Set the true cost", "Price a nutritious meal and pay caterers that amount.", "GBA"), ("Inspect monthly", "Food safety checks with public results.", "FDA"),
     ("Pay per meal served", "Verified by token data.", "GBA"), ("Adjust menus", "Add millets and eggs where accepted; keep local tastes.", "Caterer"),
     ("Review locations", "Move or add canteens where demand is.", "GBA")],
    ["Subsidy cost grows with use", "Political branding makes them vulnerable to changes in government"], examples=["indira_canteens", "amma_canteens", "belo_horizonte_food"],
    rules=["Food Safety and Standards Act 2006"]),
 PB("terrace_kitchen_gardens", "Terrace, balcony and community kitchen gardens", ["urban_agriculture", "food_security", "household_action", "solid_waste"],
    "Fresh vegetables are expensive and travel far, while terraces and wet waste go unused.", ["household", "apartment", "ward"], ["Households", "RWAs", "Horticulture department (Oota From Your Thota melas)"],
    [("Grow bags or raised beds", "Lightweight containers on waterproofed terraces"), ("Compost", "From home wet waste"), ("Drip or wick watering", "Using grey water or harvested rain where safe"),
     ("Seeds of local varieties", "Greens, beans, gourds, herbs")],
    [("Check the roof", "Waterproofing and load; keep beds light.", "Owner"), ("Start small", "Greens and herbs first.", "Household"),
     ("Close the loop", "Compost kitchen waste; reuse rinse water.", "Household"), ("Share", "Seed swaps and apartment community plots.", "RWA")],
    ["Roof leaks if waterproofing is poor", "Lead and contaminants if using untreated wastewater"], cost="Rs 2,000-10,000 to start (indicative)",
    examples=["oota_thota", "havana_organoponicos", "rosario_urban_ag"], traditions=["pit_composting"]),
 PB("food_waste_redistribution", "Redistributing surplus food and cutting food waste", ["food_security", "solid_waste"],
    "Weddings, hotels and caterers discard edible food while many people go hungry.", ["city", "ward"], ["Food banks and NGOs", "Hotels and caterers", "FSSAI (Save Food Share Food)", "GBA"],
    [("Surplus pickup network", "Apps or helplines connecting donors to food banks"), ("Cold chain", "Insulated boxes and vehicles"), ("Safety rules", "Time and temperature limits"),
     ("Bulk-generator duty", "Large kitchens report surplus and waste")],
    [("Register donors and receivers", "Hotels, caterers, shelters.", "NGO network"), ("Set safety protocols", "Collect within hours; check temperature.", "FSSAI guidance"),
     ("Count", "Record kilograms redistributed and diverted from landfill.", "GBA")],
    ["Food safety liability worries donors", "Logistics cost"], examples=["france_food_waste_law"], rules=["FSSAI (Recovery and Distribution of Surplus Food) Regulations 2019"]),
]

PLAYBOOKS += [
 PB("weather_early_warning", "Using forecasts and early warnings in every ward", ["weather_climate", "flooding_drainage", "heat_greening", "public_health"],
    "Forecasts exist (IMD, KSNDMC) but rarely turn into action at street level before floods or heat waves.", ["ward", "city", "household"],
    ["KSNDMC and IMD", "GBA disaster cell and ward engineers", "Traffic police", "RWAs and volunteers"],
    [("Forecast feed", "IMD and KSNDMC warnings plus an open forecast API on the dashboard (engine.adapters.weather)"),
     ("Impact thresholds", "e.g. 64.5 mm in 24 h = heavy rain; 35 °C = heat alert, each linked to actions"),
     ("Ward action cards", "Who clears which drain inlet, closes which underpass, opens which shelter"), ("Alert channels", "SMS, WhatsApp groups, ward loudspeakers"),
     ("Working rain gauges", "Maintained telemetry (CAG found 43-52% defective)")],
    [("Map hotspots", "Use the 372 flood hotspots and heat-vulnerable areas.", "GBA"), ("Agree thresholds and actions", "Write one-page action cards per ward.", "GBA with KSNDMC"),
     ("Connect alerts", "Automate messages to ward groups when thresholds are forecast.", "GBA"), ("Drill", "Run a pre-monsoon drill each May.", "Ward committee"),
     ("Review after events", "Record what flooded and update cards.", "GBA")],
    ["Alert fatigue if thresholds are too low", "Hardware fails without maintenance budgets"], examples=["odisha_cyclone_warning", "karnataka_dm_preparedness", "ahmedabad_hap", "dolo_ado_flood_twin"],
    methods=["impact_forecasting", "radar_nowcasting", "open_meteo"], ev=["cag_dm_2025"]),
 PB("ward_participatory_budget", "Ward committees and participatory budgeting", ["municipal_finance", "governance_data"],
    "Budgets are decided centrally; social welfare and education allocations go unspent while wards cannot fix local problems.", ["ward", "city"],
    ["Corporations", "Ward committees and area sabhas", "Citizens", "Civic groups"],
    [("Ward fund", "A fixed share of the budget for ward-chosen works"), ("Public works list", "Every work in the ward, with cost and status, online"),
     ("Ward committee meetings", "Monthly, minuted, with officials present"), ("Spending tracker", "Budget against actual by ward and function")],
    [("Publish ward budgets", "Break the budget down by ward.", "Corporation"), ("Hold area sabhas", "Collect and rank proposals.", "Ward committee"),
     ("Approve and fund", "Include ranked works in the budget.", "Corporation council"), ("Track", "Publish quarterly progress and spending.", "Corporation")],
    ["Capture by organised groups", "Small funds can become token gestures"], examples=["porto_alegre_pb", "pune_pb", "kerala_peoples_plan", "bengaluru_ward_committees"],
    rules=["Karnataka Municipal Corporations Act (ward committees)", "Greater Bengaluru Governance Act 2024"]),
 PB("urban_poor_graduation", "A graduation programme for the urban poor", ["poverty_livelihoods", "food_security", "housing_informal"],
    "The lowest-income households are missed by schemes or cycle in and out of poverty.", ["ward", "city", "state"], ["State and GBA welfare departments", "NGOs and self-help groups", "Banks"],
    [("Targeting", "Find the lowest-income households using ward data and community mapping"), ("Consumption support", "Short-term cash or food (Anna Bhagya, Gruha Lakshmi)"),
     ("Asset or skills", "A productive asset, vending licence or job placement"), ("Savings and coaching", "Self-help groups and weekly mentoring for 18-24 months"),
     ("Link to services", "Health, ration, housing and children's schooling")],
    [("Identify", "Use ward surveys, not only ration-card lists.", "NGO with GBA"), ("Support and coach", "Combine cash with mentoring.", "NGO"),
     ("Connect to schemes", "Enrol in existing guarantees and services.", "GBA"), ("Track graduation", "Income, food security and assets after 2-3 years.", "Evaluator")],
    ["Costly per household", "Urban jobs are less stable than rural livestock assets"], examples=["brac_graduation", "kudumbashree", "bolsa_familia", "gruha_lakshmi", "pm_svanidhi"]),
]
