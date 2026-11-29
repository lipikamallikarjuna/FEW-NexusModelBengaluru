"""Write registry/*.json and cities/bengaluru/*.json from the authoring files.

Core files (topics, methods, cases, bengaluru) plus every batch in authoring/batches/ (one file per research batch).
Contributions accepted by authoring/ingest.py live in registry/contrib/ and are merged at load time, not here.
Run: python3 authoring/build.py"""
import glob, importlib.util, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from topics import TOPICS
from methods import METHODS
from cases import CASES
from bengaluru import CITY, PARAMETERS, CAPABILITIES
from budgets import BUDGET_LINES, VARIANCE

def slug(s):
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")[:60]

def seed_evidence():
    """Evidence entries carried over from the v0.1 site library."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "seed_library.json")
    if not os.path.exists(path): return []
    TYPE_MAP = {"news": "news", "report": "report", "dataset": "dataset", "paper": "paper", "policy": "policy_document", "law": "law", "lecture": "lecture", "website": "website"}
    out = []
    for e in json.load(open(path))["evidence"]:
        d = dict(id=slug(e["title"]), title=e["title"], authors=e.get("authors", ""), year=e.get("year", ""), type=TYPE_MAP.get(e.get("type", "report"), "report"),
                 place=e.get("place", ""), numbers=e.get("numbers", ""), notes=e.get("notes", ""), evidence_grade="news" if e.get("type") == "news" else "descriptive",
                 batch="2026-v0.1-site")
        if e.get("url", "").startswith("https://"): d["url"] = e["url"]
        out.append(d)
    return out

def batches():
    mods = []
    for f in sorted(glob.glob(os.path.join(HERE, "batches", "b*.py"))):
        spec = importlib.util.spec_from_file_location(os.path.basename(f)[:-3], f)
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); mods.append(m)
    return mods

def write(rel, data):
    p = os.path.join(ROOT, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f: json.dump(data, f, ensure_ascii=False, indent=1)
    return len(data) if isinstance(data, list) else 1

if __name__ == "__main__":
    methods, cases, evidence, factors, practices = list(METHODS), list(CASES), seed_evidence(), [], []
    projects, playbooks, traditions = [], [], []
    params, blines = [dict(p) for p in PARAMETERS], list(BUDGET_LINES)
    batch_ids, extra_files = [], {}
    for b in batches():
        batch_ids.append(b.BATCH)
        methods += getattr(b, "METHODS", []); cases += getattr(b, "CASES", []); evidence += getattr(b, "EVIDENCE", [])
        factors += getattr(b, "FACTORS", []); practices += getattr(b, "PRACTICES", []); blines += getattr(b, "BUDGET_LINES", [])
        params += getattr(b, "NEW_PARAMETERS", [])
        projects += getattr(b, "PROJECTS", []); playbooks += getattr(b, "PLAYBOOKS", []); traditions += getattr(b, "TRADITIONS", [])
        for pid, upd in getattr(b, "PLAYBOOK_UPDATES", {}).items():
            next(x for x in playbooks if x["id"] == pid).update(upd)
        for (mod, pid), upd in getattr(b, "PARAM_UPDATES", {}).items():  # keep the old value in history
            p = next(x for x in params if x["module"] == mod and x["id"] == pid)
            p.setdefault("history", []).append(dict(value=p["value"], date="initial", status=p["status"], source=p.get("source", "")))
            p.update(upd); p["last_updated"] = b.BATCH
        for fid, upd in getattr(b, "FACTOR_UPDATES", {}).items():  # keep the old value in history
            f = next(x for x in factors if x["id"] == fid)
            old = {k: f.get(k) for k in ("value", "status", "evidence_id", "notes")}
            f.update(upd); f["notes"] = (f.get("notes", "") + f" [was {old['value']} ({old['status']}, {old['evidence_id'] or 'no source'}) before {b.BATCH}]").strip()
        for rel, data in getattr(b, "EXTRA_FILES", {}).items():
            extra_files[rel] = data
        for mid, upd in getattr(b, "METHOD_UPDATES", {}).items():
            m = next(x for x in methods if x["id"] == mid)
            if isinstance(upd, list): m["topics"] = m["topics"] + [t for t in upd if t not in m["topics"]]   # add topics
            else: m.update(upd)
        for cid, upd in getattr(b, "CASE_UPDATES", {}).items():
            c = next(x for x in cases if x["id"] == cid); c.update(upd); c["batch"] = b.BATCH
    n = dict(topics=write("registry/topics.json", TOPICS), methods=write("registry/methods.json", methods),
             cases=write("registry/cases.json", cases), evidence=write("registry/evidence.json", evidence),
             factors=write("registry/factors.json", factors), practices=write("registry/practices.json", practices),
             projects=write("cities/bengaluru/projects.json", projects), playbooks=write("registry/playbooks.json", playbooks),
             traditions=write("registry/traditions.json", traditions),
             capabilities=write("registry/capabilities.json", [dict(id=k, description=v[1]) for k, v in CAPABILITIES.items()]),
             city=write("cities/bengaluru/city.json", CITY), parameters=write("cities/bengaluru/parameters.json", params),
             budget_lines=write("cities/bengaluru/budget_lines.json", blines), budget_variance=write("cities/bengaluru/budget_variance.json", VARIANCE))
    for rel, data in extra_files.items(): n[rel] = write(rel, data)
    write("registry/build_info.json", dict(batches=batch_ids, counts=n))
    print(n, "batches:", batch_ids)
