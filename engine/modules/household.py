"""Personal and household footprint, practices, adoption and the link from people to the city.

footprint(p, F)     -> monthly kg CO2e per person by domain, water L/day, waste to landfill kg/day
apply(p, practices) -> parameters after a person adopts a set of practices
city_levers(...)    -> levers for the city modules if a share of residents adopts each practice
bass(...)           -> adoption path over time (Bass diffusion)

Honesty rules built in:
- Food factors are farm-gate (Vetter et al. 2017) times an assumed post-farm uplift; buying local only cuts the transport share.
- Practices list what they need (money, space, ownership, safe streets); feasibility differs by income segment.
- Footprints scale with consumption, so most of the reduction potential sits with higher-consumption households."""
ID = "household"
METHODS = ["personal_footprint", "bass_diffusion", "household_practice_probit"]
FOOD = {"rice_kg": "f_rice", "wheat_kg": "f_wheat", "other_cereals_kg": "f_other_cereals", "pulses_kg": "f_pulses", "vegetables_kg": "f_vegetables",
        "fruit_kg": "f_fruit", "milk_kg": "f_milk", "chicken_kg": "f_chicken", "mutton_kg": "f_mutton", "eggs_kg": "f_eggs", "oil_kg": "f_oil"}
REQUIRES = list(FOOD) + ["household_size", "food_waste_pct", "local_share", "electricity_kwh", "lpg_kg", "water_lpcd", "home_pump_kwh_m3",
                         "bus_km", "metro_km", "auto_km", "two_wheeler_km", "car_km", "two_wheeler_ev", "ev_kwh_per_km", "garments_per_year", "garment_kg",
                         "secondhand_share", "secondhand_displacement", "garment_life_extended", "wet_kg_day", "dry_waste_kg_day", "sanitary_kg_day",
                         "segregates", "home_compost_share", "dry_recycled_share", "landfill_kgco2e_per_kg_wet"]
W0 = 0.10
BARRIER_FEASIBILITY = {  # share of each segment for whom a practice with this need is realistic (placeholder judgements)
    "upfront_capital": {"low": 0.1, "mid": 0.4, "high": 0.9}, "home_ownership": {"low": 0.2, "mid": 0.4, "high": 0.7},
    "rooftop": {"low": 0.1, "mid": 0.3, "high": 0.6}, "own_vehicle": {"low": 0.3, "mid": 0.7, "high": 0.9},
    "space": {"low": 0.3, "mid": 0.6, "high": 0.9}, "time": {"low": 0.5, "mid": 0.7, "high": 0.8},
    "food_choice": {"low": 0.6, "mid": 0.9, "high": 1.0}, "nearby_service": {"low": 0.6, "mid": 0.7, "high": 0.8},
    "safe_streets": {"low": 0.5, "mid": 0.5, "high": 0.5}, "physical_ability": {"low": 0.85, "mid": 0.85, "high": 0.85},
    "reliable_supply": {"low": 0.5, "mid": 0.7, "high": 0.9}, "information": {"low": 0.6, "mid": 0.8, "high": 0.9}}


def factors(factor_list):
    return {f["id"]: f["value"] for f in factor_list}


def footprint(p, F):
    hs = p["household_size"]
    food_farm = sum(p[k] * F[f] for k, f in FOOD.items())
    uplift, tshare = F["f_postfarm_uplift"], F["f_transport_share"]
    # The basket is read as purchases at a 10% baseline waste rate; a lower waste rate means buying less for the same amount eaten.
    food = food_farm * uplift * (1 - tshare * p["local_share"]) * (1 - W0) / (1 - p["food_waste_pct"] / 100)
    ev_kwh = p["two_wheeler_km"] * p["ev_kwh_per_km"] if p["two_wheeler_ev"] else 0
    electricity = (p["electricity_kwh"] / hs + ev_kwh) * F["f_grid"]
    cooking = p["lpg_kg"] / hs * F["f_lpg"]
    water_m3 = p["water_lpcd"] * 30 / 1000
    water = water_m3 * (F["f_water_kwh"] + p["home_pump_kwh_m3"]) * F["f_grid"]
    mobility = (p["bus_km"] * F["f_bus"] + p["metro_km"] * F["f_metro"] + p["auto_km"] * F["f_auto"] + p["car_km"] * F["f_car"]
                + (0 if p["two_wheeler_ev"] else p["two_wheeler_km"] * F["f_scooter"]))
    new_kg = p["garments_per_year"] * p["garment_kg"] * (1 - p["secondhand_share"] * p["secondhand_displacement"])
    goods = new_kg * F["f_clothing_reuse"] / 12 * (1 - F["f_clothing_life"] * p["garment_life_extended"])
    wet_landfill = p["wet_kg_day"] * (1 - p["home_compost_share"]) * (0.5 if p["segregates"] else 1.0)  # segregated wet waste assumed half processed by city
    dry_landfill = p["dry_waste_kg_day"] * (1 - p["dry_recycled_share"])
    waste = wet_landfill * 30 * p["landfill_kgco2e_per_kg_wet"]
    total = food + electricity + cooking + water + mobility + goods + waste
    return dict(kgco2e_month=round(total, 1),
                by_domain={k: round(v, 1) for k, v in dict(food=food, electricity=electricity, cooking=cooking, water=water,
                                                             mobility=mobility, goods=goods, waste=waste).items()},
                water_lpcd=round(p["water_lpcd"], 1),
                waste_to_landfill_kg_day=round(wet_landfill + dry_landfill + p["sanitary_kg_day"], 3))


def apply(p, practices):
    q = dict(p)
    for pr in practices:
        for e in pr["effects"]:
            k = e["parameter"]
            if k not in q: continue
            q[k] = e["value"] if e["op"] == "set" else q[k] + e["value"] if e["op"] == "add" else q[k] * e["value"]
            q[k] = max(0.0, q[k])
    return q


def feasibility(practice, segment):
    """Share of a segment for whom the practice is realistic: product over its needs."""
    f = 1.0
    for n in practice.get("needs", []):
        f *= BARRIER_FEASIBILITY.get(n, {}).get(segment, 1.0)
    return f


def compare(p, F, practices):
    """Effect of each practice alone and of all together, for one person."""
    base = footprint(p, F)
    rows = []
    for pr in practices:
        after = footprint(apply(p, [pr]), F)
        rows.append(dict(practice=pr["id"], name=pr["name"], domain=pr["domain"], cost=pr["cost"], needs=pr.get("needs", []),
                         saving_kg_month=round(base["kgco2e_month"] - after["kgco2e_month"], 1),
                         water_saving_lpcd=round(base["water_lpcd"] - after["water_lpcd"], 1),
                         landfill_saving_kg_day=round(base["waste_to_landfill_kg_day"] - after["waste_to_landfill_kg_day"], 3),
                         feasibility={s: round(feasibility(pr, s), 2) for s in ("low", "mid", "high")},
                         traditional=pr.get("traditional", False), caveat=pr.get("caveat", "")))
    rows.sort(key=lambda r: -r["saving_kg_month"])
    return base, rows


def segments(p, F):
    """Footprint by income segment and each segment's share of the city's household footprint."""
    base = footprint(p, F)["kgco2e_month"]
    seg = {s: dict(pop_share=p[f"seg_{s}_share"], kgco2e_month=round(base * p[f"seg_{s}_mult"], 1)) for s in ("low", "mid", "high")}
    tot = sum(v["pop_share"] * v["kgco2e_month"] for v in seg.values())
    for v in seg.values(): v["share_of_footprint"] = round(v["pop_share"] * v["kgco2e_month"] / tot, 2)
    return seg


def city_levers(p, F, practices, adoption, city):
    """adoption: {practice_id: share of residents who would adopt if able}. Feasibility by segment caps it.
    Returns levers for the water, waste and traffic modules (city-level parameters in `city`)."""
    by_id = {pr["id"]: pr for pr in practices}
    eff = {}  # effective adoption share of the population
    for pid, a in adoption.items():
        pr = by_id[pid]
        eff[pid] = sum(p[f"seg_{s}_share"] * a * feasibility(pr, s) for s in ("low", "mid", "high"))
    # aggregate per-person changes as adoption-weighted deltas
    def delta(key):
        d = 0.0
        for pid, share in eff.items():
            d += share * (apply(p, [by_id[pid]])[key] - p[key])
        return d
    water_cut = -delta("water_lpcd") / p["water_lpcd"]
    compost_kg = sum(share * apply(p, [by_id[pid]])["home_compost_share"] * p["wet_kg_day"] for pid, share in eff.items())
    dry_cut = -delta("dry_waste_kg_day")
    seg_add = sum(share for pid, share in eff.items() if pid == "segregate_3way") * 100
    recyc = delta("dry_recycled_share")
    mob_shift = -(delta("car_km") + delta("two_wheeler_km")) / (p["car_km"] + p["two_wheeler_km"])
    w, wa, tr = city["water"], city["waste"], city["traffic"]
    levers = [
        dict(module="water", parameter="demand_cut_pct", value=w["demand_cut_pct"] + 100 * water_cut * p["domestic_share_of_demand"]),
        dict(module="waste", parameter="generation_kg_pc", value=max(0.1, wa["generation_kg_pc"] - compost_kg - dry_cut)),
        dict(module="waste", parameter="segregation_pct", value=min(100, wa["segregation_pct"] + seg_add * (1 - wa["segregation_pct"] / 100))),
        dict(module="waste", parameter="dry_recovery_pct", value=min(100, wa["dry_recovery_pct"] + 100 * recyc)),
        dict(module="traffic", parameter="pt_share_pct", value=min(90, tr["pt_share_pct"] + mob_shift * (100 - tr["pt_share_pct"]))),
    ]
    for lv in levers: lv["source_case"] = "household_adoption"; lv["value"] = round(lv["value"], 3)
    return levers, {k: round(v, 3) for k, v in eff.items()}


def bass(p_innov=0.03, q_imit=0.38, market=1.0, years=10):
    """Cumulative adoption share each year (Bass 1969). Defaults are commonly quoted averages, treated as assumptions."""
    out, N = [], 0.0
    for _ in range(years):
        N += (p_innov + q_imit * N / market) * (market - N)
        out.append(round(min(N, market), 3))
    return out


def run(p, years=range(2026, 2051)):
    """Module interface: households are summarised, not simulated per year here."""
    return []
