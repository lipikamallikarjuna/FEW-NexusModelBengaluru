"""Eggs in school meals (engine/food.py school_eggs and the food strategy's egg lever in engine/pathway.py)."""
from engine.registry import Registry
from engine import pathway as PW, food as FD

REG = Registry()
P = PW.inputs(REG)
E, PF, F = P["school_eggs"], P["food"], P["factors"]


def test_inputs_have_a_status_and_sources_exist():
    ev = REG.evidence_by_id()
    for p in REG.parameters:
        if p["module"] != "school_eggs": continue
        assert p["status"] in ("sourced", "derived", "assumption", "placeholder")
        if p["status"] in ("sourced", "derived"): assert p["source"] in ev, p["id"]
        if p["status"] == "placeholder": assert p.get("low") is not None and p["high"] > p["low"], p["id"]


def test_eggs_by_hand():
    r = FD.school_eggs(E, PF, F)
    eggs = E["children_city"] * E["uptake"] * (E["egg_days_wk"] + E["donor_days_wk"]) * E["weeks_yr"]
    assert abs(r["eggs_yr"] - eggs) < 1e-6
    assert abs(r["cost_cr"] - eggs * E["rs_per_egg"] / 1e7) < 1e-9
    assert r["full_cost_cr"] > r["cost_cr"]
    kg = eggs * E["egg_g"] / 1000
    assert abs(r["co2_t"] - kg * F["f_eggs"] * F["f_postfarm_uplift"] / 1000) < 1e-6
    assert abs(r["blue_ml"] - kg * PF["blue_wf_dairy_eggs"] / 1e6) < 1e-9


def test_scales_with_children_and_days():
    a, b = FD.school_eggs(E, PF, F), FD.school_eggs(E, PF, F, children=2 * E["children_city"])
    assert abs(b["eggs_yr"] - 2 * a["eggs_yr"]) < 1e-6
    two = FD.school_eggs(E, PF, F, days=2)
    assert abs(two["eggs_yr"] * 3 - a["eggs_yr"]) < 1e-6


def test_state_cost_close_to_the_donor_grant():
    # the donor's Rs 1,500 crore over 3 years paid 4 of 6 days for 55 lakh children: Rs 500 crore a year at full uptake
    r = FD.school_eggs(dict(E, uptake=1.0), PF, F, children=E["children_state"], days=E["donor_days_wk"])
    assert 450 < r["cost_cr"] < 550


def test_wards_add_up_to_the_city():
    pops = {1: 1000, 2: 3000, 3: 6000}
    w, c = FD.ward_eggs(E, PF, F, pops), FD.school_eggs(E, PF, F)
    assert abs(sum(x["eggs_yr"] for x in w.values()) - c["eggs_yr"]) < 1e-3
    assert abs(sum(x["cost_cr"] for x in w.values()) - c["cost_cr"]) < 1e-9


def test_pathway_donor_days_end_and_strategy_keeps_six():
    b, x = PW.run(P), PW.run(P, {"food": 1.0})
    assert b[0]["school_egg_days"] == 6 and b[-1]["school_egg_days"] == E["egg_days_wk"]
    assert all(r["school_egg_days"] == 6 for r in x)
    assert x[-1]["school_eggs_m"] > b[-1]["school_eggs_m"]
    # eggs are reported beside the food totals, not added to them
    assert abs(PW.run(P, {"food": 1.0})[-1]["food_ghg_mt"] - PW.run(P, {"food": 1.0}, only={("food", "food_waste_cut_pct"), ("food", "rice_to_millet_pct")})[-1]["food_ghg_mt"]) < 1e-12
