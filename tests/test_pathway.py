"""2026 -> 2050 pathway (engine/pathway.py)."""
from engine.registry import Registry
from engine import pathway as PW, briefs as BR
from engine.modules import waste, water

REG = Registry()
P = PW.inputs(REG)


def test_no_strategies_is_business_as_usual():
    b = PW.run(P)
    for r in b:
        assert abs(r["ghg_mt"] - r["ghg_bau_mt"]) < 1e-9


def test_waste_twin_matches_waste_module():
    Pw = dict(P["waste"], pop_growth_pct=P["links"]["pop_growth_pct"])
    ref, mine = waste.run(Pw, PW.YEARS), PW._waste(Pw, [P["waste"]] * len(PW.YEARS), PW.YEARS)
    for r, m in zip(ref, mine):
        assert abs(r["landfill_ch4_kt"] - m["ch4_kt"]) < 1e-9 and abs(r["landfilled_tpd"] - m["landfilled_tpd"]) < 1e-9


def test_2026_is_todays_model_output():
    r = PW.run(P, PW.FULL)[0]
    W = dict(P["water"], demand_growth_pct=0)
    assert abs(r["water_demand_mld"] - water.run(W, [2026])[0]["demand_mld"]) < 1e-9   # strategies start at zero in 2026
    assert r["solar_mw"] == PW.SOLAR["mw_2026"]


def test_strategies_help_every_counted_system_by_2050():
    b, p = PW.run(P)[-1], PW.run(P, PW.FULL)[-1]
    assert p["overdraft_mld"] < b["overdraft_mld"] and p["landfilled_tpd"] < b["landfilled_tpd"] and p["ch4_kt"] < b["ch4_kt"]
    assert p["ghg_mt"] < b["ghg_mt"] and p["solar_mw"] > b["solar_mw"] and p["reuse_mld"] > b["reuse_mld"]


def test_half_strength_lies_between():
    b, h, p = PW.run(P)[-1], PW.run(P, {s: 0.5 for s in PW.IDS})[-1], PW.run(P, PW.FULL)[-1]
    for k in ("ghg_mt", "overdraft_mld", "landfilled_tpd"):
        assert p[k] <= h[k] <= b[k]


def test_bands_contain_central_run():
    out = PW.bands(P, PW.uncertain(REG, BR.kind), n=200)
    for sc, rows in (("bau", PW.run(P)), ("pathway", PW.run(P, PW.FULL))):
        y, lo, hi = out[sc]["ghg_mt"][-1]
        assert lo <= rows[-1]["ghg_mt"] <= hi and lo < hi


def test_food_carbon_agrees_with_household_model():
    from engine import food
    from engine.modules import household as H
    F = H.factors(REG.factors)
    per_month = food.person_day(P["food"], P["household"], F)["co2_kg"] * 365 / 12
    hh = H.footprint(REG.params("household"), F)["by_domain"]["food"]   # household model also credits local buying (about 2%)
    assert abs(per_month - hh) / hh < 0.03


def test_food_strategy_cuts_water_carbon_and_waste():
    b, f = PW.run(P)[-1], PW.run(P, {"food": 1.0})[-1]
    assert f["food_blue_mld"] < b["food_blue_mld"] and f["food_ghg_mt"] < b["food_ghg_mt"] and f["food_waste_tpd"] < b["food_waste_tpd"]
    assert f["waste_tpd"] < b["waste_tpd"] and f["ch4_kt"] < b["ch4_kt"]   # food not wasted is waste not made


def test_food_is_reported_beside_city_carbon_not_inside_it():
    b, f = PW.run(P)[-1], PW.run(P, {"food": 1.0})[-1]
    # only less food waste reaches the city's own inventory: landfill and compost gas, and a little less bio-CNG made
    assert abs((b["ghg_mt"] - f["ghg_mt"]) - (b["waste_mt"] - f["waste_mt"]) - (b["other_energy_mt"] - f["other_energy_mt"])) < 1e-9
    assert b["electricity_mt"] == f["electricity_mt"] and b["transport_mt"] == f["transport_mt"]

def test_trees_cool_the_ground_and_take_up_carbon():
    b, p = PW.run(P)[-1], PW.run(P, PW.FULL)[-1]
    tr = PW.TREES
    assert abs(p["tree_cover_pct"] - (tr["cover_2026_pct"] + tr["add_pp_2050"])) < 1e-9          # full target by 2050
    assert abs((b["surface_c"] - p["surface_c"]) - tr["cooling_c_per_pp"] * tr["add_pp_2050"]) < 1e-9
    assert p["tree_sink_mt"] > b["tree_sink_mt"]


def test_trees_alone_only_change_tree_rows_and_carbon():
    b, t = PW.run(P), PW.run(P, {"trees": 1.0})
    for rb, rt in zip(b, t):
        assert rb["overdraft_mld"] == rt["overdraft_mld"] and rb["landfilled_tpd"] == rt["landfilled_tpd"]
        assert abs((rb["ghg_mt"] - rt["ghg_mt"]) - (rt["tree_sink_mt"] - rb["tree_sink_mt"])) < 1e-9


def test_trees_today_come_from_open_data():
    tr = PW.trees_now("site/data/open.json")
    assert 5 < tr["cover_2026_pct"] < 50 and 25 < tr["surface_c_2026"] < 50
    assert PW.trees_now("no/such/file.json") == PW.TREES


# ---- the nexus beyond the city's pipes and bins (engine/nexus.py) ----
from engine import nexus as NX


def test_pump_energy_is_physics():
    h = dict(P["hinterland"], pump_head_m=100, pump_eff=1.0)
    assert abs(NX.kwh_per_m3(h) - 9.81 * 100 / 3600) < 1e-12   # 0.27 kWh lifts 1 m3 by 100 m at 100% efficiency


def test_farms_strategy_cuts_farm_water_and_pump_carbon_but_sits_beside_city_carbon():
    b, x = PW.run(P)[-1], PW.run(P, {"farms": 1.0})[-1]
    assert x["food_blue_mld"] < b["food_blue_mld"] and x["farm_pump_co2_mt"] < b["farm_pump_co2_mt"] and x["agri_land_ha"] > 0
    assert abs(x["ghg_mt"] - b["ghg_mt"]) < 1e-9


def test_farm_reuse_never_exceeds_spare_treated_sewage():
    Q = {m: dict(v) for m, v in P.items()}; Q["hinterland"]["farm_reuse_mld"] = 1e6
    for r in PW.run(Q, PW.FULL):
        assert r["farm_reuse_mld"] <= r["sewage_treated_mld"] - r["reuse_mld"] + 1e-9


def test_bioenergy_cuts_city_carbon_and_digesters_leak_less_than_compost():
    b, x = PW.run(P)[-1], PW.run(P, {"bioenergy": 1.0})[-1]
    assert x["ghg_mt"] < b["ghg_mt"] and x["cbg_tpd"] > b["cbg_tpd"] and x["sludge_gwh"] > b["sludge_gwh"] and x["dung_biogas_m3pd"] > b["dung_biogas_m3pd"]
    lo, hi = (NX.bioenergy(dict(P["bioenergy"], biogas_share_pct=s), 1000, 1000, 0.7)["wet_process_mt"] for s in (0, 100))
    assert hi < lo


def test_drought_makes_over_pumping_worse_and_strategies_still_help():
    for full in (None, PW.FULL):
        n, d = PW.run(P, full)[-1], PW.run(P, full, drought=True)[-1]
        assert d["overdraft_mld"] > n["overdraft_mld"]
    assert PW.run(P, PW.FULL, drought=True)[-1]["overdraft_mld"] < PW.run(P, None, drought=True)[-1]["overdraft_mld"]


def test_adaptive_pathways_hold_longer_as_steps_are_added():
    ad = PW.adaptive(P, PW.TREES)
    for block in ad.values():
        for run in block["runs"]:
            years = [r["sell_by"] or 2051 for r in run["rows"]]
            assert years == sorted(years)


def test_tanker_water_costs_poor_households_far_more():
    hh = REG.params("household")
    n, d = NX.water_bill(P["stress"], hh), NX.water_bill(P["stress"], hh, True)
    assert n["tanker_share"] > 5 * n["piped_share"] and d["tanker_share"] > n["tanker_share"]


def test_who_gains_reads_the_survey_by_spending_fifth():
    acc = dict(all=dict(piped_home_use=0.8, city_garbage_pickup=0.8, own_house_with_roof=0.3, sheet_roof=0.1),
               fifths=[dict(piped_home_use=0.80, city_garbage_pickup=0.60, own_house_with_roof=0.30, sheet_roof=0.20)] * 4
               + [dict(piped_home_use=0.85, city_garbage_pickup=0.90, own_house_with_roof=0.10, sheet_roof=0.00)])
    rows = {r["id"]: r for r in NX.who_gains(acc, 8)}
    assert rows["water"]["lean"] == "even" and rows["waste"]["lean"] == "richer"
    assert rows["energy"]["lean"] == "poorer" and abs(rows["trees"]["gap_pts"] + 20) < 1e-9


def test_awd_nitrous_oxide_offsets_part_of_the_methane_cut():
    from engine import nexus as NX
    h = dict(awd_share_pct=100, awd_water_cut_pct=23.4, awd_ch4_cut_pct=53, rice_ch4_share=0.6, awd_n2o_rise_pct=105, rice_n2o_share=0.08)
    rw, rc = NX.rice_factors(h)
    no_n2o = NX.rice_factors(dict(h, awd_n2o_rise_pct=0))[1]
    assert no_n2o < rc < 1.0          # still a net cut, but smaller than methane alone suggests
    assert abs(rc - (1 - (0.53 * 0.6 - 1.05 * 0.08))) < 1e-12


def test_cleaner_grid_lowers_carbon_in_both_runs():
    n, c = PW.run(P, PW.FULL)[-1], PW.run(P, PW.FULL, clean_grid=True)[-1]
    nb, cb = PW.run(P)[-1], PW.run(P, None, clean_grid=True)[-1]
    assert c["ghg_mt"] < n["ghg_mt"] and cb["ghg_bau_mt"] < nb["ghg_bau_mt"]
    assert abs(c["grid_kg_per_kwh"] - P["links"]["grid_2030_kg_per_kwh"]) < 1e-12
    assert PW.run(P, None, clean_grid=True)[0]["grid_kg_per_kwh"] == P["links"]["grid_kg_per_kwh"]
