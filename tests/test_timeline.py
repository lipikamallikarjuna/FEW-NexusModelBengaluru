"""Project timeline (engine/timeline.py): the dataset is sourced and complete, and delay and overrun follow the stated rules."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import timeline as T
from engine.registry import Registry

BASE = dict(status="delayed", first_deadline=2020, current_deadline=None, completed_year=None, budget_cr_then=100, cost_cr_now=150)


def test_dataset_checks_clean():
    reg = Registry()
    assert T.check(evidence_ids={e["id"] for e in reg.evidence}) == []


def test_every_sector_and_enough_projects():
    ps = T.load()["projects"]
    assert 25 <= len(ps) <= 40
    assert {p["sector"] for p in ps} == set(T.SECTORS)


def test_cases_exist():
    cases = {c["id"] for c in Registry().cases}
    for p in T.load()["projects"]:
        assert set(p["cases"]) <= cases, p["id"]


def test_delay_rules():
    d = lambda **k: T.derive(dict(BASE, **k), 2026)
    assert d(status="done", completed_year=2024)["delay_years"] == 4                         # finished late
    assert d(status="done", completed_year=2019)["delay_years"] == 0                         # early counts as on time
    assert d(current_deadline=2030) == dict(delay_years=10, delay_basis="new deadline", overrun_pct=50.0, late=True)
    assert d(current_deadline=2023)["delay_years"] == 6 and d(current_deadline=2023)["delay_basis"] == "still open"   # passed: counted to today
    assert d()["delay_years"] == 6                                                          # no new deadline: counted to today
    assert d(status="shelved")["delay_years"] is None and d(status="failed")["late"] is False
    assert d(first_deadline=None)["delay_years"] is None
    assert T.derive(dict(BASE, first_deadline=2028), 2026)["delay_years"] == 0             # not yet due


def test_overrun_rules():
    d = lambda **k: T.derive(dict(BASE, **k), 2026)["overrun_pct"]
    assert d() == 50.0 and d(cost_cr_now=80) == -20.0
    assert d(cost_cr_now=None) is None and d(budget_cr_then=None) is None


def test_summary_by_hand():
    ps = [dict(BASE, id=str(i), **T.derive(dict(BASE, current_deadline=c), 2026)) for i, c in enumerate([2022, 2027, 2030])]
    s = T.summary(ps)
    assert s["n_late"] == 3 and s["median_delay_late"] == 7 and s["overrun_cr"] == 150 and s["overrun_pct"] == 50.0


def test_known_projects():
    by = {p["id"]: p for p in T.export()["projects"]}
    assert by["suburban_rail"]["delay_years"] == 4                       # 2026 -> March 2030
    assert by["steel_flyover"]["status"] == "shelved" and by["steel_flyover"]["delay_years"] is None
    assert round(by["yettinahole"]["overrun_pct"]) == 179                 # Rs 8,323.50 -> 23,251.66 crore (CAG)
    assert by["civic_elections"]["delay_years"] == 6                     # council lapsed September 2020
