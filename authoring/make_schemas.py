"""Generate JSON Schemas (draft 2020-12) for every entity in the city twin."""
import json, os
OUT = os.path.join(os.path.dirname(__file__), "..", "schema")

ID = {"type": "string", "pattern": "^[a-z0-9][a-z0-9_.-]*$"}
STR = {"type": "string", "minLength": 1}
TOPIC_IDS = {"type": "array", "items": ID, "minItems": 1, "uniqueItems": True}
VERIFY = {"enum": ["verified", "to_verify"], "description": "verified = checked against a primary or strong secondary source"}
GRADE = {"enum": ["rct", "quasi_experimental", "before_after", "modelled", "descriptive", "news", "expert_opinion"],
         "description": "Strength of evidence for the outcome claim"}

# Context: the variables used to score transferability between places. Ordinal 1-5 unless stated.
CONTEXT = {
    "type": "object", "additionalProperties": False,
    "properties": {
        "income_level": {"enum": ["low", "lower_middle", "upper_middle", "high"], "description": "World Bank class of the country"},
        "climate": {"enum": ["tropical_wet", "tropical_savanna", "arid", "semi_arid", "humid_subtropical", "mediterranean", "temperate_oceanic", "continental", "polar"]},
        "city_size": {"enum": ["small", "medium", "large", "mega"], "description": "<1 M, 1-5 M, 5-10 M, >10 M people"},
        "density": {"type": "integer", "minimum": 1, "maximum": 5},
        "governance_capacity": {"type": "integer", "minimum": 1, "maximum": 5, "description": "Implementation and enforcement capacity"},
        "informality": {"type": "integer", "minimum": 1, "maximum": 5, "description": "Share of informal housing, work and services"},
        "fiscal_capacity": {"type": "integer", "minimum": 1, "maximum": 5, "description": "Own revenue and borrowing ability of the implementing body"},
        "decentralisation": {"type": "integer", "minimum": 1, "maximum": 5, "description": "Authority of the local government over the sector"},
        "water_stress": {"type": "integer", "minimum": 1, "maximum": 5},
        "civic_participation": {"type": "integer", "minimum": 1, "maximum": 5},
    }}

schemas = {
 "topic": {"type": "object", "required": ["id", "name", "description", "indicators"], "additionalProperties": False,
   "properties": {"id": ID, "name": STR, "description": STR, "group": STR,
     "indicators": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["id", "name", "unit", "direction"], "additionalProperties": False,
        "properties": {"id": ID, "name": STR, "unit": STR, "direction": {"enum": ["lower_better", "higher_better", "target_band"]}}}},
     "links": {"type": "array", "items": ID, "description": "Topics this one strongly affects"},
     "sdg": {"type": "array", "items": {"type": "integer", "minimum": 1, "maximum": 17}}}},

 "method": {"type": "object", "required": ["id", "name", "family", "kind", "description", "topics", "maturity", "twin_status", "verification"], "additionalProperties": False,
   "properties": {"id": ID, "name": STR,
     "family": {"enum": ["engineering", "hydrology", "ecology", "statistics", "optimisation", "simulation", "systems", "economics", "finance",
                         "social_science", "participatory", "health", "spatial", "data_ai", "ethics_philosophy", "governance", "traditional_knowledge", "accounting_standards"]},
     "kind": {"enum": ["model", "method", "framework", "tool", "index", "standard", "practice"]},
     "origin": {"type": "string", "description": "Developer, author or tradition"},
     "description": STR, "topics": TOPIC_IDS, "scale": {"type": "string"}, "access": {"type": "string"},
     "maturity": {"enum": ["established", "emerging", "historical", "traditional"]},
     "twin_status": {"enum": ["in_twin", "to_couple", "catalogued"]},
     "use_in_city": {"type": "string"}, "verification": VERIFY,
     "evidence_ids": {"type": "array", "items": ID}, "batch": {"type": "string"}}},

 "case": {"type": "object", "required": ["id", "title", "place", "topics", "intervention_type", "description", "outcome", "context", "evidence_grade", "verification"], "additionalProperties": False,
   "properties": {"id": ID, "title": STR,
     "place": {"type": "object", "required": ["city", "country"], "properties": {"city": STR, "country": STR, "level": {"enum": ["city", "state", "national", "community", "regional"]}}, "additionalProperties": False},
     "period": {"type": "string"}, "topics": TOPIC_IDS,
     "intervention_type": {"enum": ["policy", "regulation", "pricing", "subsidy", "infrastructure", "technology", "programme", "institution", "community", "traditional_practice", "market", "data_platform"]},
     "description": STR,
     "outcome": {"type": "object", "required": ["status", "summary"], "additionalProperties": False,
       "properties": {"status": {"enum": ["worked", "mixed", "failed", "ongoing", "new", "revived", "abandoned"]}, "summary": STR,
                      "metrics": {"type": "array", "items": {"type": "object", "required": ["indicator", "change"], "properties": {"indicator": STR, "change": STR}}}}},
     "context": CONTEXT,
     "preconditions": {"type": "array", "items": ID, "description": "Capability ids the case relied on (see capabilities vocabulary)"},
     "mechanism": {"type": "string"}, "lessons": {"type": "string"},
     "cost_class": {"enum": ["low", "medium", "high", "very_high"]},
     "levers": {"type": "array", "items": {"type": "object", "required": ["module", "parameter", "value"], "additionalProperties": False,
        "properties": {"module": ID, "parameter": ID, "value": {"type": "number"}, "note": {"type": "string"}}}},
     "evidence_grade": GRADE, "sources": {"type": "array", "items": {"type": "string"}}, "verification": VERIFY,
     "evidence_ids": {"type": "array", "items": ID}, "batch": {"type": "string"}}},

 "evidence": {"type": "object", "required": ["id", "title", "type", "year"], "additionalProperties": False,
   "properties": {"id": ID, "title": STR, "authors": {"type": "string"}, "year": {"type": ["string", "integer"]},
     "type": {"enum": ["paper", "report", "dataset", "policy_document", "law", "news", "lecture", "book", "website"]},
     "url": {"type": "string", "pattern": "^https://"}, "doi": {"type": "string"}, "place": {"type": "string"},
     "topics": {"type": "array", "items": ID}, "numbers": {"type": "string"}, "local_file": {"type": "string"}, "notes": {"type": "string"},
     "evidence_grade": GRADE,
     "peer_reviewed": {"type": "boolean"}, "key_points": {"type": "string", "description": "Paraphrased, in our own words"},
     "use_note": {"type": "string", "description": "How (and whether) to use this source"}, "batch": {"type": "string"}}},

 "city": {"type": "object", "required": ["id", "name", "country", "context", "capabilities"], "additionalProperties": False,
   "properties": {"id": ID, "name": STR, "country": STR, "population_millions": {"type": "number"}, "area_km2": {"type": "number"},
     "context": CONTEXT,
     "capabilities": {"type": "object", "additionalProperties": {"enum": ["present", "partial", "absent", "unknown"]}},
     "priority_topics": {"type": "array", "items": ID}, "notes": {"type": "string"}}},

 "parameter": {"type": "object", "required": ["id", "module", "value", "unit", "status"], "additionalProperties": False,
   "properties": {"id": ID, "module": ID, "label": {"type": "string"}, "value": {"type": "number"}, "low": {"type": "number"}, "high": {"type": "number"},
     "unit": STR, "status": {"enum": ["sourced", "derived", "placeholder", "assumption"]},
     "source": {"type": "string", "description": "Evidence id or citation"}, "notes": {"type": "string"},
     "last_updated": {"type": "string"},
     "history": {"type": "array", "items": {"type": "object", "required": ["value", "date", "status"],
        "properties": {"value": {"type": "number"}, "date": STR, "status": STR, "source": {"type": "string"}, "contributor": {"type": "string"}}}}}},

 "practice": {"type": "object", "required": ["id", "name", "domain", "description", "effects", "cost", "verification"], "additionalProperties": False,
   "properties": {"id": ID, "name": STR, "description": STR,
     "domain": {"enum": ["food", "energy", "water", "waste", "mobility", "goods", "civic"]},
     "effects": {"type": "array", "items": {"type": "object", "required": ["parameter", "op", "value"], "additionalProperties": False,
        "properties": {"parameter": ID, "op": {"enum": ["set", "add", "scale"]}, "value": {"type": "number"}, "note": {"type": "string"}}},
        "description": "Changes to household-module parameters when a person adopts the practice (empty for civic actions)"},
     "cost": {"enum": ["saves_money", "no_cost", "small_cost", "large_cost"]},
     "needs": {"type": "array", "items": {"enum": ["time", "space", "home_ownership", "rooftop", "upfront_capital", "own_vehicle", "food_choice",
                                                    "physical_ability", "nearby_service", "reliable_supply", "safe_streets", "information"]}},
     "who_can": {"type": "string"}, "caveat": {"type": "string"},
     "traditional": {"type": "boolean"}, "topics": {"type": "array", "items": ID},
     "evidence_ids": {"type": "array", "items": ID}, "verification": VERIFY, "batch": {"type": "string"}}},

 "factor": {"type": "object", "required": ["id", "domain", "item", "value", "unit", "scope", "status"], "additionalProperties": False,
   "properties": {"id": ID, "domain": {"enum": ["food", "electricity", "cooking", "water", "mobility", "goods", "waste"]}, "item": STR,
     "value": {"type": "number"}, "unit": STR, "region": {"type": "string"},
     "scope": {"enum": ["farm_gate", "lifecycle", "direct_combustion", "grid_average", "tank_to_wheel", "per_passenger_km", "relative"]},
     "status": {"enum": ["sourced", "derived", "placeholder", "assumption"]}, "evidence_id": {"type": "string"}, "notes": {"type": "string"}}},

 "budget_line": {"type": "object", "required": ["id", "year", "body", "head", "amount_crore", "topics", "status"], "additionalProperties": False,
   "properties": {"id": ID, "year": STR, "body": STR, "head": STR, "amount_crore": {"type": "number"}, "kind": {"enum": ["revenue", "capital", "receipt"]},
     "topics": {"type": "array", "items": ID}, "status": {"enum": ["sourced", "derived", "placeholder"]}, "source": {"type": "string"},
     "level": {"enum": ["total", "function", "category", "line_item"]}, "basis": {"enum": ["BE", "RE", "actual"]}, "share_pct": {"type": "number"}}},
 "project": {"type": "object", "required": ["id", "name", "topics", "agency", "status", "description", "verification", "as_of"], "additionalProperties": False,
   "description": "A current or planned project in the city (what is being done now)",
   "properties": {"id": ID, "name": STR, "topics": TOPIC_IDS, "agency": STR, "place": {"type": "string"},
     "status": {"enum": ["proposed", "approved", "tendered", "under_construction", "partly_operational", "operational", "stalled", "cancelled", "completed"]},
     "start_year": {"type": ["integer", "null"]}, "end_year": {"type": ["integer", "null"], "description": "Expected or actual completion"},
     "cost_crore": {"type": ["number", "null"]}, "funding": {"type": "string"}, "description": STR, "progress": {"type": "string"},
     "concerns": {"type": "array", "items": STR}, "related_cases": {"type": "array", "items": ID}, "related_playbooks": {"type": "array", "items": ID},
     "evidence_ids": {"type": "array", "items": ID}, "sources": {"type": "array", "items": {"type": "string", "pattern": "^https://"}},
     "verification": VERIFY, "as_of": STR, "batch": {"type": "string"}}},

 "playbook": {"type": "object", "required": ["id", "title", "topics", "problem", "scale", "actors", "components", "steps", "downsides", "verification"], "additionalProperties": False,
   "description": "A detailed solution: what to use, the steps, who does it, cost, upkeep and downsides",
   "properties": {"id": ID, "title": STR, "topics": TOPIC_IDS, "problem": STR,
     "scale": {"type": "array", "items": {"enum": ["household", "building", "apartment", "campus", "ward", "city", "region", "state"]}, "minItems": 1},
     "actors": {"type": "array", "items": STR, "minItems": 1},
     "components": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["item", "what"], "additionalProperties": False,
        "properties": {"item": STR, "what": STR, "spec": {"type": "string"}}}},
     "steps": {"type": "array", "minItems": 2, "items": {"type": "object", "required": ["step", "detail"], "additionalProperties": False,
        "properties": {"step": STR, "detail": STR, "who": {"type": "string"}}}},
     "cost": {"type": "string"}, "time": {"type": "string"}, "upkeep": {"type": "string"},
     "benefits": {"type": "array", "items": STR}, "downsides": {"type": "array", "items": STR, "minItems": 1},
     "preconditions": {"type": "array", "items": STR}, "bengaluru_notes": {"type": "string"},
     "examples": {"type": "array", "items": ID, "description": "Case ids"}, "traditions": {"type": "array", "items": ID},
     "methods": {"type": "array", "items": ID}, "rules": {"type": "array", "items": STR, "description": "Laws, bylaws, standards that apply"},
     "effect": {"type": "object", "additionalProperties": False, "required": ["what", "value", "unit"],
       "description": "Indicative effect per unit of the plan quantity (same unit as plan.unit), for the 'Try it' tool",
       "properties": {"what": STR, "value": {"type": "number"}, "unit": STR, "note": {"type": "string"},
         "sim": {"type": "object", "additionalProperties": False, "required": ["module", "param", "scale"],
                 "properties": {"module": STR, "param": STR, "scale": {"type": "number"}}}}},
     "economic": {"type": "array", "items": STR, "description": "Economic downsides: who pays, running costs, opportunity costs"},
     "plan": {"type": "object", "additionalProperties": False, "required": ["unit", "low", "high", "rule", "recurring", "basis"],
       "description": "Cost basis for ward and city plans (rupees per unit, quantity rule)",
       "properties": {"unit": STR, "low": {"type": "number", "minimum": 0}, "high": {"type": "number", "minimum": 0},
         "rule": {"enum": ["fixed", "households_share", "area_rate", "dogs_unneutered", "waste_tpd_share", "road_km_share", "solar_kw", "meals_per_day", "roof_m2_share", "people_share"]},
         "param": {"type": "number"}, "param_label": {"type": "string"}, "recurring": {"enum": ["one-time", "per year"]}, "scope": {"enum": ["ward", "city"]}, "basis": STR}},
     "evidence_ids": {"type": "array", "items": ID}, "verification": VERIFY, "batch": {"type": "string"}}},

 "tradition": {"type": "object", "required": ["id", "name", "region", "topics", "how_it_works", "status", "verification"], "additionalProperties": False,
   "description": "A traditional or indigenous practice: how it works, what it did, why it declined, how it is used today",
   "properties": {"id": ID, "name": STR, "local_names": {"type": "array", "items": STR}, "region": STR, "country": {"type": "string"}, "topics": TOPIC_IDS,
     "functions": {"type": "array", "items": STR}, "how_it_works": STR, "what_it_achieved": {"type": "string"},
     "status": {"enum": ["living", "declining", "lost", "revived", "adapted"]}, "why_declined": {"type": "string"}, "modern_adaptation": {"type": "string"},
     "bengaluru_relevance": {"type": "string"}, "cautions": {"type": "string"},
     "related_cases": {"type": "array", "items": ID}, "evidence_ids": {"type": "array", "items": ID}, "sources": {"type": "array", "items": {"type": "string", "pattern": "^https://"}},
     "verification": VERIFY, "batch": {"type": "string"}}},
}
os.makedirs(OUT, exist_ok=True)
for name, s in schemas.items():
    s = {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": f"citytwin/{name}.schema.json", "title": name, **s}
    json.dump(s, open(os.path.join(OUT, f"{name}.schema.json"), "w"), indent=2)
print("wrote", len(schemas), "schemas")
