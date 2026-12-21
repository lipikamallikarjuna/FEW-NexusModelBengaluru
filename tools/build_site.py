"""Build the website's data files (site/data/*.json) from the registry, city data and models.

Run after `citytwin.py build`:  python3 tools/build_site.py
Everything the site shows comes from here, so the site never has numbers the twin does not."""
import csv, json, math, os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
from engine.registry import Registry
from engine import briefs as BR, transfer, links, calibration, pathway, nexus as NX, food, timeline
from engine.modules import water, waste, traffic, dogs, air, rabies, household as H
from engine.adapters import flood, groundwater

OUT = os.path.join(HERE, "site", "data")
RAW = os.path.join(HERE, "data_raw")
OPEN_DATA = os.path.join(HERE, "site", "data", "open.json")   # weekly open data (tree cover, heat) for the 2050 pathway
CITY = os.path.join(HERE, "cities", "bengaluru")


def dump(name, obj):
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name)
    json.dump(obj, open(p, "w"), separators=(",", ":"), ensure_ascii=False, default=float)
    return os.path.getsize(p)


# ---------------- geometry
def _perp(p, a, b):
    if a == b: return math.dist(p, a)
    (x, y), (x1, y1), (x2, y2) = p, a, b
    return abs((y2 - y1) * x - (x2 - x1) * y + x2 * y1 - y2 * x1) / math.dist(a, b)


def simplify(pts, tol):
    """Douglas-Peucker."""
    if len(pts) < 4: return pts
    dmax, idx = 0, 0
    for i in range(1, len(pts) - 1):
        d = _perp(pts[i], pts[0], pts[-1])
        if d > dmax: dmax, idx = d, i
    if dmax > tol:
        return simplify(pts[:idx + 1], tol)[:-1] + simplify(pts[idx:], tol)
    return [pts[0], pts[-1]]


def rings(geom):
    polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    return [p[0] for p in polys]


def wards():
    g = json.load(open(os.path.join(RAW, "wards", "bbmp_wards_2012_census2011.geojson")))
    acc = json.load(open(os.path.join(CITY, "data", "ward_transit_access.json")))
    look = {k: {w["ward_no"]: w for w in v["wards"]} for k, v in acc.items()}
    out = []
    for f in g["features"]:
        pr = f["properties"]; no = pr["WARD_NO"]
        rr = []
        for r in rings(f["geometry"]):
            s = simplify([(round(x, 5), round(y, 5)) for x, y in r], 0.0003)
            if len(s) >= 4: rr.append([[round(x, 4), round(y, 4)] for x, y in s])
        pop = pr["POP_TOTAL"]; area = pr["AREA_SQ_KM"]
        a = lambda k, f2="covered_share": look[k].get(no, {}).get(f2)
        out.append(dict(no=int(no), name=pr["WARD_NAME"].replace(" Ward", ""), ac=pr["ASS_CONST1"], pop=int(pop), sc=int(pr["POP_SC"]), st=int(pr["POP_ST"]),
                        area=area, density=round(pop / area) if area else None, scst=round((pr["POP_SC"] + pr["POP_ST"]) / pop, 3) if pop else None,
                        lat=round(pr["LAT"], 4), lon=round(pr["LON"], 4), cov500=a("all_500m"), cov300=a("all_300m"), covf100=a("frequent100_500m"), covf300=a("frequent300_500m"),
                        dist=a("all_500m", "median_dist_m"), distf=a("frequent100_500m", "median_dist_m"), rings=rr))
    return out


def constituencies(ws):
    acs = {}
    for w in ws:
        a = acs.setdefault(w["ac"], dict(name=w["ac"], wards=[], pop=0, area=0, scst_pop=0, cov500=0, covf100=0))
        a["wards"].append(w["no"]); a["pop"] += w["pop"]; a["area"] += w["area"]; a["scst_pop"] += w["sc"] + w["st"]
        a["cov500"] += (w["cov500"] or 0) * w["pop"]; a["covf100"] += (w["covf100"] or 0) * w["pop"]
    for a in acs.values():
        a["area"] = round(a["area"], 2); a["density"] = round(a["pop"] / a["area"]); a["scst"] = round(a["scst_pop"] / a["pop"], 3)
        a["cov500"] = round(a["cov500"] / a["pop"], 3); a["covf100"] = round(a["covf100"] / a["pop"], 3); del a["scst_pop"]
    return sorted(acs.values(), key=lambda a: a["name"])


def stops():
    out = []
    for r in csv.DictReader(open(os.path.join(RAW, "gtfs", "bmtc_2026", "aggregated.csv"), encoding="utf-8")):
        x, y = r["geometry"].replace("POINT (", "").rstrip(")").split()
        out.append([round(float(x), 5), round(float(y), 5), int(float(r["trip_count"])), int(float(r["route_count"])), r["name"]])
    return out


# ---------------- registry content
def content(reg, sens):
    issues = [BR.brief(reg, k, sens, root=HERE) for k in BR.ISSUES]
    for b in issues: b["config"] = {k: v for k, v in BR.ISSUES[b["id"]].items()}
    ev = {e["id"]: dict(title=e["title"], url=e.get("url", ""), year=e.get("year"), type=e["type"], grade=e["evidence_grade"]) for e in reg.evidence}
    topics = {t["id"]: dict(label=t["name"], group=t.get("group", ""), description=t.get("description", "")) for t in reg.topics}
    cases = []
    for c in reg.cases:
        sc = {}
        for t in c["topics"][:2]:
            r, w = transfer.rank([c], reg.city, t)
            row = (r or w or [None])[0]
            if row: sc[t] = row["promise"]
        cases.append(dict(id=c["id"], title=c["title"], place=c["place"], period=c.get("period", ""), topics=c["topics"], type=c["intervention_type"],
                          status=c["outcome"]["status"], summary=c["outcome"]["summary"], lessons=c.get("lessons", ""), verification=c["verification"],
                          evidence=c.get("evidence_ids", []), promise=max(sc.values()) if sc else None))
    return dict(issues=issues, playbooks=reg.playbooks, projects=reg.projects, traditions=reg.traditions, cases=cases, evidence=ev, topics=topics,
                practices=reg.practices)


def params(reg):
    out = {}
    for p in reg.parameters:
        out.setdefault(p["module"], {})[p["id"]] = dict(value=p["value"], low=p.get("low"), high=p.get("high"), label=p.get("label", p["id"]), unit=p.get("unit", ""),
                                                        status=p["status"], source=p.get("source", ""), kind=BR.kind(p["id"]))
    return out


# ---------------- trends (past data, each with a source id)
def trends(reg):
    bbmp = {}
    for l in reg.budget_lines:
        if l["body"] == "BBMP" and l["level"] == "function": bbmp.setdefault(l["year"], 0); bbmp[l["year"]] += l["amount_crore"]
    T = dict(
        dogs=dict(title="Street dogs counted and share neutered", unit="dogs", source="bbmp_dog_survey_report_2023",
                  points=[dict(year=2019, value=310000, neutered=51.16), dict(year=2023, value=279335, neutered=71.85)]),
        bmtc=dict(title="BMTC passengers per day (lakh)", unit="lakh/day", source="cag_bmtc_pa",
                  points=[dict(year=2017, value=44.37), dict(year=2019, value=33.10), dict(year=2021, value=14.38)],
                  note="The 2017 and 2019 values are annual averages for 2017-18 and 2019-20; the 2021 value is the average for 2020-22."),
        mode_share=dict(title="Share of motorised peak-hour trips by mode", unit="%", source="dult_cmp_2020_final",
                        series={"Public transport": [[2015, 48], [2031, 36]], "Car and taxi": [[2015, 21], [2031, 30]]}, note="The 2031 value is the Comprehensive Mobility Plan's projection if current trends continue."),
        bbmp_budget=dict(title="BBMP payments by year (Rs crore)", unit="Rs crore", source="bbmp_budget_tables_2025_26",
                         points=[dict(label=k, value=round(v)) for k, v in sorted(bbmp.items())]),
        water_supply=dict(title="Cauvery supply (MLD)", unit="MLD", source="cw_bwssb_ufw",
                          points=[dict(year=2023, value=1500), dict(year=2025, value=2275)], note="Supply was about 1,500 MLD before Cauvery Stage V and 2,275 MLD after it was commissioned in October 2024."),
        nrw=dict(title="Unaccounted-for water (%)", unit="%", source="cw_bwssb_ufw", points=[dict(year=2026, value=26.5)], note="Earlier values, often cited as 30-40%, still need a source."),
        women_crime=dict(title="Crimes against women registered by the city police", unit="cases", source="bs_blr_crime_2023",
                         points=[dict(year=2021, value=2020), dict(year=2022, value=2630), dict(year=2023, value=3260)], note="A rise in registered cases can reflect greater willingness to report as well as more crime."),
        harassment=dict(title="Sexual assault and harassment cases registered by the police", unit="cases", source="tnm_molestation_2023; nk_harassment_2024",
                        points=[dict(year=2021, value=573), dict(year=2022, value=731), dict(year=2023, value=1135), dict(year=2024, value=1247)],
                        note="Police records list these offences as molestation (Section 354 of the Indian Penal Code, now Section 74 of the Bharatiya Nyaya Sanhita). The counts include only cases reported to the police, and most incidents are never reported, so the figures are far below the true number and a rise can reflect more reporting."),
        total_crime=dict(title="All criminal cases registered", unit="cases", source="dh_blr_crime_2023_total", points=[dict(year=2022, value=46187), dict(year=2023, value=68518)]),
        property_crime=dict(title="Property offences", unit="cases", source="dh_property_crime_2024", points=[dict(year=2023, value=12441), dict(year=2024, value=11089)]),
        cybercrime=dict(title="Cybercrime cases", unit="cases", source="tnm_cyber_2024", points=[dict(year=2023, value=17623), dict(year=2024, value=17561)]),
        road_accidents=dict(title="Road accidents", unit="accidents", source="hans_road_accidents",
                            points=[dict(year=2022, value=3822), dict(year=2023, value=4974), dict(year=2024, value=4769), dict(year=2025, value=5459)]),
        road_rage=dict(title="Road-rage cases", unit="cases", source="dh_road_rage_2025", points=[dict(year=2023, value=36), dict(year=2024, value=34), dict(year=2025, value=95)]),
        tn_road_deaths=dict(title="Road deaths in Tamil Nadu", unit="deaths", source="swaddle_tn_road_2020; wb_tn_road_safety",
                            points=[dict(year=2016, value=17218), dict(year=2017, value=16157), dict(year=2018, value=12216), dict(year=2019, value=10525)],
                            note="Some sources give 16,517 deaths for 2017. The fall followed the 2016 target set by the Supreme Court Committee on Road Safety."),
        waste_generation=dict(title="Waste generated in Bengaluru (tonnes per day)", unit="tonnes/day", source="iisc_swm_quantity; tnm_waste_doubled",
                              points=[dict(year=1988, label="1988", lo=650, hi=650, value=650), dict(year=2000, label="2000", lo=1450, hi=1450, value=1450), dict(year=2015, label="2014-15", lo=2500, hi=3000, value=2750), dict(year=2019, label="About 2019", lo=6000, hi=6000, value=6000)],
                              note="Where a source gives a range, the bar shows its midpoint and the label shows the range. Sources differ for 2000, and the dates of the most recent figures are approximate."),
        land_cover=dict(title="Change in Bengaluru's land cover, 1973-2025 (%)", unit="%", source="mongabay_green_2026",
                        points=[dict(label="Built-up area", value=1078), dict(label="Vegetation", value=-88), dict(label="Water bodies", value=-79)]),
        trees=dict(title="Tree cover and felling", unit="", source="dh_biodiversity_tree_cover", points=[dict(year=2024, value=14.7)], note="Tree cover was 14.7%, and about 19,000 trees were felled in 2023-26."),
    )
    return T


def fixtures(reg):
    F = H.factors(reg.factors)
    yrs = list(range(2026, 2036))
    return dict(water=water.run(reg.params("water"), yrs), waste=waste.run(reg.params("waste"), yrs), traffic=traffic.run(reg.params("traffic"), yrs),
                dogs=dogs.run(reg.params("dogs"), yrs), rabies=_rabies(reg, yrs), flood=flood._fallback(reg.params("flood")), household=H.footprint(reg.params("household"), F),
                factors=F, flood_valleys=flood.VALLEYS, kc=_kc(reg.params("flood")),
                links=links.run(reg.params("links"), reg.params("water"), reg.params("waste"), reg.params("traffic"), yrs),
                air=air.run(reg.params("air")), groundwater=_gw(reg.params("groundwater")),
                water_bills=NX.water_bills_by_group(reg.params("stress"), reg.params("household"),
                                                    json.load(open(os.path.join(CITY, "data", "hces_2023_24_karnataka_urban.json")))["fractiles"]),
                eggs=_eggs(reg, F), timeline=_timeline())


def _rabies(reg, yrs):
    """Rabies fixtures: the model at present values and with levers and uncertain inputs moved, and the strategy comparison."""
    p, d = reg.params("rabies"), reg.params("dogs"); now = {k: ({**p, **d})[k] for k in rabies.LEVERS}
    changes = [{}, dict(campaign_pct_per_yr=70), dict(sheltered_pct_per_yr=10, sterilisations_per_yr=60000), dict(campaign_pct_per_yr=0), dict(r0=1.85, immunity_years=2, treated_pct=60)]
    pick = lambda q, c: {**q, **{k: v for k, v in c.items() if k in q}}
    return dict(cases=[dict(change=c, rows=rabies.run(pick(p, c), pick(d, c), yrs, now)) for c in changes], compare=rabies.compare(p, d, yrs))


def _timeline():
    """Project timeline fixtures: every real project plus edge cases (early finish, passed deadline, dropped, cost fell), with the summary."""
    data = timeline.load(); y = int(data["as_of"][:4])
    base = dict(status="delayed", first_deadline=2020, current_deadline=None, completed_year=None, budget_cr_then=100, cost_cr_now=150)
    edge = [dict(base, id="early", status="done", completed_year=2019), dict(base, id="passed", current_deadline=y - 1), dict(base, id="later", current_deadline=y + 3),
            dict(base, id="dropped", status="shelved"), dict(base, id="cheaper", cost_cr_now=80), dict(base, id="no_deadline", first_deadline=None, budget_cr_then=None)]
    cases = [dict(p, **timeline.derive(p, y)) for p in data["projects"] + edge]
    return dict(as_of_year=y, cases=[{k: c.get(k) for k in ("id", "status", "first_deadline", "current_deadline", "completed_year", "budget_cr_then", "cost_cr_now",
                                                             "delay_years", "delay_basis", "overrun_pct", "late")} for c in cases],
                summary=timeline.summary(cases[:len(data["projects"])]))


def _eggs(reg, F):
    """School-meal egg fixtures: the city today, the whole state, state-paid days only, low uptake; and a ward share-out."""
    e, pf = reg.params("school_eggs"), reg.params("food")
    cases = [dict(change={}), dict(change={}, children=e["children_state"]), dict(change={}, days=e["egg_days_wk"]),
             dict(change=dict(uptake=0.5, rs_per_egg=6.5, weeks_yr=42))]
    for c in cases: c["out"] = food.school_eggs(dict(e, **c["change"]), pf, F, c.get("children"), c.get("days"))
    pops = {"1": 1000, "2": 3000, "3": 6000}   # test populations, not ward data
    return dict(cases=cases, pops=pops, wards=food.ward_eggs(e, pf, F, pops), city_eggs_m=food.city_eggs(e, 14.0))


def _kc(p):
    """K&C valley network and test cases: today's storm, the old design storm, a recent peak, lakes lowered, sponge + wider drains."""
    cases = [{}, dict(design_intensity_mm_h=75, storm_hours=1), dict(design_intensity_mm_h=125, storm_hours=1), dict(lake_drawdown_m=1),
             dict(rwh_capture_share=0.15, imperv_reduction=0.1, drain_capacity_gain=0.3)]
    runs = []
    for c in cases:
        r = flood.kc_valley(dict(p, **c))
        runs.append(dict(change=c, street_ml=r["street_ml"], lake_spill_ml=r["lake_spill_ml"],
                         parts={k: v["street_ml"] for k, v in r["parts"].items()}, lakes={k: v["rise_m"] for k, v in r["lakes"].items()}))
    return dict(parts=flood.KC_PARTS, lakes=flood.KC_LAKES, cases=runs)


def _gw(p):
    """Groundwater fixtures: today's inputs, more recharge, less pumping, and a thin aquifer that is mined from storage."""
    cases = [{}, dict(recharge_mld=700), dict(pumping_mld=800), dict(aquifer_thickness_m=60, transmissivity_m2_d=150)]
    return dict(shape=groundwater.shape(), cases=[dict(change=c, out=groundwater._fallback(dict(p, **c))) for c in cases])


def main():
    reg = Registry()
    if sys.argv[1:] == ["pathway"]:   # only the 2050 pathway (needs no raw data files)
        print(f"pathway {dump('pathway.json', pathway.export(reg, BR.kind, open_path=OPEN_DATA, access=json.load(open(os.path.join(CITY, 'data', 'nss76_water_by_spending.json'))))) / 1024:8.0f} KB"); return
    sens = json.load(open(os.path.join(CITY, "data", "sensitivity.json")))
    ws = wards()
    sizes = dict(wards=dump("wards.json", ws), constituencies=dump("constituencies.json", constituencies(ws)), stops=dump("stops.json", stops()),
                 content=dump("content.json", content(reg, sens)), params=dump("params.json", params(reg)), sensitivity=dump("sensitivity.json", sens),
                 trends=dump("trends.json", trends(reg)), calibration=dump("calibration.json", calibration.run(reg)), layers=dump("layers.json", json.load(open(os.path.join(HERE, "cities", "bengaluru", "layers.json")))), fixtures=dump("model_fixtures.json", fixtures(reg)),
                 pathway=dump("pathway.json", pathway.export(reg, BR.kind, open_path=OPEN_DATA, access=json.load(open(os.path.join(CITY, "data", "nss76_water_by_spending.json"))))))
    sizes["timeline"] = dump("timeline.json", timeline.export())
    D = lambda f: json.load(open(os.path.join(CITY, "data", f)))
    budget = dict(lines=[l for l in reg.budget_lines if l["level"] in ("function", "total")], variance=reg.budget_function_variance)
    sizes["city"] = dump("city.json", dict(budget=budget, dog_zones=D("dog_census_2023_zones.json"), hces=D("hces_2023_24_karnataka_urban.json"), water_access=D("nss76_water_by_spending.json"),
                                           sldc=D("sldc_snapshot_20261128.json"), rain=D("imd_district_rain_2026_postmonsoon.json"),
                                           access_summary={k: {kk: vv for kk, vv in v.items() if kk != "wards"} for k, v in json.load(open(os.path.join(CITY, "data", "ward_transit_access.json"))).items()}))
    for k, v in sizes.items(): print(f"{k:15s} {v / 1024:8.0f} KB")


if __name__ == "__main__":
    main()
