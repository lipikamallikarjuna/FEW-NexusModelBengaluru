"""Load registries and city configuration, merge accepted contributions, validate against the JSON Schemas, check cross-references."""
import glob, json, os
from jsonschema import Draft202012Validator

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENTITY_FILES = {"topic": "topics", "method": "methods", "case": "cases", "evidence": "evidence", "factor": "factors", "practice": "practices"}

def _load(*parts, default=None, root=None):
    p = os.path.join(root or ROOT, *parts)
    if default is not None and not os.path.exists(p): return default
    with open(p, encoding="utf-8") as f:
        return json.load(f)

def schema(name):
    return Draft202012Validator(_load("schema", f"{name}.schema.json"))

def _key(x):
    return (x["module"], x["id"]) if "module" in x and "unit" in x else x["id"]

def _merge(core, extra):
    """Contributions override core entries with the same id (the override is recorded in the changelog by ingest)."""
    idx = {_key(x): i for i, x in enumerate(core)}
    out = list(core)
    for x in extra:
        if _key(x) in idx: out[idx[_key(x)]] = x
        else: idx[_key(x)] = len(out); out.append(x)
    return out

class Registry:
    def __init__(self, city="bengaluru", root=None):
        self.root = root or ROOT
        L = lambda *a, **k: _load(*a, root=self.root, **k)
        for ent, fname in ENTITY_FILES.items():
            setattr(self, fname, _merge(L("registry", f"{fname}.json", default=[]), L("registry", "contrib", f"{fname}.json", default=[])))
        self.city = L("cities", city, "city.json")
        self.parameters = _merge(L("cities", city, "parameters.json"), L("cities", city, "contrib_parameters.json", default=[]))
        self.budget_lines = _merge(L("cities", city, "budget_lines.json", default=[]), L("cities", city, "contrib_budget_lines.json", default=[]))
        self.budget_variance = L("cities", city, "budget_variance.json", default=[])
        self.budget_function_variance = L("cities", city, "budget_function_variance.json", default=[])
        self.leads = L("registry", "leads.json", default=[])
        self.playbooks = _merge(L("registry", "playbooks.json", default=[]), L("registry", "contrib", "playbooks.json", default=[]))
        self.traditions = _merge(L("registry", "traditions.json", default=[]), L("registry", "contrib", "traditions.json", default=[]))
        self.projects = _merge(L("cities", city, "projects.json", default=[]), L("cities", city, "contrib_projects.json", default=[]))
        self.capabilities = L("registry", "capabilities.json", default=[])
        self.topic_ids = {t["id"] for t in self.topics}

    def params(self, module):
        return {p["id"]: p["value"] for p in self.parameters if p["module"] == module}

    def param(self, module, pid):
        return next(p for p in self.parameters if p["module"] == module and p["id"] == pid)

    def case(self, case_id):
        return next(c for c in self.cases if c["id"] == case_id)

    def evidence_by_id(self):
        return {e["id"]: e for e in self.evidence}

    def validate(self):
        """Return a list of problems; empty means everything validates."""
        errs = []
        groups = [("topic", self.topics), ("method", self.methods), ("case", self.cases), ("evidence", self.evidence),
                  ("factor", self.factors), ("practice", self.practices), ("parameter", self.parameters), ("budget_line", self.budget_lines),
                  ("project", self.projects), ("playbook", self.playbooks), ("tradition", self.traditions)]
        for name, items in groups:
            v = schema(name); ids = set()
            for it in items:
                for e in v.iter_errors(it): errs.append(f"{name} {it.get('id')}: {e.message}")
                key = (it.get("module"), it.get("id")) if name == "parameter" else it.get("id")
                if key in ids: errs.append(f"{name} {it.get('id')}: duplicate id")
                ids.add(key)
        for e in schema("city").iter_errors(self.city): errs.append(f"city: {e.message}")
        ev = set(self.evidence_by_id())
        caps = set(self.city["capabilities"])
        param_keys = {(p["module"], p["id"]) for p in self.parameters}
        for t in self.topics:
            for l in t.get("links", []):
                if l not in self.topic_ids: errs.append(f"topic {t['id']}: unknown link {l}")
        for kind, items in (("method", self.methods), ("case", self.cases), ("practice", self.practices)):
            for m in items:
                for t in m.get("topics", []):
                    if t not in self.topic_ids: errs.append(f"{kind} {m['id']}: unknown topic {t}")
                for e in m.get("evidence_ids", []):
                    if e not in ev: errs.append(f"{kind} {m['id']}: unknown evidence {e}")
        for c in self.cases:
            for p in c.get("preconditions", []):
                if p not in caps: errs.append(f"case {c['id']}: precondition '{p}' not in city capability list")
            for lv in c.get("levers", []):
                if (lv["module"], lv["parameter"]) not in param_keys: errs.append(f"case {c['id']}: lever {lv['module']}.{lv['parameter']} has no city parameter")
        for pr in self.practices:
            for e in pr["effects"]:
                if ("household", e["parameter"]) not in param_keys: errs.append(f"practice {pr['id']}: effect on unknown household parameter {e['parameter']}")
        case_ids, pb_ids, tr_ids, m_ids = {c["id"] for c in self.cases}, {p["id"] for p in self.playbooks}, {t["id"] for t in self.traditions}, {m["id"] for m in self.methods}
        for kind, items in (("project", self.projects), ("playbook", self.playbooks), ("tradition", self.traditions)):
            for x in items:
                for t in x.get("topics", []):
                    if t not in self.topic_ids: errs.append(f"{kind} {x['id']}: unknown topic {t}")
                for e in x.get("evidence_ids", []):
                    if e not in ev: errs.append(f"{kind} {x['id']}: unknown evidence {e}")
                for c in x.get("related_cases", []) + x.get("examples", []):
                    if c not in case_ids: errs.append(f"{kind} {x['id']}: unknown case {c}")
                for p in x.get("related_playbooks", []):
                    if p not in pb_ids: errs.append(f"{kind} {x['id']}: unknown playbook {p}")
                for t in x.get("traditions", []):
                    if t not in tr_ids: errs.append(f"{kind} {x['id']}: unknown tradition {t}")
                for m in x.get("methods", []):
                    if m not in m_ids: errs.append(f"{kind} {x['id']}: unknown method {m}")
        for f in self.factors:
            if f.get("evidence_id") and f["evidence_id"] not in ev: errs.append(f"factor {f['id']}: unknown evidence {f['evidence_id']}")
        for b in self.budget_lines:
            if b.get("source") and b["source"] not in ev: errs.append(f"budget_line {b['id']}: unknown evidence {b['source']}")
            for t in b["topics"]:
                if t not in self.topic_ids: errs.append(f"budget_line {b['id']}: unknown topic {t}")
        return errs
