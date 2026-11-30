"""Analyses for the manuscript (method tests and Bengaluru application). Reproducible: same seed, same inputs.

    python3 tools/paper_analysis.py        # writes docs/paper/results.json and CSV tables

1. Backtest (preliminary, internal): does context similarity to other cases of the same kind predict a case's outcome?
2. Ranking robustness: how stable are Bengaluru's top-ranked cases when every weight in the transfer score is perturbed?
3. Cost-effectiveness: rupees per unit of benefit (t CO2e, kL of water, t of waste) with Monte Carlo ranges.
4. Co-benefit matrix: which options serve several systems, and which trade one off against another.
5. Ward targeting: where trees, cool roofs and footpaths give the most, from satellite, OpenStreetMap and population data.
6. Trees and heat: ward regression with and without built-up share.
"""
import csv
import json
import math
import random
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine import transfer as T  # noqa: E402
from engine.registry import Registry  # noqa: E402

OUT = ROOT / "docs/paper"
SEED = 20261130
SUCCESS, FAIL = {"worked", "revived"}, {"failed", "abandoned"}


def auc(pos, neg):
    """Probability that a random positive scores above a random negative (ties count half)."""
    if not pos or not neg:
        return None
    s = sum((p > n) + 0.5 * (p == n) for p in pos for n in neg)
    return s / (len(pos) * len(neg))


def spearman(a, b):
    ra = {k: i for i, k in enumerate(a)}
    rb = {k: i for i, k in enumerate(b)}
    common = [k for k in a if k in rb]
    n = len(common)
    if n < 3:
        return None
    d2 = sum((ra[k] - rb[k]) ** 2 for k in common)
    return 1 - 6 * d2 / (n * (n * n - 1))


# ------------------------------------------------------------------ 1. backtest
def backtest(cases):
    """Leave-one-out. For each case that clearly worked or failed, look at the other cases of the same kind
    (same intervention type and at least one shared topic) with a clear outcome. Prediction A: plain share of
    those peers that worked. Prediction B: share weighted by how similar each peer's context is to this case's
    context (the transfer score's similarity). If B separates worked from failed cases better than A (higher AUC),
    context similarity carries information about transfer success."""
    clear = [c for c in cases if c["outcome"]["status"] in SUCCESS | FAIL]
    rows = []
    for x in clear:
        peers = [p for p in clear if p["id"] != x["id"] and p["intervention_type"] == x["intervention_type"] and set(p["topics"]) & set(x["topics"])]
        if len(peers) < 2:
            continue
        target = {"context": x["context"]}
        sims = [(T.similarity(p, target)[0], p["outcome"]["status"] in SUCCESS) for p in peers]
        plain = sum(ok for _, ok in sims) / len(sims)
        w = [s ** 4 for s, _ in sims]   # sharpen: near-identical contexts count far more
        weighted = sum(wi * ok for wi, (_, ok) in zip(w, sims)) / sum(w)
        best_success = max((s for s, ok in sims if ok), default=0)
        best_fail = max((s for s, ok in sims if not ok), default=0)
        rows.append(dict(case=x["id"], worked=x["outcome"]["status"] in SUCCESS, peers=len(peers), plain=plain, weighted=weighted,
                         margin=best_success - best_fail))
    pos = [r for r in rows if r["worked"]]
    neg = [r for r in rows if not r["worked"]]
    res = dict(n_cases=len(rows), n_worked=len(pos), n_failed=len(neg),
               auc_plain=auc([r["plain"] for r in pos], [r["plain"] for r in neg]),
               auc_weighted=auc([r["weighted"] for r in pos], [r["weighted"] for r in neg]),
               auc_margin=auc([r["margin"] for r in pos], [r["margin"] for r in neg]))
    # bootstrap the AUC difference
    rnd = random.Random(SEED)
    diffs = []
    for _ in range(2000):
        P = [rnd.choice(pos) for _ in pos]
        N = [rnd.choice(neg) for _ in neg]
        diffs.append(auc([r["weighted"] for r in P], [r["weighted"] for r in N]) - auc([r["plain"] for r in P], [r["plain"] for r in N]))
    diffs.sort()
    res["auc_gain_ci90"] = [round(diffs[int(0.05 * len(diffs))], 3), round(diffs[int(0.95 * len(diffs))], 3)]
    res["auc_gain_median"] = round(st.median(diffs), 3)
    for k in ("auc_plain", "auc_weighted", "auc_margin"):
        res[k] = round(res[k], 3)
    return res


# ------------------------------------------------------------------ 2. ranking robustness
def robustness(cases, city, runs=500):
    topics = sorted({t for c in cases for t in c["topics"]})
    base = {}
    for t in topics:
        recs, _ = T.rank(cases, city, topic=t)
        if len(recs) >= 5:
            base[t] = [r["case"] for r in recs]
    saved = (dict(T.BASE_W), {k: dict(v) for k, v in T.TYPE_W.items()}, {k: dict(v) for k, v in T.TOPIC_W.items()}, dict(T.OUTCOME_W), dict(T.EVIDENCE_W))
    rnd = random.Random(SEED)
    rho, top5 = {t: [] for t in base}, {t: [] for t in base}
    for _ in range(runs):
        f = lambda: rnd.uniform(0.5, 1.5)  # noqa: E731
        T.BASE_W.update({k: v * f() for k, v in saved[0].items()})
        for k, v in saved[1].items():
            T.TYPE_W[k] = {kk: vv * f() for kk, vv in v.items()}
        for k, v in saved[2].items():
            T.TOPIC_W[k] = {kk: vv * f() for kk, vv in v.items()}
        T.OUTCOME_W.update({k: min(1.0, v * f()) for k, v in saved[3].items()})
        T.EVIDENCE_W.update({k: min(1.0, v * f()) for k, v in saved[4].items()})
        for t, b in base.items():
            recs, _ = T.rank(cases, city, topic=t)
            ids = [r["case"] for r in recs]
            r = spearman(b, ids)
            if r is not None:
                rho[t].append(r)
            top5[t].append(len(set(b[:5]) & set(ids[:5])) / 5)
    T.BASE_W.clear(); T.BASE_W.update(saved[0])
    T.TYPE_W.clear(); T.TYPE_W.update(saved[1])
    T.TOPIC_W.clear(); T.TOPIC_W.update(saved[2])
    T.OUTCOME_W.clear(); T.OUTCOME_W.update(saved[3])
    T.EVIDENCE_W.clear(); T.EVIDENCE_W.update(saved[4])
    per = {t: dict(n=len(base[t]), rho_median=round(st.median(rho[t]), 3), rho_p10=round(sorted(rho[t])[int(0.1 * len(rho[t]))], 3),
                   top5_kept=round(st.mean(top5[t]), 3), top1=base[t][0]) for t in base}
    allrho = [x for t in base for x in rho[t]]
    return dict(runs=runs, perturbation="each weight x U(0.5, 1.5)", topics=len(base), rho_median=round(st.median(allrho), 3),
                top5_kept_mean=round(st.mean([v["top5_kept"] for v in per.values()]), 3), per_topic=per)


# ------------------------------------------------------------------ 3. cost-effectiveness
LIFE = {  # assumed service life in years for one-time investments (assumption; varied +-30% in the Monte Carlo)
    "rwh_home": 20, "rwh_apartment_campus": 20, "nrw_reduction": 15, "fair_water_tariff": 10, "borewell_registration_fee": 10,
    "decentralised_stp_reuse": 20, "drip_mulch_periurban": 8, "home_composting": 8, "rooftop_solar_home": 25, "rooftop_first_solar": 25,
    "home_energy_efficiency": 10, "sewage_energy_nutrients": 20, "electrification_readiness": 10, "urban_forest": 30,
    "biogas_wet_waste": 15, "compost_to_farms": 10, "safe_streets_lighting": 15, "source_segregation_ward": 1, "one_change_a_week": 1,
}
DISC = 0.08  # real discount rate for annualising one-time costs (assumption)


def crf(r, n):
    return r * (1 + r) ** n / ((1 + r) ** n - 1)


def cost_effectiveness(pbs, runs=4000):
    rnd = random.Random(SEED)
    out = []
    for p in pbs:
        pl = p.get("plan")
        if not pl:
            continue
        e, c = p.get("effect") or {}, p.get("carbon")
        metrics = {}
        if c and c["kg_per_unit_yr"] > 0:
            metrics["t_co2e"] = c["kg_per_unit_yr"] / 1000
        unit = (e.get("unit") or "") + " " + (e.get("what") or "")
        if e and "litres" in unit and e.get("value"):
            scale = 1e6 if "million litres" in unit else 1.0
            metrics["kl_water"] = e["value"] * scale / 1000
        if e and ("waste kept" in (e.get("what") or "")):
            v = e["value"] / (1000 if "kg" in e["unit"] else 1)
            metrics["t_waste"] = v
        if not metrics:
            continue
        yearly = pl["recurring"] == "per year"
        life = LIFE.get(p["id"], 15)
        res = {}
        for m, benefit in metrics.items():
            vals = []
            for _ in range(runs):
                cost = rnd.uniform(pl["low"], pl["high"])
                ann = cost if yearly else cost * crf(DISC, max(1, life * rnd.uniform(0.7, 1.3)))
                b = benefit * (rnd.uniform(0.9, 1.1) if m == "t_co2e" else rnd.uniform(0.8, 1.2))   # grid factor / effect +-
                vals.append(ann / b)
            vals.sort()
            res[m] = dict(median=round(vals[len(vals) // 2]), p10=round(vals[int(0.1 * runs)]), p90=round(vals[int(0.9 * runs)]))
        out.append(dict(id=p["id"], title=p["title"], unit=pl["unit"], life_yr=None if yearly else life, **res))
    return out


# ------------------------------------------------------------------ 4. co-benefit matrix
SYSTEMS = {
    "water": {"water_supply", "groundwater_lakes", "wastewater_reuse", "water_quality", "flooding_drainage"},
    "energy_carbon": {"energy_power", "climate_risk"},
    "waste": {"solid_waste"},
    "air": {"air_quality"},
    "heat_green": {"heat_greening", "built_environment"},
    "food": {"food_security", "nutrition_health", "urban_agriculture", "farmer_welfare"},
    "mobility_safety": {"transport_traffic", "roads_infrastructure", "road_safety", "public_safety", "womens_safety"},
    "equity_health": {"poverty_livelihoods", "housing_informal", "public_health", "stray_animals_onehealth"},
}


def cobenefits(pbs):
    rows = []
    for p in pbs:
        r = {"id": p["id"], "title": p["title"]}
        for s, ts in SYSTEMS.items():
            r[s] = "+" if set(p["topics"]) & ts else ""
        c, pm = p.get("carbon"), p.get("pm")
        if c:
            r["energy_carbon"] = "+q" if c["kg_per_unit_yr"] > 0 else "-q"
        if pm:
            r["air"] = "+q"
        if p.get("effect", {}).get("unit", "").find("litres") >= 0 or "water" in (p.get("effect", {}).get("what") or ""):
            r["water"] = "+q"
        if "waste kept" in (p.get("effect", {}).get("what") or ""):
            r["waste"] = "+q"
        r["n_systems"] = sum(1 for s in SYSTEMS if r[s].startswith("+"))
        r["tradeoff"] = any(r[s].startswith("-") for s in SYSTEMS)
        rows.append(r)
    rows.sort(key=lambda r: -r["n_systems"])
    return rows


# ------------------------------------------------------------------ 5 & 6. wards
def wards_analysis():
    import numpy as np
    W = {str(w["no"]): w for w in json.loads((ROOT / "site/data/wards.json").read_text())}
    O = json.loads((ROOT / "site/data/open.json").read_text())
    growth = 14.0e6 / sum(w["pop"] for w in W.values())
    pop_city = sum(w["pop"] for w in W.values()) * growth
    rows = []
    for k, w in W.items():
        L, H = O["land"]["wards"].get(k), O["heat"]["wards"].get(k)
        if not (L and H):
            continue
        P = O["pop"]["wards"].get(k, 0) / O["pop"]["city"] * pop_city
        osm = O["osm"]["wards"].get(k, {})
        rows.append(dict(no=int(k), name=w["name"], area=w["area"], people=P, tree=L["tree"], built=L["built"], water=L["water"],
                         heat=H["vs_city"], lst=H["lst_c"], foot_per_road=(osm.get("footpath_km", 0) / osm["road_km"]) if osm.get("road_km") else None))
    x = np.array([[1, r["tree"] * 100] for r in rows]); y = np.array([r["heat"] for r in rows])
    b1, *_ = np.linalg.lstsq(x, y, rcond=None)
    x2 = np.array([[1, r["tree"] * 100, r["built"] * 100, r["water"] * 100] for r in rows])
    b2, res2, *_ = np.linalg.lstsq(x2, y, rcond=None)
    yhat = x2 @ b2
    r2 = 1 - ((y - yhat) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    yhat1 = x @ b1
    r2_1 = 1 - ((y - yhat1) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    # bootstrap CI for the tree coefficient in the full model
    rnd = np.random.default_rng(SEED)
    bs = []
    for _ in range(2000):
        i = rnd.integers(0, len(rows), len(rows))
        bb, *_ = np.linalg.lstsq(x2[i], y[i], rcond=None)
        bs.append(bb[1])
    bs.sort()
    heat = dict(n=len(rows), tree_only_per10pp=round(b1[1] * 10, 2), r2_tree_only=round(r2_1, 2),
                full_tree_per10pp=round(b2[1] * 10, 2), full_tree_ci90=[round(bs[100] * 10, 2), round(bs[1900] * 10, 2)],
                full_built_per10pp=round(b2[2] * 10, 2), full_water_per10pp=round(b2[3] * 10, 2), r2_full=round(r2, 2))
    # targeting: people exposed to heat with little shade; crowded wards with few footpaths
    for r in rows:
        r["tree_priority"] = max(0, r["heat"]) * (1 - r["tree"]) * r["people"] / 1e5
        r["roof_priority"] = max(0, r["heat"]) * r["built"] * r["people"] / 1e5
        r["foot_priority"] = (1 - min(1, (r["foot_per_road"] or 0) / 0.5)) * r["people"] / r["area"] / 1e4 if r["foot_per_road"] is not None else None
    tgt = {}
    for key in ("tree_priority", "roof_priority", "foot_priority"):
        rs = sorted([r for r in rows if r[key] is not None], key=lambda r: -r[key])
        share = sum(r["people"] for r in rs[:20]) / pop_city
        tgt[key] = dict(top10=[dict(no=r["no"], name=r["name"], heat=r["heat"], tree=round(r["tree"], 3), built=round(r["built"], 3),
                                    people=round(r["people"], -2), score=round(r[key], 2)) for r in rs[:10]],
                        top20_share_of_people=round(share, 3), top20_heat_mean=round(st.mean(r["heat"] for r in rs[:20]), 2))
    return heat, tgt


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    reg = Registry()
    cases = json.loads((ROOT / "registry/cases.json").read_text())
    cases = cases if isinstance(cases, list) else list(cases.values())
    pbs = json.loads((ROOT / "registry/playbooks.json").read_text())
    pbs = pbs if isinstance(pbs, list) else list(pbs.values())
    res = {"backtest": backtest(cases), "robustness": robustness(cases, reg.city)}
    res["cost_effectiveness"] = cost_effectiveness(pbs)
    cb = cobenefits(pbs)
    res["cobenefits_summary"] = dict(options=len(cb), multi_system=sum(r["n_systems"] >= 3 for r in cb),
                                     tradeoffs=[r["id"] for r in cb if r["tradeoff"]], top=[(r["id"], r["n_systems"]) for r in cb[:10]])
    res["heat"], res["targeting"] = wards_analysis()
    (OUT / "results.json").write_text(json.dumps(res, indent=1))
    with open(OUT / "cobenefits.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(cb[0].keys())); w.writeheader(); w.writerows(cb)
    with open(OUT / "cost_effectiveness.csv", "w", newline="") as f:
        cols = ["id", "title", "unit", "life_yr", "t_co2e", "kl_water", "t_waste"]
        w = csv.writer(f); w.writerow(cols)
        for r in res["cost_effectiveness"]:
            w.writerow([r.get(c) if not isinstance(r.get(c), dict) else f"{r[c]['median']} ({r[c]['p10']}-{r[c]['p90']})" for c in cols])
    print(json.dumps({k: v for k, v in res.items() if k not in ("cost_effectiveness", "targeting")}, indent=1)[:4000])


if __name__ == "__main__":
    main()
