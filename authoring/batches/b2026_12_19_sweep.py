"""Batch 2026-12-19: a sweep of the thinnest topics before the site is shown publicly.

Adds sourced cases for crime, road safety and women's safety (the topics with the fewest cases), evidence for green cover,
waste, the Shakti free-bus scheme and street lighting, and one traditional practice for weather. Most figures were read
from search summaries of the articles and papers on 19 December 2026; they are marked descriptive or news and "to verify"
until checked against the original documents. Where sources disagree, the key points say so."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from contexts import ctx

BATCH = "2026-12-19-sweep"
PS, WS, RS, TR, SW, HG, WC = "public_safety", "womens_safety", "road_safety", "transport_traffic", "solid_waste", "heat_greening", "weather_climate"
SUMMARY = " Read from a search summary; to verify against the original."


def EV(id, title, authors, year, type, grade, key, use, url, topics, place="Bengaluru", peer=False):
    return dict(id=id, title=title, authors=authors, year=year, type=type, peer_reviewed=peer, evidence_grade=grade, key_points=key,
                use_note=use, topics=list(topics), place=place, url=url, batch=BATCH)


EVIDENCE = [
 # women's safety and transport: Bengaluru's own scheme
 EV("apu_shakti_2025", "Gender, Welfare, and Mobility: the Shakti scheme and women's bus travel in Bengaluru (Azim Premji University study, reported by PTI and The News Minute, 2025)",
    "Halder T, Jayadev A", 2025, "report", "quasi_experimental",
    "An analysis of about 2.7 to 2.9 crore BMTC trip records from January 2023 to January 2025 found that women's average daily ridership rose by about 150% "
    "(2.5 times) after free travel for women began in June 2023, with an initial surge followed by a stable higher level. Reports of women's share of passengers "
    "differ (from 40% to 62% in one report, about 60% in another). Eastern and peri-urban neighbourhoods with many migrant women lagged behind." + SUMMARY,
    "Shakti scheme: effect on women's bus travel.", "https://www.thenewsminute.com/karnataka/karnataka-shakti-scheme-led-to-sustained-rise-in-women-taking-bus-rides-study",
    [WS, TR]),
 EV("dh_shakti_day1_2023", "RTCs' ridership sees 28% jump a day after Shakti scheme (Deccan Herald, 2023)", "DHNS", 2023, "news", "news",
    "On the first day of the Shakti scheme BMTC carried almost 35 lakh passengers, about 25% more than its average daily ridership of 27.34 lakh." + SUMMARY,
    "Shakti scheme: first-day ridership.", "https://www.deccanherald.com/india/karnataka/rtcs-ridership-sees-28-jump-a-day-after-shakti-scheme-1227589.html", [TR, WS]),
 EV("wri_delhi_pink_2025", "Fare-free bus travel scheme for women: lessons from Delhi (WRI India working paper, 2025)", "WRI India", 2025, "report", "descriptive",
    "Women's share of daily bus ridership in Delhi rose from 33% in 2019-20 to about 42% by 2022-23 after fares were waived for women in 2019; overcrowding, "
    "unreserved seats and hostile remarks from crew and male passengers persisted." + SUMMARY,
    "Comparison case for the Shakti scheme.", "https://india.wri.org/research/fare-free-bus-travel-scheme-women-lessons-delhi", [WS, TR], place="Delhi"),
 # crime
 EV("chalfin_lights_2022", "Reducing crime through environmental design: evidence from a randomized experiment of street lighting in New York City (Journal of Quantitative Criminology, 2022)",
    "Chalfin A, Hansen B, Lerner J, Parker L", 2022, "paper", "quasi_experimental",
    "Temporary light towers were randomly allocated to New York public housing developments in 2016. After allowing for spillovers, the lights reduced "
    "night-time outdoor serious (index) crimes by at least 36%; the benefits were estimated at about four times the costs. The lights were brighter than "
    "permanent street lighting would be." + SUMMARY, "Effect size for street lighting and crime.", "https://www.nber.org/papers/w25798", [PS, WS], place="New York", peer=True),
 EV("braga_hotspots_2019", "Hot spots policing of small geographic areas effects on crime (Campbell Systematic Review, 2019)", "Braga AA, Turchan BS, Papachristos AV, Hureau DM", 2019,
    "paper", "quasi_experimental",
    "Sixty-two of 78 tests of hot spots policing reported noteworthy reductions in crime and disorder. Effects are small to modest (about 8% to 16% depending on "
    "the measure), crime was not displaced to nearby streets on average, and problem-solving approaches worked better than simply adding patrols." + SUMMARY,
    "Evidence base for focusing patrols and fixes on crime hot spots.", "https://doi.org/10.1002/cl2.1046", [PS], place="International", peer=True),
 EV("cerda_medellin_2012", "Reducing violence by transforming neighborhoods: a natural experiment in Medellín, Colombia (American Journal of Epidemiology, 2012)",
    "Cerdá M, Morenoff JD, Hansen BB et al.", 2012, "paper", "quasi_experimental",
    "Comparing 25 neighbourhoods served by the 2004 Metrocable and related public works with 23 similar neighbourhoods, the homicide rate fell 66% more "
    "in the intervention areas between 2003 and 2008, and resident-reported violence fell 75% more." + SUMMARY,
    "Evidence for neighbourhood upgrading and violence.", "https://pmc.ncbi.nlm.nih.gov/articles/PMC3353133", [PS, TR], place="Medellín", peer=True),
 EV("bogota_homicide_review", "Politics and security in three Colombian cities (LSE Crisis States Research Centre working paper 44.2)", "Gutiérrez F, Pinto ME, Arenas JC, Guzmán T, Gutiérrez MT", 2009,
    "report", "descriptive",
    "Bogotá's homicide rate fell from about 80 per 100,000 in 1993-94 to about 23 by 2003 under the mayors Mockus and Peñalosa, alongside civic-culture "
    "campaigns, restrictions on alcohol sales and guns, and recovery of public space. How much of the fall these policies caused is disputed, because "
    "homicides also fell nationally and Medellín's fell further without the same programme." + SUMMARY,
    "Bogotá case: crime fall and its contested causes.", "https://www.lse.ac.uk/international-development/Assets/Documents/PDFs/csrc-working-papers-phase-two/wp44.2-politics-and-security-in-3-colombian-cities.pdf",
    [PS], place="Bogotá"),
 # road safety
 EV("wb_tn_road_safety", "Road safety: how a state in India is leading the way to lower road crash deaths (World Bank blog)", "World Bank", 2020, "website", "descriptive",
    "After the Supreme Court Committee on Road Safety set a target in 2016, Tamil Nadu combined black-spot treatment, GIS-based crash recording (RADMS), "
    "trauma-care centres on high-risk corridors and stricter enforcement, including licence suspensions; road deaths fell sharply from 2016." + SUMMARY,
    "Tamil Nadu road-safety case.", "https://blogs.worldbank.org/en/endpovertyinsouthasia/road-safety-how-state-india-leading-way-lower-road-crash-deaths", [RS], place="Tamil Nadu"),
 EV("swaddle_tn_road_2020", "TN road safety policies lower traffic deaths by 54% in 4 years (The Swaddle, 2020)", "The Swaddle", 2020, "news", "news",
    "Tamil Nadu recorded 17,218 road deaths in 2016, 16,157 in 2017, 12,216 in 2018 and 10,525 in 2019; some sources give 16,517 for 2017. "
    "Accidents fell by nearly 38% over the period." + SUMMARY,
    "Tamil Nadu road deaths by year.", "https://www.theswaddle.com/tn-road-safety-policies-lower-traffic-deaths-by-54-in-4-years", [RS], place="Tamil Nadu"),
 # green cover and waste in Bengaluru
 EV("mongabay_green_2026", "Citizens push back infrastructure projects that threaten green cover (Mongabay India, October 2026)", "Mongabay India", 2026, "news", "news",
    "A 2025 study by T.V. Ramachandra's group at IISc found that Bengaluru's built-up area grew by 1,078% between 1973 and 2025, while vegetation cover "
    "shrank by 88% and water bodies by 79%." + SUMMARY,
    "Long-run change in Bengaluru's land cover.", "https://india.mongabay.com/2026/10/citizens-push-back-infrastructure-projects-that-threaten-green-cover/", [HG, "built_environment", "groundwater_lakes"]),
 EV("tnm_waste_doubled", "Bengaluru's garbage doubled in last five years, city churns almost 6,000 tonnes per day (The News Minute)", "The News Minute", 2019, "news", "news",
    "Citing BBMP figures, the city generated about 2,500 to 3,000 tonnes of waste a day in 2014-15 and close to 6,000 tonnes a day five years later." + SUMMARY,
    "Waste generation over time.", "https://www.thenewsminute.com/karnataka/bengalurus-garbage-doubled-last-five-years-city-churns-almost-6000-tonnes-day-102564", [SW]),
 EV("iisc_swm_quantity", "Solid waste management in Bangalore: quantity of waste (IISc Energy and Wetlands Research Group)", "Ramachandra TV et al.", 2000, "report", "descriptive",
    "A 1988 study estimated Bengaluru's waste at about 650 tonnes a day, rising to about 1,450 tonnes a day by 2000. Other sources give different figures "
    "for 2000." + SUMMARY, "Waste generation in earlier decades.", "https://wgbis.ces.iisc.ac.in/energy/paper/swmp_bangalore/quantity.htm", [SW]),
 # weather tradition
 EV("uas_almanac_rain", "Statistical validation of almanac-predicted rainfall (thesis, University of Agricultural Sciences)", "Krishikosh repository", 2019, "report", "descriptive",
    "Using 28 years (1989-2017) of Karnataka rainfall data from KSNDMC, the study found that some rules of the panchanga (almanac) rain calendar agreed with "
    "the record, with significant patterns only in a few nakshatra periods; steady rain from Rohini to Hasta." + SUMMARY,
    "Test of the traditional rain calendar.", "https://krishikosh.egranth.ac.in/handle/1/5810151360", [WC, "traditional_knowledge"], place="Karnataka"),
]


def C(id, title, place, ctxk, period, topics, itype, desc, status, summary, lessons, ev, level="city", grade="descriptive"):
    return dict(id=id, title=title, place=dict(city=place[0], country=place[1], level=level), period=period, topics=topics, intervention_type=itype, description=desc,
                outcome=dict(status=status, summary=summary, metrics=[]), context=ctx(ctxk), preconditions=[], mechanism="", lessons=lessons, cost_class="medium",
                levers=[], evidence_grade=grade, sources=[], verification="to_verify", evidence_ids=ev, batch=BATCH)


CASES = [
 C("tamil_nadu_road_deaths", "Halving road deaths through data, black spots and trauma care", ("Tamil Nadu", "India"), "tamil_nadu", "2016-2019", [RS], "programme",
   "Crash records mapped in a GIS system, treatment of black spots with five or more deaths, trauma-care centres on high-risk corridors and stricter enforcement",
   "worked", "Road deaths fell from 17,218 in 2016 to 10,525 in 2019, a fall of about 39% in three years (the state reports larger falls against other baselines).",
   "A clear target, a single crash database and fixes at the highest-risk locations produced quick results; trauma care converted crashes into survivable injuries.",
   ["wb_tn_road_safety", "swaddle_tn_road_2020"], level="state"),
 C("nyc_lighting_experiment", "Street lighting in public housing, tested by random allocation", ("New York", "USA"), "philadelphia", "2016", [PS, WS], "infrastructure",
   "Bright temporary light towers placed at randomly chosen public housing developments", "worked",
   "Night-time outdoor serious crime fell by at least 36% near the new lights, and benefits were about four times the costs.",
   "Lighting is one of the few crime-prevention measures tested by a randomised experiment; permanent lights may have a smaller effect.",
   ["chalfin_lights_2022"], grade="quasi_experimental"),
 C("hot_spots_policing", "Focusing police attention on small crime hot spots", ("Several cities", "International"), "philadelphia", "1989-2019", [PS], "programme",
   "Patrols and problem-solving concentrated on the few streets and corners where much crime occurs", "worked",
   "Sixty-two of 78 evaluations found reductions in crime and disorder, without pushing crime to nearby streets on average; the effects are modest.",
   "Problem-solving at hot spots (lighting, closing shortcuts, managing liquor outlets) worked better than extra patrols alone.",
   ["braga_hotspots_2019"], grade="quasi_experimental"),
 C("bogota_civic_culture", "Civic culture, alcohol and gun restrictions and public space", ("Bogotá", "Colombia"), "medellin", "1995-2003", [PS], "programme",
   "Campaigns on civic behaviour, early closing of bars, gun-carrying bans and recovery of public spaces under two mayors", "mixed",
   "Homicides fell from about 80 to about 23 per 100,000, but studies dispute how much the city's policies caused, since rates also fell nationally.",
   "A sustained city programme across two administrations can coincide with large falls in violence; attribution needs careful evaluation.",
   ["bogota_homicide_review"]),
 C("delhi_pink_tickets", "Free bus travel for women (pink tickets)", ("Delhi", "India"), "delhi", "2019-", [WS, TR], "subsidy",
   "Fares waived for women on public buses since 2019", "mixed",
   "Women's share of daily bus riders rose from 33% to about 42%, but overcrowding and hostile behaviour from crew and passengers persisted.",
   "Free fares bring more women onto buses; safety needs more buses, women conductors, lit stops and enforcement.", ["wri_delhi_pink_2025"]),
]

CASE_UPDATES = {"medellin_social_urbanism": dict(evidence_ids=["cerda_medellin_2012"], evidence_grade="quasi_experimental")}


def T(id, name, region, country, topics, how, status, achieved="", declined="", modern="", blr="", cautions="", local=(), functions=(), sources=()):
    return dict(id=id, name=name, local_names=list(local), region=region, country=country, topics=topics, functions=list(functions), how_it_works=how,
                what_it_achieved=achieved, status=status, why_declined=declined, modern_adaptation=modern, bengaluru_relevance=blr, cautions=cautions,
                related_cases=[], evidence_ids=["uas_almanac_rain"], sources=list(sources), verification="to_verify", batch=BATCH)


TRADITIONS = [
 T("male_nakshatra_calendar", "The rain-star calendar (male nakshatra)", "Karnataka, especially the Malnad and Western Ghats", "India", [WC, "farmer_welfare", "traditional_knowledge"],
   "Farmers divide the monsoon into periods of about fifteen days, each named after a nakshatra (lunar mansion), and time sowing and field work by the rain "
   "expected in each period; the almanac (panchanga) gives the expected rain for the year.", "declining",
   achieved="Gave farmers a shared calendar for planning sowing, transplanting and harvest around the monsoon.",
   declined="Weather forecasts on mobile phones and a monsoon that has become less regular.",
   modern="A university study tested the almanac's rules against 28 years of Karnataka rainfall and found agreement for some periods only.",
   blr="Useful as a way of communicating seasonal expectations to peri-urban farmers, alongside rather than instead of IMD and KSNDMC forecasts.",
   cautions="The calendar does not predict individual storms and has not been shown to forecast rain reliably.", local=["male nakshatra", "male panchanga"],
   functions=["seasonal planning"], sources=["https://krishikosh.egranth.ac.in/handle/1/5810151360"]),
]
