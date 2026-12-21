"""Issue briefs: the core content of the dashboard. One brief per issue, each answering

  1. the issue in Bengaluru (what the data shows, with sources)
  2. what is being done and spent now (corporation budgets, budget credibility, Bengaluru's own cases)
  3. what worked elsewhere and what failed (transfer-ranked cases, failure warnings)
  4. solutions by who can act (city and state / community and ward / household, with income-group feasibility)
  5. what the model says (baseline projection where a model exists)
  6. how sure we are (sourced vs placeholder; which missing numbers would change the answer most, from Sobol sensitivity)

Everything is assembled from registry records, so each line traces to an id.
Usage:  python3 citytwin.py sensitivity      (slow step, cached to cities/bengaluru/data/sensitivity.json)
        python3 citytwin.py briefs           (writes cities/bengaluru/briefs/*.json and dist/briefs.md)"""
import json, os
import numpy as np
from . import transfer
from .modules import household as H, budget as BU, water, waste, traffic, dogs

ISSUES = {
 "water": dict(title="Water: supply, wastewater, rainwater harvesting and quality", topics=["water_supply", "groundwater_lakes", "wastewater_reuse", "water_quality"], module="water", practice_domains=["water"],
               budget_note="Water supply and sewerage are run by BWSSB, outside the corporation budgets.", budget_topics=[]),
 "flooding": dict(title="Flooding and drains", topics=["flooding_drainage"], module="flood", practice_domains=["water"], budget_topics=["flooding_drainage"],
                  budget_note="Storm-water drains sit inside Public Works, shared with roads."),
 "food": dict(title="Food and nutrition", topics=["food_security", "nutrition_health", "urban_agriculture", "farmer_welfare"], module="household_food",
              practice_domains=["food"], budget_topics=["food_security"], budget_note="Ration (PDS) and Indira Canteens are mostly state-funded."),
 "power": dict(title="Power", topics=["energy_power"], module="power", practice_domains=["energy"], budget_topics=[],
               budget_note="Electricity is run by BESCOM and KPTCL, outside the corporation budgets."),
 "roads": dict(title="Roads and footpaths", topics=["roads_infrastructure"], module=None, practice_domains=[], budget_topics=["roads_infrastructure"],
               budget_note="Public Works also carries drains and transport works."),
 "waste": dict(title="Waste and landfills", topics=["solid_waste"], module="waste", practice_domains=["waste", "goods"], budget_topics=["solid_waste"], budget_note=""),
 "underserved": dict(title="Underserved communities: livelihoods, access and welfare", topics=["poverty_livelihoods", "housing_informal", "public_health"], module=None, practice_domains=["civic"],
                 budget_topics=["poverty_livelihoods", "public_health"], budget_note="Most welfare spending is state and central schemes."),
 "animals": dict(title="Stray and free-roaming animals (dogs, cattle and others)", topics=["stray_animals_onehealth"], module="dogs", practice_domains=[], budget_topics=["stray_animals_onehealth"],
              budget_note="Animal birth control and cattle pounds sit inside Public Health-General, so their exact amounts are not separable yet. Animal law and enforcement get their own section in a later phase."),
 "traffic": dict(title="Traffic and mobility", topics=["transport_traffic", "air_quality"], module="traffic", practice_domains=["mobility"], budget_topics=["transport_traffic"],
                 budget_note="BMTC and BMRCL budgets are separate from the corporations."),
 "greening": dict(title="Trees, heat and green cover", topics=["heat_greening"], module=None, practice_domains=[], budget_topics=["heat_greening"],
                  budget_note="Horticulture and Urban Forestry together get about 2% of corporation budgets."),
 "buildings": dict(title="Buildings and large projects", topics=["built_environment"], module=None, practice_domains=["energy"], budget_topics=[],
                   budget_note="Private and parastatal projects; the city's role is plan approval and enforcement of bylaws."),
 "air": dict(title="Air and carbon: fine dust, smoke and the city's greenhouse gas", topics=["air_quality", "climate_risk"], module=None, practice_domains=["energy", "mobility"], budget_topics=[],
             budget_note="Air monitoring and pollution rules are run by KSPCB (state); the climate plan (BCAP) is led by the city."),
 "weather": dict(title="Weather and climate", topics=["weather_climate", "climate_risk"], module=None, practice_domains=[], budget_topics=[],
                 budget_note="Forecasting and early warning are run by IMD and KSNDMC (state)."),
 "crime": dict(title="Crime and public safety", topics=["public_safety"], module=None, practice_domains=["civic"], budget_topics=[],
               budget_note="Policing is run by the state Home Department and Bengaluru City Police, outside the corporation budgets."),
 "womens_safety": dict(title="Women's safety", topics=["womens_safety"], module=None, practice_domains=["civic"], budget_topics=[],
               budget_note="Safe City (Nirbhaya Fund) money is central and state; street lighting sits with the corporations."),
 "road_safety": dict(title="Road safety", topics=["road_safety"], module=None, practice_domains=["mobility"], budget_topics=["roads_infrastructure"],
               budget_note="Road design sits in Public Works (shared with drains); enforcement is with the traffic police."),
 "budget": dict(title="City budget", topics=["municipal_finance", "governance_data"], module="budget", practice_domains=["civic"], budget_topics=["municipal_finance"], budget_note=""),
}
METRICS = {"water": ("supply_gap_mld", "Water supply gap in 2035 (MLD)"), "waste": ("landfilled_tpd", "Waste landfilled per day in 2035 (t)"),
           "traffic": ("peak_speed_kmh", "Peak-hour speed in 2035 (km/h)"), "dogs": ("bites_per_yr", "Dog bites per year in 2035"),
           "power": ("co2_t", "Power-system CO2 on a modelled day (t)"), "flood": ("mean_overflow_ratio", "Mean drain overflow ratio in a design storm"),
           "household": ("kgco2e_month", "Household footprint (kg CO2e/person/month)"), "household_food": ("food_kg", "Food footprint (kg CO2e/person/month)")}
CITY_ACTORS = {"infrastructure", "regulation", "pricing", "subsidy", "policy", "institution", "programme", "data_platform", "technology", "market"}
YEARS = range(2026, 2036)
# Policy choices (what someone can decide) vs facts about today (what data can pin down). "both" = today's value is uncertain and it can be changed.
LEVERS = {"stage5_uptake_pct", "demand_cut_pct", "rwh_mld", "biomining_mt_per_yr", "pricing_reduction_pct", "capacity_growth_pct", "sterilisations_per_yr",
          "vaccination_pct", "waste_food_cut_pct", "rwh_capture_share", "imperv_reduction", "drain_capacity_gain", "battery_mw", "battery_mwh",
          "secondhand_share", "home_compost_share", "dry_recycled_share", "ev_2w_share_2035", "ebus_share_2035",
          "food_waste_cut_pct", "rice_to_millet_pct", "awd_share_pct", "solar_pump_pct", "farm_reuse_mld", "agrivoltaic_mw",
          "biogas_share_pct", "sludge_digester_pct", "dung_biogas_pct", "lake_drawdown_m", "egg_days_wk", "donor_days_wk", "campaign_pct_per_yr", "sheltered_pct_per_yr"}
BOTH = {"nrw_pct", "reuse_pct", "segregation_pct", "wet_processed_pct", "dry_recovery_pct", "pt_share_pct", "food_waste_pct", "car_km", "two_wheeler_km",
        "electricity_kwh", "mutton_kg", "chicken_kg", "milk_kg", "evening_charging_share", "treated_pct"}
def kind(pid): return "lever" if pid in LEVERS else "both" if pid in BOTH else "unknown"


def metric_fn(reg, module):
    """Scalar outcome of a module for a parameter dict, used for the baseline and for sensitivity."""
    if module in ("water", "waste", "traffic", "dogs"):
        mod, key = {"water": water, "waste": waste, "traffic": traffic, "dogs": dogs}[module], METRICS[module][0]
        return module, lambda p: float(mod.run(p, YEARS)[-1][key])
    if module in ("household", "household_food"):
        F = H.factors(reg.factors)
        if module == "household":
            return "household", lambda p: float(H.footprint(p, F)["kgco2e_month"])
        return "household", lambda p: float(H.footprint(p, F)["by_domain"]["food"])
    if module == "power":
        from .adapters import power
        return "power", lambda p: float(power.run(p, prefer_real=False)["co2_t"])
    if module == "flood":
        from .adapters import flood
        return "flood", lambda p: float(np.mean([v["overflow_ratio"] for v in flood.run(p, prefer_real=False)["valleys"].values()]))
    return None, None


def sensitivity(reg, modules=("water", "waste", "traffic", "dogs", "household", "household_food", "flood", "power"), n=None):
    from .adapters import uncertainty as UQ
    out = {}
    for m in modules:
        pmod, f = metric_fn(reg, m)
        names, bounds = UQ.ranges(reg, pmod)
        if not names: continue
        base = reg.params(pmod)
        g = lambda x: f({**base, **x})
        k = n or (128 if m == "power" else 512)
        s = UQ.sobol(g, names, bounds, n=k)
        meta = {p["id"]: p for p in reg.parameters if p["module"] == pmod}
        ranked = sorted(names, key=lambda nm: -s["ST"][nm])
        out[m] = dict(metric=METRICS[m][1], engine=s["engine"], n=k, baseline=round(f(base), 2),
                      ranking=[dict(id=nm, label=meta[nm].get("label", nm), kind=kind(nm), ST=float(s["ST"][nm]), S1=float(s["S1"][nm]), status=meta[nm]["status"],
                                    value=meta[nm]["value"], low=meta[nm]["low"], high=meta[nm]["high"], source=meta[nm].get("source", "")) for nm in ranked])
    return out


HIGHER_IS_BETTER = {"traffic"}
# Levers kept out of suggested packages, with the reason shown in the brief
NOT_SUGGESTED = {"capacity_growth_pct": "Road widening is left out: evidence on induced demand shows added capacity fills up, and this traffic model does not yet represent that."}
MODEL_NOTES = {"food": "The food model measures the climate footprint of diets only, not nutrition, affordability or access; food-security solutions are in the cases above.",
               "water": "The water model is a city-wide balance (MLD); it says nothing about who gets water, and the gap cannot fall below zero.",
               "traffic": "The traffic model is a city-wide speed-flow relation calibrated to observed peak speed; it is not a network model.",
               "animals": "The dog model's bite figure is calibrated per 1,000 dogs and is below reported hospital counts (17,610 in 2021-22); treat its trend, not its level.",
               "power": "The power model is one representative day of state dispatch; Bengaluru is about half of state load."}


def package(reg, module, sens):
    """Suggested package: the strongest levers, each moved to the better end of its tested range, run together through the model.
    This is an upper bound of what was tested, not a forecast; the brief pairs it with cases where similar measures were tried."""
    s = sens.get(module); pmod, f = metric_fn(reg, module)
    if not s or f is None: return None
    base = reg.params(pmod); b0 = f(base); better = (lambda a, b: a > b) if module in HIGHER_IS_BETTER else (lambda a, b: a < b)
    moves = []
    for r in s["ranking"]:
        if r["kind"] not in ("lever", "both") or r["ST"] < 0.03 or r["id"] in NOT_SUGGESTED: continue
        lo, hi = f({**base, r["id"]: r["low"]}), f({**base, r["id"]: r["high"]})
        target = r["low"] if better(lo, hi) else r["high"]
        if target != base[r["id"]]: moves.append(dict(id=r["id"], label=r["label"], current=base[r["id"]], target=target, status=r["status"]))
        if len(moves) == 3: break
    if not moves: return None
    b1 = f({**base, **{m["id"]: m["target"] for m in moves}})
    left_out = [NOT_SUGGESTED[r["id"]] for r in s["ranking"] if r["id"] in NOT_SUGGESTED and r["ST"] >= 0.03]
    return dict(metric=s["metric"], baseline=round(b0, 2), with_package=round(b1, 2), change_pct=round(100 * (b1 - b0) / b0, 1) if b0 else None, moves=moves, left_out=left_out)


def _data_facts(reg, key, root):
    """Headline numbers computed from the city's data files, by issue."""
    d = os.path.join(root, "cities", "bengaluru", "data"); J = lambda f: json.load(open(os.path.join(d, f))) if os.path.exists(os.path.join(d, f)) else None
    out = []
    if key == "weather" and J("imd_district_rain_2026_postmonsoon.json"):
        r = J("imd_district_rain_2026_postmonsoon.json")
        out.append(dict(text=f"Post-monsoon {r['period']}: {r['large_deficient'] + r['deficient']} of Karnataka's {r['districts']} districts had deficient or large-deficient rain ({r['large_deficient']} large deficient), none excess.", source=r["source"]))
    if key == "animals" and J("dog_census_2023_zones.json"):
        z = [r for r in J("dog_census_2023_zones.json") if r["zone"] != "TOTAL"]; lo = min(z, key=lambda r: r["neutered_pct"])
        out.append(dict(text=f"Neutering ranges from {lo['neutered_pct']}% in {lo['zone']} ({lo['dogs']:,} dogs, the largest zone count) to {max(r['neutered_pct'] for r in z)}%; rabies control needs coverage above about 70% everywhere.", source="bbmp_dog_survey_report_2023"))
    if key in ("traffic", "underserved") and J("ward_transit_access.json"):
        a = J("ward_transit_access.json"); f = a.get("frequent100_500m", {}); al = a.get("all_500m", {})
        w = f.get("wards", []); r = round(float(np.corrcoef([x["sc_st_share"] for x in w], [x["covered_share"] for x in w])[0, 1]), 2) if len(w) > 2 else "n/a"
        worst = ", ".join(x["ward"].title() for x in sorted(w, key=lambda x: x["covered_share"])[:3])
        out.append(dict(text=f"{int(100 * al.get('population_weighted_share', 0))}% of residents live within 500 m of a bus stop, but only {int(100 * f.get('population_weighted_share', 0))}% within 500 m of a stop with 100+ trips a day; coverage is weakly lower in wards with more SC/ST residents (r = {r}). Least served: {worst}.", source="vonter_bmtc_gtfs; datameet_wards"))
    if key in ("underserved", "food") and J("hces_2023_24_karnataka_urban.json"):
        h = J("hces_2023_24_karnataka_urban.json"); fr = {x["range"]: x["mpce"] for x in h["fractiles"]}
        out.append(dict(text=f"Urban Karnataka: the lowest-spending 5% spend Rs {fr['0-5']:,} per person a month, the highest-spending 5% Rs {fr['95-100']:,} (8.5 times); half of people spend under Rs {h['deciles']['P50']:,}. Casual-labour households average Rs {h['by_household_type']['casual_labour']:,}.", source="hces_2023_24_report"))
    if key == "power" and J("sldc_snapshot_20261128.json"):
        p = J("sldc_snapshot_20261128.json"); s = p["supply_mw"]
        out.append(dict(text=f"At 07:48 on 28 Nov 2026 Karnataka drew {p['state_demand_mw']:,} MW; {int(100 * s['cgs_drawal'] / p['state_demand_mw'])}% came from central stations and {int(100 * (s['solar'] + s['wind'] + s['other_ncep']) / p['state_demand_mw'])}% from solar, wind and other renewables; BESCOM (Bengaluru) was {p['escom_mw']['BESCOM']:,} MW.", source="sldc_snapshot_20261128"))
    return out


def _facts(reg, topics, key=None, root=None):
    places = {"Bengaluru", "Karnataka"}
    pool = [e for e in reg.evidence if e.get("place") in places and e.get("topics") and len(e.get("key_points", "")) > 60]
    pool.sort(key=lambda e: (e.get("place") != "Bengaluru", -int(e.get("year") or 0)))
    picked, seen = [], set()
    for t in topics:   # at least one fact per sub-issue: main-topic evidence first, else any evidence tagged with it
        hit = [e for e in pool if e["topics"][0] == t and e["id"] not in seen] or [e for e in pool if t in e["topics"] and e["id"] not in seen]
        for e in hit[:1]: picked.append(e); seen.add(e["id"])
    for e in pool:
        if len(picked) >= 6: break
        if e["topics"][0] in topics and e["id"] not in seen: picked.append(e); seen.add(e["id"])
    data = _data_facts(reg, key, root) if root else []
    dsrc = {d["source"] for d in data}
    return data + [dict(text=e["key_points"], source=e["id"], year=e.get("year")) for e in picked if e["id"] not in dsrc]


def _spend(reg, topics):
    """2026-27 corporation spending on functions tagged with any of the issue's topics. Functions serving several issues
    (Public Works: roads, drains, transport) are counted in full under each and flagged as shared."""
    rows, tset = [], set(topics)
    bodies = sorted({l["body"] for l in reg.budget_lines if l["year"] == "2026-27" and l["level"] == "function"})
    for body in bodies:
        L = [l for l in reg.budget_lines if l["body"] == body and l["year"] == "2026-27" and l["level"] == "function"]
        tot = sum(l["amount_crore"] for l in L); hit = [l for l in L if set(l["topics"]) & tset]
        rows.append(dict(body=body, year="2026-27", total_crore=round(tot, 1), crore=round(sum(l["amount_crore"] for l in hit), 1),
                         share_pct=round(100 * sum(l["amount_crore"] for l in hit) / tot, 1) if tot else 0,
                         shared=sorted({l["head"] for l in hit if len(l["topics"]) > 1})))
    fmap = {"solid_waste": ["Solid Waste Management"], "roads_infrastructure": ["Public Works"], "flooding_drainage": ["Public Works"], "transport_traffic": ["Public Works"],
            "poverty_livelihoods": ["Social Welfare", "Public Education"], "public_health": ["Public Health-General", "Public Health-Medical"],
            "stray_animals_onehealth": ["Public Health-General"], "food_security": ["Social Welfare"], "heat_greening": ["Horticulture", "Urban Forestry"],
            "municipal_finance": ["TOTAL"]}
    fns = {f for t in topics for f in fmap.get(t, [])}
    cred = [v for v in reg.budget_function_variance if v["function"] in fns]
    return rows, cred


def _practices(reg, domains):
    if not domains: return []
    F, p = H.factors(reg.factors), reg.params("household")
    _, rows = H.compare(p, F, [pr for pr in reg.practices if pr["domain"] in domains])
    return [dict(name=r["name"], saving_kg_month=r["saving_kg_month"], water_lpcd=r["water_saving_lpcd"], landfill_kg_day=r["landfill_saving_kg_day"],
                 cost=r["cost"], feasible_low=r["feasibility"]["low"], feasible_mid=r["feasibility"]["mid"], feasible_high=r["feasibility"]["high"],
                 traditional=r["traditional"], caveat=r["caveat"]) for r in rows]


def brief(reg, key, sens=None, top=6, root=None):
    cfg = ISSUES[key]; t = cfg["topics"]
    cases = []; warns = []
    for tp in t:
        r, w = transfer.rank(reg.cases, reg.city, tp); cases += r; warns += w
    prim = lambda cid: reg.case(cid)["topics"][0] in t
    def focus(rows, need=4):   # cases whose main topic is this issue first; others only to fill a short list
        rows = list({c["case"]: c for c in rows}.values())
        a = [c for c in rows if prim(c["case"])]
        return a + [c for c in rows if not prim(c["case"])][:max(0, need - len(a))]
    cases = focus(sorted(cases, key=lambda c: -c["promise"]), 8)
    warns = focus(warns, 0)   # only failures whose main topic is this issue
    home = focus([h for h in transfer.local(reg.cases, reg.city) if set(reg.case(h["case"])["topics"]) & set(t)], 3)
    def row(c):
        k = reg.case(c["case"])
        pl = k["place"]; place = pl["city"] if pl["city"] == pl["country"] or pl["country"] in pl["city"] else f"{pl['city']}, {pl['country']}"
        return dict(case=c["case"], title=c["title"], place=place, status=c["status"], promise=c["promise"], evidence=c["evidence"],
                    missing_here=c["missing_preconditions"], lesson=c["lesson"], intervention=k["intervention_type"], verification=k["verification"])
    city = [row(c) for c in cases if reg.case(c["case"])["intervention_type"] in CITY_ACTORS][:top]
    community = [row(c) for c in cases if reg.case(c["case"])["intervention_type"] not in CITY_ACTORS][:top]
    spend, cred = _spend(reg, cfg["budget_topics"])
    model = None
    if cfg["module"] and cfg["module"] != "budget":
        m = "household_food" if cfg["module"] == "household_food" else cfg["module"]
        s = (sens or {}).get(m)
        if s:
            model = dict(metric=s["metric"], baseline=s["baseline"], model=cfg["module"].replace("household_food", "household food"))
    pkg = package(reg, cfg["module"], sens or {}) if cfg["module"] and cfg["module"] != "budget" else None
    pm = {"household_food": "household"}.get(cfg["module"], cfg["module"])
    params = [p for p in reg.parameters if p["module"] == pm] if pm else []
    trust = dict(parameters=len(params), sourced_or_derived=sum(p["status"] in ("sourced", "derived") for p in params))
    s = (sens or {}).get(cfg["module"] or "")
    if s:
        R = lambda r: dict(label=r["label"], share_of_variance=round(r["ST"], 2), status=r["status"], value=r["value"], range=[r["low"], r["high"]], get_from=r["source"], kind=r["kind"])
        trust["strongest_levers"] = [R(r) for r in s["ranking"] if r["kind"] in ("lever", "both") and r["ST"] >= 0.03][:4]
        trust["most_influential_unknowns"] = [R(r) for r in s["ranking"] if r["kind"] in ("unknown", "both")][:5]
        trust["needs_data"] = [r["label"] for r in s["ranking"] if r["kind"] in ("unknown", "both") and r["status"] in ("placeholder", "assumption") and r["ST"] >= 0.05][:4]
    meths = sorted([m for m in reg.methods if set(m["topics"]) & set(t) and len(m["topics"]) < len(reg.topics) / 2],
                   key=lambda m: {"in_twin": 0, "to_couple": 1, "catalogued": 2}[m["twin_status"]])
    tset = set(t)
    first = lambda x: 0 if x["topics"][0] in tset else 1
    projects = sorted([p for p in reg.projects if set(p["topics"]) & tset], key=first)
    playbooks = sorted([p for p in reg.playbooks if set(p["topics"]) & tset and (p["topics"][0] in tset or len(set(p["topics"]) & tset) >= 2 or (len(tset) <= 2 and set(p["topics"][:3]) & tset))], key=first)
    traditions = sorted([x for x in reg.traditions if set(x["topics"]) & tset], key=lambda x: (first(x), x["country"] != "India"))
    return dict(id=key, title=cfg["title"], topics=t,
                projects_now=[dict(id=p["id"], name=p["name"], agency=p["agency"], status=p["status"], progress=p.get("progress", ""), concerns=p.get("concerns", []),
                                   cost_crore=p.get("cost_crore"), end_year=p.get("end_year"), as_of=p["as_of"], sources=p.get("sources", [])) for p in projects],
                playbooks=[p["id"] for p in playbooks], traditions=[x["id"] for x in traditions],
                issue=dict(facts=_facts(reg, t, key, root)),
                now=dict(spend_2026_27=spend, budget_note=cfg["budget_note"], budget_vs_actual_2023_24=cred,
                         bengaluru_cases=[dict(title=h["title"], status=h["status"], summary=h["summary"]) for h in home]),
                elsewhere=dict(transferable=[row(c) for c in cases[:top]], failures=[row(c) for c in warns[:top]]),
                solutions=dict(city_and_state=city, community_and_ward=community, household=_practices(reg, cfg["practice_domains"])[:8]),
                model=model, suggested_package=pkg, methods=[dict(name=m["name"], status=m["twin_status"]) for m in meths[:8]], trust=trust)


def render(b):
    L = [f"## {b['title']}", "", "**The issue in Bengaluru**"]
    L += [f"- {f['text']} _[{f['source']}]_" for f in b["issue"]["facts"][:5]] or ["- No Bengaluru data loaded yet."]
    L += ["", "**What is being done and spent now**"]
    if b["id"] == "budget":
        L += [f"- {r['body'].replace(' City Corporation', '')}: total Rs {r['total_crore']:,.0f} crore for 2026-27" for r in b["now"]["spend_2026_27"] if r["body"].endswith("Corporation")]
    elif b["now"]["spend_2026_27"] and any(r["crore"] for r in b["now"]["spend_2026_27"]):
        L += [f"- {r['body'].replace(' City Corporation', '')}: Rs {r['crore']:,.0f} crore ({r['share_pct']}% of its budget)" for r in b["now"]["spend_2026_27"] if r["body"].endswith("Corporation")]
    if b["now"]["budget_note"]: L.append(f"- {b['now']['budget_note']}")
    L += [f"- BBMP 2023-24 {v['function']}: budgeted Rs {v['budget_crore']:,.0f} crore, spent Rs {v['actual_crore']:,.0f} crore ({v['variance_pct']:+}%)" for v in b["now"]["budget_vs_actual_2023_24"]]
    L += [f"- Tried in Bengaluru: {h['title']} [{h['status']}]" for h in b["now"]["bengaluru_cases"][:5]]
    if b.get("projects_now"):
        L += ["", "**What Bengaluru is doing now (current and planned projects)**"]
        for p in b["projects_now"][:8]:
            cost = f", Rs {p['cost_crore']:,.0f} crore" if p.get("cost_crore") else ""
            L.append(f"- {p['name']} ({p['agency']}; {p['status'].replace('_', ' ')}{cost}). {p['progress']}" + (f" Concerns: {'; '.join(p['concerns'][:2])}." if p["concerns"] else "") + f" _[as of {p['as_of']}]_")
    L += ["", "**What worked elsewhere (most transferable first)**"]
    L += [f"- {c['title']} ({c['place']}) [{c['status']}, transfer score {c['promise']}]" + (f"; missing here: {', '.join(c['missing_here'])}" if c["missing_here"] else "")
          + (f". Lesson: {c['lesson']}" if c["lesson"] else "") for c in b["elsewhere"]["transferable"][:5]]
    L += ["", "**What failed in similar places (avoid)**"]
    if not b["elsewhere"]["failures"]: L.append("- No failed cases with this as the main topic are recorded yet; worth adding.")
    if b["elsewhere"]["failures"]:
        L += [f"- {c['title']} ({c['place']}) [{c['status']}]" + (f". Lesson: {c['lesson']}" if c["lesson"] else "") for c in b["elsewhere"]["failures"][:4]]
    L += ["", "**Solutions by who can act**"]
    so = b["solutions"]
    if so["city_and_state"]: L.append("- City and state: " + "; ".join(f"{c['title']} ({c['place']})" for c in so["city_and_state"][:4]))
    if so["community_and_ward"]: L.append("- Community and ward: " + "; ".join(f"{c['title']} ({c['place']})" for c in so["community_and_ward"][:4]))
    if so["household"]:
        L.append("- Households (share who can realistically do it: lower / middle / higher income):")
        L += [f"  - {h['name']}" + (f": saves {h['saving_kg_month']} kg CO2e/month" if h["saving_kg_month"] > 0 else "") + (f", {h['water_lpcd']} L/day" if h["water_lpcd"] else "")
              + f" ({int(100 * h['feasible_low'])}% / {int(100 * h['feasible_mid'])}% / {int(100 * h['feasible_high'])}%)" + (" (traditional)" if h["traditional"] else "") for h in so["household"][:4]]
    if b["model"]:
        v = b['model']['baseline']; v = f"{v:,.0f}" if abs(v) >= 100 else f"{v:,.1f}"
        L += ["", f"**What the model says:** {b['model']['metric']}: {v} if nothing changes (the {b['model']['model']} model; inputs are ranges, see below)."]
    pk = b.get("suggested_package")
    if pk:
        fmt = lambda v: f"{v:,.0f}" if abs(v) >= 100 else f"{v:,.1f}"
        L += ["", "**Suggested solution package (tested in the simulator)**",
              "- " + "; ".join(f"{m['label']}: {m['current']} → {m['target']}" for m in pk["moves"]) + ".",
              f"- {pk['metric']}: {fmt(pk['baseline'])} → {fmt(pk['with_package'])} ({pk['change_pct']:+}%). This is the best end of the tested ranges, an upper bound rather than a forecast.",
              "- Where measures like these have been done: " + "; ".join(f"{c['title']} ({c['place']})" for c in b["elsewhere"]["transferable"][:3]) + "."]
        L += [f"- {x}" for x in pk.get("left_out", [])]
    if MODEL_NOTES.get(b["id"]): L.append(f"- Model scope: {MODEL_NOTES[b['id']]}")
    tr = b["trust"]
    L += ["", f"**How sure we are:** {tr['sourced_or_derived']} of {tr['parameters']} model inputs are sourced or derived." if tr["parameters"] else "", ]
    if tr.get("strongest_levers"):
        L.insert(L.index("**Solutions by who can act**") + 1, "- In the model, the choices that move the outcome most: " + "; ".join(f"{r['label']} (explains {int(100 * r['share_of_variance'])}% of the spread, tested {r['range'][0]}-{r['range'][1]})" for r in tr["strongest_levers"]) + ".")
    if tr.get("most_influential_unknowns"):
        L.append("Facts about today that move the answer most (share of output variance): " + "; ".join(f"{r['label']} {int(100 * r['share_of_variance'])}% [{r['status']}]" for r in tr["most_influential_unknowns"][:4]) + ".")
        if tr["needs_data"]: L.append("Worth getting real data for: " + ", ".join(tr["needs_data"]) + ".")
        else: L.append("The influential inputs are already sourced or derived, so more data is not the priority here.")
    return "\n".join(x for x in L if x is not None) + "\n"


def render_playbook(p):
    L = [f"### {p['title']}", f"_{p['problem']}_", "", f"**Scale:** {', '.join(p['scale'])}. **Who:** {', '.join(p['actors'])}."]
    if p.get("cost") or p.get("time"): L.append(f"**Cost:** {p.get('cost') or 'n/a'}. **Time:** {p.get('time') or 'n/a'}." + (f" **Upkeep:** {p['upkeep']}." if p.get("upkeep") else ""))
    L += ["", "What you need:"] + [f"- **{c['item']}**: {c['what']}" + (f" ({c['spec']})" if c.get("spec") else "") for c in p["components"]]
    L += ["", "Steps:"] + [f"{i + 1}. **{s['step']}.** {s['detail']}" + (f" _({s['who']})_" if s.get("who") else "") for i, s in enumerate(p["steps"])]
    L += ["", "Downsides and risks:"] + [f"- {d}" for d in p["downsides"]]
    if p.get("rules"): L += ["", "Rules that apply: " + "; ".join(p["rules"]) + "."]
    if p.get("bengaluru_notes"): L.append(f"Bengaluru note: {p['bengaluru_notes']}")
    L.append(f"_Draft guide ({p['verification'].replace('_', ' ')}); costs are indicative._")
    return "\n".join(L) + "\n"


def render_tradition(x):
    t = f"- **{x['name']}** ({x['region']}; {x['status']}): {x['how_it_works']}"
    if x.get("why_declined"): t += f" Declined because: {x['why_declined']}"
    if x.get("bengaluru_relevance"): t += f" For Bengaluru: {x['bengaluru_relevance']}"
    if x.get("cautions"): t += f" Caution: {x['cautions']}"
    return t + ("" if x["verification"] == "verified" else " _(to verify)_")


def build(reg, root, sens=None):
    sp = os.path.join(root, "cities", reg.city["id"] if "id" in reg.city else "bengaluru", "data", "sensitivity.json")
    if sens is None and os.path.exists(sp): sens = json.load(open(sp))
    out = os.path.join(root, "cities", "bengaluru", "briefs"); os.makedirs(out, exist_ok=True)
    bs = [brief(reg, k, sens, root=root) for k in ISSUES]
    for b in bs: json.dump(b, open(os.path.join(out, b["id"] + ".json"), "w"), indent=1, ensure_ascii=False, default=float)
    md = ["# Bengaluru: issues and solutions (working draft, generated by the simulator)", "",
          "Each section: the issue, what is spent now, what worked and failed elsewhere, who can act, what the model says, and how sure we are.", ""]
    PB = {p["id"]: p for p in reg.playbooks}; TR = {x["id"]: x for x in reg.traditions}
    for b in bs:
        part = [render(b)]
        if b["playbooks"]:
            part += ["", "**Detailed solutions (step by step)**", ""] + [render_playbook(PB[i]) for i in b["playbooks"][:6]]
        if b["traditions"]:
            part += ["", "**Traditional practices to learn from**"] + [render_tradition(TR[i]) for i in b["traditions"][:8]] + [""]
        md.append("\n".join(part))
        os.makedirs(os.path.join(root, "dist", "briefs"), exist_ok=True)
        open(os.path.join(root, "dist", "briefs", b["id"] + ".md"), "w").write("\n".join(part))
    os.makedirs(os.path.join(root, "dist"), exist_ok=True)
    open(os.path.join(root, "dist", "briefs.md"), "w").write("\n".join(md))
    return bs
