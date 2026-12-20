"""Batch 2026-12-19b: living in Bengaluru, in the manner of Our World in Data.

Population, health, learning, work and income, and housing figures for the "Living in Bengaluru" page. Most figures were read from
search summaries of the cited reports, because several primary files (the NFHS-5 district fact sheet among them) could not be opened
here; every note says so, and each is to verify against the primary source before it is cited elsewhere.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b2026_12_08b_roads_commute_links import E as _E

BATCH = "2026-12-19b-living"
GOV, HO, PH, NU, POV = "governance_data", "housing_informal", "public_health", "nutrition_health", "poverty_livelihoods"
SUMMARY = " Read from a search summary of the source; to verify against the primary document."


def E(*a):
    d = _E(*a)
    d["batch"] = BATCH
    return d


EVIDENCE = [
 E("census2011_blr_district", "Bangalore Urban district: Census 2011 population, sex ratio and literacy (Citizen Matters; census2011.co.in)", "Census of India 2011, via Citizen Matters", 2011,
   "dataset", False, "descriptive",
   "Bangalore Urban district had 96,21,551 people in 2011 (50,22,661 men and 45,98,890 women), about 4,381 people per square kilometre, 916 women for every 1,000 men (908 in 2001, the lowest in Karnataka, whose average is 968) and a literacy rate of 87.67% (91.01% for men and 84.01% for women)." + SUMMARY,
   "96,21,551 people; 916 women per 1,000 men; literacy 87.67% (men 91.01%, women 84.01%)", "Living in Bengaluru: population and literacy.",
   "https://www.census2011.co.in/census/district/242-bangalore.html", [GOV, HO], "Bengaluru"),
 E("dh_migrants_2011", "What brings so many migrants to Bengaluru? (Deccan Herald, 2020, on the Census 2011 migration tables)", "Deccan Herald", 2020, "news", False, "news",
   "According to the Census 2011 migration tables, 44,29,433 people living in Bengaluru had moved there from elsewhere, against a city population of 84,95,492, most often for work. The count includes people who moved from elsewhere in Karnataka; studies that count only people born outside the city give much lower shares." + SUMMARY,
   "44,29,433 migrants of 84,95,492 residents (2011)", "Living in Bengaluru: migration.",
   "https://www.deccanherald.com/india/karnataka/bengaluru/what-brings-so-many-migrants-to-bengaluru-928532.html", [GOV, POV], "Bengaluru"),
 E("tnm_beds_per_1000", "Bengaluru ranks third in city health infrastructure, has 3.6 hospital beds per 1,000 people (The News Minute, reporting Housing.com)", "The News Minute", 2021,
   "news", False, "news",
   "Counting public and private hospitals together, Bengaluru had about 3.6 hospital beds for every 1,000 people, the third highest among Indian cities; India as a whole has about 1.3 beds per 1,000 including private hospitals, and about 0.79 in government hospitals, against a target of 2 under the National Health Policy 2017. The year of the Bengaluru count is not stated." + SUMMARY,
   "3.6 beds per 1,000 (Bengaluru); India 1.3 (all) and 0.79 (government)", "Living in Bengaluru: hospital capacity.",
   "https://www.thenewsminute.com/news/bengaluru-ranks-third-city-health-infra-has-36-hospital-beds-1000-people-148841", [PH], "Bengaluru"),
 E("nfhs5_blr_district", "National Family Health Survey (NFHS-5), 2019-20: district fact sheet, Bangalore (IIPS and Ministry of Health and Family Welfare)", "International Institute for Population Sciences", 2021,
   "dataset", False, "descriptive",
   "Among children under five in the Bangalore district, 31.3% were stunted (too short for their age), 28.1% underweight and 4.3% overweight for their height. A Deccan Herald report on the same fact sheets found that only 7.4% of children aged 6 to 23 months received an adequate diet. The fact sheet's heading reads 'Bangalore', and whether it covers the urban district alone is to confirm. The PDF could not be opened here." + SUMMARY,
   "Stunted 31.3%; underweight 28.1%; overweight 4.3%; adequate diet 7.4% (children 6-23 months)", "Living in Bengaluru: child nutrition.",
   "https://dhsprogram.com/pubs/pdf/OF43/KA_Bangalore.pdf", [NU, PH], "Bengaluru"),
 E("southfirst_nfhs6_overweight", "Half of Bengaluru, Hyderabad, Thiruvananthapuram women are overweight or obese: NFHS-6 (The South First)", "The South First", 2026, "news", False, "news",
   "In Bengaluru Urban, 55.3% of women aged 15 to 49 were overweight or obese in NFHS-6, up from 40.1% in NFHS-5 (2019-20), the highest of the three cities compared." + SUMMARY,
   "Women overweight or obese: 40.1% (NFHS-5) to 55.3% (NFHS-6)", "Living in Bengaluru: diet-related disease.",
   "https://thesouthfirst.com/health/half-of-bengaluru-hyderabad-thiruvananthapuram-women-are-overweight-or-obese-nfhs-6/", [NU, PH], "Bengaluru"),
 E("srs_2020_karnataka_imr", "Karnataka's infant mortality rate falls by two points in 2020 (The Hindu, on the Sample Registration System bulletin)", "The Hindu", 2022, "news", False, "news",
   "Under the Sample Registration System, Karnataka's infant mortality rate fell from 21 to 19 deaths per 1,000 live births between 2019 and 2020: 16 in towns and cities and 21 in villages, against 28 for India. Under-five mortality fell from 26 to 21." + SUMMARY,
   "IMR 19 (urban 16, rural 21); India 28 (2020)", "Living in Bengaluru: infant deaths (state figures, as no city figure is published).",
   "https://www.inkl.com/news/karnataka-s-infant-mortality-rate-falls-by-two-points-in-2020", [PH], "Karnataka"),
 E("bengaluru_dengue_series", "Dengue cases in Bengaluru, 2019 to 2024 (Citizen Matters on BBMP data; Deccan Herald; Lok Sabha reply)", "Citizen Matters; Deccan Herald; Lok Sabha", 2024,
   "news", False, "news",
   "Dengue cases reported in Bengaluru: 44,863 in 2019 (BBMP data, an exceptional year); 14,433 in 2023, the largest outbreak in six years by one report (another gave about 10,468 by December); and 15,565 from 1 January to 20 November 2024, according to a reply in Parliament. Reports differ on whether they cover the BBMP area or the wider city, and only cases that are tested and notified are counted." + SUMMARY,
   "44,863 (2019); 14,433 (2023); 15,565 (to 20 Nov 2024)", "Living in Bengaluru: an illness tied to standing water.",
   "https://citizenmatters.in/?p=14599", [PH], "Bengaluru"),
 E("es_karnataka_2024_25_pci", "Karnataka's economic survey lays bare a 500% income gulf between its richest and poorest districts (ThePrint, on the Economic Survey of Karnataka 2024-25)", "ThePrint; Government of Karnataka", 2025,
   "news", False, "news",
   "Per capita income at current prices in 2024-25 was Rs 8,55,960 in Bengaluru Urban and Rs 1,44,449 in Kalaburagi, the lowest district. Bengaluru Urban produced 40.4% of the state's output (GSDP). Earlier surveys give Rs 5,41,638 for 2021-22 and Rs 7,60,362 for 2023-24. Per capita income here is district output divided by population, not the income households receive." + SUMMARY,
   "Rs 8,55,960 (Bengaluru Urban) and Rs 1,44,449 (Kalaburagi), 2024-25; 40.4% of GSDP", "Living in Bengaluru: income and inequality.",
   "https://theprint.in/india/karnatakas-economic-survey-lays-bare-a-500-income-gulf-between-its-richest-and-poorest-districts/2874071", [POV, GOV], "Karnataka"),
 E("plfs_2023_24_urban_earnings", "Periodic Labour Force Survey, annual report July 2023 to June 2024 (Ministry of Statistics and Programme Implementation)", "MoSPI", 2024,
   "dataset", False, "descriptive",
   "Average monthly earnings of salaried employees in urban India in April to June 2024 were Rs 24,434: Rs 26,105 for men and Rs 19,879 for women. Figures for urban Karnataka are in the report's state tables but were not read here." + SUMMARY,
   "Rs 24,434 a month (men 26,105; women 19,879), urban India, April-June 2024", "Living in Bengaluru: wages, and the gap between men and women.",
   "https://mospi.gov.in/sites/default/files/publication_reports/AnnualReport_PLFS2023-24L.pdf", [POV], "India"),
 E("bs_karnataka_wage_employment", "Wage employment lowest in Karnataka among industrialised states: analysis (Business Standard, 2023)", "Business Standard", 2023, "news", False, "news",
   "Casual labour made up 26.1% of Karnataka's workforce against 22.7% in India as a whole, and self-employment 48.1% against 55.8%. The survey round is not stated in the summary." + SUMMARY,
   "Casual labour 26.1% (Karnataka) vs 22.7% (India)", "Living in Bengaluru: how secure work is.",
   "https://business-standard.com/elections/karnataka-election/wage-employment-lowest-in-karnataka-among-industrialised-states-analysis-123050301130_1.html", [POV], "Karnataka"),
 E("mohua_blr_slums_2011", "Slum statistics for eight cities of Karnataka (Ministry of Housing and Urban Poverty Alleviation)", "MoHUPA", 2013, "report", False, "descriptive",
   "Bengaluru had 597 slums, of which 310 were notified and 287 were not, with about 15 lakh residents, or 17.6% of the city's 2011 population of 85 lakh. A later Deccan Herald report counts 413 declared slums; activists say official counts miss many settlements." + SUMMARY,
   "597 slums (310 notified, 287 not); about 15 lakh people, 17.6%", "Living in Bengaluru: housing.",
   "https://mohua.gov.in/upload/uploadfiles/files/5_10th_Karnataka-8_cities.pdf", [HO, POV], "Bengaluru"),
 E("dh_ka_enrolment_2024_25", "State sees small dip in school enrolment in 2024-25 academic year (Deccan Herald, on UDISE+)", "Deccan Herald", 2025, "news", False, "news",
   "In 2024-25, private unaided schools in Karnataka enrolled 56,63,887 children and state-run schools 47,34,360. City-level figures exist in the UDISE+ data for the Bengaluru Urban North and South education districts (OpenCity) but are not yet read here." + SUMMARY,
   "Private unaided 56,63,887; government 47,34,360 (Karnataka, 2024-25)", "Living in Bengaluru: schools.",
   "https://www.deccanherald.com/india/karnataka/state-sees-small-dip-in-school-enrolment-in-2024-25-academic-yr-3705077", [GOV], "Karnataka"),
]
