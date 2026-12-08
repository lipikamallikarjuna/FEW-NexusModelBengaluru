// Everything a contributor is likely to change lives in this file: topics (name, colour, icon, key numbers),
// simulators, map layers, issue combinations, "try this case" settings, plain-language glossary and model explainers.
// To add a topic: add an entry to TOPICS with the same id as in engine/briefs.py ISSUES, then rebuild the site data.

export const REPO = "https://github.com/lipikamallikarjuna/FEW-NexusModelBengaluru";
export const SITE_TITLE = "Bengaluru Nexus Model";
// CARTO basemap key (free: carto.com/basemaps/apikey). Without it the map tiles carry an "API KEY REQUIRED" stamp.
// It is sent with every tile request, so anyone can see it: in the CARTO dashboard, restrict it to this site's hosts.
export const CARTO_KEY = "cb1_5n35_1_3aeabee653ca8e53a7f02656";
// Optional: a free TomTom Maps API key (developer.tomtom.com) turns on the live-traffic layer. Restrict the key to this site's address.
export const TRAFFIC_KEY = "HJPL8PWRhM6a3CvtgV8ffG8M5E2vZwZ1";
// Colour palette: "garden" (sand and deep green), "monsoon" (cool grey-blue), "silk" (warm ivory and plum), "ink" (quiet off-white and charcoal).
export const DEFAULT_PALETTE = "garden";

// Simple 24x24 line icons (stroke = currentColor).
export const ICONS = {
  air: "M3 8h10.5a2.5 2.5 0 1 0-2.5-2.5M3 12h15.5a2.5 2.5 0 1 1-2.5 2.5M3 16h8a2.5 2.5 0 1 1-2.5 2.5",
  water: "M12 3c3.5 4.5 6 7.8 6 11a6 6 0 0 1-12 0c0-3.2 2.5-6.5 6-11z",
  flooding: "M3 15c2 0 2-1.5 4.5-1.5S9.5 15 12 15s2.5-1.5 4.5-1.5S19 15 21 15M3 19c2 0 2-1.5 4.5-1.5S9.5 19 12 19s2.5-1.5 4.5-1.5S19 19 21 19M8 11V6l4-3 4 3v5",
  food: "M12 21V9M12 9c0-3 2-5 5-5 0 3-2 5-5 5zM12 13c0-3-2-5-5-5 0 3 2 5 5 5zM12 17c0-2.5 2-4 4.5-4 0 2.5-2 4-4.5 4z",
  power: "M13 2 5 14h6l-1 8 8-12h-6z",
  traffic: "M5 17V6a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v11M5 12h14M7.5 17v2M16.5 17v2M8 15h.01M16 15h.01",
  roads: "M8 3 4 21M16 3l4 18M12 4v3M12 10v3M12 16v3",
  waste: "M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13M10 11v6M14 11v6",
  animals: "M7 10a2 2 0 1 0 0-.01M17 10a2 2 0 1 0 0-.01M10 6a2 2 0 1 0 0-.01M14 6a2 2 0 1 0 0-.01M8 17c0-3 1.8-4.5 4-4.5s4 1.5 4 4.5c0 1.5-1.5 2-4 2s-4-.5-4-2z",
  underserved: "M8 8a2.5 2.5 0 1 0 0-.01M16 8a2.5 2.5 0 1 0 0-.01M3.5 19c0-3 2-5 4.5-5s4.5 2 4.5 5M11.5 19c0-3 2-5 4.5-5s4.5 2 4.5 5",
  greening: "M12 21v-6M12 15c-4 0-7-2.5-7-6.5C5 5 8 3 12 3s7 2 7 5.5c0 4-3 6.5-7 6.5z",
  buildings: "M4 21V8l6-4v17M10 21V10h10v11M13 13h1M17 13h1M13 17h1M17 17h1M6.5 11h1M6.5 15h1",
  weather: "M7 18a4 4 0 0 1 .5-8 5 5 0 0 1 9.6 1.5A3.3 3.3 0 0 1 17 18zM9 21l1-2M13 21l1-2",
  budget: "M7 5h10M7 9h10M7 5c4 0 6 1.5 6 4s-2 4-6 4l7 6",
  crime: "M12 3 4 6v6c0 4.5 3.4 8 8 9 4.6-1 8-4.5 8-9V6z",
  womens_safety: "M12 4a4 4 0 1 0 0 8 4 4 0 0 0 0-8zM12 12v8M9 17h6",
  road_safety: "M12 3 2 20h20zM12 9v5M12 17h.01",
};

// Earthy topic colours (ochre, olive, clay, sienna, moss, slate...): tint = card background, ink = text, lines and icons.
export const TOPICS = [
  { id: "water", name: "Water", tint: "#dfe7e6", ink: "#3d6b7d", blurb: "Where our water comes from, how much is lost, and rain we could keep",
    key: [{ v: "26.5%", l: "of piped water is lost or unbilled", s: "cw_bwssb_ufw" }, { v: "2,275", l: "million litres a day from the Cauvery", s: "cw_bwssb_ufw" }, { v: "45%+", l: "of shallow wells tested too high in nitrate", s: "cgwb_quality_2024_blr" }],
    harm: [{ v: "0 of 142", l: "lakes tested in 2025 fit to drink, even after treatment; sewage is the main cause", s: "kspcb_142_lakes_2026" }, { v: "~4 in 10", l: "lakes in the worst water class (E) every month in 2025", s: "kspcb_lakes_2025" }] },
  { id: "flooding", name: "Flooding", tint: "#dde6e1", ink: "#456c66", blurb: "Streets and homes that flood when it rains hard",
    key: [{ v: "211", l: "flood-prone spots on the city's list", s: "dh_211_flood_prone" }, { v: "58", l: "of them severely at risk", s: "dh_211_flood_prone" }, { v: "134", l: "water-level sensors in drains", s: "iisc_flood_sensors" }] },
  { id: "food", name: "Food", tint: "#efe4cc", ink: "#86672a", blurb: "Eating well and affordably, and the food we waste",
    key: [{ v: "₹2,556", l: "a month: spending per person in the poorest 5% of urban Karnataka", s: "hces_2023_24_report" }, { v: "8.5×", l: "more spent by the richest 5%", s: "hces_2023_24_report" }, { v: "₹5 / ₹10", l: "breakfast / lunch at Indira Canteens", s: "" }] },
  { id: "power", name: "Energy", tint: "#eee6cf", ink: "#8f742c", blurb: "Electricity, power cuts and solar on our roofs",
    key: [{ v: "6,200 MW", l: "Bengaluru's demand on one November morning", s: "sldc_snapshot_20261128" }, { v: "22,219", l: "homes and buildings with rooftop solar", s: "bescom_solar_2026" }, { v: "7%", l: "of solar subsidy applications installed", s: "bescom_solar_2026" }],
    harm: [{ v: "59%", l: "of the city's greenhouse gas comes from using electricity", s: "bcap_summary_2023" }, { v: "0.73 kg", l: "of CO₂ for every unit (kWh) from India's grid, 2023-24", s: "cea_v20_weighted_2024" }] },
  { id: "traffic", name: "Traffic", tint: "#e3e1e8", ink: "#5a5878", blurb: "Getting around: buses, metro, jams and walking",
    key: [{ v: "73%", l: "of people live within 500 m of a frequent bus stop", s: "vonter_bmtc_gtfs" }, { v: "33 lakh", l: "bus trips a day before COVID, down from 44 lakh", s: "cag_bmtc_pa" }, { v: "169", l: "junctions with smart signals", s: "btp_batcs_award" }, { v: "168 hours", l: "a year lost in traffic by each commuter (TomTom 2025)", s: "dc_tomtom_2025" }],
    harm: [{ v: "21%", l: "of the city's greenhouse gas is from transport", s: "bcap_summary_2023" }, { v: "28%", l: "of the fine dust we breathe (PM2.5) is vehicle exhaust", s: "guttikunda_2019_blr_air" }] },
  { id: "road_safety", name: "Road safety", tint: "#f0ddd2", ink: "#9c5230", blurb: "Crashes, deaths and the most dangerous stretches",
    key: [{ v: "5,459", l: "road accidents in 2025", s: "hans_road_accidents" }, { v: "3 a day", l: "people killed (894 fatal crashes in 2023)", s: "tnm_black_spots_ped" }, { v: "64", l: "accident black spots", s: "dh_black_spots_64" }] },
  { id: "roads", name: "Roads", tint: "#e7e0d6", ink: "#6b5d4f", blurb: "Footpaths, potholes and how roads are built",
    key: [{ v: "14,795", l: "potholes identified by September 2025; 8,046 still open (to verify)", s: "theweek_potholes_2025" }, { v: "+63%", l: "more potholes after a ₹12 crore filling round", s: "dh_potholes_rise_2025" }, { v: "28%", l: "of state-agency works were completed in an audit", s: "cag_kridl" }, { v: "₹17,320 cr", l: "left unspent by that agency", s: "cag_kridl" }],
    harm: [{ v: "23%", l: "of the fine dust we breathe is road and construction dust", s: "guttikunda_2019_blr_air" }] },
  { id: "waste", name: "Waste", tint: "#e3e6d3", ink: "#5c6838", blurb: "Sorting, processing and the landfills outside the city",
    key: [{ v: "6,000 t", l: "of waste a day go to six landfills", s: "tnm_landfills_six" }, { v: "3,500 t", l: "a day to Kannur alone", s: "dh_kannur_3500" }, { v: "₹2,151–2,565", l: "per tonne in new waste contracts", s: "tnm_bswml_tipping" }],
    harm: [{ v: "11%", l: "of the city's greenhouse gas, about 2 million t CO₂e a year", s: "bcap_summary_2023" }, { v: "14%", l: "of the fine dust we breathe comes from burning waste in the open", s: "guttikunda_2019_blr_air" }, { v: "12 villages", l: "around the old Mavallipura landfill reported poisoned wells, sick cattle and deaths; the dairy stopped buying their milk", s: "dte_mavallipura_2012; cm_mavallipura_milk" }, { v: "Mandur", l: "groundwater was so contaminated that villagers had to fetch water from Hoskote", s: "ie_mandur_groundwater" }] },
  { id: "air", name: "Air & carbon", tint: "#e6e1dc", ink: "#6b5a4e", blurb: "Fine dust and smoke we breathe, and the city's greenhouse gas",
    key: [{ v: "18.7 million t", l: "greenhouse gas a year (CO₂e, 2019): 1.84 t for every resident", s: "bcap_summary_2023" },
          { v: "28% · 23% · 14%", l: "of fine dust (PM2.5) from vehicle exhaust · road and building dust · burning waste", s: "guttikunda_2019_blr_air" }],
    harm: [{ v: "59%", l: "of the city's greenhouse gas comes from electricity, most of it from coal", s: "bcap_summary_2023" }] },
  { id: "animals", name: "Animals", tint: "#eedfd3", ink: "#875a3d", blurb: "Street dogs, cattle and other animals; bites and rabies",
    key: [{ v: "2.79 lakh", l: "street dogs counted in 2023", s: "bbmp_dog_census_2023" }, { v: "72%", l: "of them neutered", s: "bbmp_dog_census_2023" }, { v: "17,610", l: "dog bites reported in a year", s: "dh_dog_bites" }] },
  { id: "underserved", name: "Underserved communities", tint: "#ecdcdc", ink: "#7a4b55", blurb: "People and areas that services reach last",
    key: [{ v: "₹6,914", l: "a month: what half of urban residents spend under", s: "hces_2023_24_report" }, { v: "45–53%", l: "shortage of doctors in some public facilities", s: "cag_public_health_2024" }],
    harm: [{ v: "Mavallipura", l: "villagers, mostly Dalit, lived beside the city's dump for over a decade, with contaminated wells", s: "esg_mavallipura" }] },
  { id: "crime", name: "Crime", tint: "#e5dee3", ink: "#5c4a60", blurb: "Crime that is reported, solved and prevented",
    key: [{ v: "68,518", l: "crime cases recorded in 2023 (up 48%)", s: "dh_blr_crime_2023_total" }, { v: "17,561", l: "cybercrime cases in 2024", s: "tnm_cyber_2024" }, { v: "−11%", l: "property crime from 2023 to 2024", s: "dh_property_crime_2024" }] },
  { id: "womens_safety", name: "Women's safety", tint: "#eedbe1", ink: "#874d63", blurb: "Safe streets, buses and homes for women and girls",
    key: [{ v: "3,260", l: "crimes against women recorded in 2023", s: "dh_caw_2023" }, { v: "+61%", l: "since 2021 (partly more reporting)", s: "dh_caw_2023" }, { v: "50", l: "safety islands with an SOS link", s: "dh_safety_islands_50" }] },
  { id: "greening", name: "Trees & heat", tint: "#dfe6d3", ink: "#4d6a38", blurb: "Shade, parks and hot streets",
    key: [{ v: "14.7%", l: "tree cover", s: "dh_biodiversity_tree_cover" }, { v: "19,000", l: "trees felled in three years", s: "dh_trees_axed_2026" }],
    harm: [{ v: "0.2 million t", l: "of CO₂ a year soaked up by the city's trees, about 1% of what the city emits", s: "bcap_summary_2023" }] },
  { id: "buildings", name: "Buildings", tint: "#f0dfd2", ink: "#965839", blurb: "Cool, water-wise buildings and big projects",
    key: [{ v: "1.8–2.1 lakh", l: "properties with rainwater harvesting", s: "rwh_compliance_news" }, { v: "42,000", l: "pay a fine instead", s: "rwh_compliance_news" }],
    harm: [{ v: "53%", l: "of the city's greenhouse gas comes from homes (27%) and offices and shops (26%)", s: "bcap_summary_2023" }] },
  { id: "weather", name: "Weather", tint: "#e0e6e8", ink: "#53707e", blurb: "Forecasts, heavy rain, heat and the changing climate",
    key: [{ v: "25 of 31", l: "Karnataka districts with too little rain after the monsoon", s: "imd_district_rain_2026_pm" }],
    harm: [{ v: "+0.23°C", l: "warmer every decade since 1975; nearly half a degree since 2009", s: "bcap_summary_2023" }] },
  { id: "budget", name: "Budget", tint: "#e5e3da", ink: "#5b5a4e", blurb: "What the city plans to spend, and what it actually spends",
    key: [{ v: "₹20,217 cr", l: "five corporations' budgets for 2026-27", s: "opencity_gba_budgets_2026" }, { v: "56–61%", l: "goes to public works (roads and drains)", s: "bncc_budget_2026_27" }] },
];
export const T = Object.fromEntries(TOPICS.map((t) => [t.id, t]));

// Issues that are better solved together. Shown on ward pages; anyone can also pick their own pair.
export const COMBOS = [
  { ids: ["animals", "underserved"], why: "Street animals and bites hit poorer areas hardest; waste on streets feeds dogs and cattle." },
  { ids: ["crime", "underserved"], why: "Jobs, youth spaces and fair services prevent crime better than policing alone." },
  { ids: ["womens_safety", "road_safety"], why: "Lit footpaths, safe crossings and good bus stops make streets safer from both harassment and crashes." },
  { ids: ["womens_safety", "traffic"], why: "Safe, frequent buses keep women in work and out of costly private trips." },
  { ids: ["water", "flooding"], why: "The same rain that floods streets can recharge wells and lakes." },
  { ids: ["waste", "animals"], why: "Sorting and clearing food waste cuts what street dogs and cattle eat." },
  { ids: ["greening", "buildings"], why: "Trees, cool roofs and shaded streets cut heat and bills together." },
  { ids: ["food", "waste"], why: "Less food waste saves money and cuts landfill loads." },
  { ids: ["traffic", "road_safety"], why: "Bus priority and calmer streets move more people with fewer deaths." },
];

// Simulators: which model inputs to show as sliders, and which results to plot.
export const SIMS = {
  water: { module: "water", sliders: ["demand_cut_pct", "reuse_pct", "nrw_pct", "rwh_mld", "stage5_uptake_pct", "demand_growth_pct", "stage6_on"],
    outputs: [{ k: "supply_gap_mld", l: "Water pumped from the ground beyond what refills", u: "MLD", better: "low" }, { k: "groundwater_mld", l: "Groundwater pumped", u: "MLD", better: "low" },
      { k: "demand_mld", l: "Water needed", u: "MLD", better: "low" }, { k: "energy_gwh", l: "Electricity to pump water", u: "GWh/yr", better: "low" }] },
  waste: { module: "waste", sliders: ["segregation_pct", "wet_processed_pct", "dry_recovery_pct", "biomining_mt_per_yr", "generation_kg_pc"],
    outputs: [{ k: "landfilled_tpd", l: "Waste dumped in landfills", u: "t/day", better: "low" }, { k: "legacy_waste_mt", l: "Old dumps left", u: "million t", better: "low" },
      { k: "landfill_ch4_kt", l: "Methane from landfills", u: "kt/yr", better: "low" }, { k: "processed_pct", l: "Waste processed", u: "%", better: "high" }] },
  traffic: { module: "traffic", sliders: ["pt_share_pct", "pricing_reduction_pct", "vehicle_growth_pct", "capacity_growth_pct"],
    outputs: [{ k: "peak_speed_kmh", l: "Rush-hour speed", u: "km/h", better: "high" }, { k: "suppressed_peak_trips_pct", l: "Rush-hour trips that cannot fit", u: "%", better: "low" }],
    warn: { capacity_growth_pct: "Widening roads: new roads fill up with new traffic over time, which this simulator does not include, so it shows too much benefit." } },
  animals: { module: "dogs", sliders: ["sterilisations_per_yr", "vaccination_pct", "waste_food_cut_pct", "inflow_per_yr"],
    outputs: [{ k: "dog_population", l: "Street dogs", u: "dogs", better: "low" }, { k: "sterilised_pct", l: "Neutered", u: "%", better: "high" }, { k: "bites_per_yr", l: "Bites (estimate)", u: "per year", better: "low" }] },
};

// "Try this case here": what the place achieved, as simulator settings. Bengaluru may get only part of the effect.
export const CASE_TRY = {
  phnom_penh_nrw: { module: "water", set: { nrw_pct: 8 }, note: "Phnom Penh cut losses from over 70% to under 10%" },
  tokyo_leakage: { module: "water", set: { nrw_pct: 5 }, note: "Tokyo keeps leakage at a few per cent" },
  cape_town_day_zero: { module: "water", set: { demand_cut_pct: 40 }, note: "Cape Town cut use by about half in a drought" },
  singapore_four_taps: { module: "water", set: { reuse_pct: 40, demand_cut_pct: 10 }, note: "Recycled water meets up to 40% of Singapore's demand" },
  orange_county_gwrs: { module: "water", set: { reuse_pct: 30 }, note: "Purified wastewater recharges the aquifer" },
  windhoek_dpr: { module: "water", set: { reuse_pct: 25 }, note: "Treated wastewater has been part of drinking supply since 1968" },
  indore_waste: { module: "waste", set: { segregation_pct: 95, wet_processed_pct: 90, dry_recovery_pct: 70 }, note: "Indore sorts almost all waste at source" },
  ambikapur_slrm: { module: "waste", set: { segregation_pct: 90, wet_processed_pct: 85, dry_recovery_pct: 65 }, note: "Women-led sorting centres in every ward" },
  alappuzha_decentralised: { module: "waste", set: { wet_processed_pct: 80 }, note: "Home and community composting" },
  pune_swach: { module: "waste", set: { dry_recovery_pct: 60, segregation_pct: 70 }, note: "Waste-picker cooperative collects door to door" },
  london_congestion: { module: "traffic", set: { pricing_reduction_pct: 18 }, note: "Traffic in the charging zone fell by about a fifth" },
  stockholm_congestion: { module: "traffic", set: { pricing_reduction_pct: 20 }, note: "Traffic across the cordon fell by about 20%" },
  singapore_erp_coe: { module: "traffic", set: { pricing_reduction_pct: 25, pt_share_pct: 48 }, note: "Road pricing and vehicle quotas with very good transit" },
  bogota_transmilenio: { module: "traffic", set: { pt_share_pct: 44 }, note: "Bus rapid transit carries millions a day" },
  curitiba_brt: { module: "traffic", set: { pt_share_pct: 45 }, note: "Land use planned around bus corridors" },
  jaipur_abc: { module: "dogs", set: { sterilisations_per_yr: 60000, vaccination_pct: 70 }, note: "Long-running neutering and vaccination" },
  mission_rabies_goa: { module: "dogs", set: { vaccination_pct: 80 }, note: "Mass dog vaccination; rabies deaths fell to near zero" },
  sikkim_anti_rabies: { module: "dogs", set: { vaccination_pct: 75, sterilisations_per_yr: 55000 }, note: "State-wide neutering and vaccination" },
};

// Ward-map colouring options.
export const WARD_LAYERS = {
  covf100: { label: "Live near a frequent bus stop", f: "pct", note: "share within 500 m of a stop with 100+ buses a day" },
  cov500: { label: "Live near any bus stop", f: "pct" },
  density: { label: "People per km² (2011)", f: "int" },
  scst: { label: "SC/ST share of residents", f: "pct" },
  pop: { label: "People (2011)", f: "int" },
};

// Plain-language glossary (shown as tooltips and on the search page).
export const GLOSSARY = {
  "Dashcam": "A small camera fixed in a vehicle that records the road ahead. With GPS and an AI model it can map potholes as the vehicle drives.",
  "Arterial road": "A main road that carries traffic between parts of the city, as opposed to the smaller ward roads where people live.",
  "Rush hour": "The busiest hours on the road, usually the morning and evening trips to and from work.",
  "Free-flow speed": "How fast traffic moves on a road when it is nearly empty, such as late at night.",
  "Grid emission factor": "How much carbon dioxide the power grid releases for each unit (kWh) of electricity, depending on how much comes from coal.",
  "Nitrous oxide": "A greenhouse gas about 270 times stronger than carbon dioxide; it comes mainly from fertiliser on farms.",
  "Antibiotic residues": "Traces of animal medicines left in milk or meat. Too much helps germs become resistant to the medicines people need.",
  "If nothing changes": "Business as usual: the city keeps growing and nothing new is done, so today's trends simply carry on.",
  "Over-pumped": "Groundwater taken out faster than rain refills it. The water table drops and borewells go dry.",
  "Tipping point": "The year a plan stops meeting its goal, so the next step must already be in place. Used in adaptive pathways planning.",
  "Adaptive pathways": "A way of planning that lists steps in order and says when each one stops being enough, so the plan can change as the future unfolds.",
  "Agrivoltaics": "Solar panels raised over working farmland, so the same land grows food and makes power.",
  "Alternate wetting and drying": "Letting rice paddies dry out between waterings instead of keeping them flooded. Saves water and cuts methane.",
  "Bio-CNG": "Gas made from wet waste or dung in a sealed tank, cleaned to the quality of natural gas so buses and kitchens can use it.",
  "Stress test": "Running a plan through a bad year (here a drought like 2024) to see whether it still holds.",
  "One Health": "The idea that the health of people, animals and the environment are linked and have to be managed together.",
  "Scorecard": "One table showing what each option does to water, energy, carbon, land and money together, so trade-offs are visible.",
  MLD: "Million litres a day. One MLD is enough for about 7,400 people at 135 litres each.",
  "t/day": "Tonnes a day. One tonne is 1,000 kg, about one small truck-load of household waste.",
  lakh: "1,00,000 (one hundred thousand).",
  crore: "1,00,00,000 (ten million). ₹1 crore = ₹100 lakh.",
  NRW: "Non-revenue water: water that is pumped but lost to leaks, theft or unbilled use.",
  RWH: "Rainwater harvesting: collecting rain from roofs and the ground to use or to refill wells.",
  STP: "Sewage treatment plant.",
  "SC/ST": "Scheduled Castes and Scheduled Tribes, as counted in the Census.",
  GBA: "Greater Bengaluru Authority, which since 2025 oversees five city corporations.",
  BBMP: "Bruhat Bengaluru Mahanagara Palike, the former single city corporation (replaced in 2025).",
  BWSSB: "Bengaluru Water Supply and Sewerage Board.",
  BESCOM: "Bangalore Electricity Supply Company.",
  BMTC: "Bangalore Metropolitan Transport Corporation (city buses).",
  KSNDMC: "Karnataka State Natural Disaster Monitoring Centre.",
  "CO₂e": "Carbon dioxide equivalent: all greenhouse gases converted to the warming effect of CO₂.",
  "black spot": "A 500 m road stretch with three or more fatal crashes in three years.",
  DWCC: "Dry waste collection centre: where paper, plastic and metal are sorted for recycling.",
  EPR: "Extended producer responsibility: companies pay for collecting their packaging.",
  ward: "The smallest unit of city government, with its own corporator once councils are elected.",
  constituency: "An assembly constituency: the area that elects one MLA to the state assembly.",
  "transfer score": "How well a case from elsewhere fits Bengaluru (0-100), based on how similar the places are and what Bengaluru still lacks.",
  "sensitivity": "How much a result changes when one input changes. It shows which facts we most need to pin down.",
  // Added for the "Words on this page" box at the end of each page.
  TPD: "Tonnes per day (same as t/day).",
  "PM2.5": "Fine dust: particles smaller than 2.5 thousandths of a millimetre. They reach deep into the lungs and blood. WHO guideline: 5 µg/m³ a year, 15 in a day.",
  PM10: "Coarser dust, smaller than 10 thousandths of a millimetre (road and construction dust, for example).",
  "µg/m³": "Micrograms per cubic metre: how much of a pollutant is in each cubic metre of air.",
  NO2: "Nitrogen dioxide, a gas mostly from vehicle engines; it inflames the airways.",
  "CO₂": "Carbon dioxide, the main gas warming the climate, mostly from burning coal, oil and gas.",
  methane: "A greenhouse gas about 28 times stronger than CO₂ over 100 years; rotting waste in landfills gives it off.",
  leachate: "The dirty liquid that seeps out of rotting waste. It can carry heavy metals and germs into wells and lakes.",
  landfill: "A site where waste is dumped and covered. 'Scientific' landfills are lined to stop leachate; most old dumps were not.",
  biomining: "Digging up old dumped waste, sieving it and recovering soil, plastic and metal so the land can be reused.",
  segregation: "Sorting waste at home into wet (food), dry (paper, plastic, metal) and hazardous.",
  kWh: "Kilowatt-hour, the 'unit' on an electricity bill. A 1,000-watt heater running for one hour uses 1 kWh.",
  kW: "Kilowatt, 1,000 watts: a measure of power (how fast energy is used or made). Rooftop solar is sized in kW.",
  MW: "Megawatt, 1,000 kW. Bengaluru needs around 6,000 MW at busy times.",
  "km²": "Square kilometre: a square 1 km on each side (100 hectares).",
  ha: "Hectare: 10,000 square metres, about the size of a football field and a half.",
  WHO: "World Health Organization.",
  KSPCB: "Karnataka State Pollution Control Board.",
  CPCB: "Central Pollution Control Board (national).",
  BMRCL: "Bangalore Metro Rail Corporation (Namma Metro).",
  KMF: "Karnataka Milk Federation (Nandini dairy).",
  BCAP: "Bengaluru Climate Action and Resilience Plan (2023), the city's plan to reach net zero by 2050.",
  CEA: "Central Electricity Authority, which publishes India's grid carbon figures.",
  SWD: "Storm water drain: the big open drains that carry rain to lakes and valleys.",
  EV: "Electric vehicle.",
  MPCE: "Monthly per-capita consumption expenditure: what a household spends in a month, divided by its members.",
  HCES: "Household Consumption Expenditure Survey (national, 2023-24).",
  IPCC: "Intergovernmental Panel on Climate Change, whose methods are used to count greenhouse gases.",
  OpenStreetMap: "A free map of the world drawn by volunteers. Anyone can add a missing footpath, toilet or streetlight.",
  CAMS: "Copernicus Atmosphere Monitoring Service: European satellite and computer estimates of air pollution.",
  "NASA POWER": "NASA's free data on sunshine, temperature and rain, from satellites and weather models.",
  ABC: "Animal Birth Control: catching, neutering, vaccinating and returning street dogs.",
  CPTED: "Crime prevention through environmental design: lighting, sight lines and active streets that discourage crime.",
  iRAP: "International Road Assessment Programme: star-rates roads for safety.",
  CMF: "Crash modification factor: how much a change (say, a raised crossing) cuts crashes.",
  POSH: "Prevention of Sexual Harassment at the workplace (2013 law).",
  BNS: "Bharatiya Nyaya Sanhita, India's criminal code since July 2024.",
  RTI: "Right to Information: a request anyone can file to get information from a government office.",
  MLA: "Member of the Legislative Assembly (state).",
  SDG: "Sustainable Development Goals, the UN's 17 goals for 2030.",
  "Monte Carlo": "Running a model many times with uncertain inputs varied at random, to see the likely range of results.",
  calibration: "Checking a model against what was actually recorded and adjusting it until it matches.",
  "proportional rollback": "A quick way to estimate cleaner air: if a source makes 28% of the dust and you halve it, the dust falls by about 14%.",
  "WorldPop": "A free map of where people live, at 100 m, built from the census, satellite images of buildings and other maps.",
  "WorldCover": "A free 10 m satellite map of land cover (trees, buildings, grass, water) by the European Space Agency.",
  Landsat: "US satellites that have photographed the Earth since 1972; their heat band shows how hot the ground is.",
  OpenAQ: "A free, open archive of air-quality readings from monitors around the world.",
  DOI: "Digital Object Identifier: a permanent link and citation for a paper, dataset or piece of software.",
  "Class E": "The worst of five water-quality classes: fit only for irrigation or industrial cooling with control.",
  GTFS: "General Transit Feed Specification: the standard file format for bus and train timetables.",
};

// What each simulator does, in plain words.
export const MODEL_EXPLAIN = {
  water: { steps: ["How many people, and how much water each needs", "Minus what is saved", "Supply from the Cauvery, after losses in pipes", "Plus treated wastewater and rain", "The rest is pumped from the ground"],
    limits: "City-wide yearly averages; it does not show which streets get water or tankers." },
  waste: { steps: ["People × waste per person", "Share sorted at home", "Sorted wet waste composted or turned to biogas", "Dry waste recycled", "The rest goes to landfills, where it slowly gives off methane"],
    limits: "Uses standard methane factors (IPCC); does not track trucks or plant breakdowns." },
  traffic: { steps: ["Vehicles grow each year", "More bus and metro use takes trips off the road", "Pricing removes some rush-hour trips", "Speed falls as roads fill (a standard road-capacity formula)"],
    limits: "One average road for the whole city; ignores induced traffic from new roads." },
  dogs: { steps: ["Dogs born, dying and arriving each year", "Neutering slows births", "Less street food lowers how many dogs an area can feed", "Bites follow the number of dogs and vaccination"],
    limits: "City-wide; based on survey counts and published rates." },
  flood: { steps: ["Rain intensity in a big storm", "How much of the valley is paved", "Water caught by rain harvesting and sponge measures", "Peak flow compared with drain capacity"],
    limits: "A quick screening method, not a full drain-network model; valley sizes are placeholders." },
};

// Tech, apps and tools people can use or suggest. Listing is not an endorsement; names and numbers to be checked before relying on them.
// kind: app | service | tech | data | product | practice
export const TECH = {
  air: [["Sameer (CPCB)", "app", "Official air quality index from government monitors"], ["OpenAQ", "data", "Open archive of monitor readings, used on this site"],
    ["Low-cost PM sensors", "tech", "Ward-level readings once corrected against an official monitor"], ["Vacuum road sweepers", "tech", "Pick up fine road dust instead of stirring it"],
    ["Electric buses and two-wheelers", "tech", "No exhaust at street level; carbon depends on the grid"], ["Rooftop solar", "tech", "Cuts the biggest source of the city's carbon: grid electricity"]],
  water: [["Smart water meters and district metering", "tech", "Find leaks by comparing what enters an area with what is billed"], ["Water-testing kits and IS 10500 lab tests", "tech", "Check borewell and tanker water for nitrate, bacteria and fluoride"],
    ["Low-flow taps, aerators and dual-flush toilets", "product", "Cut home use by a fifth or more"], ["Rainwater harvesting calculators", "tool", "Size a sump or recharge well from roof area"]],
  flooding: [["KSNDMC flood alerts and Varuna Mitra helpline", "service", "Rain and flood information for Karnataka"], ["Water-level sensors in drains", "tech", "134 already installed by KSNDMC"],
    ["Doppler radar nowcasting (IMD)", "tech", "Rain forecasts for the next few hours"], ["Permeable paving and recharge blocks", "product", "Let rain soak in where it falls"]],
  weather: [["Mausam (IMD app)", "app", "Official forecasts and warnings"], ["Damini (lightning alerts)", "app", "Warns of lightning nearby"], ["Meghdoot", "app", "Weather-based farm advice"], ["Open-Meteo", "data", "Free forecast data used on this site"]],
  traffic: [["Namma BMTC app", "app", "Live bus locations and routes"], ["Namma Metro app", "app", "Tickets and timings"], ["Adaptive signals (BATCS) and ASTraM", "tech", "Signals that respond to traffic; the traffic police's AI predicts jams from Google, Bing and TomTom data"],
    ["Navigation apps (Google Maps, Mappls)", "app", "Live traffic, the best time to leave, and red-light countdowns at linked signals"], ["ASTraM app (traffic police)", "app", "Traffic alerts and diversions"],
    ["Open bus timetable data (GTFS)", "data", "Used on this site for bus access"]],
  road_safety: [["Speed cameras and e-challans", "tech", "Automatic enforcement on fast roads"], ["iRAP star ratings", "tool", "Rates roads for safety and ranks fixes"], ["108 ambulance", "service", "Emergency medical response"], ["ISI-marked helmets with chin straps", "product", "Cut head injuries for riders"]],
  crime: [["112 emergency number", "service", "Police, fire and ambulance"], ["1930 and cybercrime.gov.in", "service", "Report online fraud quickly to freeze money"], ["Crime hotspot mapping", "tech", "Plan patrols and fixes where crime concentrates"]],
  womens_safety: [["Suraksha app (Bengaluru police)", "app", "SOS that alerts the police"], ["181 women's helpline", "service", "Support and referral"], ["Safety islands", "tech", "50 SOS booths with a direct police link"], ["Safetipin", "app", "Rate and map how safe a place feels"]],
  waste: [["Home composters and biogas units", "product", "Turn kitchen waste into compost or cooking gas"], ["Black soldier fly composting", "tech", "Larvae turn wet waste into feed and compost fast"],
    ["GPS tracking of waste trucks", "tech", "Shows missed collections"], ["Reusable bags, bottles and refill shops", "product", "Less plastic to collect"]],
  animals: [["Nets and padded catch poles with trained catchers", "practice", "Humane catching instead of ropes and wire nooses, which injure dogs and cattle"], ["Microchips and pet registration", "tech", "Trace owners; discourage abandonment"],
    ["Sight-resight dog counts with mobile apps", "tool", "How the 2023 dog census was done"], ["Cruelty-free certified products", "product", "Cosmetics and cleaners not tested on animals (look for recognised cruelty-free labels)"]],
  power: [["BESCOM Mithra app", "app", "Bills, complaints and outage updates"], ["PM Surya Ghar portal", "service", "Rooftop solar subsidy applications"], ["Smart meters and time-of-day tariffs", "tech", "Cheaper power off-peak"], ["BLDC fans, LED lights, 5-star appliances", "product", "Lower bills"]],
  roads: [["Sahaaya 2.0 (city complaints)", "app", "Report potholes, garbage and streetlights"], ["Raste Gundi Gamana (GBA pothole app)", "app", "Report a pothole with a photo and its location"],
    ["Pothole detection from phone or dashcam video", "tech", "Find damage before complaints come in; already piloted in Bengaluru East and North"], ["Open road-damage models (for example iWatchRoad, RDD2022)", "tool", "Trained on Indian roads; check the licence before use"]],
  food: [["Mera Ration app", "app", "Use a ration card anywhere in India (ONORC)"], ["Food-surplus apps and food banks", "app", "Move leftover food to people who need it"], ["Hydroponic and terrace gardens", "tech", "Grow greens in small spaces"]],
  underserved: [["Seva Sindhu", "service", "Karnataka's portal for government services"], ["Digital ration and pension tracking", "tech", "See whether benefits arrived"], ["Community radio and WhatsApp groups", "practice", "Reach people without smartphones or literacy"]],
  greening: [["Cool-roof paints", "product", "Reflect sunlight; cooler rooms"], ["Miyawaki dense planting", "practice", "Small, fast-growing native forests"], ["Satellite tree-cover maps", "data", "Track tree loss ward by ward"]],
  buildings: [["Solar water heaters", "product", "Hot water without electricity"], ["Building energy models (EnergyPlus)", "tool", "Test designs before building"], ["Fly-ash and recycled-aggregate blocks", "product", "Lower-carbon materials"]],
  budget: [["OpenCity budget data", "data", "Corporation budgets in open formats"], ["Open works dashboards", "tool", "See every work order and its status"]],
};

// Laws that matter for each topic (plain summaries; not legal advice). [name, summary, source ids, link to the text]
export const LAWS = {
  air: [
    ["Air (Prevention and Control of Pollution) Act, 1981", "Lets the pollution control boards set limits, inspect and close polluting units, and declare air pollution control areas.", "", ""],
    ["National Ambient Air Quality Standards, 2009", "India's limits: PM2.5 40 µg/m³ a year and 60 in a day; the WHO guideline is far lower (5 a year, 15 a day).", "", ""],
    ["National Clean Air Programme (NCAP), 2019", "Funds cities that miss the standards to cut dust and smoke; Bengaluru is one of them.", "", ""],
    ["Solid Waste Management Rules, 2016", "Ban open burning of waste anywhere.", "", "https://leap.unep.org/en/countries/in/national-legislation/solid-waste-management-rules-2016"],
    ["Construction and Demolition Waste Management Rules, 2016", "Builders must manage debris and dust; cities must set up recycling.", "", ""]],
  animals: [
    ["Prevention of Cruelty to Animals Act, 1960", "Makes cruelty to any animal an offence: beating, overloading, starving, abandoning, cruel tying or confinement. Report to the police (112) or the Animal Welfare Board.", "", "https://www.indiacode.nic.in/handle/123456789/1547"],
    ["Animal Birth Control Rules, 2023", "Street dogs are to be sterilised, vaccinated and returned to the same area, not relocated; residents' associations should arrange feeding spots away from children's play areas.", "", "https://pib.gov.in/PressReleasePage.aspx?PRID=1917510"],
    ["Supreme Court orders, Nov 2025 and May 2026", "Dogs to be removed from schools, hospitals, bus stands and railway stations after sterilisation and vaccination, and premises fenced; stray cattle removed from highways to shelters.", "sc_stray_order_2025; sc_stray_judgment_2026"],
    ["Karnataka Cattle Trespass Act, 1966", "Stray cattle can be impounded for up to seven days; owners pay a fine to reclaim them.", "dh_stray_cattle_2025"],
    ["Karnataka Prevention of Slaughter and Preservation of Cattle Act, 2020", "Bans cattle slaughter in the state and regulates transport; old and unproductive cattle are meant to go to gaushalas.", "", "https://www.indiacode.nic.in/handle/123456789/17222"],
  ],
  womens_safety: [["Sexual Harassment of Women at Workplace Act, 2013", "Every workplace with 10 or more staff needs an internal complaints committee.", "", "https://dfe.gov.in/sexual-harassment"],
    ["Bharatiya Nyaya Sanhita, 2023", "Replaced the IPC from 1 July 2024; sexual offences are now under new sections, which changes how cases are counted.", "", "https://www.indiacode.nic.in/handle/123456789/20062"]],
  road_safety: [["Motor Vehicles (Amendment) Act, 2019", "Higher fines, Good Samaritan protection for people who help crash victims, and road-design accountability.", "", "https://morth.gov.in/sites/default/files/notifications_document/Motor%20Vehicles%20(Amendment)%20Act%202019.pdf"]],
  waste: [["Solid Waste Management Rules, 2016", "Households must segregate waste into wet, dry and domestic hazardous; bulk generators must process wet waste on site.", "", "https://leap.unep.org/en/countries/in/national-legislation/solid-waste-management-rules-2016"],
    ["Plastic Waste Management Rules (amended 2022)", "Ban on many single-use plastics; producers responsible for collecting packaging (EPR).", "", "https://leap.unep.org/en/countries/in/national-legislation/plastic-waste-management-amendment-rules-2022-0"]],
  water: [["BWSSB (Amendment) Act and rainwater harvesting rules", "RWH is compulsory for larger plots and new houses; a penalty is added to water bills without it.", "rwh_compliance_news"]],
};

// "How it works" diagrams for models from elsewhere: sources flow into the city.
export const DIAGRAMS = {
  singapore_four_taps: { title: "Singapore's four national taps", topic: "water", caseId: "singapore_four_taps",
    flows: [["Local catchment", "Rain caught in reservoirs from two-thirds of the land", 0.3], ["Imported water", "From Malaysia under a long-term agreement", 0.3],
      ["NEWater (recycled)", "Treated wastewater purified with membranes and UV", 0.4], ["Desalination", "Seawater, about 3.5 kWh per m³", 0.25]],
    bengaluru: [["Cauvery (piped)", "2,275 MLD after Stage V"], ["Groundwater", "Borewells, falling in many areas"], ["Treated wastewater", "Half of plant output unused"], ["Rain", "Mostly runs off; RWH on about 2 lakh properties"]],
    lesson: "Singapore did not rely on one source. Bengaluru has all four kinds except the sea: the gaps are reuse and rain." },
};

// The mathematical models behind each topic (same as docs/MODELS_AND_DATA.md).
export const MODEL_LIST = [
  ["water", "Stock-and-flow mass balance (yearly difference equations)", "Demand vs Cauvery supply after losses, reuse and rain; the rest is pumped from the ground"],
  ["waste", "Mass balance + IPCC 2006 first-order decay", "Sorted, processed or landfilled waste; landfill methane"],
  ["air", "Greenhouse-gas pathway + proportional rollback", "City inventory grown by sector with phased cuts; fine dust falls with each source's share"],
  ["traffic", "BPR volume-delay function t = t₀(1 + α(v/c)⁴)", "Rush-hour speed from vehicles against road capacity"],
  ["animals", "Birth-death population model with logistic carrying capacity", "Street dogs, neutered share and bites"],
  ["flooding", "Rational method Q = C·i·A with an IDF curve", "Peak storm flow against drain capacity by valley"],
  ["food", "Emission-factor (life-cycle) accounting", "Footprint of diets, travel, electricity and waste"],
  ["road_safety", "Nilsson power model (deaths ∝ speed⁴)", "Lives saved by slower speeds and black-spot fixes"],
  ["power", "Linear programming (least-cost dispatch; HiGHS, PyPSA-ready)", "Which plants run hour by hour; CO₂ and curtailment"],
  ["buildings", "Engineering rules of thumb", "Rooftop solar output; rain from a roof"],
  ["budget", "Unit-cost scaling", "Ward plan costs from homes, roads, roofs, waste and dogs"],
  ["underserved", "Weighted similarity (multi-criteria) score", "How well a case from elsewhere fits Bengaluru"],
  ["weather", "Threshold rules on live forecasts", "Heavy-rain and heat alerts"],
];
export const METHOD_LIST = [
  ["Sobol global sensitivity (Saltelli sampling, Jansen estimators)", "Which inputs matter most (\"How sure we are\")"],
  ["Latin hypercube scenarios with regret", "Choices that hold up across many futures"],
  ["Finite-difference groundwater model (MODFLOW-ready)", "Drawdown from pumping and recharge (in the code, not yet on the site)"],
  ["FAVAD leakage power law", "Leak cuts from pressure management (code)"],
  ["Bass diffusion and an agent-based model", "How fast households take up a practice (code)"],
  ["Linear-programming capacity planning (CLEWs/OSeMOSYS-style)", "Energy, water and land trade-offs (code)"],
];
