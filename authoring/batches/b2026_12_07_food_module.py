"""Batch 2026-12-07: a food module for the 2050 pathway (engine/food.py).

What the city eats (HCES 2023-24, urban Karnataka, already in the household module) is turned into:
  - irrigation ("blue") water used to grow it, wherever it is grown;
  - greenhouse gas to grow it (Vetter et al. 2017 farm-gate factors x the post-farm uplift, as in the household model);
  - household food waste (UNEP Food Waste Index 2024), which is part of the city's wet waste.

Blue water per kg is derived from Harris et al. 2017 (Indian diets, n = 6,775): mean blue water footprint 737 L per person
a day (Table 3) times each food group's share of it (Table 3), divided by that group's mean intake (Table 2, total population):
  wheat 737 x 30.9% / 0.182 kg = 1,251 L/kg     rice 737 x 18.7% / 0.169 kg = 815 L/kg
  dairy and eggs 737 x 17.3% / 0.354 kg = 360 L/kg     fruit and vegetables 737 x 9.6% / 0.392 kg = 180 L/kg
  vegetable oils 737 x 8.8% / 0.053 kg = 1,224 L/kg
These five groups are 84.3% of the diet's blue water; the rest (pulses, meat, sugar, other cereals ...) is added in that
proportion. The +/-25% ranges are an assumption for the likely-range runs, not from the paper.

Millets instead of rice: per hectare, irrigated monsoon millets and sorghum need 44-59 mm of blue water against 307 mm for
rice (Davis et al. 2018, Table 1), but they yield less per hectare, so per kg the gap is smaller. The ratio used here is
an assumption (0.5, tested 0.2-1.0) until yields are added.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from methods import M

BATCH = "2026-12-07-food-module"

EVIDENCE = [
 dict(id="harris2017_diet_water", title="The water use of Indian diets and socio-demographic factors related to dietary blue water footprint",
      authors="Harris F, Green RF, Joy EJM, Kayatz B, Haines A, Dangour AD", year=2017, type="paper", peer_reviewed=True, evidence_grade="descriptive",
      key_points="Indian diets (n = 6,775): mean blue water footprint 737 L per person a day (SD 263) and green 2,531 L. Blue water by food group: "
                 "wheat 30.9%, rice 18.7%, dairy and eggs 17.3%, fruit and vegetables 9.6%, vegetable oils 8.8%. Mean intakes (g/day): rice 169, wheat 182, "
                 "meat 21, dairy and eggs 354, fruit and vegetables 392, oils 53.",
      numbers="737 L/person/day blue; shares 30.9, 18.7, 17.3, 9.6, 8.8%", use_note="Blue water per kg of food, derived (see the food-module batch).",
      url="https://doi.org/10.1016/j.scitotenv.2017.02.085", topics=["food_security", "groundwater_lakes"], place="India", batch=BATCH),
 dict(id="davis2018_alt_cereals", title="Alternative cereals can improve water use and nutrient supply in India",
      authors="Davis KF, Chiarelli DD, Rulli MC, Chhatre A, Richter B, Singh D, DeFries R", year=2018, type="paper", peer_reviewed=True, evidence_grade="modelled",
      key_points="National average crop water requirements, irrigated monsoon (kharif) season, blue water: rice 307 mm, maize 49, sorghum 44, finger millet 59, "
                 "pearl millet 46 mm (Table 1). Replacing rice with other cereals could cut India's blue water demand by about 32% and green by 21%.",
      numbers="Blue CWR kharif: rice 307, sorghum 44, finger millet 59, pearl millet 46 mm; -32% blue", use_note="Millets instead of rice: water saving per hectare.",
      url="https://doi.org/10.1126/sciadv.aao1108", topics=["food_security", "groundwater_lakes"], place="India", batch=BATCH),
 dict(id="unep_fwi_2024", title="Food Waste Index Report 2024. Think Eat Save: Tracking Progress to Halve Global Food Waste",
      authors="UNEP", year=2024, type="report", peer_reviewed=False, evidence_grade="descriptive",
      key_points="India household food waste 55 kg per person a year, 78.2 million tonnes, medium confidence (annex). Indian city studies range from 20 kg "
                 "(Dehradun) to 88 kg (Mangalore, Karnataka); national estimates need representative studies. SDG 12.3: halve food waste per person by 2030.",
      numbers="India 55 kg/capita/yr; city studies 20-88", use_note="Household food waste and the halving target.",
      url="https://www.unep.org/resources/publication/food-waste-index-report-2024", topics=["food_security", "solid_waste"], place="India", batch=BATCH),
]


def P_(id, label, value, unit, status, low=None, high=None, source="", notes=""):
    d = dict(id=id, module="food", label=label, value=value, unit=unit, status=status, source=source, notes=notes)
    if low is not None: d.update(low=low, high=high)
    return d


def _wf(share, grams):
    return round(737 * share / 100 / (grams / 1000))


NEW_PARAMETERS = [
 P_("blue_wf_rice", "Irrigation water to grow 1 kg of rice", _wf(18.7, 169), "L/kg", "derived", 610, 1020, "harris2017_diet_water", "737 L x 18.7% / 0.169 kg; range +/-25% (assumption)"),
 P_("blue_wf_wheat", "Irrigation water to grow 1 kg of wheat", _wf(30.9, 182), "L/kg", "derived", 940, 1560, "harris2017_diet_water", "737 L x 30.9% / 0.182 kg"),
 P_("blue_wf_dairy_eggs", "Irrigation water for 1 kg of milk or eggs", _wf(17.3, 354), "L/kg", "derived", 270, 450, "harris2017_diet_water", "737 L x 17.3% / 0.354 kg"),
 P_("blue_wf_fruit_veg", "Irrigation water for 1 kg of fruit or vegetables", _wf(9.6, 392), "L/kg", "derived", 135, 225, "harris2017_diet_water", "737 L x 9.6% / 0.392 kg"),
 P_("blue_wf_oil", "Irrigation water for 1 kg of cooking oil", _wf(8.8, 53), "L/kg", "derived", 920, 1530, "harris2017_diet_water", "737 L x 8.8% / 0.053 kg"),
 P_("blue_covered_share", "Share of the diet's irrigation water in these five groups", 0.843, "fraction", "derived", source="harris2017_diet_water",
    notes="30.9 + 18.7 + 17.3 + 9.6 + 8.8%; the rest is added in proportion"),
 P_("millet_vs_rice_blue", "Irrigation water for 1 kg of millets, as a share of rice", 0.5, "ratio", "assumption", 0.2, 1.0, "davis2018_alt_cereals",
    "Per hectare 44-59 mm vs 307 mm for rice, but lower yields per hectare; replace with per-kg figures once yields are added"),
 P_("household_waste_kg_yr", "Food wasted at home", 55, "kg/person/year", "sourced", 20, 88, "unep_fwi_2024", "India national estimate; city studies 20-88"),
 P_("waste_edible_share", "Share of food waste that was edible", 0.5, "fraction", "assumption", 0.3, 0.8,
    notes="UNEP's food waste includes inedible parts (peels, bones); only the edible part means less food bought"),
 P_("food_waste_cut_pct", "Cut in food wasted at home", 0, "%", "assumption", 0, 60, notes="SDG 12.3 asks for half"),
 P_("rice_to_millet_pct", "Share of rice swapped for millets, kg for kg", 0, "%", "assumption", 0, 50),
]

METHODS = [
 dict(M("diet_water_footprint", "Diet water footprint (blue water per kg of food)", "systems", "model", "Hoekstra water footprint method; Harris et al. 2017",
        "Water used to grow what a population eats: intake by food group times water per kg", ["food_security", "groundwater_lakes"], twin="in_twin"), batch=BATCH),
]
