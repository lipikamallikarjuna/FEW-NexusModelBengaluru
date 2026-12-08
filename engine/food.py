"""Food: what the city eats, the irrigation water and greenhouse gas used to grow it, and the food wasted at home.
Same equations in site/js/pathway.js (food part), tested against this file.

Per person a day, from the household diet (HCES 2023-24, urban Karnataka; kg per person per month / 30.42):
  swap      rice -> millets, kg for kg:   rice' = rice (1 - s),   millets' = millets + rice s
  less waste: food wasted at home falls by c; only its edible part means less food bought:
            k = 1 - (waste kg a day x c x edible share) / food bought kg a day      (every food scaled by k)
  blue water (L) = k x [ rice' x wf_rice + wheat x wf_wheat + (milk + eggs) x wf_dairy + (vegetables + fruit) x wf_fv + oil x wf_oil
                         + rest + (millets' - millets) x wf_rice x millet ratio ]
            where rest = the five groups today x (1 / covered share - 1): foods not in the five groups, held at today's level
  carbon (kg CO2e) = k x sum(kg x farm-gate factor) x post-farm uplift      (same factors as the household model)
  rice grown with alternate wetting and drying (engine/nexus.py): rice's water x rw and rice's carbon x rc, both 1 by default
City totals multiply by population. Food is grown outside the city, so its water and carbon are reported beside the
city's own figures, not added to them."""
D = 365 / 12
FOODS = {"rice_kg": "f_rice", "wheat_kg": "f_wheat", "other_cereals_kg": "f_other_cereals", "pulses_kg": "f_pulses", "vegetables_kg": "f_vegetables",
         "fruit_kg": "f_fruit", "milk_kg": "f_milk", "chicken_kg": "f_chicken", "mutton_kg": "f_mutton", "eggs_kg": "f_eggs", "oil_kg": "f_oil"}


def _five(d, pf):
    return (d["rice_kg"] * pf["blue_wf_rice"] + d["wheat_kg"] * pf["blue_wf_wheat"] + (d["milk_kg"] + d["eggs_kg"]) * pf["blue_wf_dairy_eggs"]
            + (d["vegetables_kg"] + d["fruit_kg"]) * pf["blue_wf_fruit_veg"] + d["oil_kg"] * pf["blue_wf_oil"])


def person_day(pf, hh, F, rw=1.0, rc=1.0):
    """pf: food inputs (with food_waste_cut_pct, rice_to_millet_pct); hh: household diet (kg/person/month); F: factors."""
    base = {k: hh[k] / D for k in FOODS}
    s, c = pf["rice_to_millet_pct"] / 100, pf["food_waste_cut_pct"] / 100
    d = dict(base, rice_kg=base["rice_kg"] * (1 - s), other_cereals_kg=base["other_cereals_kg"] + base["rice_kg"] * s)
    bought = sum(base.values())
    waste = pf["household_waste_kg_yr"] / 365
    k = 1 - waste * c * pf["waste_edible_share"] / bought
    rest = _five(base, pf) * (1 / pf["blue_covered_share"] - 1)
    blue = k * (_five(d, pf) - d["rice_kg"] * pf["blue_wf_rice"] * (1 - rw) + rest + base["rice_kg"] * s * pf["blue_wf_rice"] * pf["millet_vs_rice_blue"])
    co2 = k * (sum(d[f] * F[fid] for f, fid in FOODS.items()) - d["rice_kg"] * F["f_rice"] * (1 - rc)) * F["f_postfarm_uplift"]
    return dict(bought_kg=bought * k, blue_l=blue, co2_kg=co2, waste_kg=waste * (1 - c))


def city(pf, hh, F, pop_m, rw=1.0, rc=1.0):
    p = person_day(pf, hh, F, rw, rc)
    return dict(food_bought_tpd=p["bought_kg"] * pop_m * 1000, food_blue_mld=p["blue_l"] * pop_m, food_ghg_mt=p["co2_kg"] * pop_m * 365 / 1000,
                food_waste_tpd=p["waste_kg"] * pop_m * 1000, food_blue_lpcd=p["blue_l"])
