import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pytest
from engine.registry import Registry
from engine import transfer, scenario
from engine.modules import MODULES


@pytest.fixture(scope="module")
def reg():
    return Registry()


def test_registries_validate(reg):
    assert reg.validate() == []


def test_every_topic_has_20_methods_and_a_case_or_practice(reg):
    for t in reg.topics:
        assert sum(t["id"] in m["topics"] for m in reg.methods) >= 20, t["id"]
        assert any(t["id"] in c["topics"] for c in reg.cases) or any(t["id"] in p["topics"] for p in reg.practices), t["id"]


def test_modules_declare_their_parameters(reg):
    for mid, mod in MODULES.items():
        if not mod.REQUIRES: continue
        missing = set(mod.REQUIRES) - set(reg.params(mid))
        assert not missing, (mid, missing)
        assert all(any(m["id"] == x for m in reg.methods) for x in mod.METHODS), mid


def test_water_calibration_matches_reported_2026_gap(reg):
    row = MODULES["water"].run(reg.params("water"), [2026])[0]
    # reported ~500 MLD shortfall (Deccan Herald 2025) predates BWSSB's reported cut in unaccounted-for water to 26.5% (~200 MLD saved),
    # which the model now uses; Stage V uptake is also calibrated to the recorded 2,275 MLD draw (full use, batch 2026-11-29c),
    # so the 2026 groundwater overdraft is expected between ~100 and ~550 MLD
    assert 100 <= row["supply_gap_mld"] <= 550


def test_traffic_reproduces_observed_peak_speed(reg):
    p = reg.params("traffic")
    assert MODULES["traffic"].run(p, [2026])[0]["peak_speed_kmh"] == pytest.approx(p["peak_speed_obs_kmh"])


def test_dog_model_reproduces_2019_to_2023_census(reg):
    p = dict(reg.params("dogs"), dog_population=310000, sterilised_pct=51.16)  # 2019 census
    r = MODULES["dogs"].run(p, range(2020, 2024))[-1]                           # four years to 2023
    assert abs(r["dog_population"] - 279335) / 279335 < 0.02
    assert abs(r["sterilised_pct"] - 71.85) < 1.0


def test_more_sterilisation_means_fewer_dogs(reg):
    p = reg.params("dogs")
    lo = MODULES["dogs"].run(dict(p, sterilisations_per_yr=10000))[-1]["dog_population"]
    hi = MODULES["dogs"].run(dict(p, sterilisations_per_yr=60000))[-1]["dog_population"]
    assert hi < lo


def test_waste_mass_balance_and_methane(reg):
    p = reg.params("waste")
    r = MODULES["waste"].run(p, [2026])[0]
    assert r["landfilled_tpd"] <= r["waste_tpd"]
    full = MODULES["waste"].run(dict(p, segregation_pct=100, wet_processed_pct=100, dry_recovery_pct=100, biomining_mt_per_yr=0))
    assert full[-1]["landfill_ch4_kt"] < full[0]["landfill_ch4_kt"]  # legacy carbon decays, nothing new added


def test_transfer_scores_bounded_and_failures_warn(reg):
    recs, warns = transfer.rank(reg.cases, reg.city)
    assert all(0 <= r["promise"] <= 100 for r in recs + warns)
    assert all(w["status"] in ("failed", "abandoned") for w in warns)
    assert all(not r["warning"] for r in recs)


def test_identical_context_scores_similarity_one(reg):
    c = dict(reg.cases[0], context=reg.city["context"])
    assert transfer.similarity(c, reg.city)[0] == pytest.approx(1.0)


def test_discounting_shrinks_borrowed_effects(reg):
    full = scenario.borrowed_levers(reg, ["cape_town_day_zero"], discount=False)[0]["value"]
    disc = scenario.borrowed_levers(reg, ["cape_town_day_zero"], discount=True)[0]["value"]
    base = reg.params("water")["demand_cut_pct"]
    assert base <= disc <= full


def test_waste_reduction_lowers_dogs_through_coupling(reg):
    b = scenario.run(reg)["results"]["dogs"][-1]["dog_population"]
    w = scenario.run(reg, cases=["indore_waste"])["results"]["dogs"][-1]["dog_population"]
    assert w < b


# ---------------- household, budget, ask, ingest
from engine.modules import household as H, budget as BU
from engine import ask
import shutil


def test_household_footprint_and_practices(reg):
    F, p = H.factors(reg.factors), reg.params("household")
    base, rows = H.compare(p, F, reg.practices)
    assert 50 < base["kgco2e_month"] < 600
    assert all(r["saving_kg_month"] >= -0.01 for r in rows), "no practice should increase the footprint"
    assert all(0 <= v <= 1 for r in rows for v in r["feasibility"].values())
    solar = next(r for r in rows if r["practice"] == "rooftop_solar")
    assert solar["feasibility"]["low"] < solar["feasibility"]["high"]


def test_household_adoption_moves_city_levers_the_right_way(reg):
    F, p = H.factors(reg.factors), reg.params("household")
    city = {m: reg.params(m) for m in ("water", "waste", "traffic")}
    lv, eff = H.city_levers(p, F, reg.practices, {"tap_off": 0.5, "home_compost": 0.5, "segregate_3way": 0.5, "bus_metro_commute": 0.5}, city)
    v = {(l["module"], l["parameter"]): l["value"] for l in lv}
    assert v[("water", "demand_cut_pct")] > city["water"]["demand_cut_pct"]
    assert v[("waste", "generation_kg_pc")] < city["waste"]["generation_kg_pc"]
    assert v[("waste", "segregation_pct")] > city["waste"]["segregation_pct"]
    assert v[("traffic", "pt_share_pct")] > city["traffic"]["pt_share_pct"]


def test_bass_adoption_is_monotone_and_bounded():
    a = H.bass(years=30)
    assert all(x <= y for x, y in zip(a, a[1:])) and a[-1] <= 1


def test_bncc_function_totals_reconcile_with_budget_book(reg):
    fn = sum(l["amount_crore"] for l in reg.budget_lines if l["body"].startswith("Bengaluru North") and l["level"] == "function")
    tot = next(l["amount_crore"] for l in reg.budget_lines if l["id"] == "bncc_2026_27_total_payments")
    assert abs(fn - tot) < 0.1


def test_bbmp_book_totals_match_function_sum(reg):
    fn = sum(l["amount_crore"] for l in reg.budget_lines if l["body"] == "BBMP" and l["year"] == "2025-26 (book)" and l["level"] == "function")
    assert abs(fn - 19927.08) < 1  # BBMP 2025-26 BE total payments Rs 19,92,708 lakh


def test_corporation_function_totals(reg):
    totals = {"Bengaluru South City Corporation": 3825.95, "Bengaluru East City Corporation": 3889.98, "Bengaluru Central City Corporation": 3426.56}
    for body, tot in totals.items():
        s = sum(l["amount_crore"] for l in reg.budget_lines if l["body"] == body and l["level"] == "function" and l["year"] == "2026-27")
        assert abs(s - tot) < 0.5, body


def test_function_variance_total_matches_janaagraha(reg):
    tot = next(v for v in reg.budget_function_variance if v["function"] == "TOTAL")
    assert -22 < tot["variance_pct"] < -20   # Janaagraha reports a 21% expenditure variance for 2023-24


def test_ward_access_results_present_and_ordered(reg):
    import json
    acc = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cities", "bengaluru", "data", "ward_transit_access.json")))
    a, f = acc["all_500m"]["population_weighted_share"], acc["frequent100_500m"]["population_weighted_share"]
    assert 0 < f < a <= 1 and acc["all_500m"]["n_wards"] == 198


@pytest.mark.parametrize("q", ["how do we clear the landfills?", "what can I do about water?", "where does the budget go?", "stray dogs", "traditional ways to save water"])
def test_ask_answers_with_sources_or_sections(reg, q):
    a = ask.answer(reg, q)
    assert a["topics"] and a["sections"]
    assert ask.render(a).startswith("# ")


def test_ingest_round_trip(tmp_path):
    root = tmp_path / "ct"
    shutil.copytree(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), root, ignore=shutil.ignore_patterns("contrib", "dist", "outputs", "__pycache__", ".pytest_cache"))
    (root / "contrib" / "inbox").mkdir(parents=True)
    (root / "contrib" / "inbox" / "evidence__t.csv").write_text("id,title,year,type,url\nt_src,T,2026,report,https://example.org\n")
    (root / "contrib" / "inbox" / "observations__t.csv").write_text("module,parameter,value,date,source\nwaste,generation_kg_pc,0.5,2026-11-30,t_src\n")
    sys.path.insert(0, str(root / "authoring"))
    import importlib, ingest; importlib.reload(ingest)
    rep = ingest.run(root=str(root), contributor="test", now="2026-11-30T000000")
    assert rep[0]["accepted"] == 1 and rep[1]["accepted"] == 1 and rep[-1]["post_ingest_validation_problems"] == 0
    r2 = Registry(root=str(root))
    p = r2.param("waste", "generation_kg_pc")
    assert p["value"] == 0.5 and p["status"] == "sourced" and p["history"][0]["value"] == 0.45


# ---------------- adapters (fallback engines; real packages are not installed here)
import numpy as np
from engine.adapters import status, power, clews, flood, leakage, groundwater, access, abm, uncertainty


def test_adapter_status_lists_all_nine():
    assert set(status()) == {"power", "clews", "flood", "leakage", "groundwater", "access", "abm", "sensitivity", "robustness"}


def test_power_dispatch_balances_and_storage_helps(reg):
    p = reg.params("power")
    r = power.run(p, prefer_real=False)
    h = r["hourly"]
    supply = np.sum([h[t] for t in power.TECHS], axis=0)
    assert np.all(supply <= np.array(h["demand"]) + 1)          # storage and unserved close any gap
    tight = dict(p, cap_thermal_mw=5000, cap_imports_mw=0)
    a, b = power.run(tight, False), power.run(dict(tight, battery_mw=4000, battery_mwh=16000), False)
    assert b["unserved_mwh"] <= a["unserved_mwh"]


def test_clews_land_cap_costs_more_and_uses_rooftops(reg):
    p = reg.params("clews")
    free, capped = clews.run(p), clews.run(p, land_cap_ha=15000)
    assert capped["cost_crore"] >= free["cost_crore"] and capped["capacity_mw"]["solar_rooftop"] > 0


def test_flood_measures_reduce_overflow_and_inp_written(reg, tmp_path):
    p = reg.params("flood")
    a = flood.run(p, prefer_real=False)["valleys"]
    b = flood.run(dict(p, drain_capacity_gain=0.3, rwh_capture_share=0.1), prefer_real=False)["valleys"]
    assert all(b[v]["overflow_ratio"] < a[v]["overflow_ratio"] for v in a)
    txt = open(flood.write_swmm_inp(str(tmp_path / "b.inp"), p)).read()
    assert "[SUBCATCHMENTS]" in txt and "[CONDUITS]" in txt and "[TIMESERIES]" in txt


def test_leakage_lower_pressure_lowers_nrw(reg):
    p = dict(reg.params("leakage"), nrw_pct=30)
    assert leakage.favad(p, p["avg_pressure_m"])["nrw_after_pct"] == 30
    assert leakage.favad(p, p["avg_pressure_m"] * 0.7)["nrw_after_pct"] < 30


def test_groundwater_more_recharge_less_drawdown(reg):
    p = reg.params("groundwater")
    assert groundwater.run(dict(p, recharge_mld=700), False)["drawdown_centre_m"] < groundwater.run(p, False)["drawdown_centre_m"]


def test_access_counts_people_near_stops():
    stops = [(12.97, 77.59)]
    pts = [(12.9705, 77.5905, 100), (13.05, 77.70, 300)]   # ~70 m away and ~14 km away
    r = access.run(stops, pts, prefer_real=False)
    assert r["share_within"] == 0.25


def test_abm_adoption_monotone_and_capped(reg):
    pr = next(p for p in reg.practices if p["id"] == "segregate_3way")
    r = abm.run(pr, reg.params("household"), n=500, years=8)
    a = [x["adopted"] for x in r["path"]]
    assert all(x <= y for x, y in zip(a, a[1:])) and a[-1] <= r["able_share"] + 1e-9


def test_sobol_ranks_inputs_correctly():
    f = lambda x: 4 * x["a"] + x["b"]
    r = uncertainty.sobol(f, ["a", "b"], np.array([[0, 1], [0, 1]]), n=2000)
    assert r["ST"]["a"] > r["ST"]["b"] and 0.8 < r["S1"]["a"] + r["S1"]["b"] < 1.2


def test_robustness_dominant_policy_has_no_regret():
    f = lambda pol, s: s["x"] + (0 if pol == "good" else 5)
    r = uncertainty.robustness(f, ["good", "bad"], ["x"], np.array([[0.0, 1.0]]), n=50, threshold=2)
    assert r["policies"]["good"]["max_regret"] == 0 and r["policies"]["bad"]["satisficing_share"] == 0


def test_all_five_corporations_by_function(reg):
    bodies = {l["body"] for l in reg.budget_lines if l["level"] == "function" and l["year"] == "2026-27"}
    assert len([b for b in bodies if "City Corporation" in b]) == 5
    west = sum(l["amount_crore"] for l in reg.budget_lines if l["body"] == "Bengaluru West City Corporation" and l["level"] == "function")
    assert abs(west - 4732.73) < 0.5   # BWCC total payments Rs 4,73,273.41 lakh


def test_factor_updates_keep_history(reg):
    g = next(f for f in reg.factors if f["id"] == "f_grid")
    assert g["value"] == 0.675 and "was 0.727" in g["notes"]


def test_hces_segments_average_to_one(reg):
    p = {x["id"]: x["value"] for x in reg.parameters if x["module"] == "household"}
    avg = sum(p[f"seg_{s}_share"] * p[f"seg_{s}_mult"] for s in ("low", "mid", "high"))
    assert 0.97 < avg < 1.03


def test_briefs_cover_every_issue_with_solutions(reg):
    from engine import briefs
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for key in briefs.ISSUES:
        b = briefs.brief(reg, key, root=root)
        assert b["issue"]["facts"], key
        assert b["elsewhere"]["transferable"], key
        assert all(reg.case(c["case"]) for c in b["elsewhere"]["transferable"])
        assert b["solutions"]["city_and_state"] or b["solutions"]["community_and_ward"], key


def test_sensitivity_separates_levers_from_unknowns(reg):
    from engine import briefs
    s = briefs.sensitivity(reg, modules=("water",), n=64)["water"]
    kinds = {r["id"]: r["kind"] for r in s["ranking"]}
    assert kinds["demand_cut_pct"] == "lever" and kinds["demand_growth_pct"] == "unknown"


def test_new_registries_link_up(reg):
    assert len(reg.projects) >= 15 and len(reg.playbooks) >= 20 and len(reg.traditions) >= 20
    assert all(p["as_of"] and (p["sources"] or p["evidence_ids"]) for p in reg.projects)
    assert all(len(p["steps"]) >= 2 and p["downsides"] for p in reg.playbooks)
    assert any(t["id"] == "coastal_paddy_storage" and t["cautions"] for t in reg.traditions)


def test_every_issue_has_projects_or_playbooks(reg):
    from engine import briefs
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for key in briefs.ISSUES:
        b = briefs.brief(reg, key, root=root)
        assert b["playbooks"] or b["projects_now"], key
    assert "animals" in briefs.ISSUES and "weather" in briefs.ISSUES and "buildings" in briefs.ISSUES


def test_weather_alerts_from_sample_forecast():
    from engine.adapters import weather as W
    raw = {"daily": {"time": ["2026-11-28", "2026-11-29"], "temperature_2m_max": [29.0, 36.2], "temperature_2m_min": [19.0, 24.5],
                     "precipitation_sum": [70.0, 0.0], "precipitation_probability_max": [90, 5], "uv_index_max": [7, 9]}}
    s = W.summary(raw)
    kinds = {(a["date"], a["kind"]) for a in s["alerts"]}
    assert ("2026-11-28", "heavy rain") in kinds and ("2026-11-29", "heat") in kinds and ("2026-11-29", "warm night") in kinds
    assert "open-meteo.com" in W.forecast_url()


def test_calibration_checks_match_records(reg):
    from engine import calibration
    res = {c["id"]: c["verdict"] for c in calibration.run(reg)}
    assert res["dogs_2019_2023"] == "matches" and res["water_cauvery_2025"] == "matches"
    assert all(v in ("matches", "close") for v in res.values())


def test_linked_model_runs_and_adds_ev_load(reg):
    from engine import links
    rows = links.run(reg.params("links"), reg.params("water"), reg.params("waste"), reg.params("traffic"), range(2026, 2036))
    assert rows[-1]["ev_evening_mw"] > rows[0]["ev_evening_mw"] > 0
    assert rows[-1]["waste_tpd"] > rows[0]["waste_tpd"]


def test_kc_valley_routing_responds_to_storms_and_lakes(reg, tmp_path):
    p = reg.params("flood")
    base = flood.kc_valley(p)
    assert base["street_ml"] > 0 and base["parts"]["k100"]["peak_in_m3s"] > base["parts"]["k100"]["capacity_m3s"]
    small = flood.kc_valley(dict(p, design_intensity_mm_h=10, storm_hours=1))
    assert small["street_ml"] == 0 and small["lake_spill_ml"] == 0
    assert flood.kc_valley(dict(p, design_intensity_mm_h=125))["street_ml"] > base["street_ml"]
    lowered = flood.kc_valley(dict(p, lake_drawdown_m=1))
    assert lowered["lake_spill_ml"] < base["lake_spill_ml"] and lowered["street_ml"] == base["street_ml"]
    sponge = flood.kc_valley(dict(p, rwh_capture_share=0.15, imperv_reduction=0.1, drain_capacity_gain=0.3))
    assert sponge["street_ml"] < base["street_ml"]
    # water balance: what fell as runoff ends up in streets (and back in drains), lakes or downstream; nothing is created
    for k, v in base["parts"].items():
        assert v["street_peak_ml"] <= v["street_ml"] + 1e-6
    path = flood.write_kc_swmm_inp(str(tmp_path / "kc.inp"), p)
    txt = open(path).read()
    assert "[STORAGE]" in txt and "ST_bellandur" in txt and "C_k100 J_k100 ST_bellandur" in txt


# ---- rabies in street dogs
def _rab(reg, **ch):
    from engine.modules import rabies as R
    p, d = reg.params("rabies"), reg.params("dogs"); now = {k: ({**p, **d})[k] for k in R.LEVERS}
    return R.run({**p, **{k: v for k, v in ch.items() if k in p}}, {**d, **{k: v for k, v in ch.items() if k in d}}, now=now)


def test_rabies_fades_above_the_herd_threshold_and_spreads_below_it(reg):
    r0 = reg.params("rabies")["r0"]
    for rows in (_rab(reg), _rab(reg, campaign_pct_per_yr=70), _rab(reg, campaign_pct_per_yr=0)):
        for r in rows:
            if not r["grows"]: assert r["immune_pct"] > 100 * (1 - 1 / r0) - 1
    assert not any(r["grows"] for r in _rab(reg, campaign_pct_per_yr=70))
    assert any(r["grows"] for r in _rab(reg, campaign_pct_per_yr=0))


def test_rabies_below_threshold_is_sustained_only_by_arrivals(reg):
    assert sum(r["rabid_dogs"] for r in _rab(reg, imported_rabid_per_yr=0)) < 1e-6
    one, two = _rab(reg, imported_rabid_per_yr=10), _rab(reg, imported_rabid_per_yr=20)
    assert two[-1]["rabid_dogs"] == pytest.approx(2 * one[-1]["rabid_dogs"], rel=0.02)
    # with steady immunity the yearly total is close to arrivals / (1 - Re)
    r = _rab(reg)[-1]
    assert r["rabid_dogs"] == pytest.approx(reg.params("rabies")["imported_rabid_per_yr"] / (1 - r["re"]), rel=0.15)


def test_rabies_strategies(reg):
    from engine.modules import rabies as R
    c = {x["id"]: x for x in R.compare(reg.params("rabies"), reg.params("dogs"))}
    assert c["mass"]["human_deaths"] < c["present"]["human_deaths"] < c["half"]["human_deaths"]
    assert c["shelter"]["cost_cr"] > 10 * c["mass"]["cost_cr"]                       # upkeep accumulates with the dogs held
    assert c["shelter"]["dogs_end"] < c["present"]["dogs_end"] and c["shelter"]["bites"] < c["present"]["bites"]
    assert c["neuter"]["births"] < c["present"]["births"]
    assert c["present"]["cost_per_death_averted_cr"] is None


def test_rabies_treatment_and_threshold_agree_with_sources(reg):
    p = reg.params("rabies")
    assert _rab(reg, treated_pct=90)[0]["human_deaths"] < _rab(reg, treated_pct=50)[0]["human_deaths"]
    assert 100 * (1 - 1 / p["r0"]) < 30                                              # Fitzpatrick 2016: threshold below 30% for R0 = 1.41
    assert 0.5 < _rab(reg)[0]["human_deaths"] < 3                                    # same order as the 1.17 a year of the Bengaluru decision tree
