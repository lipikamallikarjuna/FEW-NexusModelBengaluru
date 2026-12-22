"""Batch 2026-12-21b: sources for the guessed inputs that move the results most.

Each guess was checked against a published record. Where a record exists the value is replaced or its range is explained; where none exists the
input stays an assumption and the gap is listed in docs/DATA_GAPS.md. Items read only as search summaries say "to verify"."""
BATCH = "2026-12-21b-better-inputs"
SUMMARY = " Read from a search summary; to verify against the original."


def EV(id, title, authors, year, type, grade, key, use, url, topics, place="Bengaluru", peer=False):
    return dict(id=id, title=title, authors=authors, year=year, type=type, peer_reviewed=peer, evidence_grade=grade, key_points=key,
                use_note=use, topics=list(topics), place=place, url=url, batch=BATCH)


EVIDENCE = [
 EV("nk_segregation_2026", "Bengaluru's waste segregation stalls despite stricter new rules (News Karnataka, July 2026)", "News Karnataka", 2026, "news", "news",
    "About 54% of households sort their waste. The city makes nearly 5,000 tonnes a day, and seven wet-waste plants can together take 1,550 tonnes a day. The article names no agency for these figures.",
    "Share of waste sorted and the capacity of the wet-waste plants.", "https://newskarnataka.com/bengaluru/bengalurus-waste-segregation-stalls-despite-stricter-new-rules/27072026/", ["solid_waste"]),
 EV("dh_waste_processed_2025", "Garbage collection taken from BSWML after low ranking (Deccan Herald)", "DHNS", 2025, "news", "news",
    "Official figures give 3,025 tonnes of wet waste a day, of which 2,180 are processed, and 1,925 tonnes of dry waste, of which 1,200 are processed. "
    "That leaves about 1,570 tonnes a day, far less than the 4,000 tonnes reported as reaching landfill." + SUMMARY,
    "Shows that official processing figures and landfill tonnage disagree.", "https://www.deccanherald.com/india/karnataka/bengaluru/poor-ranking-govt-strips-bswml-of-garbage-collection-3683325", ["solid_waste"]),
 EV("hansindia_reuse_2026", "Better treated wastewater reuse to tackle summer crisis in capital (The Hans India, February 2026)", "The Hans India", 2026, "news", "news",
    "BWSSB says 34 plants treat about 1,348 MLD of sewage. About 950 MLD is sent to fill lakes, most of it in Kolar, Chikkaballapur and Anekal, and about 80 MLD fills 23 lakes within the city. "
    "The article gives no figure for treated water that replaces fresh water in the city.",
    "Context for the share of sewage reused in the city.", "https://www.thehansindia.com/karnataka/better-treated-wastewater-reuse-to-tackle-summer-crisis-in-capital-1050589", ["water_supply", "wastewater_reuse"]),
 EV("well_labs_water_balance_2023", "How Water Flows Through Bengaluru: Urban Water Balance Report (WELL Labs, 2023)", "Kulranjan R, Palur S, Nesi M", 2023, "report", "modelled",
    "The city was estimated to use 1,372 MLD of groundwater beside 1,460 MLD of Cauvery water. BWSSB's own groundwater outlook puts extraction at 800 MLD, and the report says the true amount is uncertain." + SUMMARY,
    "Record set beside the groundwater part of the water model.", "https://data.opencity.in/dataset/how-water-flows-through-bengaluru", ["water_supply", "groundwater_lakes"]),
 EV("dh_vehicles_2025", "Vehicles registered in Bengaluru, 2020-21 to 2024-25 (Deccan Herald, 2025)", "DHNS", 2025, "news", "news",
    "Registered vehicles rose from about 1 crore in 2020-21 to 1.16 crore in 2023-24 and 1.23 crore in 2024-25. Another report gives 1.03 crore at March 2024, so the series is uncertain." + SUMMARY,
    "Growth in vehicles.", "https://www.deccanherald.com/india/karnataka/bengaluru/bengaluru-adds-722l-new-vehicles-total-hits-123-cr-3484861", ["transport_traffic"]),
 EV("autopunditz_blr_ev_2026", "Bengaluru drives Karnataka's EV growth (AutoPunditz, September 2026)", "AutoPunditz, from transport department data", 2026, "news", "news",
    "At the end of August 2026 the city had about 3.8 lakh electric two-wheelers among more than 88.5 lakh registered two-wheelers and about 1.3 crore vehicles in all. In August 17.5% of newly registered vehicles were electric.",
    "Share of two-wheelers that are electric.", "https://www.autopunditz.com/post/bengaluru-ev-registrations-august-2026-karnataka", ["transport_traffic", "energy_power"]),
 EV("wiki_bmtc_fleet_2026", "Bengaluru Metropolitan Transport Corporation: fleet (Wikipedia, read December 2026)", "Wikipedia contributors", 2026, "website", "descriptive",
    "The transport minister put the fleet at 7,067 buses in October 2025, of which 1,799 were electric. A July 2026 figure on the same page is over 1,700 of 6,955.",
    "Share of city buses that are electric.", "https://en.wikipedia.org/wiki/Bengaluru_Metropolitan_Transport_Corporation", ["transport_traffic", "energy_power"]),
 EV("tide_wri_her_blr_2021", "Shifting Household Energy Use in Bangalore, India: Using Behaviorally Informed Energy Reports (WRI and TIDE working paper)", "Hernandez M, Bhagavatula K, Cibi S, Ravichandran K, Krishnan S, Malaviya S, Jairaj B", 2021, "report", "before_after",
    "BESCOM records for 2,196 Bengaluru households that joined a savings programme show an average of 120.4 kWh a month before the energy reports and 112.1 kWh afterwards, within 2015 to 2019. "
    "The households volunteered, so they may not represent the city.",
    "Average household electricity use.", "https://tide-india.org/wp-content/uploads/2023/10/shifting-household-energy-use-bangalore-india.pdf", ["energy_power"]),
 EV("mnre_re_stats_2025", "Renewable Energy Statistics 2024-25 (Ministry of New and Renewable Energy)", "Government of India", 2025, "dataset", "descriptive",
    "In 2024-25 Karnataka generated 13,620 million units from wind and 14,056 from large hydro. Installed capacity was 6,020 MW (March 2024) and 7,351 MW (March 2025) for wind, and 3,689 MW for large hydro.",
    "Yearly average output of wind and hydro.", "https://cdnbbsr.s3waas.gov.in/s3716e1b8c6cd17b771da77391355749f3/uploads/2025/11/202511061627678782.pdf", ["energy_power"], place="Karnataka"),
 EV("hansindia_kpcl_hydro_2026", "Karnataka sets record in hydropower generation (The Hans India, April 2026)", "The Hans India", 2026, "news", "news",
    "KPCL generated 15,509 million units of hydropower in 2025-26, a record, against 13,853 in 2024-25.",
    "Year-to-year change in hydropower.", "https://www.thehansindia.com/karnataka/karnataka-sets-record-in-hydropower-generation-as-kpcl-produces-15509-million-units-1064463", ["energy_power"], place="Karnataka"),
 EV("hawk_ka_peak_2026", "Karnataka earns Rs 423 crore from surplus power sales (The Hawk, 2026)", "The Hawk", 2026, "news", "news",
    "Karnataka's highest demand in 2025-26 was 18,655 MW, and the state used 96,383 million units in the year." + SUMMARY,
    "Peak demand of a full recent year.", "https://www.thehawk.in/news/economy-and-business/ktaka-earns-rs-423-crore-from-surplus-power-sales-minister-kj-george", ["energy_power"], place="Karnataka"),
 EV("nk_ka_peak_sept_2026", "Karnataka prepares for summer power demand amid outages (News Karnataka, October 2026)", "News Karnataka", 2026, "news", "news",
    "Demand reached 20,094 MW on 11 September 2026, the highest of the year so far, and fell by about a quarter by 1 October after rain.",
    "Upper part of the range for peak demand.", "https://newskarnataka.com/bengaluru/karnataka-prepares-for-summer-power-demand-amid-outages/02102026/", ["energy_power"], place="Karnataka"),
 EV("blr_idf_nonstationary_2023", "Rainfall intensity-duration-frequency curves for Bengaluru under changing climate (Journal of Hydrology, 2023)", "Rastogi and others", 2023, "paper", "modelled",
    "For 100 automated rain gauges in Bengaluru, a one-hour storm is reported as 62.9 mm/h for a two-year return period when change over time is allowed for, and 57 mm/h for a five-year return period when it is not." + SUMMARY,
    "Design storm of the flood model.", "https://www.sciencedirect.com/science/article/abs/pii/S0022169423000781", ["flooding_drainage"], peer=True),
 EV("arkavathi_idf_2025", "Intensity Duration Frequency Curves of Arkavathi River (TIJER, 2025)", "Keerthana H, Nyamathi SJ", 2025, "paper", "modelled",
    "Uses the India Meteorological Department rule in which rainfall depth grows with the cube root of duration, at ten gauges of the Arkavathi basin west of Bengaluru. The rule means that intensity falls with duration to the power 2/3.",
    "Shape of the storm curve.", "https://tijer.org/tijer/papers/TIJER2506289.pdf", ["flooding_drainage"], place="Arkavathi basin"),
 EV("un_wup2025_blr", "Population of Indian cities in 2026, from the UN 2025 revision (StatisticsTimes)", "StatisticsTimes, from UN World Urbanization Prospects 2025", 2026, "website", "modelled",
    "The UN 2025 revision gives 13.26 million people in the built-up area in 2026, growing 0.56% a year. The 2018 revision, which draws the city differently, gives 14.77 million." + SUMMARY,
    "Lower end of the range for population growth.", "https://m.statisticstimes.com/demographics/city/india-cities-population.php", ["governance_data"]),
 EV("reece_jaipur_dogs_2008", "Fecundity and longevity of roaming dogs in Jaipur, India (BMC Veterinary Research, 2008)", "Reece JF, Chawla SK, Hiby EF, Hiby LR", 2008, "paper", "descriptive",
    "Yearly survival of neutered females was 0.70 (95% interval 0.62 to 0.78), which means about 30% die each year." + SUMMARY,
    "Upper end of the range for dog deaths.", "https://doi.org/10.1186/1746-6148-4-6", ["stray_animals_onehealth"], place="Jaipur", peer=True),
 EV("dh_abc_targets_2026", "ABC programme reset needed before Bengaluru raises targets (Deccan Herald editorial, 2026)", "Deccan Herald", 2026, "news", "expert_opinion",
    "The minister asked for the yearly neutering target to be doubled from 45,000 to 90,000. The editorial says that records may be inflated and monitoring is weak." + SUMMARY,
    "Record set beside the number of dogs neutered in the model.", "https://www.deccanherald.com/amp/story/opinion/editorial/abc-reset-before-raising-targets-4059131", ["stray_animals_onehealth"]),
]

PARAM_UPDATES = {
 ("waste", "segregation_pct"): dict(value=54, status="sourced", source="nk_segregation_2026", notes="Share of households that sort, used here as the share of waste sorted."),
 ("waste", "wet_processed_pct"): dict(value=83, status="derived", source="nk_segregation_2026",
    notes="Plant capacity of 1,550 t/day divided by about 1,860 t/day of sorted wet waste (5,740 x 54% x 60%). It assumes the plants run full, so it is an upper estimate."),
 ("waste", "dry_recovery_pct"): dict(status="assumption", source="dh_waste_processed_2025", notes="Officials report 1,200 of 1,925 t/day processed, which does not fit with the tonnage reaching landfill; the assumption is kept."),
 ("waste", "pop_growth_pct"): dict(low=0.5, source="un_wup2025_blr; un_wup2018_blr", notes="UN revisions give 0.6% (2025) and about 3.2% (2018) a year; there has been no census since 2011."),
 ("links", "pop_growth_pct"): dict(low=0.5, source="un_wup2025_blr; un_wup2018_blr", notes="Shared by water, waste and traffic in the linked model. UN revisions give 0.6% (2025) and about 3.2% (2018) a year."),
 ("water", "reuse_pct"): dict(status="assumption", source="hansindia_reuse_2026", notes="No record gives treated water that replaces fresh water in the city. About 80 of 1,348 MLD (6%) fills lakes within the city; most of the rest leaves it."),
 ("traffic", "peak_speed_obs_kmh"): dict(value=18.2, low=13.9, status="sourced", source="dh_btp_speed_2025", notes="Traffic police, 2025. TomTom gives 13.9 km/h (tomtom_index_2025)."),
 ("traffic", "vehicle_growth_pct"): dict(value=5.3, status="derived", source="dh_vehicles_2025", notes="About 1.00 to 1.23 crore registered vehicles over four years. Registered vehicles include some no longer in use, and trips may grow at another rate."),
 ("links", "ev_2w_share_now"): dict(value=4.3, status="derived", source="autopunditz_blr_ev_2026", notes="3.8 lakh of 88.5 lakh registered two-wheelers, August 2026."),
 ("links", "ebus_share_now"): dict(value=25, status="derived", source="wiki_bmtc_fleet_2026", notes="1,799 of 7,067 buses, October 2025."),
 ("links", "two_wheelers_per_person"): dict(high=0.65, source="autopunditz_blr_ev_2026", notes="88.5 lakh registered for about 1.4 crore people is 0.63; the lower value allows for vehicles no longer in use."),
 ("household", "electricity_kwh"): dict(value=120, status="sourced", source="tide_wri_her_blr_2021", notes="Mean of 2,196 volunteer households before the programme, 2015 to 2019; not a city sample."),
 ("household", "food_waste_pct"): dict(status="assumption", source="unep_fwi_2024", notes="55 kg a person a year is about 18% of the food in this model, but it includes peel, bones and other parts not eaten."),
 ("household", "household_size"): dict(status="assumption", notes="The 2011 census gives about 4.0 for Bengaluru Urban; a smaller size is assumed for today."),
 ("budget", "sterilisation_cost_rs"): dict(status="sourced", source="awbi_abc_rate_2025"),
 ("power", "peak_demand_mw"): dict(value=18655, status="sourced", source="hawk_ka_peak_2026", notes="Highest demand of 2025-26. Demand reached 20,094 MW on 11 September 2026 (nk_ka_peak_sept_2026)."),
 ("power", "wind_cf_mean"): dict(value=0.23, status="derived", source="mnre_re_stats_2025", notes="13,620 million units from an average of 6,685 MW in 2024-25. Output is far higher in the monsoon than in the dry season."),
 ("power", "hydro_avail"): dict(status="assumption", source="mnre_re_stats_2025; hansindia_kpcl_hydro_2026", notes="The yearly average was 0.43 in 2024-25; a little more is assumed to be available on a peak day."),
 ("flood", "design_intensity_mm_h"): dict(status="derived", source="blr_idf_nonstationary_2023", notes="Between the 57 and 62.9 mm/h reported for one-hour storms with return periods of two to five years."),
 ("flood", "idf_exponent"): dict(status="derived", source="arkavathi_idf_2025", notes="The Meteorological Department rule gives 2/3."),
 ("dogs", "death_rate"): dict(status="derived", source="dh_abc_targets_2026; reece_jaipur_dogs_2008",
    notes="With 0.20 the 2019 and 2023 counts imply about 46,000 dogs neutered a year, close to the city's target of 45,000. The Jaipur rate of 0.30 would imply about 64,000."),
 ("dogs", "inflow_per_yr"): dict(status="assumption", notes="No count of abandoned pets exists for the city; see docs/DATA_GAPS.md."),
}
