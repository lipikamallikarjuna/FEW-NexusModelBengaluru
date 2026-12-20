"""Batch 2026-12-08d: figures read from documents the project owner downloaded (BAHS 2025, BWSSB tariff 2025, NSS 76th round).

  dairy  Karnataka milking herd and yields, 2024-25 (replaces a secondary summary of BAHS 2024)
  water  the BWSSB domestic tariff from April 2025, and the September 2025 revision for apartments
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from b2026_12_08b_roads_commute_links import E as _E

BATCH = "2026-12-08d-documents"


def E(*a):
    d = _E(*a)
    d["batch"] = BATCH
    return d


EVIDENCE = [
 E("bahs2025", "Basic Animal Husbandry Statistics 2025", "Department of Animal Husbandry and Dairying, Government of India", 2025, "dataset", False,
   "descriptive", "From the Integrated Sample Survey, March 2024 to February 2025. Karnataka 2024-25: 2.30 million crossbred cows in milk at 10.71 kg a day; "
   "0.98 million indigenous at 3.45 kg and 0.55 million non-descript at 3.82 kg; 1.03 million indigenous buffaloes at 4.95 kg and 0.65 million non-descript "
   "at 4.16 kg. Milk production 13.90 million tonnes (India 247.87 million tonnes). Karnataka produced 6.67% of India's eggs.",
   "Karnataka 2024-25: crossbred 10.71 kg/day; 2.30 of 5.51 million cows and buffaloes in milk are crossbred; milk 13.90 Mt",
   "Dairy: the herd behind the city's milk.", "https://dahd.gov.in/statistics/annual-publications", ["food_security", "stray_animals_onehealth"], "Karnataka"),
 E("bwssb_tariff_2025", "BWSSB revised water tariff, ready reckoner (consumption from 1 April 2025)", "Bangalore Water Supply and Sewerage Board", 2025,
   "policy_document", False, "descriptive", "Domestic: Rs 8.50 per kL up to 8 kL (minimum Rs 68), Rs 14 for 8-25 kL, Rs 34 for 25-50 kL, Rs 55 above 50 kL. "
   "Sanitary charge 31.25% of the water charge; meter charge Rs 30-150 a month by use. 3% automatic rise every April. Worked example in the reckoner: "
   "15 kL a month costs Rs 267. Previous (2014) rates: Rs 7, 11, 26, 45. Obtained via the Bangalore Apartments' Federation.",
   "Rs 8.5/14/34/55 per kL; 15 kL = Rs 267 a month", "Water bills: what piped water costs a household.",
   "https://www.baf.org.in/docs/BWSSB_WaterTarrif_Reckoner_April2025", ["water_supply", "poverty_livelihoods", "municipal_finance"], "Bengaluru"),
 E("bwssb_apartments_2025", "BWSSB notification: revised bulk water tariff for apartments and paying-guest homes (billing from 1 September 2025)",
   "Bangalore Water Supply and Sewerage Board", 2025, "policy_document", False, "descriptive",
   "After objections from apartment associations, apartments are charged by number of flats: Rs 32 per kL up to a minimum use of 6 kL per flat a month "
   "(for example 1.8 ML for up to 300 flats), Rs 55 beyond it. Smaller blocks: Rs 25 per kL up to 200 kL, Rs 28 up to 500 kL. Paying-guest homes Rs 2,000-3,000 "
   "a month (cut from Rs 5,000-7,500).", "Apartments Rs 25-32/kL, Rs 55 above the minimum", "Water bills: apartments pay more per kL than houses.",
   "https://www.baf.org.in/docs/BWSSB_WaterTarrif_RevisedOrder_Sept2025", ["water_supply", "municipal_finance", "housing_informal"], "Bengaluru"),
]
EVIDENCE.append(
 E("nss76_dwsh_2018", "Drinking Water, Sanitation, Hygiene and Housing Condition: NSS 76th round, July-December 2018 (unit-level data, Schedule 1.2)",
   "National Statistical Office, MoSPI", 2019, "dataset", False, "descriptive",
   "Our tabulation of the public-use data (tools/nss76_water.py), urban Karnataka (2,399 households) and Bengaluru Urban district (840). Share of people "
   "whose main water for cooking, washing and bathing is piped to the home or plot: 78% in urban Karnataka and 83% in Bengaluru, about the same in every "
   "spending fifth. Borewells are the main source for 20% of Bengaluru's richest fifth and almost none of its lowest-spending. Public taps serve 10% of "
   "Bengaluru's lowest-spending fifth and almost no one else. 42% of Bengaluru drinks bottled or can water. Bengaluru fifths have 99-292 households each, so "
   "differences under about 8 points are not reliable. Before the 2024-25 Cauvery Stage V extension. "
   "Also by fifth, Bengaluru (lowest to highest spending): city garbage pickup 65, 86, 90, 90, 74%; metal or asbestos sheet roof 16, 1, 4, 1, 0%; "
   "owns an independent house 25, 21, 18, 15, 23%. In urban Karnataka owning an independent house falls from 59% (poorest) to 23% (richest).",
   "Bengaluru 2018: piped home water 83% (75-89% across fifths); borewell 0-20%; public tap 10% of lowest-spending fifth",
   "Who has a piped connection, by spending group.", "https://microdata.gov.in/NADA/index.php/catalog/153",
   ["water_supply", "poverty_livelihoods", "housing_informal"], "Karnataka"))
EVIDENCE += [
 E("yang2026_diet_transitions", "Strategies for achieving healthy, sustainable, and equitable dietary transitions (Science, 2026)",
   "Yang Y, Tilman D, Bellemare MF, Fanzo J, ... Barrett CB", 2026, "paper", True, "descriptive",
   "Review across seven intervention areas: research and product innovation; affordability and access (food assistance, supply chains, pricing "
   "spillovers); food as medicine; rules shaping food environments; public procurement standards; metrics and data; education and social norms. Key "
   "finding: consumers' knowledge and willpower are often overridden by food environments that manufacturers, retailers and restaurants shape "
   "through procurement, marketing, formulation, taste, availability and price, so nudges aimed at individuals have limited effect alone. Calls for "
   "study of online food-delivery platforms.", "7 intervention domains; individual nudges alone have limited impact",
   "Food: why the diet-shift strategy leans on school meals, canteens and retailers, not only advice.", "https://doi.org/10.1126/science.adr7162",
   ["food_security", "nutrition_health", "household_action"], "Global"),
 E("jmp2025_wash", "Progress on household drinking water, sanitation and hygiene 2000-2024: special focus on inequalities (WHO/UNICEF JMP, 2025)",
   "WHO and UNICEF Joint Monitoring Programme", 2025, "report", False, "descriptive",
   "The first report with a full 'safely managed drinking water' estimate for India, made possible by newly compiled data on urban drinking-water "
   "quality. Safely managed means water on the premises, available when needed and free of contamination; having a pipe is not enough.",
   "India's first full safely-managed estimate (urban water-quality data)", "Water: access is more than a pipe (quality and reliability count).",
   "https://washdata.org/reports/jmp-2025-wash-households", ["water_supply", "water_quality", "public_health"], "Global"),
]
NEW_PARAMETERS, CASES, PLAYBOOKS = [], [], []
