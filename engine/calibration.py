"""Checks against the past: run each model from an earlier year with what was known then, and compare with what was
recorded. A check 'matches' when the model is within 5% of the record (or inside the range of records), 'close'
within 15%, otherwise 'off'. Results are written to site/data/calibration.json and shown on the site."""
from .modules import dogs, water, waste, traffic


def verdict(model, lo, hi=None):
    hi = lo if hi is None else hi
    if lo <= model <= hi: return "matches"
    gap = min(abs(model - lo), abs(model - hi)) / max(abs(lo), 1e-9)
    return "matches" if gap <= 0.05 else "close" if gap <= 0.15 else "off"


def run(reg):
    out = []
    # 1. Street dogs: start from the 2019 count and run four years with today's rates; compare with the 2023 count.
    p = dict(reg.params("dogs"), dog_population=310000, sterilised_pct=51.16)
    r = dogs.run(p, years=range(2020, 2024))
    out.append(dict(id="dogs_2019_2023", topic="animals", what="Street dogs in 2023, starting from the 2019 count",
                    series=dict(model=[[x["year"], round(x["dog_population"])] for x in r], observed=[[2019, 310000], [2023, 279335]]),
                    model=round(r[-1]["dog_population"]), observed=279335, unit="dogs", verdict=verdict(r[-1]["dog_population"], 279335),
                    extra=f"Neutered share: model {r[-1]['sterilised_pct']:.1f}%, counted 71.85%.",
                    note="Birth and death rates are partly derived from the same surveys, so this is a consistency check, not a fully independent test.",
                    source="bbmp_dog_census_2023"))
    # 2. Water: Cauvery water drawn after Stage V (2025) against the model's piped supply.
    W = reg.params("water"); piped = W["cauvery_mld"] + W["stage5_mld"] * W["stage5_uptake_pct"] / 100
    out.append(dict(id="water_cauvery_2025", topic="water", what="Cauvery water drawn after Stage V",
                    model=round(piped), observed=2275, unit="MLD", verdict=verdict(piped, 2275),
                    note="Recorded draw implies Stage V is used at about full capacity; the simulator's Stage V uptake is set from this check.",
                    source="cw_bwssb_ufw"))
    # 3. Waste: generation backcast to 2023 and 2026 against the range of reported figures (definitions differ between reports).
    Wa = reg.params("waste"); g = Wa.get("pop_growth_pct", 2.0) / 100
    gen = lambda yr: Wa["population_m"] * (1 + g) ** (yr - 2026) * 1e6 * Wa["generation_kg_pc"] / 1000
    out.append(dict(id="waste_generation", topic="waste", what="Waste made per day, 2023-2026",
                    series=dict(model=[[y, round(gen(y))] for y in range(2023, 2027)], observed=[[2023, 4300], [2026, 6000]]),
                    model=round(gen(2026)), observed="4,300-6,000", unit="t/day", verdict=verdict(gen(2026), 4300, 6000),
                    note="Reports range from about 4,300 t/day (2023) to 6,000 t/day (2025-26); collected and generated waste are often mixed up.",
                    source="tnm_landfills_six"))
    # 4. Traffic: rush-hour speed level and yearly slowdown against the TomTom Traffic Index and traffic-police figures.
    T = reg.params("traffic"); tr = traffic.run(T, years=range(2026, 2028))
    drop = tr[0]["peak_speed_kmh"] - tr[1]["peak_speed_kmh"]
    out.append(dict(id="traffic_speed", topic="traffic", what="Rush-hour speed and how fast it is falling",
                    model=round(tr[0]["peak_speed_kmh"], 1), observed="13.9-18.2", unit="km/h", verdict=verdict(tr[0]["peak_speed_kmh"], 13.9, 18.2),
                    extra=f"Model slows by {drop:.1f} km/h in a year; TomTom recorded about 1 km/h slower in 2025 than 2024.",
                    note="TomTom (13.9 km/h) and the traffic police (18.2 km/h) measure differently; the model's base speed sits at the police figure.",
                    source="tomtom_index_2025; dh_btp_speed_2025"))
    # 5. Waste sent to landfill: sorting and plant capacity (inputs) against the tonnage reported at the landfills.
    lf = waste.run(Wa, years=[2026])[0]["landfilled_tpd"]
    out.append(dict(id="waste_landfilled", topic="waste", what="Waste sent to landfill each day",
                    model=round(lf), observed=4000, unit="t/day", verdict=verdict(lf, 4000),
                    note="Records disagree. Official processing figures would leave only about 1,570 t/day for landfill, while reports from the landfills give about 4,000 t/day.",
                    source="dh_kannur_3500; dh_waste_processed_2025"))
    # 6. Groundwater: what the model must pump to meet demand, against two published estimates.
    gw = water.run(W, years=[2026])[0]["groundwater_mld"]
    out.append(dict(id="water_groundwater", topic="water", what="Groundwater pumped each day",
                    model=round(gw), observed="800-1,372", unit="MLD", verdict=verdict(gw, 800, 1372),
                    note="BWSSB estimates 800 MLD and WELL Labs 1,372 MLD, before Stage V brought more Cauvery water. The range is wide, so this is a weak test.",
                    source="well_labs_water_balance_2023"))
    # 7. Dogs neutered a year: the number the two counts imply, against the city's yearly target.
    st = p["sterilisations_per_yr"]
    out.append(dict(id="dogs_neutered", topic="animals", what="Dogs neutered each year, against the city's target",
                    model=round(st), observed=45000, unit="dogs/yr", verdict=verdict(st, 45000),
                    note="The model figure is what the 2019 and 2023 counts imply. The recorded figure is the city's target, and the completed number may be lower.",
                    source="dh_abc_targets_2026"))
    return out
