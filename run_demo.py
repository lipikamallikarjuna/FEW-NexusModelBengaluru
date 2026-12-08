"""Rebuild the registries, validate them, and write example outputs for Bengaluru to outputs/.
Run from this folder:  python3 run_demo.py"""
import csv, os, subprocess, sys
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
subprocess.run([sys.executable, os.path.join(HERE, "authoring", "build.py")], check=True)
from engine.registry import Registry
from engine import transfer, scenario

OUT = os.path.join(HERE, "outputs"); os.makedirs(OUT, exist_ok=True)

def save(name, rows):
    with open(os.path.join(OUT, name), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

reg = Registry()
errs = reg.validate()
print("validation problems:", len(errs)); [print("  ", e) for e in errs[:20]]

# coverage: methods (topic-specific vs cross-cutting) and cases by outcome status
n = len(reg.topics); cov = []
for t in reg.topics:
    ms = [m for m in reg.methods if t["id"] in m["topics"]]
    cs = [c for c in reg.cases if t["id"] in c["topics"]]
    st = Counter(c["outcome"]["status"] for c in cs)
    cov.append(dict(topic=t["id"], methods_topic_specific=sum(len(m["topics"]) < n / 2 for m in ms),
                    methods_cross_cutting=sum(len(m["topics"]) >= n / 2 for m in ms), methods_total=len(ms), cases=len(cs),
                    **{s: st.get(s, 0) for s in ("worked", "mixed", "failed", "ongoing", "new", "revived", "abandoned")}))
save("coverage_by_topic.csv", cov)

# transfer rankings for every topic
rank_rows = []
for t in reg.topics:
    recs, warns = transfer.rank(reg.cases, reg.city, t["id"])
    for i, r in enumerate(recs[:10], 1):
        rank_rows.append(dict(topic=t["id"], rank=i, kind="candidate", **{k: (("; ".join(v)) if isinstance(v, list) else v) for k, v in r.items()}))
    for r in warns:
        rank_rows.append(dict(topic=t["id"], rank="", kind="warning", **{k: (("; ".join(v)) if isinstance(v, list) else v) for k, v in r.items()}))
save("transfer_rankings_bengaluru.csv", rank_rows)
save("bengaluru_track_record.csv", transfer.local(reg.cases, reg.city))

# example scenarios, discounted (default) and undiscounted
SCEN = {"Waste: Indore + SWaCH + biomining": dict(cases=["indore_waste", "pune_swach", "indore_devguradia"]),
        "Waste + dogs: add Jaipur ABC and Goa vaccination": dict(cases=["indore_waste", "pune_swach", "jaipur_abc", "mission_rabies_goa"]),
        "Water: Cape Town demand + Malkapur NRW": dict(cases=["cape_town_day_zero", "malkapur_24x7"]),
        "Traffic: Stockholm pricing + ORR bus lane": dict(cases=["stockholm_congestion", "bengaluru_orr_bus_lane"])}
rows = [dict(r, discounted=True) for r in scenario.compare(reg, SCEN)] + \
       [dict(r, discounted=False) for r in scenario.compare(reg, SCEN, discount=False)[1:]]
save("scenarios_2035.csv", rows)
for r in rows: print({k: r[k] for k in ("scenario", "discounted", "water_gap_mld", "landfilled_tpd", "peak_speed_kmh", "dogs")})

# household: footprint, every practice with cost, needs and feasibility, segments, and the people-to-city scenario
from engine.modules import household as H, budget as BU
from engine import ask
F, hp = H.factors(reg.factors), reg.params("household")
base, prs = H.compare(hp, F, reg.practices)
save("household_practices.csv", [dict(r, needs=";".join(r["needs"]), feas_low=r["feasibility"]["low"], feas_mid=r["feasibility"]["mid"],
                                      feas_high=r["feasibility"]["high"]) for r in prs])
save("household_baseline.csv", [dict(domain=k, kgco2e_month=v) for k, v in base["by_domain"].items()] + [dict(domain="TOTAL", kgco2e_month=base["kgco2e_month"])])
save("household_segments.csv", [dict(segment=k, **v) for k, v in H.segments(hp, F).items()])
ADOPT = {"segregate_3way": 0.5, "home_compost": 0.3, "tap_off": 0.5, "short_bath": 0.3, "raddiwala": 0.5, "bus_metro_commute": 0.2, "no_disposables": 0.4}
lv, eff = H.city_levers(hp, F, reg.practices, ADOPT, {m: reg.params(m) for m in ("water", "waste", "traffic")})
save("scenario_residents_act_2035.csv", scenario.compare(reg, {"Residents act (illustrative adoption)": dict(levers=lv),
                                                               "Residents act + Indore system": dict(levers=lv, cases=["indore_waste"])}))
# budget
alloc = []
for a in BU.compare(reg.budget_lines):
    alloc += [dict(body=a["body"], year=a["year"], **b) for b in a["by_topic"]]
save("budget_allocation_by_topic.csv", alloc)
save("budget_needs.csv", BU.needs(reg.params("budget"), reg.params("waste"), reg.params("dogs"), reg.budget_lines, "Bengaluru North City Corporation", "2026-27"))
# example questions answered from the registry
QS = ["How do we clear Bengaluru's landfills, and what failed elsewhere?", "What can I do about water and waste at home?",
      "Where does the city budget go?", "What should we do about stray dogs?", "Which traditional practices should be brought back for groundwater?",
      "How much are policies really helping farmers?", "How do we fix traffic?"]
with open(os.path.join(OUT, "example_answers.md"), "w", encoding="utf-8") as f:
    f.write("\n\n---\n\n".join(ask.render(ask.answer(reg, q)) for q in QS))
print("wrote", sorted(os.listdir(OUT)))

# open-source model adapters (fallback engines unless the real packages are installed)
from engine.adapters import status, power, clews, flood, leakage, groundwater, abm, uncertainty
from engine.modules import MODULES
import json as _json
ad = dict(status=status())
pw = reg.params("power")
ad["power_today"] = {k: v for k, v in power.run(pw).items() if k != "hourly"}
ad["power_with_battery_3gw_12gwh"] = {k: v for k, v in power.run(dict(pw, battery_mw=3000, battery_mwh=12000)).items() if k != "hourly"}
cl = reg.params("clews")
ad["clews_no_land_cap"] = clews.run(cl); ad["clews_land_cap_15000ha"] = clews.run(cl, land_cap_ha=15000)
fl = reg.params("flood")
ad["flood_today"] = flood.run(fl); ad["flood_sponge_and_drains"] = flood.run(dict(fl, rwh_capture_share=0.15, imperv_reduction=0.1, drain_capacity_gain=0.3))
flood.write_swmm_inp(os.path.join(OUT, "bengaluru_valleys.inp"), fl)
ad["kc_valley_today"] = {k: v for k, v in flood.kc_valley(fl).items() if k != "series"}
flood.write_kc_swmm_inp(os.path.join(OUT, "kc_valley.inp"), fl)
lk = dict(reg.params("leakage"), nrw_pct=reg.params("water")["nrw_pct"])
ad["leakage_pressure_15_to_10m"] = leakage.run(lk, pressure_after_m=10)
gw = reg.params("groundwater")
ad["groundwater_today"] = groundwater.run(gw); ad["groundwater_recharge_700"] = groundwater.run(dict(gw, recharge_mld=700))
ad["abm"] = {pid: abm.run(next(p for p in reg.practices if p["id"] == pid), reg.params("household"))["path"][-1] for pid in ("segregate_3way", "home_compost", "rooftop_solar")}
names, b = uncertainty.ranges(reg, "water"); base = reg.params("water")
gap = lambda x: next(r["supply_gap_mld"] for r in MODULES["water"].run(dict(base, **x)) if r["year"] == 2035)
ad["sobol_water_gap_2035"] = uncertainty.sobol(gap, names, b, n=256)
POL = {"none": {}, "demand_cut_12pct": {"demand_cut_pct": 12}, "nrw_to_20": {"nrw_pct": 20}, "both": {"demand_cut_pct": 12, "nrw_pct": 20}}
unc = [n for n in names if n in ("demand_growth_pct", "stage5_uptake_pct", "gw_safe_mld", "rwh_mld")]
ad["robustness_water_gap_2035"] = uncertainty.robustness(lambda pol, sc: next(r["supply_gap_mld"] for r in MODULES["water"].run(dict(base, **sc, **POL[pol])) if r["year"] == 2035),
                                                         list(POL), unc, b[[names.index(n) for n in unc]], n=200, threshold=300)
_json.dump(ad, open(os.path.join(OUT, "model_adapters.json"), "w"), indent=1, default=float)
print("adapters:", {k: v["installed"] for k, v in ad["status"].items()})

