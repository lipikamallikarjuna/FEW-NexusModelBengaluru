"""Project timeline: Bengaluru's big projects and schemes, planned against actual.

Reads cities/bengaluru/data/projects_timeline.json (written by authoring/batches/b2026_12_09_project_timeline.py) and works out,
for each project, how late it is and how far its cost has grown. The same rules run in the browser (site/js/models.js
`timelineDerive`), kept equal by tests/test_site_models.mjs.

Rules (kept deliberately simple so anyone can check them by hand):
  delay_years   only when a first deadline is known and the project was not dropped (shelved or failed):
                  finished             -> year finished - first deadline
                  not finished         -> max(current deadline, this year) - first deadline   (current deadline falls back to the first)
                Whole calendar years; months are ignored. A delay never goes below 0 (early is shown as 0).
                `delay_basis` says which case applied: "finished", "new deadline" (a later deadline not yet reached) or "still open"
                (unfinished with no later deadline, or one that falls this year: a minimum that grows every year).
  overrun_pct   (cost now / budget then - 1) x 100, only when both are known. Rupees of the day, not adjusted for inflation.
  late          delay_years > 0.
"""
import json, os
from statistics import median

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "cities", "bengaluru", "data", "projects_timeline.json")

STATUSES = ("done", "ongoing", "delayed", "stalled", "revived", "shelved", "failed")
SECTORS = ("water", "floods_lakes", "waste", "energy", "transport", "food", "housing_buildings", "governance")
DROPPED = ("shelved", "failed")


def derive(p, as_of_year):
    """Return {delay_years, delay_basis, overrun_pct, late} for one project (a dict with the raw fields)."""
    fd, st = p.get("first_deadline"), p["status"]
    delay, basis = None, None
    if fd is not None and st not in DROPPED:
        if p.get("completed_year") is not None:
            delay, basis = p["completed_year"] - fd, "finished"
        else:
            cur = p.get("current_deadline")
            end = max(cur if cur is not None else fd, as_of_year)
            delay = end - fd
            basis = "new deadline" if cur is not None and cur > as_of_year and cur != fd else "still open"
        delay = max(0, delay)
    b, c = p.get("budget_cr_then"), p.get("cost_cr_now")
    over = round((c / b - 1) * 100, 1) if b and c is not None else None
    return dict(delay_years=delay, delay_basis=basis, overrun_pct=over, late=bool(delay and delay > 0))


def summary(projects):
    """Headline numbers: how many are late, the median delay of the late ones, and the overrun where both costs are known."""
    late = [p for p in projects if p["late"]]
    both = [p for p in projects if p["overrun_pct"] is not None]
    then, now = sum(p["budget_cr_then"] for p in both), sum(p["cost_cr_now"] for p in both)
    return dict(n=len(projects), n_with_deadline=sum(p["delay_years"] is not None for p in projects), n_late=len(late),
                median_delay_late=median([p["delay_years"] for p in late]) if late else None,
                max_delay=max((p["delay_years"] for p in late), default=None),
                n_costed=len(both), budget_then_cr=round(then, 1), cost_now_cr=round(now, 1), overrun_cr=round(now - then, 1),
                overrun_pct=round((now / then - 1) * 100, 1) if then else None,
                by_status={s: sum(p["status"] == s for p in projects) for s in STATUSES},
                n_dropped=sum(p["status"] in DROPPED for p in projects))


def load(path=PATH):
    return json.load(open(path, encoding="utf-8"))


def export(data=None):
    """The dataset with derived fields recomputed, plus the headline summary (what the website reads)."""
    data = data or load()
    y = int(str(data["as_of"])[:4])
    ps = [dict(p, **derive(p, y)) for p in data["projects"]]
    return dict(data, projects=ps, summary=summary(ps))


def check(data=None, evidence_ids=None):
    """Problems with the dataset: unknown sector or status, missing sources, numbers without a source, stale derived fields."""
    data = data or load(); errs = []; y = int(str(data["as_of"])[:4]); seen = set()
    for p in data["projects"]:
        i = p["id"]
        if i in seen: errs.append(f"{i}: duplicate id")
        seen.add(i)
        if p["sector"] not in SECTORS: errs.append(f"{i}: unknown sector {p['sector']}")
        if p["status"] not in STATUSES: errs.append(f"{i}: unknown status {p['status']}")
        if not p.get("sources"): errs.append(f"{i}: no sources")
        if evidence_ids is not None:
            errs += [f"{i}: unknown source {s}" for s in p.get("sources", []) if s not in evidence_ids]
        for k in ("announced_year", "budget_cr_then", "first_deadline", "current_deadline", "completed_year", "cost_cr_now"):
            skip = p.get("to_find", []) + p.get("not_applicable", []) + ["completed_year"]
            if p.get(k) is None and k not in skip and not (k == "current_deadline" and p["status"] in DROPPED + ("done",)):
                errs.append(f"{i}: {k} is empty but not listed in to_find")
        if p["status"] == "done" and p.get("completed_year") is None: errs.append(f"{i}: done but no completed_year")
        d = derive(p, y)
        for k in ("delay_years", "overrun_pct"):
            if p.get(k) != d[k]: errs.append(f"{i}: stored {k} {p.get(k)} != derived {d[k]}")
    return errs
