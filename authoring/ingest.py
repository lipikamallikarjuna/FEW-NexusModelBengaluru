"""Contribution pipeline: drop files in contrib/inbox/, run this, and accepted records join the registry.

File names say what they contain:  <entity>__<anything>.csv  or  .json
  entity = cases | methods | practices | evidence | observations | budget_lines
Templates with every column are in contrib/templates/.

For each file: rows are converted, validated against the schemas and against the current registry (topics, evidence ids,
capabilities, parameters); accepted rows are merged into registry/contrib/*.json (or the city's contrib files);
rejected rows and their errors go to contrib/rejected/; the file moves to contrib/processed/<stamp>/;
every accepted change is appended to CHANGELOG.jsonl and registry/VERSION is bumped.
Observations update a parameter's value, set its status to 'sourced' and keep the old value in its history.

Run: python3 authoring/ingest.py [--dry-run] [--contributor NAME]"""
import argparse, csv, datetime as dt, json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT); sys.path.insert(0, HERE)
from engine.registry import Registry, schema
from contexts import P as CONTEXT_PRESETS, KEYS as CONTEXT_KEYS

LIST = lambda s: [x.strip() for x in str(s or "").replace(",", ";").split(";") if x.strip()]
BOOL = lambda s: str(s).strip().lower() in ("1", "true", "yes", "y")
NUM = lambda s: float(s) if str(s).strip() not in ("", "None") else None
ENTITY = {"cases": ("case", "registry/contrib/cases.json"), "methods": ("method", "registry/contrib/methods.json"),
          "practices": ("practice", "registry/contrib/practices.json"), "evidence": ("evidence", "registry/contrib/evidence.json"),
          "budget_lines": ("budget_line", "cities/{city}/contrib_budget_lines.json"), "observations": ("parameter", "cities/{city}/contrib_parameters.json")}


def _context(row):
    if row.get("context_place"):
        return dict(zip(CONTEXT_KEYS, CONTEXT_PRESETS[row["context_place"].strip()]))
    c = {}
    for k in CONTEXT_KEYS:
        v = row.get(k, "")
        if v != "": c[k] = int(v) if str(v).isdigit() else v
    return c


def to_case(r, batch):
    return {k: v for k, v in dict(
        id=r["id"], title=r["title"], place=dict(city=r["city"], country=r["country"], level=r.get("level") or "city"), period=r.get("period", ""),
        topics=LIST(r["topics"]), intervention_type=r["intervention_type"], description=r["description"],
        outcome=dict(status=r["status"], summary=r["summary"], metrics=[]), context=_context(r), preconditions=LIST(r.get("preconditions")),
        mechanism=r.get("mechanism", ""), lessons=r.get("lessons", ""), cost_class=r.get("cost_class") or "medium", levers=[],
        evidence_grade=r.get("evidence_grade") or "descriptive", sources=LIST(r.get("sources")), verification=r.get("verification") or "to_verify",
        evidence_ids=LIST(r.get("evidence_ids")), batch=batch).items()}


def to_method(r, batch):
    return dict(id=r["id"], name=r["name"], family=r["family"], kind=r["kind"], origin=r.get("origin", ""), description=r["description"],
                topics=LIST(r["topics"]), maturity=r.get("maturity") or "established", twin_status=r.get("twin_status") or "catalogued",
                access=r.get("access", ""), scale=r.get("scale", ""), verification=r.get("verification") or "to_verify", evidence_ids=LIST(r.get("evidence_ids")), batch=batch)


def to_practice(r, batch):
    eff = []
    for e in LIST(r.get("effects")):  # parameter:op:value
        p, o, v = e.split(":"); eff.append(dict(parameter=p, op=o, value=float(v)))
    return dict(id=r["id"], name=r["name"], domain=r["domain"], description=r["description"], effects=eff, cost=r["cost"], needs=LIST(r.get("needs")),
                who_can=r.get("who_can", ""), caveat=r.get("caveat", ""), traditional=BOOL(r.get("traditional")), topics=LIST(r.get("topics")) or ["household_action"],
                evidence_ids=LIST(r.get("evidence_ids")), verification=r.get("verification") or "to_verify", batch=batch)


def to_evidence(r, batch):
    d = dict(id=r["id"], title=r["title"], authors=r.get("authors", ""), year=r.get("year", ""), type=r["type"], peer_reviewed=BOOL(r.get("peer_reviewed")),
             evidence_grade=r.get("evidence_grade") or "descriptive", key_points=r.get("key_points", ""), use_note=r.get("use_note", ""),
             topics=LIST(r.get("topics")), place=r.get("place", ""), numbers=r.get("numbers", ""), batch=batch)
    for k in ("url", "doi", "local_file", "notes"):
        if r.get(k): d[k] = r[k]
    return d


def to_budget_line(r, batch):
    d = dict(id=r["id"], year=r["year"], body=r["body"], head=r["head"], amount_crore=float(r["amount_crore"]), topics=LIST(r["topics"]),
             level=r.get("level") or "line_item", basis=r.get("basis") or "BE", status=r.get("status") or "sourced", source=r.get("source", ""))
    if r.get("kind"): d["kind"] = r["kind"]
    return d


CONVERT = dict(cases=to_case, methods=to_method, practices=to_practice, evidence=to_evidence, budget_lines=to_budget_line)


def read_rows(path):
    if path.endswith(".json"):
        data = json.load(open(path, encoding="utf-8")); return data if isinstance(data, list) else [data]
    with open(path, newline="", encoding="utf-8-sig") as f:
        return [{k.strip(): (v or "").strip() for k, v in row.items() if k} for row in csv.DictReader(f)]


def _load(path, default):
    return json.load(open(path, encoding="utf-8")) if os.path.exists(path) else default


def _save(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def _refcheck(reg, kind, obj, pending_evidence):
    errs = []
    ev = set(reg.evidence_by_id()) | pending_evidence
    for t in obj.get("topics", []):
        if t not in reg.topic_ids: errs.append(f"unknown topic {t}")
    for e in obj.get("evidence_ids", []):
        if e not in ev: errs.append(f"unknown evidence {e} (add it in an evidence__ file first or in the same run)")
    if kind == "case":
        for p in obj.get("preconditions", []):
            if p not in reg.city["capabilities"]: errs.append(f"unknown capability {p}")
        if len(obj["context"]) < len(CONTEXT_KEYS): errs.append("context incomplete: give context_place or all ten context columns")
    if kind == "practice":
        hp = set(reg.params("household"))
        for e in obj["effects"]:
            if e["parameter"] not in hp: errs.append(f"unknown household parameter {e['parameter']}")
    if kind == "budget_line" and obj.get("source") and obj["source"] not in ev: errs.append(f"unknown evidence {obj['source']}")
    return errs


def run(root=ROOT, city="bengaluru", contributor="unknown", dry=False, now=None):
    now = now or dt.datetime.now().strftime("%Y-%m-%dT%H%M%S")
    inbox = os.path.join(root, "contrib", "inbox")
    files = sorted(f for f in os.listdir(inbox) if f.endswith((".csv", ".json"))) if os.path.isdir(inbox) else []
    # evidence first so other files in the same run can cite it
    files.sort(key=lambda f: 0 if f.startswith("evidence__") else 1)
    reg = Registry(city, root=root)
    report, log, pending_ev = [], [], set()
    for fn in files:
        ent = fn.split("__")[0]
        if ent not in ENTITY:
            report.append(dict(file=fn, error=f"unknown entity prefix '{ent}'")); continue
        kind, target = ENTITY[ent]; target = os.path.join(root, target.format(city=city))
        store = _load(target, []); idx = {x["id"] if kind != "parameter" else (x["module"], x["id"]): i for i, x in enumerate(store)}
        acc, rej = 0, []
        v = schema(kind)
        for n, r in enumerate(read_rows(os.path.join(inbox, fn)), 1):
            try:
                if ent == "observations":
                    base = dict(next(p for p in reg.parameters if p["module"] == r["module"] and p["id"] == r["parameter"]))
                    hist = list(base.get("history", [])) + [dict(value=base["value"], date=base.get("last_updated", "initial"), status=base["status"], source=base.get("source", ""))]
                    obj = dict(base, value=float(r["value"]), status="sourced", source=r["source"], last_updated=r.get("date") or now[:10], history=hist)
                    for k in ("low", "high"):
                        if NUM(r.get(k)) is not None: obj[k] = NUM(r[k])
                    key = (obj["module"], obj["id"])
                else:
                    obj = r if fn.endswith(".json") else CONVERT[ent](r, f"contrib-{now[:10]}")
                    key = obj["id"]
                errs = [e.message for e in v.iter_errors(obj)] + _refcheck(reg, kind, obj, pending_ev)
            except StopIteration:
                errs, obj, key = [f"no parameter {r.get('module')}.{r.get('parameter')}"], r, None
            except Exception as e:  # malformed row
                errs, obj, key = [f"{type(e).__name__}: {e}"], r, None
            if errs:
                rej.append(dict(row=n, errors=errs, data=r)); continue
            action = "update" if key in idx or (kind == "parameter") else "add"
            if key in idx: store[idx[key]] = obj
            else: idx[key] = len(store); store.append(obj)
            if kind == "evidence": pending_ev.add(obj["id"])
            acc += 1
            log.append(dict(time=now, entity=kind, id=obj["id"], action=action, file=fn, contributor=r.get("contributor") or contributor))
        if not dry:
            if acc: _save(target, store)
            if rej: _save(os.path.join(root, "contrib", "rejected", f"{now}_{fn}.json"), rej)
            dest = os.path.join(root, "contrib", "processed", now); os.makedirs(dest, exist_ok=True)
            shutil.move(os.path.join(inbox, fn), os.path.join(dest, fn))
        report.append(dict(file=fn, accepted=acc, rejected=len(rej), first_errors=[x["errors"] for x in rej[:3]]))
    if log and not dry:
        with open(os.path.join(root, "CHANGELOG.jsonl"), "a", encoding="utf-8") as f:
            for e in log: f.write(json.dumps(e, ensure_ascii=False) + "\n")
        vp = os.path.join(root, "registry", "VERSION")
        major, minor, patch = (open(vp).read().strip() if os.path.exists(vp) else "0.2.0").split(".")
        open(vp, "w").write(f"{major}.{int(minor) + 1}.0")
        problems = Registry(city, root=root).validate()
        report.append(dict(post_ingest_validation_problems=len(problems), sample=problems[:5]))
    return report


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--dry-run", action="store_true"); a.add_argument("--contributor", default="unknown")
    args = a.parse_args()
    for r in run(contributor=args.contributor, dry=args.dry_run): print(r)
