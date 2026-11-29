"""Budget analysis: where the money goes by topic, how bodies compare, how credible budgets are, and money against need.

allocation(lines, body, year)     -> spending by primary topic (function-level lines), Rs crore and share
compare(lines)                    -> topic shares side by side for every body-year with function data
credibility(variance)             -> mean absolute variance of actuals from estimates
needs(p, city_params, lines, ...) -> rough cost of named needs vs the matching allocation (unit costs are placeholders)"""
ID = "budget"
METHODS = ["budget_function_analysis", "budget_variance", "participatory_budgeting"]
REQUIRES = ["biomining_cost_rs_per_t", "sterilisation_cost_rs", "bncc_population_m"]


def allocation(lines, body, year, level="function"):
    rows = [l for l in lines if l["body"] == body and l["year"] == year and l["level"] == level]
    total = sum(l["amount_crore"] for l in rows)
    by = {}
    for l in rows:
        t = l["topics"][0]
        by[t] = by.get(t, 0) + l["amount_crore"]
    return dict(body=body, year=year, total_crore=round(total, 2),
                by_topic=sorted([dict(topic=t, crore=round(v, 2), share_pct=round(100 * v / total, 1)) for t, v in by.items()], key=lambda r: -r["crore"]))


def compare(lines):
    keys = sorted({(l["body"], l["year"]) for l in lines if l["level"] == "function"})
    return [allocation(lines, b, y) for b, y in keys]


def credibility(variance):
    vals = [abs(v[k]) for v in variance for k in ("receipts_pct", "expenditure_pct") if v.get(k) is not None]
    return dict(mean_abs_variance_pct=round(sum(vals) / len(vals), 1), n=len(vals), latest=variance[-1])


def needs(p, waste_p, dogs_p, lines, body, year):
    """Order-of-magnitude needs, with every unit cost flagged as a placeholder in parameters.json."""
    alloc = {r["topic"]: r["crore"] for r in allocation(lines, body, year)["by_topic"]}
    legacy_cost = waste_p["legacy_mt"] * 1e6 * p["biomining_cost_rs_per_t"] / 1e7  # crore, whole city
    unsterilised = dogs_p["dog_population"] * (1 - dogs_p["sterilised_pct"] / 100)
    abc_cost = unsterilised * p["sterilisation_cost_rs"] / 1e7
    return [dict(need="Clear all legacy waste by biomining (whole city)", cost_crore=round(legacy_cost, 0), compare_to=f"{body} solid waste allocation {year}",
                 allocation_crore=alloc.get("solid_waste"), note="Unit cost is a placeholder; tipping, transport and land reuse not included"),
            dict(need="Sterilise and vaccinate all unsterilised street dogs once (whole city)", cost_crore=round(abc_cost, 1), compare_to=f"{body} public health allocation {year}",
                 allocation_crore=alloc.get("public_health"), note="Dog numbers and unit cost are placeholders")]


def run(p, years=()):
    return []
