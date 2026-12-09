"""Bengaluru 2026 -> 2050: the same models run twice, once if nothing changes ("business as usual") and once with
six strategies phased in. The website runs the same equations in site/js/pathway.js (tests/test_pathway.mjs checks them).

What is held the same in both runs: population growth, the grid's carbon per unit, prices. So every difference between
the two runs comes from the strategies, not from outside changes.

Strategies change model inputs by a set amount (a "delta" from today's value). Each delta phases in on a straight line
from 2026 and is complete by FULL_YEAR, then holds:
    input(y) = today + delta x strength x phase(y),   phase = clamp((y - 2026) / (FULL_YEAR - 2026), 0, 1)
Electric-vehicle targets use the linked city model's own ramp to 2035 instead. Rooftop solar and tree cover grow on a
straight line to their 2050 targets (trees take years to grow, so they are not complete by FULL_YEAR).

Trees and heat. Tree cover starts from the satellite map (ESA WorldCover) and, if nothing changes, moves by a set number
of points a year (assumption: 0, tested from -0.25 to +0.05). The strategy adds points of cover by 2050. Then:
    ground temperature = today's hot-season city median - cooling per point x (cover - today's cover)
    CO2 taken up by trees = today's uptake (BCAP) x cover / today's cover
The cooling per point comes from the ward regression in tools/paper_analysis.py (198 wards, holding built-up and
water share fixed). It compares wards with each other; using it for change over time is an assumption. New trees
take years to reach full uptake and need water while young: neither is modelled.

Carbon (Mt CO2e a year) starts from the city inventory split into four parts (engine/modules/air.py) and grows at the
business-as-usual rate. The strategies then take off what the other models say they save:
    electricity  -= efficiency share + (pumping energy saved + extra rooftop solar) x grid factor
    other fuel   -= efficiency share
    transport    -= CO2 saved by extra electric two-wheelers and buses (linked city model)
    waste        x= landfill methane with the strategies / landfill methane without (waste model, IPCC decay)
    total        -= extra CO2 taken up by the strategy's trees
Food (engine/food.py): what the city eats, the irrigation water and greenhouse gas used to grow it (outside the city, so
reported beside the city's own figures, not added to them) and food wasted at home. Food not wasted is also waste not
made: the waste model's waste per person falls by the food waste saved.
The farms that feed the city, energy from waste, sewage and dung, and who pays for water: engine/nexus.py. Their carbon
inside the city (composting and digester gas, gas and power they replace) changes the city total:
    waste        += digester and compost gas with the strategies - without
    other fuel   -= fossil gas replaced by bio-CNG (with - without)
    electricity  -= power from sewage sludge (with - without) x grid factor
Farm pumping, agrivoltaics and dung biogas happen outside the city, so they are reported beside it.
Eggs in school meals (engine/food.py school_eggs): six egg days a week today, two paid by the state and four by a donor
(Azim Premji Foundation) until DONOR_END_YEAR. If nothing changes, the donor's days end and two remain; the food strategy has
the state pay for all six. Egg days do not phase in (the state takes over the days when the donor stops), and never exceed six:
    egg days(y) = min(6, state days + donor days if y <= DONOR_END_YEAR)
Children in the scheme are held at today's number (assumption: government-school enrolment is flat or falling). Eggs, cost,
feed, irrigation water and carbon are reported beside the food totals, not added: whether a school egg replaces one eaten at
home is not known.
Drought year (stress test): safe groundwater yield, harvested rain and Cauvery supply are cut by the stress inputs, in
both runs, after the strategies are applied."""
import math
import random
from .modules import water as WM
from . import links as LK, food as FD, nexus as NX
from .modules import household as H

YEARS = list(range(2026, 2051))
FULL_YEAR = 2040          # assumption: strategies are fully in place by 2040
SOLAR_KWH_PER_KW_YR = 1533  # 4.2 kWh per kW a day (playbook rooftop_solar_home)
SOLAR = dict(mw_2026=460, mw_2026_source="bescom_solar_2026",
             bau_growth_pct=5.0, bau_growth_range=(0.0, 15.0), bau_growth_status="assumption",
             mw_2050_target=6000, mw_2050_status="placeholder (rooftop potential studies, 3,000-12,000 MW)")
TREES = dict(cover_2026_pct=19.8, cover_source="ESA WorldCover 2021, city share of tree pixels (site/data/open.json)",
             bau_change_pp_yr=0.0, bau_change_range=(-0.25, 0.05), bau_status="assumption",
             add_pp_2050=10.0, add_status="assumption (pathway choice)",
             cooling_c_per_pp=0.094, cooling_range=(0.075, 0.118),
             cooling_source="ward regression, docs/paper/results.json heat.full_tree_per10pp (90% interval 0.75-1.18 C per 10 points)",
             surface_c_2026=39.0, surface_source="Landsat 8/9 surface temperature, city median, March-May 2026 (site/data/open.json)",
             sink_mt_2026=0.20, sink_source="bcap_summary_2023")
DONOR_END_YEAR = 2027    # derived: the Azim Premji Foundation's three years from August 2024 (batch 2026-12-08e)
EGG_DAYS_MAX = 6         # the scheme's six school days a week
DOCF, F_CH4, OX, MCF = 0.5, 0.5, 0.1, 0.8  # same IPCC defaults as engine/modules/waste.py

# Each lever: (module, input, change from today). Status of every change: assumption (a choice for the pathway).
STRATEGIES = [
    dict(id="water", topic="water", name="Reuse, rain and fair water prices",
         what="Treated sewage reused, rainwater caught, leaks fixed, and a free first tier with higher prices for heavy users.",
         levers=[("water", "reuse_pct", 35), ("water", "rwh_mld", 120), ("water", "nrw_pct", -11.5), ("water", "demand_cut_pct", 5)]),
    dict(id="waste", topic="waste", name="Wet waste back to soil and energy",
         what="Waste sorted at home, wet waste turned into compost and biogas for farms around the city, old dumps cleared.",
         levers=[("waste", "segregation_pct", 30), ("waste", "wet_processed_pct", 40), ("waste", "dry_recovery_pct", 30), ("waste", "biomining_mt_per_yr", 0.7)]),
    dict(id="energy", topic="power", name="Rooftops first, then electrify",
         what="Solar on roofs, canals and car parks before farmland; more electric two-wheelers and buses, after a grid check.",
         levers=[("solar", "mw_2050", None), ("links", "ev_2w_share_2035", 30), ("links", "ebus_share_2035", 40)]),
    dict(id="trees", topic="greening", name="Shade where heat and people meet",
         what="Native trees, cool roofs and shaded footpaths, starting with the hottest, least-shaded, most crowded wards.",
         levers=[("trees", "cover_2050", None)]),
    dict(id="food", topic="food", name="Waste less food, eat more millets",
         what="Half the food wasted at home (SDG 12.3), a fifth of rice swapped for millets, through vendors, canteens and school meals, and an egg every school day paid by the state once the donor's grant ends.",
         levers=[("food", "food_waste_cut_pct", 50), ("food", "rice_to_millet_pct", 20), ("school_eggs", "egg_days_wk", 4)]),
    dict(id="farms", topic="food", name="Farms that feed the city",
         what="Rice grown with alternate wetting and drying, solar farm pumps that pay farmers to pump less, the city's treated sewage sent to farm tanks as designed, and solar panels over working farmland.",
         levers=[("hinterland", "awd_share_pct", 30), ("hinterland", "solar_pump_pct", 45), ("hinterland", "farm_reuse_mld", 310), ("hinterland", "agrivoltaic_mw", 1000)]),
    dict(id="bioenergy", topic="waste", name="Energy from wet waste, sewage and dung",
         what="Most processed wet waste to bio-CNG instead of compost, gas engines on sewage sludge, and dung from the city's milk herd to biogas.",
         levers=[("bioenergy", "biogas_share_pct", 50), ("bioenergy", "sludge_digester_pct", 60), ("dairy", "dung_biogas_pct", 45)]),
    dict(id="people", topic="underserved", name="One change a week, most from the biggest users",
         what="Habits at home that save power and water, asked first of the households that use the most.",
         levers=[("air", "efficiency_pct", 15), ("water", "demand_cut_pct", 5)]),
]
IDS = [s["id"] for s in STRATEGIES]


def phase(y, full=FULL_YEAR):
    return min(1.0, max(0.0, (y - 2026) / (full - 2026)))


def _set(P, strength, y, drought=False, only=None):
    """Inputs for year y: today's values plus each strategy's phased change (only: the levers to use, all if None)."""
    out = {m: dict(v) for m, v in P.items()}
    for s in STRATEGIES:
        k = strength.get(s["id"], 0.0)
        for mod, pid, d in s["levers"]:
            if mod in ("solar", "trees") or d is None: continue
            if only is not None and (mod, pid) not in only: continue
            f = 1.0 if mod in ("links", "school_eggs") else phase(y)
            out[mod][pid] = P[mod][pid] + d * k * f
    if "food" in P:   # food not wasted at home is waste not made
        cut = (out["food"]["food_waste_cut_pct"] - P["food"]["food_waste_cut_pct"]) / 100
        out["waste"]["generation_kg_pc"] = P["waste"]["generation_kg_pc"] - P["food"]["household_waste_kg_yr"] / 365 * cut
    if drought:
        S, w = P["stress"], out["water"]
        for k in ("cauvery_mld", "stage5_mld", "stage6_mld"): w[k] *= 1 - S["drought_cauvery_cut_pct"] / 100
        w["gw_safe_mld"] *= 1 - S["drought_gw_cut_pct"] / 100
        w["rwh_mld"] *= 1 - S["drought_rain_cut_pct"] / 100
    return out


def _waste(Pw, wa_by_year, years):
    """engine/modules/waste.py with inputs that change from year to year (same equations)."""
    rows, legacy = [], Pw["legacy_mt"]
    legacy_d = Pw["legacy_mt"] * 1e6 * Pw["doc_frac"] * DOCF * MCF * Pw["legacy_undecayed_frac"]
    ddocm = 0.0
    for i, y in enumerate(years):
        p = wa_by_year[i]
        pop = Pw["population_m"] * (1 + Pw["pop_growth_pct"] / 100) ** i
        gen = pop * 1e6 * p["generation_kg_pc"] / 1000
        seg = gen * p["segregation_pct"] / 100
        wet, dry = seg * p["wet_share_pct"] / 100, seg * (1 - p["wet_share_pct"] / 100)
        wet_ret = wet * p["wet_processed_pct"] / 100
        processed = wet_ret + dry * p["dry_recovery_pct"] / 100
        landfilled = gen - processed
        dep = landfilled * 365 * p["doc_frac"] * DOCF * MCF
        decayed = (ddocm + legacy_d) * (1 - math.exp(-p["k_decay"]))
        share_new = ddocm / (ddocm + legacy_d) if ddocm + legacy_d else 0
        ddocm = ddocm - decayed * share_new + dep
        legacy_d -= decayed * (1 - share_new)
        ch4 = decayed * F_CH4 * 16 / 12 * (1 - OX) / 1000
        mined = min(legacy, p["biomining_mt_per_yr"])
        if legacy > 0: legacy_d *= (1 - mined / legacy)
        legacy -= mined
        rows.append(dict(waste_tpd=gen, wet_returned_tpd=wet_ret, landfilled_tpd=landfilled, legacy_mt=legacy, ch4_kt=ch4))
    return rows


def _solar(strength, years, sol=SOLAR):
    g = sol["bau_growth_pct"] / 100
    bau = [sol["mw_2026"] * (1 + g) ** (y - 2026) for y in years]
    extra = max(0.0, sol["mw_2050_target"] - sol["mw_2026"] * (1 + g) ** 24) * strength.get("energy", 0.0)
    return [b + extra * (y - 2026) / 24 for b, y in zip(bau, years)]


def _trees(strength, years, tr=TREES):
    """Tree cover (%), hot-season ground temperature (C) and CO2 taken up by trees (Mt a year), one row a year."""
    c0, out = tr["cover_2026_pct"], []
    for y in years:
        cover = c0 + tr["bau_change_pp_yr"] * (y - 2026) + tr["add_pp_2050"] * strength.get("trees", 0.0) * (y - 2026) / 24
        out.append(dict(tree_cover_pct=cover, surface_c=tr["surface_c_2026"] - tr["cooling_c_per_pp"] * (cover - c0),
                        tree_sink_mt=tr["sink_mt_2026"] * cover / c0))
    return out


def _physical(P, strength, years, sol, drought=False, only=None):
    L = P["links"]; g = L["pop_growth_pct"] / 100
    yearly = [_set(P, strength, y, drought, only) for y in years]
    # water: stateless, run one year at a time with that year's inputs
    wrows = []
    for i, y in enumerate(years):
        W = dict(yearly[i]["water"], demand_growth_pct=((1 + g) * (1 + L["water_percap_growth_pct"] / 100) - 1) * 100)
        wrows.append(WM.run(W, [y])[0])
    Pw = dict(P["waste"], pop_growth_pct=L["pop_growth_pct"])
    arows = _waste(Pw, [r["waste"] for r in yearly], years)
    lk = LK.run(yearly[0]["links"], P["water"], Pw, P["traffic"], years)   # EV shares; links levers do not phase
    solar = _solar(strength, years, sol)
    return wrows, arows, lk, solar, yearly


def egg_days(e, y):
    return min(EGG_DAYS_MAX, e["egg_days_wk"] + (e["donor_days_wk"] if y <= DONOR_END_YEAR else 0))


def _eggs(e, pf, F, pop, y):
    s = FD.school_eggs(e, pf, F, days=egg_days(e, y))
    return dict(school_egg_days=egg_days(e, y), school_eggs_m=s["eggs_yr"] / 1e6, school_egg_cost_cr=s["cost_cr"], school_egg_feed_t=s["feed_t"],
                school_egg_blue_ml=s["blue_ml"], school_egg_co2_t=s["co2_t"], home_eggs_m=FD.city_eggs(e, pop))


def grid_at(L, y, clean=False):
    """Cleaner grid (CEA plan): today's factor in 2026 to the 2029-30 factor in 2030, then held (no source for later years)."""
    if not clean: return L["grid_kg_per_kwh"]
    return L["grid_kg_per_kwh"] + (L["grid_2030_kg_per_kwh"] - L["grid_kg_per_kwh"]) * min(1.0, max(0.0, (y - 2026) / 4))


def _ev_kwh_yr(L, r):
    return r["ev_evening_mw"] * 4 * 1000 / L["evening_charging_share"] * 365


def run(P, strength=None, years=YEARS, sol=SOLAR, tr=None, drought=False, only=None, clean_grid=False):
    """P: {links, water, waste, air, traffic, food, household, factors, hinterland, bioenergy, dairy, stress: {input: value}};
    strength: {strategy id: 0..1}; drought: every year a drought year; only: the levers to use. Returns one row a year."""
    strength, tr = strength or {}, tr or TREES
    A = P["air"]; L = P["links"]; grid0 = L["grid_kg_per_kwh"]
    w0, a0, l0, s0, y0 = _physical(P, {}, years, sol, drought)
    w1, a1, l1, s1, yearly = _physical(P, strength, years, sol, drought, only)
    t0, t1 = _trees({}, years, tr), _trees(strength, years, tr)
    rows = []
    for i, y in enumerate(years):
        G = (1 + A["bau_growth_pct"] / 100) ** (y - 2019)
        grid = grid_at(L, y, clean_grid)
        base = {k: A["ghg_2019_mt"] * A[f"share_{k}_pct"] / 100 * G * (grid / grid0 if k == "electricity" else 1.0)
                for k in ("electricity", "other_energy", "transport", "waste")}
        eff = yearly[i]["air"]["efficiency_pct"] / 100
        water_kt = (w0[i]["energy_gwh"] - w1[i]["energy_gwh"]) * grid
        solar_kt = (s1[i] - s0[i]) * SOLAR_KWH_PER_KW_YR / 1000 * grid
        ev_kt = l1[i]["co2_saved_kt"] - l0[i]["co2_saved_kt"] + (grid0 - grid) * (_ev_kwh_yr(L, l1[i]) - _ev_kwh_yr(L, l0[i])) / 1e6
        tr0 = NX.treated_mld(y0[i]["bioenergy"], w0[i]["delivered_mld"] + w0[i]["groundwater_mld"], y)
        tr1 = NX.treated_mld(yearly[i]["bioenergy"], w1[i]["delivered_mld"] + w1[i]["groundwater_mld"], y)
        b0 = NX.bioenergy(y0[i]["bioenergy"], a0[i]["wet_returned_tpd"], tr0, grid)
        b1 = NX.bioenergy(yearly[i]["bioenergy"], a1[i]["wet_returned_tpd"], tr1, grid)
        parts = dict(electricity=max(0.0, base["electricity"] * (1 - eff) - (water_kt + solar_kt) / 1000 - (b1["sludge_co2_mt"] - b0["sludge_co2_mt"])),
                     other_energy=max(0.0, base["other_energy"] * (1 - eff) - (b1["cbg_co2_mt"] - b0["cbg_co2_mt"])),
                     transport=max(0.0, base["transport"] - ev_kt / 1000),
                     waste=base["waste"] * (a1[i]["ch4_kt"] / a0[i]["ch4_kt"] if a0[i]["ch4_kt"] else 1.0) + b1["wet_process_mt"] - b0["wet_process_mt"])
        pop = l1[i]["population_m"]; ghg = sum(parts.values()) - (t1[i]["tree_sink_mt"] - t0[i]["tree_sink_mt"])
        w, a = w1[i], a1[i]
        h = yearly[i]["hinterland"]; rw, rc = NX.rice_factors(h)
        fd = FD.city(yearly[i]["food"], P["household"], P["factors"], pop, rw, rc)
        hl = NX.hinterland(h, fd["food_blue_mld"], tr1 - w1[i]["reuse_mld"], grid)
        dy = NX.dairy(yearly[i]["dairy"], P["household"]["milk_kg"] / FD.D, pop)
        rows.append(dict(year=y, population_m=pop,
                         water_demand_mld=w["demand_mld"], piped_mld=w["delivered_mld"], reuse_mld=w["reuse_mld"], rwh_mld=yearly[i]["water"]["rwh_mld"],
                         groundwater_mld=w["groundwater_mld"], overdraft_mld=w["supply_gap_mld"], water_energy_gwh=w["energy_gwh"],
                         waste_tpd=a["waste_tpd"], wet_returned_tpd=a["wet_returned_tpd"], landfilled_tpd=a["landfilled_tpd"], legacy_mt=a["legacy_mt"], ch4_kt=a["ch4_kt"],
                         solar_mw=s1[i], solar_gwh=s1[i] * SOLAR_KWH_PER_KW_YR / 1000, ev_evening_mw=l1[i]["ev_evening_mw"], pumping_mw=w["energy_gwh"] * 1000 / 8760,
                         grid_kg_per_kwh=grid, ghg_mt=ghg, ghg_bau_mt=sum(base.values()), ghg_t_per_person=ghg / pop, **{f"{k}_mt": v for k, v in parts.items()}, **t1[i], **fd, **hl, **b1, **dy,
                         **_eggs(yearly[i]["school_eggs"], yearly[i]["food"], P["factors"], pop, y),
                         tanker_value_cr=NX.tanker_value_cr(P["stress"], w["supply_gap_mld"], drought)))
    return rows


KEYS = ["population_m", "water_demand_mld", "piped_mld", "reuse_mld", "groundwater_mld", "overdraft_mld", "water_energy_gwh", "waste_tpd", "wet_returned_tpd",
        "landfilled_tpd", "legacy_mt", "ch4_kt", "solar_mw", "ev_evening_mw", "pumping_mw", "ghg_mt", "ghg_t_per_person",
        "tree_cover_pct", "surface_c", "tree_sink_mt", "food_blue_mld", "food_ghg_mt", "food_waste_tpd", "food_bought_tpd",
        "farm_gw_mld", "farm_pump_gwh", "farm_pump_co2_mt", "farm_reuse_mld", "agri_gwh", "agri_land_ha", "cbg_tpd", "sewage_treated_mld", "sludge_gwh",
        "milk_tpd", "dairy_herd_k", "dung_biogas_m3pd", "tanker_value_cr", "school_eggs_m", "school_egg_cost_cr"]
NEXUS = ("hinterland", "bioenergy", "dairy", "stress")
FULL = {s: 1.0 for s in IDS}


def bands(P, ranges, n=300, seed=12345, years=YEARS, tr=None):
    """Likely ranges (10th-90th percentile): vary every uncertain input across its tested range; strategies stay fixed.
    ranges: {(module, input): (low, high)}. Returns per scenario {key: [[year, lo, hi], ...]}."""
    rnd, tr = random.Random(seed), tr or TREES
    runs = {"bau": [], "pathway": []}
    for _ in range(n):
        Q = {m: dict(v) for m, v in P.items()}
        for (m, pid), (lo, hi) in ranges.items(): Q[m][pid] = lo + rnd.random() * (hi - lo)
        Q["waste"]["pop_growth_pct"] = Q["links"]["pop_growth_pct"]
        sol = dict(SOLAR, bau_growth_pct=rnd.uniform(*SOLAR["bau_growth_range"]))
        T = dict(tr, bau_change_pp_yr=rnd.uniform(*tr["bau_change_range"]), cooling_c_per_pp=rnd.uniform(*tr["cooling_range"]))
        runs["bau"].append(run(Q, {}, years, sol, T)); runs["pathway"].append(run(Q, FULL, years, sol, T))
    out = {}
    for sc, rr in runs.items():
        out[sc] = {}
        for k in KEYS:
            series = []
            for i, y in enumerate(years):
                v = sorted(r[i][k] for r in rr)
                series.append([y, v[int(0.1 * n)], v[int(0.9 * n) - 1]])
            out[sc][k] = series
    return out


SCORE = ["overdraft_mld", "tanker_value_cr", "ghg_mt", "landfilled_tpd", "food_blue_mld", "farm_pump_gwh", "ev_evening_mw", "surface_c", "agri_land_ha"]


def scorecard(P, tr, sol=SOLAR):
    """Each strategy on its own: change in 2050 from 'if nothing changes', on the same card (the WEF Nexus Tool idea)."""
    b, bd = run(P, {}, YEARS, sol, tr)[-1], run(P, {}, YEARS, sol, tr, drought=True)[-1]
    out = []
    for s in STRATEGIES:
        x, xd = run(P, {s["id"]: 1.0}, YEARS, sol, tr)[-1], run(P, {s["id"]: 1.0}, YEARS, sol, tr, drought=True)[-1]
        out.append(dict(id=s["id"], **{k: x[k] - b[k] for k in SCORE}, overdraft_drought_mld=xd["overdraft_mld"] - bd["overdraft_mld"]))
    x, xd = run(P, FULL, YEARS, sol, tr)[-1], run(P, FULL, YEARS, sol, tr, drought=True)[-1]
    out.append(dict(id="all", **{k: x[k] - b[k] for k in SCORE}, overdraft_drought_mld=xd["overdraft_mld"] - bd["overdraft_mld"]))
    return out


WATER_STAGES = [("Fix leaks", [("water", "nrw_pct")]), ("Save water at home", [("water", "demand_cut_pct")]),
                ("Catch rain", [("water", "rwh_mld")]), ("Reuse treated water", [("water", "reuse_pct")])]
CARBON_STAGES = [("Rooftop solar and electric vehicles", "energy"), ("Save energy at home and work", "people"), ("Energy from waste, sewage and dung", "bioenergy"),
                 ("Wet waste out of landfills", "waste"), ("Trees", "trees")]


def _sell_by(rows, key, limit):
    for r in rows:
        if r[key] > limit + 1e-9: return r["year"]
    return None


def adaptive(P, tr, sol=SOLAR):
    """Adaptive pathways (Haasnoot et al. 2013): add actions one by one and find the year each set stops meeting the goal
    (its tipping point, or 'sell-by' year). Water goal: over-pumping no worse than today. Carbon goal: per person no more than today."""
    t0 = run(P, {}, YEARS, sol, tr)[0]
    out = {}
    for key, goal, label in (("overdraft_mld", t0["overdraft_mld"], "Over-pumping no worse than today"),):
        stages, only = [], set()
        for drought in (False, True):
            only, rows = set(), [dict(name="If nothing changes", sell_by=_sell_by(run(P, {}, YEARS, sol, tr, drought), key, goal))]
            for name, lv in WATER_STAGES:
                only |= set(lv)
                rr = run(P, {"water": 1.0, "people": 1.0}, YEARS, sol, tr, drought, only)
                rows.append(dict(name="+ " + name, sell_by=_sell_by(rr, key, goal), value_2050=rr[-1][key]))
            stages.append(dict(drought=drought, rows=rows))
        out["water"] = dict(key=key, goal=goal, label=label, runs=stages)
    k = "ghg_t_per_person"
    st, rows = {}, [dict(name="If nothing changes", sell_by=_sell_by(run(P, {}, YEARS, sol, tr), k, t0[k]))]
    for name, sid in CARBON_STAGES:
        st[sid] = 1.0
        rr = run(P, dict(st), YEARS, sol, tr)
        rows.append(dict(name="+ " + name, sell_by=_sell_by(rr, k, t0[k]), value_2050=rr[-1][k]))
    out["carbon"] = dict(key=k, goal=t0[k], label="Greenhouse gas per person no more than today", runs=[dict(drought=False, rows=rows)])
    return out


def equity(reg, P, access=None):
    hh = reg.params("household")
    out = dict(normal=NX.water_bill(P["stress"], hh), drought=NX.water_bill(P["stress"], hh, True), stress=P["stress"],
               household=dict(water_lpcd=hh["water_lpcd"], household_size=hh["household_size"]))
    if access:   # NSS 2018 survey by spending fifth (cities/<city>/data/nss76_water_by_spending.json)
        gap = P["stress"]["reach_gap_pts"]
        out["who_gains"] = dict(source=access["source"], year=access["year"], gap_pts=gap,
                                areas={a: dict(n=access[a]["all"]["n"], mpce=[g["mpce"] for g in access[a]["fifths"]],
                                               n_fifths=[g["n"] for g in access[a]["fifths"]], rows=NX.who_gains(access[a], gap))
                                       for a in ("bengaluru_urban", "urban_karnataka")})
    return out


def inputs(reg):
    P = {m: reg.params(m) for m in ("links", "water", "waste", "air", "traffic", "food", "school_eggs") + NEXUS}
    hh = reg.params("household")
    F = H.factors(reg.factors)
    P["household"] = {k: hh[k] for k in FD.FOODS}
    P["factors"] = {k: F[k] for k in list(FD.FOODS.values()) + ["f_postfarm_uplift"]}
    return P


def uncertain(reg, kind):
    """Inputs to vary for the likely ranges: those with a tested range that are not choices (levers)."""
    return {(p["module"], p["id"]): (p["low"], p["high"]) for p in reg.parameters
            if p["module"] in ("links", "water", "waste", "air", "food", "school_eggs") + NEXUS and p.get("low") is not None and p.get("high") is not None
            and p["high"] > p["low"] and kind(p["id"]) == "unknown"}


def trees_now(open_path):
    """TREES with today's tree cover and ground temperature from the weekly open data, when it has them."""
    import json, os
    tr = dict(TREES)
    if os.path.exists(open_path):
        o = json.load(open(open_path))
        cover = o.get("land", {}).get("city", {}).get("tree"); temp = o.get("heat", {}).get("city_median_c")
        if cover: tr["cover_2026_pct"] = round(cover * 100, 1)
        if temp: tr["surface_c_2026"] = temp
    return tr


def export(reg, kind, n=300, open_path=None, access=None):
    P = inputs(reg)
    tr = trees_now(open_path) if open_path else TREES
    bau, path = run(P, None, YEARS, SOLAR, tr), run(P, FULL, YEARS, SOLAR, tr)
    half = run(P, {s: 0.5 for s in IDS}, YEARS, SOLAR, tr)
    strat = []
    for s in STRATEGIES:
        lv = []
        for mod, pid, d in s["levers"]:
            if mod == "solar":
                lv.append(dict(module="solar", input="mw_2050", label="Rooftop solar in 2050 (MW)", today=SOLAR["mw_2026"],
                               target=SOLAR["mw_2050_target"], status=SOLAR["mw_2050_status"], source=SOLAR["mw_2026_source"]))
                continue
            if mod == "trees":
                lv.append(dict(module="trees", input="cover_2050", label="Tree cover in 2050 (%)", today=tr["cover_2026_pct"],
                               target=tr["cover_2026_pct"] + tr["add_pp_2050"], status=tr["add_status"], source=tr["cover_source"]))
                continue
            p = reg.param(mod, pid)
            lv.append(dict(module=mod, input=pid, label=p.get("label", pid), unit=p.get("unit", ""), today=p["value"], change=d,
                           target=p["value"] + d, status="assumption (pathway choice)", today_status=p["status"], source=p.get("source", "")))
        strat.append(dict({k: v for k, v in s.items() if k != "levers"}, levers=lv))
    return dict(years=YEARS, full_year=FULL_YEAR, runs=n, solar=SOLAR, trees=tr, strategies=strat, bau=bau, pathway=path,
                bands=bands(P, uncertain(reg, kind), n=n, tr=tr), fixture_half=half,
                food_inputs={k: P[k] for k in ("food", "household", "factors", "school_eggs")}, donor_end_year=DONOR_END_YEAR, egg_days_max=EGG_DAYS_MAX, nexus_inputs={k: P[k] for k in NEXUS},
                drought=dict(bau=run(P, None, YEARS, SOLAR, tr, drought=True), pathway=run(P, FULL, YEARS, SOLAR, tr, drought=True)),
                clean_grid=dict(bau=run(P, None, YEARS, SOLAR, tr, clean_grid=True), pathway=run(P, FULL, YEARS, SOLAR, tr, clean_grid=True)),
                scorecard=scorecard(P, tr), adaptive=adaptive(P, tr), equity=equity(reg, P, access))
