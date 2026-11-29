"""Transferability scoring: how promising is a case from elsewhere for a target city?

promise = 100 x similarity x (0.5 + 0.5 x readiness) x outcome_weight x evidence_weight

- similarity: weighted match of context variables (0-1); weights depend on the intervention type
- readiness: share of the case's preconditions the target city already has (present=1, partial=0.5, absent=0)
- outcome_weight: worked counts more than mixed, mixed more than failed
- evidence_weight: stronger designs (RCT, quasi-experimental) count more than news reports
A failed or abandoned case from a similar context is returned as a WARNING, not a recommendation.
All weights are explicit and editable, so the score can be audited and recalibrated against known transfers."""

ORDINAL = {"density": 4, "governance_capacity": 4, "informality": 4, "fiscal_capacity": 4,
           "decentralisation": 4, "water_stress": 4, "civic_participation": 4}
LEVELS = {"income_level": ["low", "lower_middle", "upper_middle", "high"],
          "city_size": ["small", "medium", "large", "mega"]}
CLIMATE_GROUPS = [{"tropical_wet", "tropical_savanna"}, {"arid", "semi_arid"},
                  {"temperate_oceanic", "continental", "humid_subtropical", "mediterranean"}]
BASE_W = {k: 1.0 for k in list(ORDINAL) + list(LEVELS) + ["climate"]}
TYPE_W = {  # extra weight on the context variables that matter most for each kind of intervention
    "pricing": {"governance_capacity": 2, "income_level": 1.5}, "regulation": {"governance_capacity": 2.5, "informality": 1.5},
    "institution": {"civic_participation": 2, "decentralisation": 1.5}, "community": {"civic_participation": 2},
    "infrastructure": {"fiscal_capacity": 2, "density": 1.5}, "technology": {"fiscal_capacity": 2, "income_level": 1.5},
    "market": {"governance_capacity": 1.5, "fiscal_capacity": 1.5}, "subsidy": {"fiscal_capacity": 2},
    "programme": {"governance_capacity": 1.5, "informality": 1.5}, "traditional_practice": {"climate": 2.5, "civic_participation": 1.5},
    "policy": {"governance_capacity": 1.5}, "data_platform": {"governance_capacity": 1.5},
}
TOPIC_W = {"water_supply": {"water_stress": 2, "climate": 1.5}, "groundwater_lakes": {"water_stress": 2, "climate": 2},
           "flooding_drainage": {"climate": 2, "density": 1.5}, "transport_traffic": {"density": 2, "city_size": 1.5},
           "heat_greening": {"climate": 2.5}, "farmer_welfare": {"climate": 1.5, "income_level": 1.5}}
OUTCOME_W = {"worked": 1.0, "revived": 0.85, "mixed": 0.6, "ongoing": 0.5, "new": 0.5, "abandoned": 0.3, "failed": 0.2}
EVIDENCE_W = {"rct": 1.0, "quasi_experimental": 0.9, "before_after": 0.75, "modelled": 0.6, "descriptive": 0.55,
              "expert_opinion": 0.45, "news": 0.4}
CAP_SCORE = {"present": 1.0, "partial": 0.5, "absent": 0.0, "unknown": 0.5}


def _sim_one(k, a, b):
    if a is None or b is None:
        return None
    if k in ORDINAL:
        return 1 - abs(a - b) / ORDINAL[k]
    if k in LEVELS:
        L = LEVELS[k]; return 1 - abs(L.index(a) - L.index(b)) / (len(L) - 1)
    if k == "climate":
        if a == b: return 1.0
        return 0.7 if any(a in g and b in g for g in CLIMATE_GROUPS) else 0.3
    return None


def similarity(case, city):
    w = dict(BASE_W)
    for k, v in TYPE_W.get(case["intervention_type"], {}).items(): w[k] = max(w[k], v)
    for t in case["topics"]:
        for k, v in TOPIC_W.get(t, {}).items(): w[k] = max(w[k], v)
    num = den = 0.0; diffs = []
    for k, wk in w.items():
        s = _sim_one(k, case["context"].get(k), city["context"].get(k))
        if s is None: continue
        num += wk * s; den += wk
        if s < 0.75: diffs.append((wk * (1 - s), k, case["context"][k], city["context"][k]))
    diffs.sort(reverse=True)
    return (num / den if den else 0.0), [f"{k}: {a} there vs {b} here" for _, k, a, b in diffs[:3]]


def readiness(case, city):
    pre = case.get("preconditions", [])
    if not pre: return 1.0, []
    caps = city["capabilities"]
    gaps = [p for p in pre if caps.get(p, "unknown") != "present"]
    return sum(CAP_SCORE[caps.get(p, "unknown")] for p in pre) / len(pre), [f"{p} ({caps.get(p, 'unknown')})" for p in gaps]


def score(case, city):
    sim, diffs = similarity(case, city)
    ready, gaps = readiness(case, city)
    ow, ew = OUTCOME_W[case["outcome"]["status"]], EVIDENCE_W[case["evidence_grade"]]
    promise = 100 * sim * (0.5 + 0.5 * ready) * ow * ew
    warning = case["outcome"]["status"] in ("failed", "abandoned") and sim >= 0.7
    return dict(case=case["id"], title=case["title"], place=f"{case['place']['city']}, {case['place']['country']}",
                status=case["outcome"]["status"], promise=round(promise, 1), similarity=round(sim, 2),
                readiness=round(ready, 2), evidence=case["evidence_grade"], verification=case["verification"],
                key_differences=diffs, missing_preconditions=gaps, warning=warning,
                lesson=case.get("lessons", ""))


def rank(cases, city, topic=None, include_home=False):
    """Rank cases for a city, optionally for one topic. Cases from the city itself are listed separately."""
    out = []
    for c in cases:
        if topic and topic not in c["topics"]: continue
        if not include_home and c["place"]["city"].lower() == city["name"].lower():
            continue
        out.append(score(c, city))
    recs = sorted([r for r in out if not r["warning"]], key=lambda r: -r["promise"])
    warns = sorted([r for r in out if r["warning"]], key=lambda r: -r["similarity"])
    return recs, warns


def local(cases, city):
    """The city's own track record: what it has already tried, and how it went."""
    name = city["name"].lower()
    return [dict(case=c["id"], title=c["title"], status=c["outcome"]["status"], summary=c["outcome"]["summary"],
                 lesson=c.get("lessons", "")) for c in cases if c["place"]["city"].lower() == name]
