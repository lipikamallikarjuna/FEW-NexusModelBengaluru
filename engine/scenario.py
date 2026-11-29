"""Scenarios: start from the city's parameters, apply levers (directly or borrowed from cases), run every module.

Coupling between modules (kept explicit so it can be argued about):
  waste -> dogs: carrying capacity falls in proportion to the drop in unprocessed (landfilled/street) waste share
                 versus baseline, unless the scenario sets dogs.waste_food_cut_pct itself."""
from .modules import MODULES
from . import transfer


def params_for(reg):
    return {m: reg.params(m) for m in MODULES}


def apply(base, levers):
    p = {m: dict(v) for m, v in base.items()}
    for lv in levers:
        p[lv["module"]][lv["parameter"]] = lv["value"]
    return p


def borrowed_levers(reg, case_ids, discount=True):
    """Levers taken from cases. With discount=True the change from the city's current value is scaled by
    the case's transfer factor, similarity x (0.5 + 0.5 x readiness): an effect seen elsewhere is not assumed to arrive whole."""
    base = params_for(reg); out = []
    for cid in case_ids:
        c = reg.case(cid)
        f = 1.0
        if discount:
            s = transfer.score(c, reg.city); f = s["similarity"] * (0.5 + 0.5 * s["readiness"])
        for lv in c.get("levers", []):
            b = base[lv["module"]][lv["parameter"]]
            out.append(dict(lv, value=b + (lv["value"] - b) * f, source_case=cid, transfer_factor=round(f, 2)))
    return out


def run(reg, levers=(), cases=(), years=range(2026, 2051), discount=True, _baseline_waste=None):
    """levers: [{module, parameter, value}] set directly; cases: case ids whose levers are borrowed (later ones win)."""
    all_levers = borrowed_levers(reg, cases, discount) + list(levers)
    p = apply(params_for(reg), all_levers)
    out = {}
    out["waste"] = MODULES["waste"].run(p["waste"], years)
    explicit_dog_food = any(lv["module"] == "dogs" and lv["parameter"] == "waste_food_cut_pct" for lv in all_levers)
    if not explicit_dog_food:
        base_w = _baseline_waste or MODULES["waste"].run(params_for(reg)["waste"], years)
        b0, s0 = base_w[0]["street_food_waste_index"], out["waste"][0]["street_food_waste_index"]
        p["dogs"]["waste_food_cut_pct"] = max(0.0, 100 * (1 - s0 / b0)) * 0.5  # half of food comes from waste (assumption)
    for m in ("water", "traffic", "dogs"):
        out[m] = MODULES[m].run(p[m], years)
    return dict(levers=all_levers, params=p, results=out)


def compare(reg, scenarios, year=2035, discount=True):
    """scenarios: {name: dict(levers=[...], cases=[...])}. Returns a flat table of indicators in one year."""
    base_w = MODULES["waste"].run(params_for(reg)["waste"])
    rows = []
    for name, s in {"Baseline": {}, **scenarios}.items():
        r = run(reg, s.get("levers", ()), s.get("cases", ()), discount=discount, _baseline_waste=base_w)["results"]
        pick = lambda m, k: next(x[k] for x in r[m] if x["year"] == year)
        rows.append(dict(scenario=name, year=year,
                         water_gap_mld=round(pick("water", "supply_gap_mld")), water_energy_gwh=round(pick("water", "energy_gwh")),
                         landfilled_tpd=round(pick("waste", "landfilled_tpd")), legacy_mt=round(pick("waste", "legacy_waste_mt"), 1),
                         landfill_ch4_kt=round(pick("waste", "landfill_ch4_kt"), 1), peak_speed_kmh=round(pick("traffic", "peak_speed_kmh"), 1),
                         suppressed_trips_pct=round(pick("traffic", "suppressed_peak_trips_pct")),
                         dogs=round(pick("dogs", "dog_population")), bites_per_yr=round(pick("dogs", "bites_per_yr"))))
    return rows
