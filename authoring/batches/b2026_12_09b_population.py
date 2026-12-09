"""Batch 2026-12-09b: how many people live in Bengaluru.

Sources the city's population (until now a placeholder of 14.0 million) and records that the 198-ward population data add up to the
2001 Census total, not the 2011 one. The 2026 value is interpolated from the UN's 2018 projection; the 2050 runs keep their own
growth assumption (links.pop_growth_pct), which the UN projection exceeds, so the 2050 population may be an underestimate.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b2026_12_08b_roads_commute_links import E as _E

BATCH = "2026-12-09b-population"
GOV, HO = "governance_data", "housing_informal"


def E(*a):
    d = _E(*a)
    d["batch"] = BATCH
    return d


EVIDENCE = [
 E("census_bbmp_2001_2011", "BBMP delimitation note, 2019: Census population of the BBMP area, 2001 and 2011 (via OpenCity)", "Bruhat Bengaluru Mahanagara Palike", 2019,
   "report", False, "descriptive",
   "The population of the BBMP area grew from 58,40,155 at the 2001 Census to 84,43,675 at the 2011 Census (about 3.8% a year). Read from a search summary of the note; the PDF is behind a bot check, so to verify against Census of India table A-4.",
   "58,40,155 (2001); 84,43,675 (2011)", "Population baseline; shows the 198-ward data use 2001 counts.",
   "https://data.opencity.in/dataset/23239fff-4694-44bf-bc16-0c6d0d580d76/resource/a354f3f2-7d9d-43d6-9895-e9db826ed53a/download/bbmp-delimitation-note-2019.pdf",
   [GOV, HO], "Bengaluru"),
 E("un_wup2018_blr", "Delhi will be world's biggest city by 2028: UN (World Urbanization Prospects 2018; IANS via Business Standard, 17 May 2018)", "IANS; UN DESA", 2018,
   "news", False, "news",
   "The UN's World Urbanization Prospects 2018 projected Bengaluru's urban agglomeration to grow from about 10 million people in 2015 to about 16 million in 2030 (about 3.2% a year), moving from 29th to 21st largest city. Read from a search summary; to verify in the WUP 2018 file of urban agglomerations.",
   "10 million (2015) to 16 million (2030)", "Interpolated to about 14.1 million in 2026 for the simulator's population.",
   "https://www.business-standard.com/article/news-ians/delhi-will-be-world-s-biggest-city-by-2028-un-118051701052_1.html", [GOV, HO], "Bengaluru"),
 E("macrotrends_blr_2026", "Bangalore, India metro area population 1950-2026 (Macrotrends, based on UN World Urbanization Prospects)", "Macrotrends", 2026,
   "website", False, "descriptive",
   "Metro area population: 13,608,000 (2023), 14,008,000 (2024), 14,395,000 (2025) and 14,772,000 (2026), growing 2.6-3.2% a year. Its own list of Indian cities shows 18,066,000 for Bangalore, which conflicts with the 2026 figure (probably a different year or definition) and is not used.",
   "14,772,000 (2026); +2.62% a year", "Upper estimate for 2026 alongside the UN 2018 interpolation (14.1 million).",
   "https://www.macrotrends.net/global-metrics/cities/21176/bangalore/population", [GOV, HO], "Bengaluru"),
 E("un_wup2025_dh", "Bengaluru among world's top 10 most densely populated cities; India houses five megacities: UN report (Deccan Herald, 18 Nov 2025)", "Kalyan Ray (Deccan Herald); UN DESA World Urbanization Prospects 2025", 2025,
   "news", False, "news",
   "UN DESA's World Urbanization Prospects 2025 counts Bengaluru among 33 megacities of 10 million or more, and among the ten most densely populated cities in the world, at over 20,000 people per square kilometre.",
   "Over 10 million people; over 20,000 per km2", "Population and density context for the home page and the paper.",
   "https://www.deccanherald.com/india/karnataka/bengaluru/bengaluru-among-worlds-top-10-most-densely-populated-cities-india-houses-five-megacities-un-report-3802567",
   [GOV, HO], "Bengaluru"),
]

PARAM_UPDATES = {
 ("waste", "population_m"): dict(value=14.0, status="derived", low=12, high=15,
     source="un_wup2018_blr: 10 million (2015) to 16 million (2030), about 3.2% a year, gives about 14.1 million in 2026 (urban agglomeration); macrotrends_blr_2026: 14.77 million in 2026 (metro area); census_bbmp_2001_2011: 84.4 lakh in the BBMP area in 2011"),
}
