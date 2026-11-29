"""Answer plain-language questions from the registries, models and data, without a language model.

Every answer is assembled from records, so each statement carries an id that can be traced to a source.
Usage:  python3 -m engine.ask "how do we clear the landfills?"
        python3 -m engine.ask "what can I do about water?"

The same answer object is what a frontend (or a language model wrapper) would render; nothing here generates text the registry does not contain."""
import re, sys
from . import transfer, scenario
from .modules import household as H, budget as BU

SYNONYMS = {
 "water_supply": ["water", "tanker", "cauvery", "tap", "drinking", "scarcity", "shortage", "bwssb"],
 "groundwater_lakes": ["groundwater", "borewell", "lake", "kere", "tank", "aquifer", "recharge", "kalyani"],
 "wastewater_reuse": ["sewage", "wastewater", "stp", "reuse", "sanitation", "foam"],
 "flooding_drainage": ["flood", "drain", "rajakaluve", "waterlogging", "rain"],
 "solid_waste": ["waste", "garbage", "trash", "landfill", "dump", "segregat", "compost", "plastic", "legacy", "biomining"],
 "energy_power": ["power", "electricity", "outage", "power cut", "solar", "bescom", "energy"],
 "transport_traffic": ["traffic", "congestion", "bus", "metro", "commute", "transport", "mobility"],
 "roads_infrastructure": ["road", "pothole", "footpath", "pavement", "street"],
 "air_quality": ["air", "pollution", "pm2.5", "smog"],
 "heat_greening": ["heat", "tree", "green", "canopy", "park"],
 "food_security": ["food", "hunger", "canteen", "ration", "pds", "meal"],
 "nutrition_health": ["nutrition", "diet", "millet", "anaemia", "malnutrition"],
 "urban_agriculture": ["urban farm", "terrace garden", "local farm", "vendor", "market"],
 "farmer_welfare": ["farmer", "crop", "msp", "agricultur", "irrigation"],
 "poverty_livelihoods": ["poverty", "poor", "livelihood", "job", "income", "welfare"],
 "housing_informal": ["housing", "slum", "informal", "eviction", "rent"],
 "public_health": ["health", "clinic", "disease", "dengue"],
 "stray_animals_onehealth": ["dog", "stray", "rabies", "animal", "bite"],
 "municipal_finance": ["budget", "money", "tax", "revenue", "spend", "fund", "crore", "allocation"],
 "governance_data": ["governance", "ward", "data", "complaint", "corruption", "accountab"],
 "climate_risk": ["climate", "emission", "carbon", "resilien", "drought"],
 "traditional_knowledge": ["traditional", "old method", "lost knowledge", "heritage", "indigenous"],
 "household_action": ["i ", "me ", "my ", "myself", "household", "personal", "individual", "footprint", "thrift", "second-hand"],
}
INTENTS = {"personal": ["what can i", "how can i", "can i ", "should i", "my ", "personal", "individual", "household", "footprint"],
           "failed": ["fail", "didn't work", "did not work", "mistake", "avoid", "went wrong", "warning"],
           "budget": ["budget", "money", "spend", "allocation", "crore", "fund", "afford"],
           "traditional": ["traditional", "old", "bring back", "revive", "lost"],
           "data": ["data", "missing", "source", "placeholder", "evidence"]}


def classify(q):
    ql = " " + q.lower() + " "
    scores = {t: sum(ql.count(w) for w in ws) for t, ws in SYNONYMS.items()}
    topics = [t for t, s in sorted(scores.items(), key=lambda x: -x[1]) if s > 0]
    intents = [i for i, ws in INTENTS.items() if any(w in ql for w in ws)]
    if "household_action" in topics and len(topics) > 1 and "personal" not in intents:
        topics.remove("household_action")
    return topics[:3], intents


def _sources(reg, ids):
    ev = reg.evidence_by_id()
    return [dict(id=i, title=ev[i]["title"], peer_reviewed=ev[i].get("peer_reviewed", False), url=ev[i].get("url", ev[i].get("local_file", "")))
            for i in dict.fromkeys(ids) if i in ev]


def answer(reg, q, top=5):
    topics, intents = classify(q)
    out = dict(question=q, topics=topics, intents=intents, sections=[], data_gaps=[], sources=[])
    if not topics:
        out["sections"].append(dict(title="Not matched", items=["No topic matched. Try naming the issue, e.g. water, landfills, traffic, dogs, budget, or 'what can I do'."]))
        return out
    ev_ids = []
    for t in topics:
        if t == "household_action": continue
        recs, warns = transfer.rank(reg.cases, reg.city, t)
        home = [c for c in transfer.local(reg.cases, reg.city) if t in reg.case(c["case"])["topics"]]
        if home:
            out["sections"].append(dict(title=f"What Bengaluru has already tried ({t})",
                                        items=[f"{h['title']} [{h['status']}]: {h['summary']}" for h in home]))
        if "traditional" in intents:
            recs = [r for r in recs if reg.case(r["case"])["intervention_type"] in ("traditional_practice", "community")] or recs
        out["sections"].append(dict(title=f"Most transferable cases from elsewhere ({t})",
                                    items=[f"{r['title']} ({r['place']}) [{r['status']}, evidence {r['evidence']}, promise {r['promise']}]"
                                           + (f"; missing here: {', '.join(r['missing_preconditions'])}" if r['missing_preconditions'] else "")
                                           + (f"; lesson: {r['lesson']}" if r['lesson'] else "") for r in recs[:top]]))
        if warns or "failed" in intents:
            out["sections"].append(dict(title=f"Warnings: failures from similar places ({t})",
                                        items=[f"{w['title']} ({w['place']}) [{w['status']}]: {w['lesson'] or reg.case(w['case'])['outcome']['summary']}" for w in warns[:top]]
                                        or ["No failed cases from similar contexts are recorded yet for this topic."]))
        meths = [m for m in reg.methods if t in m["topics"] and len(m["topics"]) < len(reg.topics) / 2]
        meths.sort(key=lambda m: {"in_twin": 0, "to_couple": 1, "catalogued": 2}[m["twin_status"]])
        out["sections"].append(dict(title=f"Methods and models for this topic ({len(meths)} topic-specific)",
                                    items=[f"{m['name']} [{m['twin_status']}]" for m in meths[:8]]))
        for r in recs[:top] + warns[:top]: ev_ids += reg.case(r["case"]).get("evidence_ids", [])
    if "budget" in intents or "municipal_finance" in topics:
        for a in BU.compare(reg.budget_lines):
            focus = [b for b in a["by_topic"] if b["topic"] in topics] or a["by_topic"][:3]
            out["sections"].append(dict(title=f"Budget: {a['body']} {a['year']} (total Rs {a['total_crore']:,.0f} crore)",
                                        items=[f"{b['topic']}: Rs {b['crore']:,.0f} crore ({b['share_pct']}%)" for b in focus]))
        cred = BU.credibility(reg.budget_variance)
        items = [f"Mean absolute gap between BBMP estimates and actuals: {cred['mean_abs_variance_pct']}% ({cred['n']} year-values)"]
        items += [f"BBMP 2023-24 {v['function']}: budgeted Rs {v['budget_crore']:,.0f} crore, spent Rs {v['actual_crore']:,.0f} crore ({v['variance_pct']:+}%)"
                  for v in reg.budget_function_variance if v["function"] in ("TOTAL", "Public Works", "Solid Waste Management", "Public Health-General", "Social Welfare", "Urban Forestry")]
        out["sections"].append(dict(title="Budget credibility (estimates vs actual spending)", items=items))
        ev_ids += ["bncc_budget_2026_27", "janaagraha2025_bbmp"]
    if "personal" in intents or "household_action" in topics:
        F, p = H.factors(reg.factors), reg.params("household")
        domain_map = {"water_supply": "water", "groundwater_lakes": "water", "solid_waste": "waste", "energy_power": "energy",
                      "transport_traffic": "mobility", "food_security": "food", "nutrition_health": "food", "stray_animals_onehealth": "civic"}
        doms = {domain_map[t] for t in topics if t in domain_map}
        base, rows = H.compare(p, F, [pr for pr in reg.practices if not doms or pr["domain"] in doms or pr["domain"] == "civic"])
        out["sections"].append(dict(title=f"Your footprint (typical Bengaluru resident, placeholder data): {base['kgco2e_month']} kg CO2e per month",
                                    items=[f"{k}: {v} kg" for k, v in base["by_domain"].items()]))
        out["sections"].append(dict(title="Things you can do, largest effect first (and who can realistically do them)",
                                    items=[f"{r['name']}: saves {r['saving_kg_month']} kg CO2e/month"
                                           + (f", {r['water_saving_lpcd']} L/day" if r['water_saving_lpcd'] else "")
                                           + (f", {r['landfill_saving_kg_day']} kg/day less to landfill" if r['landfill_saving_kg_day'] else "")
                                           + f"; {r['cost'].replace('_', ' ')}; realistic for {int(100 * r['feasibility']['low'])}% / {int(100 * r['feasibility']['mid'])}% / {int(100 * r['feasibility']['high'])}% of lower / middle / higher-income households"
                                           + (" (traditional practice)" if r["traditional"] else "") + (f". Note: {r['caveat']}" if r['caveat'] else "") for r in rows[:8]]))
        seg = H.segments(p, F)
        out["sections"].append(dict(title="Who carries the footprint", items=[
            f"Higher-income households are {int(100 * seg['high']['pop_share'])}% of people but about {int(100 * seg['high']['share_of_footprint'])}% of the household footprint; changes there matter most.",
            "Many high-impact actions need money, space or a home you own. Civic actions (ward committees, reporting, lake and dog groups) are open to more people."]))
        ev_ids += ["vetter2017_india_food", "cea_v20_2024", "shahbaz2022_household", "wrap_clothing"]
    # data gaps: parameters behind the modules this answer touched
    modmap = {"water_supply": "water", "groundwater_lakes": "water", "solid_waste": "waste", "transport_traffic": "traffic",
              "stray_animals_onehealth": "dogs", "household_action": "household", "municipal_finance": "budget"}
    mods = {modmap[t] for t in topics if t in modmap} | ({"household"} if "personal" in intents else set())
    for m in sorted(mods):
        ph = [x for x in reg.parameters if x["module"] == m and x["status"] in ("placeholder", "assumption")]
        if ph:
            out["data_gaps"].append(f"{m}: {len(ph)} of {sum(1 for x in reg.parameters if x['module'] == m)} parameters are placeholders or assumptions, e.g. "
                                    + ", ".join(f"{x['label']}" + (f" (get from {x['source']})" if x.get('source') else "") for x in ph[:4]))
    out["sources"] = _sources(reg, ev_ids)
    return out


def render(a):
    lines = [f"# {a['question']}", f"_Topics: {', '.join(a['topics']) or 'none'}; intents: {', '.join(a['intents']) or 'general'}_", ""]
    for s in a["sections"]:
        lines.append(f"## {s['title']}")
        lines += [f"- {i}" for i in s["items"]] + [""]
    if a["data_gaps"]:
        lines.append("## How much to trust this"); lines += [f"- {g}" for g in a["data_gaps"]] + [""]
    if a["sources"]:
        lines.append("## Sources"); lines += [f"- {s['title']}{' (peer-reviewed)' if s['peer_reviewed'] else ''} {s['url']}" for s in a["sources"]]
    return "\n".join(lines)


if __name__ == "__main__":
    from .registry import Registry
    print(render(answer(Registry(), " ".join(sys.argv[1:]) or "how do we clear the landfills?")))
