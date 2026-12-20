"""Batch 2026-11-29b: examples, methods, inventions and numbers from the Fall 2026 Cornell course
"The Global Food, Energy, and Water Nexus" (lectures, guest lectures and class debates), turned into sources, cases,
guides and readiness checks for Bengaluru. Also adds an indicative 'effect' to guides for the 'Try it' tool.

Lecture slides are cited by speaker, title and date; they are course material, not public documents, so claims taken
from them are marked to_verify until checked against the primary study each slide cites."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from methods import M
from contexts import ctx
from b2026_11_28c_playbooks import PB as _PB
BATCH = "2026-11-29b-course-lectures"
COURSE = "Cornell ANSC/FDSC/GDEV/AEM/CHEME 4880/6880, The Global Food, Energy, and Water Nexus, Fall 2026"


def L(id, title, speaker, date, key, use, topics):
    return dict(id=id, title=f"{title} ({speaker}, lecture, {date})", authors=speaker, year=2026, type="lecture", peer_reviewed=False,
                evidence_grade="expert_opinion", key_points=key, use_note=use + f" Course: {COURSE}.", topics=list(topics), place="Global", batch=BATCH)


def D(id, n, motion, key, topics):
    return dict(id=id, title=f"Class debate {n}: {motion}", authors="Course debate teams", year=2026, type="lecture", peer_reviewed=False,
                evidence_grade="expert_opinion", key_points=key, use_note=f"Student debate evidence; each number traces to a cited study to verify. Course: {COURSE}.",
                topics=list(topics), place="Global", batch=BATCH)


EVIDENCE = [
 L("lec_papadopoulos_ammonia", "Renewable energy costs, barriers, and need for a liquid-fuel carrier: green ammonia", "Jim Papadopoulos", "2 Oct 2026",
   "Clean electricity rose from about 32% (2010) to 43% (2025) of world supply: at that pace 100% takes about 75 years, so clean energy must grow 4-8 times faster. "
   "Green ammonia (NH3) made from wind or solar, water and air can carry clean energy and fertiliser: a farm-scale 1 MW unit makes about 2.3 t NH3 a day; "
   "80 kg N per acre a year fertilises about 10,000 acres; payback about 7 years. Risks: toxic spills and NOx/N2O from burning.",
   "Basis for the green-ammonia guide and for readiness checks on electrification.", ["energy_power", "food_security", "farmer_welfare", "climate_risk"]),
 L("lec_tester_hydro", "Water and energy nexus: value and caveats of hydropower", "Jeff Tester", "16 Sep 2026",
   "The Haber-Bosch process (ammonia fertiliser) feeds about half of humanity. Hydropower gives about 14% of world electricity. Land per MW (US): solar about 43.5 acres, "
   "wind 70, hydro 20-240, gas 12, nuclear 10. Thermal power plants need cooling water; dams change floods, sediment, fish and can displace people.",
   "Land and water costs of energy choices.", ["energy_power", "water_supply"]),
 L("lec_tarannum_industrial", "Water for industrial and household uses: supply, recycling, regeneration, decontamination", "Fawzia Tarannum", "9 Sep 2026",
   "Orange County GWRS purifies 130 MGD (about 492 MLD) by microfiltration, reverse osmosis and UV/AOP to recharge drinking-water aquifers. Tirupur textile cluster was forced "
   "to zero liquid discharge (ZLD) by courts; ZLD shifts burdens to energy and salt. Mezquital: treated wastewater can be recontaminated in canals. "
   "A tap connection is not a service: intermittent, low-pressure supply pulls contamination into leaky pipes.", "Reuse, quality and last-mile supply.",
   ["wastewater_reuse", "water_quality", "water_supply"]),
 L("lec_tarannum_safe", "Safe drinking water: energy, economics, equity and engineering", "Fawzia Tarannum", "11 Sep 2026",
   "Jal Jeevan Mission: rural tap coverage 17% to 82% in six years (3.2 to 15.7 crore households). Cape Town cut use from about 180 to 50 L per person a day with tariffs, "
   "limits and public data. Phnom Penh cut non-revenue water from 72% to 6%. Singapore NEWater meets about 40% of demand (55% targeted by 2060). AguaClara: 26 gravity-powered, "
   "electricity-free treatment plants serving 105,000+ people. Latur: tanker markets fill the gap when utilities fail. Over half a wastewater utility's electricity could come from the energy in sewage.",
   "Cases and numbers for water supply and quality.", ["water_supply", "water_quality", "wastewater_reuse"]),
 L("lec_wzhang_water", "Who pays for clean water? Farms, factories, data centres and birds", "Wendong Zhang", "28 Oct 2026",
   "Toledo, Ohio (2014): about 400,000 people could not drink tap water for 3 days after an algal bloom fed by farm phosphorus. Paying $80 an acre lifts cover crops from 21% to about 60% of acres, "
   "but payments alone cut phosphorus far less than the 40% target; a fertiliser tax gets larger cuts at little cost to taxpayers. Anglers would pay $40-60 a trip for a 40% cut. "
   "China grades local officials on water quality.", "Polluter-pays vs beneficiary-pays design for lakes and drains.", ["water_quality", "groundwater_lakes", "municipal_finance"]),
 L("lec_kishore_nexus", "The water-energy-food-environment nexus in India", "Avinash Kishore (IFPRI)", "18 Sep 2026",
   "About 22 million irrigation pumps use over 200 billion kWh a year; flat-rate or free farm power means zero marginal cost and over-pumping; guaranteed procurement of rice and wheat "
   "explains about two-thirds of the groundwater decline; ethanol blending targets push water-hungry crops. Solar pumps can turn the nexus virtuous or worse, depending on rules.",
   "Energy pricing as a groundwater lever; solar pumps.", ["groundwater_lakes", "energy_power", "farmer_welfare"]),
 L("lec_huang_irrigation", "Irrigation in China: status, challenges and options (with Israeli examples)", "Guanhua Huang", "25 Sep 2026",
   "Mulched drip irrigation saved about 30% of water and 27% of fertiliser while keeping yields; Israel's smart irrigation and reuse are models for dry regions.",
   "Micro-irrigation for peri-urban farms.", ["urban_agriculture", "farmer_welfare", "water_supply"]),
 L("lec_lei_animal", "Animal agriculture: food security, health, economy and environment", "Xingen Lei", "7 Oct 2026",
   "Livestock use over 80% of farmland and about 30% of farm water and cause about 18% of human greenhouse gases, but supply 25-33% of protein and 17-18% of calories and "
   "support 1.3 billion livelihoods. Land per kg of protein: beef 144-258 m2, mutton 100-165, pork 47-64, poultry 42-52, milk 33-59.", "Diet and animal-production trade-offs.",
   ["nutrition_health", "food_security", "climate_risk"]),
 L("lec_jzhang_soil", "Build-up of healthy soil in intensive agro-ecosystems", "Junling Zhang (CAU)", "9 Oct 2026",
   "Soil degradation affects over 25% of land; Chinese cropland pH fell 0.5 from the 1980s to 2000s from over-fertilising. Straw return raised soil carbon about 19%; organic fertiliser "
   "changes soil microbes for the better; intercropping overyields, 28-51% of it from soil microbes.", "Compost from city waste to farms; soil health.", ["urban_agriculture", "farmer_welfare", "solid_waste"]),
 L("lec_zhao_onehealth", "One Health: human, animal and environment nexus", "Ruqian Zhao", "16 Oct 2026",
   "People and animals share many microbes; about 1,400 cause disease. Nipah (Malaysia 1998-99): forest clearing pushed fruit bats to pig farms, then to people (105 deaths, one million pigs culled). "
   "Hantavirus followed a rodent boom after rains. Health of people, animals and environment is linked.", "Zoonoses and joint surveillance.", ["stray_animals_onehealth", "public_health"]),
 L("lec_miller_food", "Food systems, health and the quadruple burden of malnutrition; healthy diets", "Dennis Miller", "31 Aug and 19-21 Oct 2026",
   "India has about 120 million farms averaging 1.2 ha; undernutrition, micronutrient deficiency and obesity co-exist. Policy levers: subsidise healthy food, nutrition labels, "
   "public procurement (schools), fortification, cutting food loss and waste; EAT-Lancet planetary health diet; ICMR-NIN 2024 dietary guidelines promote millets.", "Food policy options.",
   ["nutrition_health", "food_security"]),
 L("lec_fan_foodsystems", "Food, water and energy nexus in food systems transformation", "Shenggen Fan (CAU)", "26 Oct 2026",
   "Agrifood systems use about 30% of global energy, 70% of it after the farm gate; urea prices nearly doubled by April 2026 with energy shocks, threatening food security for poor households.",
   "Energy shocks reach food prices.", ["food_security", "energy_power"]),
 L("lec_sekher_trueprice", "The real price of food: uncharged costs of land use and environmental impacts", "Madhushree Sekher (TISS)", "2 Nov 2026",
   "Market prices leave out land, water, labour and care costs (true cost accounting); rainfed farming depends on 'green water' that policy ignores; loss of access to forests and commons "
   "removes foods and knowledge without any market signal; land-record digitisation needs inclusive co-governance.", "Equity in food and land.", ["food_security", "poverty_livelihoods"]),
 L("lec_joglekar_regulation", "Regulating sustainable food systems", "Chandrashekhar Joglekar (TISS)", "Nov 2026",
   "Regulatory mix for food: taxes (market-based), labels (information), subsidies (economic) and private voluntary standards, applied to food loss and waste, packaging plastic and emissions.",
   "Food regulation options.", ["food_security", "solid_waste", "nutrition_health"]),
 L("lec_dhiman_vulnerability", "Cities and measuring vulnerability", "Ravinder Dhiman (TISS)", "4 Nov 2026",
   "A safe meal needs food, water and energy together; one outage hits households unequally (those with little storage or backup suffer first). Lessons from Mumbai slums, the 2021 Texas blackout "
   "and Cape Town: work and costs shift from utilities to households. Digital twins and GeoAI help only if they show who is protected from which harm.", "Equity-first assessment.",
   ["poverty_livelihoods", "climate_risk", "governance_data"]),
 L("lec_goldfarb_biofuels", "Biofuels and the food-energy-water nexus", "Jillian Goldfarb", "23 Sep 2026",
   "About 40% of the US corn crop goes to ethanol, with land-use change and food-price effects; China uses biogas widely in rural areas; anaerobic digestion makes methane from wet waste.",
   "Biogas vs crop biofuels.", ["energy_power", "solid_waste", "food_security"]),
 L("lec_degorter_biofuels", "Economics of biofuels and the cost of energy", "Harry de Gorter", "11 Nov 2026",
   "One acre of corn for ethanol drives an F-150 about 10,700 miles; one acre of solar drives an electric F-150 about 720,000 miles. Biofuels are 4.3% of transport fuel; "
   "mandates plus subsidies raise costs and may not cut emissions once land-use change is counted.", "Land efficiency of energy choices.", ["energy_power", "food_security"]),
 L("lec_hanrath_transition", "Four shapes of change: reading the energy transition", "Tobias Hanrath", "22 Sep 2026",
   "Solar modules and batteries keep getting cheaper (about 20% per doubling, Wright's law); storage is the weak point of variable power; end-of-life solar panels may reach about 78 million tonnes "
   "by 2050 holding over $15 billion of recoverable material; energy security now drives the transition more than climate.", "Recycling solar and batteries; storage.",
   ["energy_power", "solid_waste"]),
 L("lec_maxzhang_energy", "Energy systems overview", "Max Zhang", "28 Aug 2026",
   "AI data centres could use about 649 TWh in the US by 2030 (about 12% of US electricity); local opposition slows new solar farms.", "Data-centre load on grids.", ["energy_power", "built_environment"]),
 L("lec_sotomayor_pr", "Conflicts in the food-energy nexus: Puerto Rico's renewable transition", "David Sotomayor", "13 Nov 2026",
   "Utility-scale solar planned on farmland (one project: 98% agricultural land) risks 'solar extractivism' and food insecurity; rooftops, brownfields and agrivoltaics are alternatives.",
   "Siting solar without losing farms.", ["energy_power", "urban_agriculture", "farmer_welfare"]),
 D("deb1_groundwater_tax", 1, "Should governments tax groundwater withdrawal by cities and farmers?",
   "San Luis Valley, Colorado: a local pumping fee rising from $45 to $150 per acre-foot cut extraction 32%. Linze county, China: tiered irrigation prices above a quota. Philadelphia caps "
   "water bills at about 2-4% of income for eligible households. Several European countries charge for farm water abstraction.", ["groundwater_lakes", "water_supply", "municipal_finance"]),
 D("deb2_three_gorges", 2, "Is the Three Gorges Dam the most effective way to deliver clean power and flood control?",
   "1.8 trillion kWh generated by 2025 and over a billion tonnes of CO2 avoided, but about 87% of sediment trapped and Poyang Lake fish catch down 35.5%.", ["energy_power", "flooding_drainage"]),
 D("deb3_electrification", 3, "Should the US subsidise full electrification of transport?",
   "An EV has about 4 t more CO2 at manufacture; break-even can take up to about 78,000 miles on coal-heavy grids; only about 5% of lithium-ion batteries are recycled; "
   "charging adds load on local distribution transformers.", ["transport_traffic", "energy_power"]),
 D("deb6_fortification", 6, "Should India require fortification and biofortification of staple crops?",
   "Karnataka added eggs to school meals in seven northern districts (Dec 2021); a state-commissioned study reported Class 8 girls gained up to 71% more weight. Kerala's diverse, fish-rich diet "
   "goes with the lowest child anaemia among states. Diversifying diets (eggs, pulses, millets, cold chains) vs fortifying a few staples.", ["nutrition_health", "food_security"]),
 D("deb7_us_agriculture", 7, "Should the world reduce dependence on US crop and animal production and subsidies?",
   "Intelligent sprayers cut spray volume by about 71% in orchards; 83% of field trials found environmental benefits from precision agriculture; subsidies need reform rather than removal.",
   ["farmer_welfare", "food_security"]),
 D("deb8_productivity", 8, "Should the least developed countries invest in farm productivity for self-sufficiency?",
   "Drought-tolerant maize in Zambia: about 15% more yield and 38% less year-to-year variation; Bangladesh rice yields grew 3.8% a year and farm wages 2.1% a year (2000-10).", ["food_security", "farmer_welfare"]),
 D("deb9_negative_emissions", 9, "Can agriculture reach negative carbon emissions?",
   "Agroforestry, biochar, enhanced rock weathering and soil carbon can store carbon and pay farmers through carbon markets, but methane and nitrous oxide limit how far farming can go.",
   ["climate_risk", "farmer_welfare"]),
 D("deb10_digital_agri", 10, "Will digital tools and AI help India's smallholders?",
   "Digital Green (video advice, Bihar), Avaaj Otalo (phone advice, Gujarat) and e-NAM (online markets) reach small farmers cheaply; drones, credit and data gaps limit gains; "
   "cooperatives and shared services can spread benefits.", ["farmer_welfare", "governance_data"]),
 dict(id="term_paper_one_change", title="One change a week: scaling individual behaviour shifts across the food-energy-water nexus (term paper outline)", authors="Lipika Mallikarjuna",
      year=2026, type="report", peer_reviewed=False, evidence_grade="expert_opinion",
      key_points="The household is where food, energy and water decisions meet. One change a week (a plant-forward day, planning meals to cut waste, water-smart routines, "
                 "lighter digital and AI use, working from home a day, buying from street vendors who buy from farmers) can become a norm; farmers' welfare must be part of any animal-welfare or label policy.",
      use_note="Basis for the 'one change a week' guide and the You page.", topics=["food_security", "energy_power", "water_supply"], place="Global", batch=BATCH),
 dict(id="cornell_lsc", title="Cornell Lake Source Cooling and Earth Source Heat (Cornell Facilities and Campus Services)", authors="Cornell University", year=2026, type="website",
      peer_reviewed=False, evidence_grade="descriptive",
      key_points="Since July 2000, cold water from deep Cayuga Lake cools the campus through heat exchangers; it saves over 29 million kWh a year, about an 85% cut in energy for campus cooling. "
                 "Earth Source Heat explores deep geothermal heat for a carbon-neutral campus.", use_note="Campus-scale example of district cooling from a natural cold source.",
      url="https://fcs.cornell.edu/departments/energy-sustainability/district-energy-water/district-cooling/cooling-production/lake-source-cooling",
      topics=["energy_power", "built_environment"], place="Ithaca, USA", batch=BATCH),
]
for e in EVIDENCE: e.setdefault("place", "Global")


def C(id, title, place, ctxk, period, topics, itype, desc, status, summary, lessons, ev, level="city"):
    return dict(id=id, title=title, place=dict(city=place[0], country=place[1], level=level), period=period, topics=topics, intervention_type=itype, description=desc,
                outcome=dict(status=status, summary=summary, metrics=[]), context=ctx(ctxk), preconditions=[], mechanism="", lessons=lessons, cost_class="medium",
                levers=[], evidence_grade="descriptive", sources=[], verification="to_verify", evidence_ids=ev, batch=BATCH)


CASES = [
 C("aguaclara_plants", "AguaClara gravity-powered water treatment", ("Honduras, Nicaragua and India", "Multiple"), "honduras", "2005-", ["water_quality", "water_supply"], "technology",
   "Open-source treatment plants that run on gravity, with no electricity, built and run by local operators", "worked", "26 plants serving over 105,000 people (reported)",
   "Simple, low-energy designs that local staff can run last longer", ["lec_tarannum_safe"], level="community"),
 C("toledo_2014_algae", "Toledo drinking-water ban from an algal bloom", ("Toledo", "USA"), "ohio", "2014", ["water_quality", "groundwater_lakes"], "policy",
   "Farm phosphorus fed a toxic bloom at the city's intake", "failed", "About 400,000 people told not to drink tap water for 3 days",
   "Pollution from fields needs rules or prices, not only voluntary payments", ["lec_wzhang_water"]),
 C("lake_erie_payments", "Paying farmers to cut runoff into Lake Erie", ("Maumee basin, Ohio", "USA"), "ohio", "2016-", ["water_quality"], "subsidy",
   "Payments for cover crops and fertiliser placement towards a 40% phosphorus cut", "mixed", "Adoption rose, but the 40% target is still largely unmet after ten years",
   "Payments alone are costly; a fertiliser tax gets bigger cuts", ["lec_wzhang_water"], level="regional"),
 C("philadelphia_tap", "Income-based water bills (Tiered Assistance Program)", ("Philadelphia", "USA"), "philadelphia", "2017-", ["water_supply", "poverty_livelihoods"], "pricing",
   "Water bills capped at about 2-4% of household income for eligible households", "worked", "Keeps lower-income households connected while others pay full tariffs (reported)",
   "Fair tariffs protect low-income households without cheap water for all", ["deb1_groundwater_tax"]),
 C("linze_tiered_irrigation", "Tiered irrigation water prices above a quota", ("Linze county, Gansu", "China"), "china", "2010s-", ["groundwater_lakes", "farmer_welfare"], "pricing",
   "Base price up to a quota, then 1.2x, 1.5x and 2x above it", "mixed", "Compared with a flat price next door; effects depend on metering",
   "Tiers need meters and a fair quota", ["deb1_groundwater_tax"], level="community"),
 C("farm_green_ammonia", "Wind-powered green ammonia on a farm research station", ("Morris, Minnesota", "USA"), "minnesota", "2013-", ["energy_power", "farmer_welfare", "food_security"], "technology",
   "Wind electricity, water and air make ammonia fertiliser and tractor fuel on site", "new", "Small demonstration; farm-scale units (about 2.3 t a day per MW) now offered commercially",
   "Local fertiliser from local power cuts imports and price shocks; ammonia is toxic and needs trained handling", ["lec_papadopoulos_ammonia"], level="community"),
 C("cornell_lake_source_cooling", "Lake Source Cooling at Cornell", ("Ithaca", "USA"), "ithaca", "2000-", ["energy_power", "built_environment"], "infrastructure",
   "Cold water from deep in Cayuga Lake cools campus buildings through a heat exchanger instead of electric chillers", "worked", "Large cut in cooling electricity (reported about 80%+)",
   "Use cold or treated water nearby for district cooling; needs a cold water source", ["cornell_lsc"], level="community"),
 C("china_rural_biogas", "Rural household biogas", ("Rural China", "China"), "china", "2000s-", ["energy_power", "solid_waste"], "programme",
   "Small digesters turn manure and kitchen waste into cooking gas", "mixed", "Millions built; many fell out of use without maintenance support",
   "Biogas needs steady feedstock and repair services", ["lec_goldfarb_biofuels"], level="national"),
 C("us_corn_ethanol", "Corn ethanol mandates", ("United States", "USA"), "ohio", "2005-", ["energy_power", "food_security"], "policy",
   "Blend mandates and subsidies for ethanol from corn", "mixed", "About 40% of the corn crop goes to ethanol; carbon savings small once land-use change is counted",
   "Per acre, solar for electric vehicles moves far more than crops for fuel", ["lec_degorter_biofuels", "lec_goldfarb_biofuels"], level="national"),
 C("texas_2021_blackout", "Texas winter blackout, 2021", ("Texas", "USA"), "texas", "2021", ["energy_power", "climate_risk", "poverty_livelihoods"], "infrastructure",
   "A cold snap froze gas supply and power plants on an isolated grid", "failed", "Millions without power for days; deaths; water systems failed too",
   "Linked systems fail together; plan for the households with the least backup", ["lec_dhiman_vulnerability"], level="state"),
 C("digital_green_bihar", "Digital Green farmer videos", ("Bihar", "India"), "bihar", "2008-", ["farmer_welfare", "governance_data"], "data_platform",
   "Farmers make and watch short local videos on practices, shown in groups", "worked", "Cheaper per adopter than classic extension visits (reported)",
   "Peer videos in local language reach small farmers", ["deb10_digital_agri"], level="state"),
 C("zambia_drought_maize", "Drought-tolerant maize", ("Zambia", "Zambia"), "zambia", "2010s-", ["food_security", "farmer_welfare", "climate_risk"], "technology",
   "Seed varieties bred to yield in dry spells", "worked", "About 15% more yield and 38% less variation for adopters (model-based)",
   "Climate-ready seeds reduce food-price shocks", ["deb8_productivity"], level="national"),
 C("three_gorges", "Three Gorges Dam", ("Yangtze", "China"), "china", "1994-", ["energy_power", "flooding_drainage"], "infrastructure",
   "World's largest hydropower plant (22,500 MW) with flood storage", "mixed", "1.8 trillion kWh by 2025, but most sediment trapped, Poyang Lake fishery down 35%, over a million people moved",
   "Big dams trade clean power for river health and displacement", ["deb2_three_gorges", "lec_tester_hydro"], level="regional"),
]

CASE_UPDATES = {"karnataka_eggs": dict(evidence_ids=["deb6_fortification"])}


def _m(*a, **k):
    d = M(*a, **k); d["batch"] = BATCH; return d


METHOD_UPDATES = {"lcoe": ["energy_power"], "swat": ["water_quality", "urban_agriculture"]}

METHODS = [
 _m("true_cost_accounting", "True cost accounting for food", "economics", "framework", "Rockefeller Foundation (2021); Pingali; FAO SOFA 2023-25", "Adds health, environmental and social costs to food prices",
    ["food_security", "nutrition_health"]),
 _m("pressure_release", "Pressure and Release vulnerability framework", "social_science", "framework", "Wisner et al. (2004)", "Traces disaster risk from root causes to unsafe conditions", ["climate_risk", "poverty_livelihoods"]),
 _m("choice_experiment", "Choice experiments for non-market values", "economics", "method", "Zhang & Sohngen (2018)", "Infers what people would pay for cleaner lakes or safer streets", ["groundwater_lakes", "water_quality"]),
 _m("gleam", "GLEAM livestock emissions model", "systems", "model", "FAO", "Greenhouse gases from livestock supply chains", ["climate_risk", "nutrition_health"]),
 _m("wrights_law", "Learning curves (Wright's law)", "economics", "method", "Wright (1936)", "Cost falls a fixed share with each doubling of production", ["energy_power"]),
]

PRACTICES = [
 dict(id="plant_forward_day", name="One plant-forward day a week", domain="food", description="Swap meat for dal, eggs or millets one day a week",
      effects=[dict(parameter="chicken_kg", op="scale", value=0.86), dict(parameter="mutton_kg", op="scale", value=0.86)], cost="saves_money", needs=[], who_can="Most households",
      caveat="Many households already eat little meat; this matters most for high consumers", traditional=True, topics=["household_action"], evidence_ids=["term_paper_one_change"], verification="to_verify", batch=BATCH),
 dict(id="wfh_one_day", name="Work from home one day a week (where the job allows)", domain="mobility", description="Skip one commute a week",
      effects=[dict(parameter="car_km", op="scale", value=0.8), dict(parameter="two_wheeler_km", op="scale", value=0.8)], cost="saves_money", needs=["information"], who_can="Office workers",
      caveat="Not possible for most jobs; benefits shift to those who can", traditional=False, topics=["household_action"], evidence_ids=["term_paper_one_change"], verification="to_verify", batch=BATCH),
]


def PBx(*a, plan=None, economic=(), effect=None, **k):
    d = _PB(*a, **k); d["batch"] = BATCH; d["economic"] = list(economic)
    if plan: d["plan"] = plan
    if effect: d["effect"] = effect
    return d


def P(unit, low, high, rule, basis, recurring="one-time", param=None, param_label=None, scope="ward"):
    d = dict(unit=unit, low=low, high=high, rule=rule, recurring=recurring, scope=scope, basis=basis)
    if param is not None: d["param"] = param
    if param_label: d["param_label"] = param_label
    return d


def E(what, value, unit, note="", sim=None):
    d = dict(what=what, value=value, unit=unit)
    if note: d["note"] = note
    if sim: d["sim"] = dict(zip(("module", "param", "scale"), sim))
    return d


MLD_PER_LYR = 1 / 365 / 1e6   # litres a year -> MLD

PLAYBOOKS = [
 PBx("electrification_readiness", "Electric buses, two-wheelers and cooking, with a grid check first", ["energy_power", "transport_traffic", "air_quality"],
     "Electrifying transport and cooking cuts fumes and fuel imports, but chargers, transformers and the evening peak must be ready, and batteries must be recycled.",
     ["ward", "city"], ["BESCOM", "BMTC", "GBA", "Charging operators"],
     [("Load check", "Spare capacity at each substation and distribution transformer at the evening peak"), ("Chargers", "Depot chargers for buses; public slow and fast chargers for two-wheelers and autos"),
      ("Time-of-day tariff", "Cheaper charging at midday when solar is high"), ("Battery recycling", "Collection and recycling under the Battery Waste Management Rules 2022")],
     [("Map headroom", "List substations and transformers with spare capacity at 7-10 pm; mark where new load can go.", "BESCOM"),
      ("Site chargers", "Put chargers at bus depots, metro stations and markets where the grid has room.", "BESCOM, GBA"),
      ("Shift charging", "Offer midday and night tariffs so charging avoids the evening peak.", "KERC, BESCOM"),
      ("Electric buses first", "Buses carry the most people per kWh; electrify depots route by route.", "BMTC"),
      ("Recycle", "Set up battery take-back with registered recyclers.", "KSPCB, producers")],
     ["Coal-heavy power cuts the climate benefit (break-even can take tens of thousands of km)", "Transformer overloads cause outages if charging clusters", "Battery minerals and recycling"],
     cost="About ₹1-3 lakh per slow charger, ₹15-40 lakh per fast charger (indicative)", time="1-5 years", upkeep="Charger maintenance; transformer upgrades",
     benefits=["Cleaner air", "Lower running costs", "Less imported oil"], examples=["namma_metro", "bescom_rooftop"], methods=["lcoe"],
     rules=["Battery Waste Management Rules 2022", "Karnataka EV Policy"], ev=["deb3_electrification", "lec_papadopoulos_ammonia", "lec_hanrath_transition"],
     plan=P("per public charging point", 1e5, 3e5, "fixed", "Slow chargers for two-wheelers and autos at markets and stations", param=20, param_label="charging points"),
     economic=["Transformer upgrades can cost more than the chargers", "Subsidies needed until buses are cheaper than diesel over their life"],
     effect=E("two-wheelers charged a day", 6, "per charging point", "about 6 charges a day per point")),
 PBx("green_ammonia_fertiliser", "Local green ammonia: fertiliser and fuel from sun or wind", ["energy_power", "farmer_welfare", "food_security"],
     "Farmers depend on imported fertiliser whose price follows gas prices (urea nearly doubled in 2026).", ["region", "state"], ["KREDL", "Fertiliser companies", "Farmer producer organisations"],
     [("Wind or solar plant", "About 2.5 MW of turbines for 1 MW average power"), ("Ammonia unit", "Container-sized electrolyser and synthesis unit"), ("Safe storage", "Pressurised tanks with trained handlers")],
     [("Pilot", "One unit at an agricultural university or FPO with strong wind or sun.", "UAS Bengaluru, KREDL"),
      ("Use locally", "Supply fertiliser to member farms; test ammonia in tractors or gensets.", "FPO"),
      ("Scale", "If costs hold, add units at solar parks such as Pavagada.", "State")],
     ["Ammonia is toxic: spills harm people and ponds", "Burning it can release NOx and N2O"], cost="About ₹30 crore per 1 MW unit (indicative)", time="2-3 years",
     benefits=["Fertiliser price security", "Use for curtailed solar"], examples=["farm_green_ammonia", "pavagada_lease"], ev=["lec_papadopoulos_ammonia", "lec_tester_hydro", "lec_fan_foodsystems"],
     plan=P("per 1 MW unit", 2.5e8, 3.5e8, "fixed", "Wind or solar plus ammonia unit, from a US farm-scale product price", param=1, param_label="units", scope="city"),
     economic=["Seven-year payback in good wind; longer elsewhere", "Competes with cheap subsidised urea"],
     effect=E("tonnes of ammonia a year", 840, "per unit", "enough nitrogen for about 4,000 ha")),
 PBx("sewage_energy_nutrients", "Energy and fertiliser from sewage", ["wastewater_reuse", "energy_power", "solid_waste"],
     "Sewage plants use a lot of electricity while the energy and nutrients in sewage are thrown away.", ["ward", "city"], ["BWSSB", "Apartment STP operators"],
     [("Anaerobic digesters", "Turn sludge into biogas for power"), ("Nutrient recovery", "Recover ammonia and phosphorus (struvite) as fertiliser"), ("Compost or biochar from sludge", "After testing for metals")],
     [("Audit", "Measure plant power use and sludge.", "BWSSB"), ("Digest", "Add digesters and gas engines at large plants.", "BWSSB"),
      ("Recover", "Pilot struvite or ammonia recovery; sell to farmers.", "BWSSB, FPOs")],
     ["Sludge can carry metals and medicines; test before farm use"], cost="Several crore per large plant (indicative)", time="2-4 years",
     benefits=["Lower power bills", "Local fertiliser"], examples=["orange_county_gwrs"], ev=["lec_tarannum_safe", "lec_tarannum_industrial"],
     plan=P("per MLD of sewage treated", 5e6, 1.5e7, "fixed", "Digester share and nutrient recovery per MLD", param=1, param_label="MLD", scope="city"),
     economic=["Pays back only at larger plants"], effect=E("electricity from biogas", 70, "kWh a day per MLD", "rough; depends on sewage strength")),
 PBx("fair_water_tariff", "Fair water tariffs: low price for the first litres, more for heavy users", ["water_supply", "poverty_livelihoods", "municipal_finance"],
     "Flat or low tariffs waste water and starve the utility, while the lowest-income households pay tanker prices.", ["city"], ["BWSSB", "KERC-like regulator", "Ward committees"],
     [("Meters for every connection", "Including slums and apartments"), ("Lifeline block", "Low price for the first 135 L per person a day"), ("Steeper blocks", "Higher prices for heavy use"),
      ("Income-based caps", "Bills capped as a share of income for eligible households")],
     [("Meter", "Finish metering.", "BWSSB"), ("Set blocks", "Publish tariff blocks after public hearings.", "BWSSB"), ("Protect low-income households", "Enrol eligible households in bill caps.", "BWSSB, GBA")],
     ["Unpopular with heavy users", "Needs accurate meters and billing"], cost="Mostly administrative", time="1-2 years",
     benefits=["Less waste", "Utility revenue for repairs", "Fairness"], examples=["philadelphia_tap", "cape_town_day_zero", "san_luis_valley_fee", "linze_tiered_irrigation"],
     ev=["deb1_groundwater_tax", "lec_tarannum_safe"], plan=P("per connection", 500, 2000, "households_share", "Meter replacement and enrolment", param=0.3, param_label="share of connections needing new meters"),
     economic=["Revenue may fall at first if many enrol in caps"], effect=E("water saved", 10000, "litres a year per connection", "assumes about 10% less use by heavy users")),
 PBx("borewell_registration_fee", "Borewell registration, metering and a pumping fee", ["groundwater_lakes", "water_supply"],
     "Private borewells pump without limit while shallow aquifers fall and go bad.", ["city"], ["KGWA", "BWSSB", "Apartments"],
     [("Registry and meters", "Every commercial and apartment borewell"), ("Fee per kilolitre", "Money goes to recharge"), ("Recharge credit", "Lower fee for proven recharge")],
     [("Register", "Online registration with location and depth.", "KGWA"), ("Meter", "Start with apartments and commercial users.", "KGWA"),
      ("Charge", "A small fee per kilolitre, rising over time; spend it on recharge wells.", "KGWA")],
     ["Hard to enforce on thousands of private wells"], cost="About ₹10,000-25,000 per meter (indicative)", time="1-3 years",
     benefits=["Data on groundwater use", "Money for recharge"], examples=["san_luis_valley_fee", "kgwa_regulation", "mexico_vedas"], ev=["deb1_groundwater_tax", "lec_kishore_nexus"],
     plan=P("per borewell meter", 10000, 25000, "households_share", "Meters for apartment and commercial borewells", param=0.02, param_label="borewells as a share of homes"),
     economic=["Pumping costs rise for apartments that rely on borewells"], effect=E("groundwater not pumped", 300000, "litres a year per metered borewell", "assumes about 10% less pumping")),
 PBx("household_water_safety", "Safe water at home: test, treat, store", ["water_quality", "public_health"],
     "Water can be contaminated in pipes, tankers and storage even when it left the plant clean.", ["household", "ward"], ["Households", "BWSSB", "Ward health staff"],
     [("Test kit or lab test", "Bacteria, nitrate, fluoride"), ("Treatment", "Boiling, chlorine tablets, or filters suited to the problem"), ("Safe storage", "Covered tanks, cleaned every few months")],
     [("Test", "Test borewell, tanker and tap water once a year.", "Household"), ("Treat", "Boil or chlorinate for bacteria; use RO only for dissolved salts and reuse its reject water.", "Household"),
      ("Clean tanks", "Clean sumps and overhead tanks every 3-6 months.", "Household")],
     ["RO wastes water and removes useful minerals"], cost="₹500-5,000 per home (indicative)", time="Days", benefits=["Fewer diarrhoeal illnesses"],
     examples=["aguaclara_plants", "jjm_women_testers"], ev=["lec_tarannum_safe", "lec_tarannum_industrial"],
     plan=P("per home", 500, 5000, "households_share", "Test plus simple treatment and storage", param=0.1, param_label="share of homes"),
     economic=["Lab tests cost more than kits"], effect=E("homes with tested water", 1, "per home")),
 PBx("diverse_school_meals", "Eggs, millets and pulses in school and anganwadi meals", ["nutrition_health", "food_security", "poverty_livelihoods"],
     "Anaemia and stunting stay high while meals rely on rice and wheat.", ["ward", "state"], ["Education department", "ICDS", "Local suppliers and FPOs"],
     [("Egg or alternative", "Eggs, or bananas and milk for families who do not eat eggs"), ("Millets", "Ragi and jowar dishes several days a week"), ("Pulses and vegetables", "From local FPOs")],
     [("Menu", "Revise menus with nutritionists.", "Education department"), ("Supply", "Contract local FPOs for millets and pulses.", "District"),
      ("Measure", "Track height, weight and haemoglobin.", "Health department")],
     ["Food choice is sensitive; offer alternatives"], cost="About ₹6-8 per egg per child per day (indicative)", time="Months",
     benefits=["Growth and learning", "Income for local farmers"], examples=["karnataka_eggs", "tn_breakfast", "odisha_millets", "brazil_pnae"], ev=["deb6_fortification", "lec_miller_food"],
     plan=P("per child a year", 1500, 2500, "people_share", "Eggs or alternatives three days a week for children in government schools", recurring="per year", param=0.08, param_label="share of residents who are children in government schools"),
     economic=["Recurring cost rises with food prices"], effect=E("children fed better", 1, "per child")),
 PBx("healthy_food_environment", "A healthier food environment: labels, prices and public buying", ["nutrition_health", "food_security"],
     "Cheap ultra-processed food is everywhere; fruit, vegetables and pulses cost more.", ["city", "state"], ["FSSAI", "State food department", "GBA"],
     [("Front-of-pack labels", "Simple warnings for high sugar, salt and fat"), ("Public procurement", "Canteens, hospitals and schools buy healthy food"), ("Price support", "Lower prices for fruit, vegetables and pulses in ration shops")],
     [("Procure", "Set healthy menus in public canteens.", "GBA, state"), ("Label", "Push for front-of-pack labels.", "FSSAI"), ("Subsidise", "Add pulses and millets to ration shops.", "State")],
     ["Industry opposition", "Taxes on food can hurt poor households if not paired with subsidies"], cost="Varies", time="Years",
     benefits=["Less diabetes and heart disease"], examples=["chile_labelling", "mexico_soda_tax", "tn_universal_pds"], ev=["lec_miller_food", "lec_joglekar_regulation"],
     plan=P("per year", 1e6, 5e6, "fixed", "Healthy menus and procurement rules for public canteens in a ward", recurring="per year"),
     economic=["Healthy food costs more per calorie"], effect=None),
 PBx("digital_farm_advisory", "Digital advice and markets for small farmers near the city", ["farmer_welfare", "urban_agriculture", "governance_data"],
     "Small farmers around Bengaluru lack timely advice and fair prices.", ["region"], ["Agriculture department", "FPOs", "NGOs"],
     [("Local videos or voice messages", "In Kannada, by farmers for farmers"), ("Weather and pest alerts", "By SMS or WhatsApp"), ("Online market access", "e-NAM and FPO sales to city buyers")],
     [("Form groups", "Work through FPOs.", "NGO"), ("Advise", "Short videos shown in groups.", "Extension staff"), ("Sell", "Link FPOs to city canteens and markets.", "FPO")],
     ["Smartphones and data cost money; women farmers are often left out"], cost="Low per farmer", time="Months", benefits=["Better yields and prices"],
     examples=["digital_green_bihar", "e_nam"], ev=["deb10_digital_agri"], plan=P("per farmer a year", 200, 800, "fixed", "Advice and alerts", recurring="per year", param=1000, param_label="farmers", scope="city"),
     economic=["Benefits go first to better-off farmers unless targeted"], effect=None),
 PBx("drip_mulch_periurban", "Drip irrigation and mulch for farms around the city", ["urban_agriculture", "water_supply", "farmer_welfare"],
     "Peri-urban farms pump groundwater for flood irrigation of vegetables.", ["region"], ["Horticulture department", "Farmers", "FPOs"],
     [("Drip lines and filters", "Water to each plant"), ("Plastic or organic mulch", "Cuts evaporation and weeds"), ("Solar pump", "With a limit on hours or a meter")],
     [("Subsidy", "Use PM-KUSUM and micro-irrigation subsidies.", "Horticulture department"), ("Install", "Fit drip and mulch on vegetable plots.", "Farmers"),
      ("Train", "Fertigation through drip.", "Extension")],
     ["Plastic mulch waste", "Water saved can be used to irrigate more land (rebound)"], cost="About ₹50,000-1,00,000 per acre (indicative)", time="Weeks",
     benefits=["About 30% less water and 27% less fertiliser with the same yield (lecture example)"], examples=["pm_kusum", "surya_raitha"], ev=["lec_huang_irrigation", "lec_kishore_nexus"],
     plan=P("per acre", 50000, 100000, "fixed", "Drip, filters and mulch", param=100, param_label="acres", scope="city"),
     economic=["Rebound: farmers may expand irrigated area"], effect=E("water saved", 1.5e6, "litres a year per acre", "about 30% of a vegetable crop's water")),
 PBx("compost_to_farms", "City compost back to farms for healthy soil", ["solid_waste", "urban_agriculture", "farmer_welfare"],
     "City wet waste goes to landfills while farm soils lose carbon from heavy chemical fertiliser.", ["ward", "city"], ["GBA", "Compost plants", "FPOs"],
     [("Clean compost", "From segregated wet waste, tested for contaminants"), ("Delivery to FPOs", "Bagged or bulk"), ("Demonstration plots", "Show yields with compost plus fertiliser")],
     [("Clean the input", "Only segregated wet waste goes to compost.", "GBA"), ("Test", "Meet compost standards (FCO).", "Plant"), ("Sell", "Contracts with FPOs; market development assistance.", "GBA")],
     ["Mixed waste compost carries glass and plastic"], cost="Transport about ₹500-1,000 per tonne (indicative)", time="Months",
     benefits=["Soil carbon up (straw and organic matter raised it about 19% in trials)", "Less landfill"], examples=["indore_waste", "apcnf"], ev=["lec_jzhang_soil"],
     plan=P("per tonne a day of compost moved", 1.8e5, 3.6e5, "waste_tpd_share", "Transport and marketing a year", recurring="per year", param=0.1, param_label="share of the ward's waste"),
     economic=["Compost sells for little; needs support"], effect=E("waste kept from landfill", 365, "tonnes a year per tonne a day")),
 PBx("one_health_surveillance", "One Health watch: people, animals and environment together", ["stray_animals_onehealth", "public_health"],
     "Rabies, zoonoses and antibiotic resistance cross between animals, people and the environment, but agencies work apart.", ["city"], ["Health department", "Animal husbandry", "GBA", "KSPCB"],
     [("Joint reporting", "Dog bites, rabies, animal deaths and outbreaks in one system"), ("Sewage and lake testing", "Early warning for pathogens and resistance"), ("Rapid response team", "Vets, doctors and environment staff")],
     [("Link data", "Share bite, rabies and outbreak data weekly.", "Health and animal husbandry"), ("Test", "Sample sewage and lakes monthly.", "KSPCB, labs"),
      ("Respond", "Joint teams for clusters.", "All")],
     ["Data sharing between departments is slow"], cost="₹1-3 crore a year city-wide (indicative)", time="1 year", benefits=["Earlier warning of outbreaks"],
     examples=["mission_rabies_goa", "surat_post_plague"], ev=["lec_zhao_onehealth", "sc_stray_order_2025"],
     plan=P("per year", 1e7, 3e7, "fixed", "Joint surveillance and response", recurring="per year", scope="city"), economic=["Recurring staff cost"], effect=None),
 PBx("humane_animal_handling", "Humane catching, handling and reporting cruelty", ["stray_animals_onehealth"],
     "Dogs and cattle are often caught with ropes, wire nooses or by dragging, which injures them and makes them fear people.", ["ward", "city"], ["GBA veterinary", "ABC contractors", "Animal welfare groups", "Police"],
     [("Nets and padded catch poles", "Never wire nooses or dragging"), ("Trained catchers", "With certification and ID"), ("Cattle handling", "Low-stress handling, proper vehicles with ramps"),
      ("Cruelty reporting", "112, police and the Animal Welfare Board; photos and location")],
     [("Train", "Certify catchers in humane methods.", "GBA, NGOs"), ("Equip", "Supply nets, poles and vehicles.", "GBA"),
      ("Monitor", "Video or checks during drives; complaint line.", "GBA"), ("Enforce", "Register cruelty cases under the PCA Act 1960.", "Police")],
     ["Training takes time; contractors may cut corners"], cost="About ₹2-5 lakh per team for training and gear (indicative)", time="Months",
     benefits=["Fewer injured animals", "Less fear and fewer bites"], examples=["jaipur_abc", "netherlands_dogs"], ev=["sc_stray_order_2025"],
     rules=["Prevention of Cruelty to Animals Act 1960", "Animal Birth Control Rules 2023"],
     plan=P("per catching team", 2e5, 5e5, "fixed", "Training, nets, poles and vehicle fit-out", param=1, param_label="teams"),
     economic=["Humane catching is slower, so more teams are needed"], effect=None),
 PBx("one_change_a_week", "One change a week: habits that add up", ["food_security", "energy_power", "water_supply", "solid_waste"],
     "Households are where food, energy and water choices meet, but advice comes as long lists people ignore.", ["household", "ward"], ["Households", "Schools", "RWAs"],
     [("One change each week", "Plant-forward day, plan meals, fix a leak, segregate, switch off, bus one day, buy from vendors who buy from farmers"), ("Simple tracker", "A card or app"),
      ("Group challenge", "Schools and RWAs compare progress")],
     [("Pick", "Choose one change this week from the list.", "Household"), ("Keep", "Keep it for a month before adding another.", "Household"),
      ("Share", "Share results in the RWA or school group.", "RWA")],
     ["Changes are small for lean households; the biggest cuts come from high consumers"], cost="Free to low", time="Ongoing",
     benefits=["Savings on bills", "Health"], examples=[], ev=["term_paper_one_change"], plan=P("per home", 0, 500, "households_share", "Printed cards and a campaign", param=0.3, param_label="share of homes"),
     economic=["Little cost; benefits depend on staying with it"], effect=E("kg CO2e saved a year", 120, "per home", "rough: a few small changes kept for a year")),
 PBx("rooftop_first_solar", "Rooftops, canals and car parks first: solar without losing farms", ["energy_power", "urban_agriculture"],
     "Large solar farms on farmland can push out farming; Bengaluru has huge unused roof area.", ["city", "state"], ["BESCOM", "GBA", "KREDL"],
     [("Roof survey", "Map roof area by ward"), ("Public roofs", "Schools, offices, depots, metro stations"), ("Canal-top and car-park solar", "Where land is already used")],
     [("Survey", "Use satellite data to map usable roofs.", "KREDL"), ("Public first", "Fit government roofs through RESCO contracts.", "GBA"),
      ("Rules", "Require solar on new large buildings, as France does for car parks.", "State")],
     ["Roofs vary; shade and structure limit them"], cost="About ₹50,000-70,000 per kW (indicative)", time="1-3 years", benefits=["No farmland lost", "Power near demand"],
     examples=["france_aper", "puerto_rico_solar_farmland", "gujarat_sky"], ev=["lec_sotomayor_pr", "lec_degorter_biofuels"],
     plan=P("per kW", 50000, 70000, "roof_m2_share", "About 10 m² of roof per kW; cost per kW", param=0.002, param_label="kW per m² of ward roof (20% of roofs usable)"),
     economic=["Net-metering rules can change"], effect=E("electricity a year", 1533, "kWh per kW")),
 PBx("solar_battery_recycling", "Recycle solar panels, batteries and e-waste", ["solid_waste", "energy_power"],
     "Panels, batteries and electronics are piling up, with valuable materials lost to informal burning.", ["city"], ["KSPCB", "Producers (EPR)", "Recyclers", "Informal sector"],
     [("Collection points", "In every corporation"), ("Registered recyclers", "Proper recovery of lithium, silver, copper and glass"), ("Informal sector inclusion", "Safe work for existing collectors")],
     [("Collect", "Drop-off points and take-back by sellers.", "Producers"), ("Recycle", "Contract registered recyclers.", "KSPCB"), ("Include", "Train and equip informal collectors.", "NGOs")],
     ["Low collection rates", "Fire risk from damaged batteries"], cost="Collection centres ₹10-30 lakh each (indicative)", time="1-2 years",
     benefits=["Materials recovered", "Less toxic burning"], examples=["korea_vbwf", "germany_deposit"], ev=["lec_hanrath_transition", "deb3_electrification"],
     plan=P("per collection centre", 1e6, 3e6, "fixed", "Centre with storage and safety gear", param=1, param_label="centres"),
     economic=["Recycling pays only at scale"], effect=None),
 PBx("vulnerability_first_planning", "Protect the most exposed first: outages, floods and heat", ["poverty_livelihoods", "climate_risk", "flooding_drainage"],
     "When power, water or roads fail, households with no storage or backup suffer first and longest.", ["ward", "city"], ["GBA", "BESCOM", "BWSSB", "Ward committees"],
     [("Who is exposed", "Map slums, older people living alone, outdoor workers"), ("Backup", "Community water tanks, cooling centres, solar lights"), ("Priority restoration", "Restore those areas first")],
     [("Map", "List the most exposed areas and people with ward staff.", "Ward committee"), ("Prepare", "Place tanks, cooling centres and backup lights.", "GBA"),
      ("Restore first", "Utilities restore these areas first after failures.", "BESCOM, BWSSB")],
     ["Lists need regular updating"], cost="₹5-20 lakh per ward (indicative)", time="Months", benefits=["Fewer deaths and lost workdays"],
     examples=["texas_2021_blackout", "ahmedabad_hap", "odisha_cyclone_warning"], ev=["lec_dhiman_vulnerability"],
     plan=P("per ward", 5e5, 2e6, "fixed", "Tanks, cooling centre fit-out and backup lights"), economic=["Spending on backup can look idle in normal times"], effect=None),
]

# 'Try it' effects for existing guides (indicative; per unit of the guide's cost quantity)
PLAYBOOK_UPDATES = {
 "rwh_home": dict(effect=E("rain caught or recharged", 78000, "litres a year per house", "100 m² roof × 970 mm × 0.8", ("water", "rwh_mld", MLD_PER_LYR))),
 "rwh_apartment_campus": dict(effect=E("rain caught or recharged", 20000, "litres a year per home", "shared roof and paved area", ("water", "rwh_mld", MLD_PER_LYR))),
 "recharge_wells_community": dict(effect=E("water recharged", 4e7, "litres a year per km²", "20 wells × about 2 million litres each", ("water", "rwh_mld", MLD_PER_LYR))),
 "home_composting": dict(effect=E("waste kept from landfill", 90, "kg a year per home")),
 "source_segregation_ward": dict(effect=E("waste kept from landfill", 75, "kg a year per home", "about half of a home's waste processed instead of dumped")),
 "biogas_wet_waste": dict(effect=E("LPG cylinders replaced", 950, "a year per tonne a day", "about 80 m³ of biogas per tonne")),
 "rooftop_solar_home": dict(effect=E("electricity a year", 1533, "kWh per kW", "4.2 kWh per kW a day")),
 "home_energy_efficiency": dict(effect=E("electricity saved", 300, "kWh a year per home")),
 "urban_forest": dict(effect=E("trees planted", 200, "per km²")),
 "dog_population_rabies": dict(effect=E("dogs neutered and vaccinated", 1, "per dog")),
 "safe_streets_lighting": dict(effect=E("new street lights", 33, "per km")),
 "black_spot_fixes": dict(effect=E("lives saved (estimate)", 0.5, "a year per black spot", "if each spot had about one death a year and fixes halve it")),
 "community_kitchens": dict(effect=E("meals served", 1, "per meal")),
 "nrw_reduction": dict(effect=E("water saved", 18000, "litres a year per connection", "about 50 litres a day of losses avoided")),
 "decentralised_stp_reuse": dict(effect=E("treated water reused", 365, "million litres a year per MLD")),
 "terrace_kitchen_gardens": dict(effect=E("vegetables grown", 50, "kg a year per home")),
 "heat_action_cool_roofs": dict(effect=E("roof made reflective", 1, "m²", "rooms below can be a few °C cooler")),
}
