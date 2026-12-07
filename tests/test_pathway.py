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


def test_food_strategy_is_listed_but_not_counted():
    food = next(s for s in PW.STRATEGIES if s["id"] == "food")
    assert food["levers"] == [] and food["needs"]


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
