"""Batch 2026-12-08e: eggs, and eggs in school meals (engine/food.py school_eggs).

Karnataka added eggs to school meals in seven northern districts in December 2021 (deb6_fortification). Since 2024 children in
Classes 1-10 of government and aided schools across the state are offered an egg (or a banana or chikki if they do not eat eggs)
six days a week: the state pays for two days and the Azim Premji Foundation for four (about Rs 1,500 crore over three years).

Inputs and their status:
  sourced     children in the scheme statewide (55 lakh), days a week paid by the state (2) and the donor (4), price per egg (Rs 6),
              what schools add to that price (Rs 1.50-2), land per kg of poultry protein (lecture), Karnataka's share of India's eggs (bahs2025)
  derived     school weeks with eggs a year: the donor's Rs 1,500 crore / 3 years / (55 lakh children x 4 days x Rs 6) = 37.9 weeks
  placeholder children in government and aided schools in Bengaluru (no ward or city count found; Akshaya Patra alone feeds 1.2 lakh),
              share of children who take the egg, eggs eaten per person a month in urban Karnataka (HCES 2023-24 item table not found)
  assumption  weight and protein of an egg, feed per kg of eggs
Water and carbon per kg of eggs reuse the food module: blue water from Harris et al. 2017 (milk and eggs group) and the Vetter
et al. 2017 farm-gate factor x the post-farm uplift. Everything marked "to verify" in the notes should be checked against the
PM POSHAN orders and the HCES 2023-24 item tables before it goes into a paper.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from b2026_12_08b_roads_commute_links import E as _E, P_ as _P
from methods import M

BATCH = "2026-12-08e-school-eggs"
FS, NH = "food_security", "nutrition_health"


def E(*a):
    d = _E(*a)
    d["batch"] = BATCH
    return d


def P_(id, label, value, unit, status, low=None, high=None, source="", notes=""):
    return _P("school_eggs", id, label, value, unit, status, low, high, source, notes)


EVIDENCE = [
 E("udayavani_eggs_2024", "Mid-day meals: school teachers face financial burden in egg procurement (Udayavani, November 2024)", "Udayavani", 2024, "news", False, "news",
   "The government fixed the cost at Rs 5 an egg plus about Rs 1 for fuel, peeling and transport (Rs 6 in all). With the Azim Premji Foundation's support "
   "eggs went from two to six days a week, about Rs 1,500 crore for 55 lakh students in 53,080 schools. Read from a search summary; to verify against the "
   "PM POSHAN orders.", "Rs 5 + Rs 1 an egg; 55 lakh students; 53,080 schools; Rs 1,500 crore", "Food: size and price of the school egg scheme.",
   "https://english.udayavani.com/article/mid-day-meals-school-teachers-face-financial-burden-in-egg-procurement/1739987", [FS, NH], "Karnataka"),
 E("dh_egg_headmasters_2024", "Free egg scheme pinches headmasters' pockets (Deccan Herald, December 2024)", "Deccan Herald", 2024, "news", False, "news",
   "The state pays a fixed Rs 6 an egg while the market price is near Rs 6.50, so headmasters make up the gap. Read from a search summary; to verify.",
   "Rs 6 an egg paid; market about Rs 6.50", "Food: what the state pays per egg.",
   "https://www.deccanherald.com/india/karnataka/free-egg-scheme-pinches-headmasters-pockets-3331310", [FS, NH], "Karnataka"),
 E("dh_preprimary_eggs_2025", "Karnataka: pre-primary kids at government schools to get eggs, bananas (Deccan Herald)", "Deccan Herald", 2025, "news", False, "news",
   "The Azim Premji Foundation pays for eggs on four days a week and the education department for the other two. Pre-primary children in government "
   "schools are to get eggs and bananas too. Year of the article to verify.", "Donor 4 days, state 2 days a week", "Food: who pays for which egg days.",
   "https://www.deccanherald.com/india/karnataka/karnataka-pre-primary-kids-at-govt-schools-to-get-eggs-bananas-3816500", [FS, NH], "Karnataka"),
 E("federal_egg_prices", "Rising egg prices strain Karnataka's mid-day meal scheme, teachers bear the brunt (The Federal)", "The Federal", 2025, "news", False, "news",
   "Eggs go to Classes 1 to 10 in government and aided schools. The Rs 6 an egg is not enough: teachers pay about Rs 1.50 to Rs 2 more per egg, and gas for "
   "cooking six days a week is also a strain. Year of the article to verify.", "Teachers add Rs 1.50-2 an egg", "Food: the real cost of an egg at school.",
   "https://thefederal.com/category/states/south/karnataka/karnataka-mid-day-meal-scheme-egg-prices-strain-teachers-suffer-222083", [FS, NH], "Karnataka"),
 E("apf_egg_audit_2025", "Azim Premji Foundation flags lapses in Karnataka school egg distribution scheme (Asianet Newsable, July 2025)", "Asianet Newsable", 2025,
   "news", False, "news", "The Foundation visited 762 schools and found 568 not serving eggs as the scheme lays down; some school committees gave bananas instead. "
   "Separately, show-cause notices went to 98 officials (Udayavani). To verify.", "568 of 762 schools visited not following the egg guidelines",
   "Food: how many children actually get the egg.",
   "https://newsable.asianetnews.com/karnataka-news/azim-premji-foundation-flags-lapses-in-karnataka-school-egg-distribution-scheme-articleshow-gczsfgk", [FS, NH], "Karnataka"),
 E("akshayapatra_blr_2024", "Back to school, back to meals: Akshaya Patra resumes mid-day meals (India Education Diary, 2024)", "India Education Diary", 2024, "news", False,
   "descriptive", "In 2024-25 Akshaya Patra's central kitchens serve over 1,20,000 children in 1,272 government and aided schools in Bengaluru. This is one "
   "kitchen provider, so it is a lower bound for the city's children in the scheme.", "1.2 lakh children, 1,272 schools in Bengaluru (one provider)",
   "Food: a floor for the number of school children in Bengaluru.", "https://indiaeducationdiary.in/?p=528196", [FS, NH], "Bengaluru"),
 E("mekonnen2012_animal_wf", "A global assessment of the water footprint of farm animal products", "Mekonnen MM, Hoekstra AY", 2012, "paper", True, "modelled",
   "Water footprints of animal products, 1996-2005, by country and system (grazing, mixed, industrial). Chicken eggs: about 3,300 L per kg globally, green, "
   "blue and grey together (from a summary; the blue part is much smaller). Feed is most of the footprint.", "Eggs about 3,300 L/kg (all water, global)",
   "Food: how egg water compares with other foods; the model uses blue (irrigation) water only.", "https://doi.org/10.1007/s10021-011-9517-8", [FS, "groundwater_lakes"], "Global"),
]

NEW_PARAMETERS = [
 P_("children_state", "Children offered eggs at school, Karnataka", 5500000, "children", "sourced", source="udayavani_eggs_2024",
    notes="Classes 1-10, government and aided schools, 53,080 schools; to verify against the PM POSHAN MIS"),
 P_("children_city", "Children in government and aided schools in Bengaluru", 300000, "children", "placeholder", 120000, 860000,
    notes="No city or ward count found (UDISE+ district tables to check). Low: Akshaya Patra alone feeds 1.2 lakh (akshayapatra_blr_2024). "
          "High: Bengaluru Urban's share of Karnataka's people (15.7%, Census 2011) x 55 lakh, but most city children go to private schools. To verify"),
 P_("egg_days_wk", "Egg days a week paid by the state", 2, "days/week", "sourced", 0, 6, "dh_preprimary_eggs_2025",
    notes="The other four days are paid by the Azim Premji Foundation for three years from 2024"),
 P_("donor_days_wk", "Egg days a week paid by the Azim Premji Foundation", 4, "days/week", "sourced", 0, 4, "dh_preprimary_eggs_2025",
    notes="Rs 1,500 crore over about three years (udayavani_eggs_2024); what happens after is not decided"),
 P_("weeks_yr", "School weeks with eggs in a year", 38, "weeks", "derived", 36, 42, "udayavani_eggs_2024",
    notes="Rs 1,500 crore / 3 years / (55 lakh children x 4 donor days x Rs 6) = 37.9 weeks; range is an assumption"),
 P_("rs_per_egg", "What the state pays for one egg", 6, "Rs", "sourced", 5, 6.5, "dh_egg_headmasters_2024",
    notes="Rs 5 for the egg and Re 1 for fuel, peeling and transport (udayavani_eggs_2024); to verify the latest order"),
 P_("extra_rs_per_egg", "What schools add to that price", 1.75, "Rs", "sourced", 1.5, 2, "federal_egg_prices",
    notes="Teachers and headmasters cover the gap to the market price; to verify"),
 P_("uptake", "Share of children who get an egg on egg days", 0.8, "fraction", "placeholder", 0.5, 0.95,
    notes="Children whose parents say no get a banana or chikki; an audit found 568 of 762 schools not following the egg rules (apf_egg_audit_2025). "
          "No count of egg takers found; to verify"),
 P_("egg_g", "Weight of one egg (edible part)", 50, "g", "assumption", 45, 60, notes="To verify against the Indian Food Composition Tables (IFCT 2017)"),
 P_("protein_share", "Protein in an egg", 0.125, "fraction", "assumption", 0.12, 0.13, notes="About 12.5 g per 100 g; to verify against IFCT 2017"),
 P_("feed_kg_per_kg", "Feed to make 1 kg of eggs", 2.2, "kg/kg", "assumption", 2.0, 4.5,
    notes="Commercial layers; backyard and indigenous birds need about twice as much. To verify with an Indian layer study"),
 P_("land_m2_per_kg_protein", "Land per kg of poultry protein", 47, "m2/kg protein", "sourced", 42, 52, "lec_lei_animal",
    notes="Midpoint of 42-52 (poultry); beef 144-258"),
 P_("eggs_pp_month", "Eggs eaten at home per person a month, urban Karnataka", 8, "eggs", "placeholder", 4, 14,
    notes="HCES 2023-24 item table (eggs, number per 30 days) not found. The household diet's 0.4 kg a month (placeholder) at 50 g an egg is 8. To verify"),
]

METHODS = [
 dict(M("school_egg_scheme", "School-meal egg scheme (eggs, cost, feed, water and carbon)", "systems", "model", "This project; PM POSHAN egg norms",
        "Children x share taking eggs x egg days x school weeks = eggs a year; x price = cost; x weight x per-kg water, carbon, feed and land",
        [FS, NH], twin="in_twin"), batch=BATCH),
]
