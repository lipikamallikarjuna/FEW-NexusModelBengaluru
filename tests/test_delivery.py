"""'What it takes' (delivery) blocks on every guide, and cost per unit on the Promises projects."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PB = json.load(open(os.path.join(ROOT, "registry/playbooks.json"), encoding="utf-8"))
EV = {e["id"] for e in json.load(open(os.path.join(ROOT, "registry/evidence.json"), encoding="utf-8"))}
TL = json.load(open(os.path.join(ROOT, "cities/bengaluru/data/projects_timeline.json"), encoding="utf-8"))
STATUSES = {"sourced", "derived", "assumption", "to verify"}


def _sourced(x):
    assert x["status"] in STATUSES, x
    if x["status"] in ("sourced", "to verify"):
        assert x.get("source") in EV, x          # a sourced number names a source in the library
    if x.get("source"):
        assert x["source"] in EV, x


def test_every_guide_has_delivery():
    assert len(PB) >= 72
    for p in PB:
        d = p.get("delivery"); assert d, p["id"]
        assert len(d["stages"]) >= 3 and all(0 <= s["months"][0] <= s["months"][1] for s in d["stages"]), p["id"]
        assert d["contract"]["model"] and d["contract"]["who_pays"], p["id"]
        assert d["resources"] and d["labour"]["text"] and d["risks"] and d["watch"], p["id"]


def test_cost_shares_add_up_and_carry_status():
    for p in PB:
        d = p["delivery"]
        assert abs(sum(b["share"] for b in d["build_up"]) - 100) < 1, p["id"]
        for b in d["build_up"]: _sourced(b)
        for r in d["resources"]: _sourced(r)
        for c in d["compare"]: _sourced(c)
        _sourced(d["labour"]); _sourced(d["wage"])


def test_works_carry_overheads_profit_and_gst():
    w = next(p for p in PB if p["id"] == "road_maintenance_performance")["delivery"]
    parts = {b["part"]: b for b in w["build_up"]}
    assert parts["Contractor's profit"]["source"] == "morth_sdb_2019" and parts["GST on the contract"]["lo"] == 18
    # direct 100 -> overheads 12.5 -> profit 10% of 112.5 -> GST 18% of 123.75 -> design 3.5% and contingency 4% of 123.75
    direct = sum(b["share"] for b in w["build_up"] if b["group"] == "direct")
    assert abs(direct - 100 / (123.75 * 1.18 + 123.75 * 0.075) * 100) < 0.5


def test_unit_costs_on_promises():
    ps = {p["id"]: p for p in TL["projects"]}
    assert abs(ps["white_topping"]["unit_cost"]["per_unit_cr"] - 986.64 / 94.5) < 1e-3
    assert abs(ps["metro_phase_2"]["unit_cost"]["per_unit_cr"] - 40425 / 75.06) < 1e-3
    n = 0
    for p in ps.values():
        u = p.get("unit_cost")
        if not u: continue
        n += 1
        for c in u["compare"]: _sourced(c)
    assert n >= 12
