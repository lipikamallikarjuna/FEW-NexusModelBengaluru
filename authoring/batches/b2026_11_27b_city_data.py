"""Batch 2026-11-27b: Bengaluru data found by web search (budgets of the five GBA corporations, 2023 dog census,
waste tender rates, mobility plan, CAG audits). Updates parameters and cases with sources; values are as reported."""
BATCH = "2026-11-27b-city-data"

def EV(id, title, authors, year, type, grade, key, use, url, numbers="", topics=(), peer=False):
    return dict(id=id, title=title, authors=authors, year=year, type=type, peer_reviewed=peer, evidence_grade=grade, key_points=key,
                use_note=use, url=url, numbers=numbers, topics=list(topics), place="Bengaluru", batch=BATCH)

EVIDENCE = [
 EV("opencity_gba_budgets_2026", "GBA Corporation Budgets 2026-27 (budget books of the five corporations)", "OpenCity.in", 2026, "dataset", "descriptive",
    "Budget books for Bengaluru Central, North, South, East and West City Corporations, published 28 March 2026.", "Download all five PDFs; North is already parsed.",
    "https://data.opencity.in/dataset/gba-corporation-budgets-2026-27", topics=["municipal_finance"]),
 EV("opencity_gba_budget_analysis", "Analysis: GBA Budgets 2026-27", "OpenCity.in", 2026, "website", "descriptive",
    "Gap between 2025-26 estimates and 2026-27 projections is more than double across corporations; Brand Bengaluru utilisation under 50% in Central and West, about 65% in East and South.",
    "Use for budget credibility across corporations.", "https://opencity.in/analysis-gba-budgets-2026-27/", topics=["municipal_finance"]),
 EV("print_becc_2026", "Bengaluru East City Corpn presents maiden budget of Rs 3,889.98 cr", "PTI / ThePrint", 2026, "news", "news",
    "East outlay Rs 3,889.98 crore for 2026-27.", "Total until the budget book is parsed.", "https://theprint.in/india/bengaluru-east-city-corpn-presents-maiden-budget-of-rs-3889-98-cr-focus-on-infra-healthcare/2890217", topics=["municipal_finance"]),
 EV("print_bscc_2026", "Bengaluru South Corporation presents Rs 3,825.95 crore maiden budget", "PTI / ThePrint", 2026, "news", "news",
    "South outlay Rs 3,825.95 crore; receipts Rs 3,826.43 crore.", "Total until the budget book is parsed.", "https://theprint.in/india/bengaluru-south-corporation-presents-rs-3825-95-crore-maiden-budget/2891149", topics=["municipal_finance"]),
 EV("bwcc_highlights_2026", "Bengaluru West City Corporation budget 2026-27: key highlights", "Bengaluru West City Corporation", 2026, "policy_document", "descriptive",
    "Total revenue for 2026-27 estimated at Rs 4,732.81 crore.", "Total until the budget book is parsed.",
    "https://data.opencity.in/dataset/6442ea62-7f2d-49c2-9de1-320d6a5c1de1/resource/990b19ad-72d7-420e-93ec-306cf025b790/download/key-highlights-of-the-2026-english.pdf", topics=["municipal_finance"]),
 EV("hans_gba_interim_2025", "Greater Bengaluru Authority presents Rs 7,977 cr interim budget estimate", "The Hans India", 2025, "news", "news",
    "Interim allocation: East 1,766, West 1,710.6, North 1,599.6, Central 1,478.4, South 1,423.2 crore.", "Use for 2025-26 split across corporations.",
    "https://assets.thehansindia.com/news/cities/bengaluru/greater-bluru-authority-presents-7977-cr-interim-budget-estimate-1014325", topics=["municipal_finance"]),
 EV("bbmp_dog_census_2023", "BBMP street dog survey 2023 (press note and ward data)", "BBMP Animal Husbandry; OpenCity", 2023, "dataset", "descriptive",
    "Sight-resight survey in all wards, 11 July to 2 August 2023: 2,79,335 street dogs, 71.85% neutered, versus about 3.10 lakh and 51.16% in 2019. The 2013 census reported 1.85 lakh.",
    "Calibration data for the dog model.", "https://data.opencity.in/dataset/04eb9f7a-5880-4e35-afce-1547eb330ceb/resource/251396d3-ab9f-4c97-bd58-bf4967c5b93c/download/press-note-english.pdf",
    numbers="2023: 279,335 dogs, 71.85% neutered; 2019: ~310,000, 51.16%; 2013: ~185,000", topics=["stray_animals_onehealth"]),
 EV("dh_dog_bites", "The challenge of managing street dogs", "Deccan Herald", 2022, "news", "news",
    "17,610 people bitten by dogs (strays and pets) in Bengaluru in 2021-22, excluding many private-hospital cases. A later editorial cites about 35,000 bites a year.",
    "Bite rate range for the dog module.", "https://www.deccanherald.com/amp/story/india%2Fkarnataka%2Fbengaluru%2Fthe-challenge-of-managing-street-dogs-1194927.html", topics=["stray_animals_onehealth", "public_health"]),
 EV("dh_mandur_biomining", "Biomining of Mandur landfill begins", "Deccan Herald", 2022, "news", "news",
    "Nearly 20 lakh tonnes of legacy waste at Mandur to be processed at an estimated Rs 95 crore (about Rs 475 per tonne).", "Biomining unit cost.",
    "https://www.deccanherald.com/india/karnataka/bengaluru/biomining-of-mandur-landfill-begins-file-sent-to-udd-for-approval-1107154.html", topics=["solid_waste"]),
 EV("ngt_kolkata_biomining", "NGT filing: Kolkata biomining accepted rate", "National Green Tribunal record", 2023, "law", "descriptive",
    "Accepted rate Rs 660 per tonne of legacy waste bio-mined and disposed (Kolkata, 2023).", "Comparator for biomining cost.",
    "https://www.greentribunal.gov.in/sites/default/files/news_updates/1758345771_pagenumber.pdf", topics=["solid_waste"]),
 EV("tnm_bswml_tipping", "BJP seeks probe into alleged irregularities in Bengaluru waste management tender", "The News Minute", 2026, "news", "news",
    "DPR tipping fee about Rs 1,398 per tonne, revised to Rs 2,151; BSWML approved Rs 2,565 (North package) and Rs 2,151 (South package).",
    "Processing cost range; also a governance warning.", "https://www.thenewsminute.com/karnataka/bjp-seeks-probe-into-alleged-irregularities-in-bengaluru-waste-management-tender", topics=["solid_waste", "governance_data"]),
 EV("cw_bswml_generation", "BSWML releases tenders to streamline waste management", "Construction World", 2023, "news", "news",
    "Bengaluru generates 5,500-6,000 tonnes of waste a day; households about 4,000-4,500 tonnes.", "Waste generation calibration.",
    "https://www.constructionworld.in/urban-infrastructure/wastewater-and-sewage-treatment/bswml-releases-tenders-to-streamline-waste-management-/39000", topics=["solid_waste"]),
 EV("dult_cmp_2020", "Comprehensive Mobility Plan for Bengaluru (final report 2020)", "DULT", 2020, "report", "descriptive",
    "City mobility plan; target to raise public transport mode share from about 30% to 73% by 2035.", "Download for mode shares, trip lengths and indicators.",
    "https://data.opencity.in/dataset/7c5d56b4-3cc7-407a-842a-5cacd28a46f3/resource/538f7e60-4546-4573-aafb-0a1da8787293/download/dult-comprehensive-mobility-plan-2020.pdf", topics=["transport_traffic"]),
 EV("print_cmp_review_2026", "Bengaluru reworks mobility plan 6 years on", "ThePrint", 2026, "news", "news",
    "Experts say barely 20-30% of the 2020 plan's objectives were met; the plan is being reworked with the master plan.", "Outcome of CMP 2020.",
    "https://theprint.in/india/bengaluru-reworks-mobility-plan-6-years-on-but-big-ticket-projects-may-limit-its-options/3077432/", topics=["transport_traffic"]),
 EV("greenpeace_blr_mobility", "Bengaluru mobility report (citing draft CMP 2019)", "Greenpeace India", 2022, "report", "descriptive",
    "Public transport (bus and metro) share about 32% per the draft CMP; buses carried more than 3.6 million trips a day.", "Public transport share parameter.",
    "https://www.greenpeace.org/static/planet4-india-stateless/2022/10/e2cb9b42-bengaluru-report-final-1.pdf", topics=["transport_traffic"]),
 EV("cag_2021_stormwater", "Performance audit of management of storm water in Bengaluru Urban area (Report 2 of 2021)", "Comptroller and Auditor General of India", 2021, "report", "descriptive",
    "Covers 2013-18. No robust storm water policy; drains documented differently by agencies; water bodies and drains not inter-connected, causing frequent flooding; mandatory rainwater harvesting not adopted; sewage flowing in storm drains.",
    "Primary source of documented failures for flooding and drainage.", "https://cag.gov.in/en/audit-report/details/114419", topics=["flooding_drainage", "groundwater_lakes", "governance_data"]),
 EV("cag_2014_swm_bbmp", "Performance audit of solid waste management in BBMP (Report 5 of 2014, chapter 4)", "Comptroller and Auditor General of India", 2014, "report", "descriptive",
    "No notified SWM policy and no reliable data on waste generated, leaving management without direction.", "Documented failure; baseline for waste governance.",
    "https://cag.gov.in/uploads/download_audit_report/2014/Karnataka_Report_5_2014_chap_4.pdf", topics=["solid_waste", "governance_data"]),
 EV("cag_2018_swm_ulb", "Performance audit of solid waste management in urban local bodies, Karnataka (Report 4 of 2018)", "Comptroller and Auditor General of India", 2018, "report", "descriptive",
    "Covers 2012-17 across Karnataka ULBs: planning, institutions, funds, segregation and processing.", "Download for state-wide failure evidence.",
    "https://cag.gov.in/en/audit-report/details/48495", topics=["solid_waste"]),
 EV("dc_gba_west_population", "Greater Bengaluru Authority with 5 corporations takes over", "Deccan Chronicle", 2025, "news", "news",
    "West City Corporation has the largest population, 2.6 million.", "Population of corporations (others to source).",
    "https://www.deccanchronicle.com/southern-states/karnataka/greater-bengaluru-authority-with-5-corporations-takes-over-bengalurus-governance-1901108", topics=["municipal_finance"]),
]

# parameter updates: (module, id) -> new fields; history is kept by the build
PARAM_UPDATES = {
 ("dogs", "dog_population"): dict(value=279335, status="sourced", source="bbmp_dog_census_2023 (2023 count; model starts in 2026 from this value)", low=250000, high=310000),
 ("dogs", "sterilised_pct"): dict(value=71.85, status="sourced", source="bbmp_dog_census_2023", low=60, high=78),
 ("dogs", "birth_rate"): dict(value=0.97, status="derived", source="Fitted so the model reproduces the 2019 and 2023 censuses (exactly identified: 2 targets, 2 unknowns)", low=0.7, high=1.2),
 ("dogs", "sterilisations_per_yr"): dict(value=46000, status="derived", source="Fitted to the 2019-2023 census change; check against BBMP ABC records", low=30000, high=60000),
 ("dogs", "bites_per_1000_dogs"): dict(value=60, status="derived", source="dh_dog_bites: 17,610 bites in 2021-22 / ~295,000 dogs (includes pet bites; under-reported)", low=60, high=125),
 ("waste", "generation_kg_pc"): dict(value=0.41, status="derived", source="cw_bswml_generation: 5,500-6,000 t/day / ~14 million people", low=0.39, high=0.43),
 ("budget", "biomining_cost_rs_per_t"): dict(value=475, status="derived", source="dh_mandur_biomining: Rs 95 crore for ~20 lakh t (Kolkata comparator Rs 660/t: ngt_kolkata_biomining)", low=400, high=700),
 ("traffic", "pt_share_pct"): dict(value=32, status="sourced", source="greenpeace_blr_mobility citing draft CMP 2019 (bus + metro)", low=28, high=36),
}
NEW_PARAMETERS = [
 dict(id="pt_share_base_pct", module="traffic", label="Public transport share when the base v/c was observed", value=32, unit="%", status="sourced",
      source="greenpeace_blr_mobility", notes="Mode shift is measured relative to this"),
 dict(id="processing_fee_rs_per_t", module="budget", label="Waste processing tipping fee", value=2151, unit="Rs/t", status="sourced",
      source="tnm_bswml_tipping (South package; North Rs 2,565)", low=1398, high=2565),
]

# case updates (merged into existing cases by id)
CASE_UPDATES = {
 "bbmp_abc": dict(outcome=dict(status="mixed", summary="Dogs fell from about 3.10 lakh (2019) to 2.79 lakh (2023) while the neutered share rose from 51% to 72%; earlier the count rose from 1.85 lakh (2013) to 3.1 lakh (2019); zones vary widely (Mahadevapura under 60% neutered)",
                                metrics=[dict(indicator="dog_population", change="-10% 2019-2023"), dict(indicator="neutered_pct", change="51% to 72%")]),
                  evidence_grade="before_after", verification="verified", evidence_ids=["bbmp_dog_census_2023", "dh_dog_bites"]),
 "mandur_landfill": dict(evidence_ids=["dh_mandur_biomining"]),
}

def C(id, title, period, topics, itype, desc, status, summary, pre, lessons, ev, grade="descriptive"):
    from contexts import ctx
    return dict(id=id, title=title, place=dict(city="Bengaluru", country="India", level="city"), period=period, topics=topics, intervention_type=itype,
                description=desc, outcome=dict(status=status, summary=summary, metrics=[]), context=ctx("bengaluru"), preconditions=pre, mechanism="",
                lessons=lessons, cost_class="high", levers=[], evidence_grade=grade, sources=[], verification="verified", evidence_ids=ev, batch=BATCH)

CASES = [
 C("bengaluru_stormwater_cag", "Bengaluru storm water management (CAG audit 2013-18)", "2013-2018", ["flooding_drainage", "groundwater_lakes", "governance_data"], "infrastructure",
   "Remodelling of storm water drains and lake management by BBMP, BDA and BWSSB", "failed",
   "Audit found no robust policy, drains and lakes not inter-connected, mandatory rainwater harvesting not adopted, and sewage in storm drains; frequent flooding",
   [], "Treat storm water as a resource and manage the valley network as one system", ["cag_2021_stormwater"]),
 C("bengaluru_swm_cag2014", "BBMP solid waste management (CAG audit 2013)", "2008-2013", ["solid_waste", "governance_data"], "programme",
   "City solid waste management before the 2016 rules", "failed", "No notified SWM policy and no reliable data on waste generated", [],
   "Measure waste and set policy before contracting", ["cag_2014_swm_bbmp"]),
 C("bengaluru_cmp_2020", "Comprehensive Mobility Plan 2020", "2020-2026", ["transport_traffic", "roads_infrastructure"], "policy",
   "Plan to raise public transport share from about 30% to 73% by 2035 with suburban rail, bus corridors and cycling", "mixed",
   "Experts estimate only 20-30% of objectives met by 2026; plan being reworked", ["dedicated_agency", "political_continuity", "borrowing_capacity"],
   "Plans without a single accountable agency and funding drift", ["dult_cmp_2020", "print_cmp_review_2026"], grade="news"),
 C("bengaluru_bswml_tipping", "Waste processing tender and tipping fee escalation (BSWML)", "2025-2026", ["solid_waste", "governance_data", "municipal_finance"], "market",
   "City-wide waste processing packages awarded at tipping fees well above the DPR estimate", "new",
   "Tipping fee rose from about Rs 1,398/t (DPR) to Rs 2,151-2,565/t; probe sought", ["regulatory_capacity"], "Transparent cost benchmarks before award", ["tnm_bswml_tipping"], grade="news"),
]

SR, NB = "Bengaluru South City Corporation", "Bengaluru East City Corporation"
def B(id, year, body, head, crore, ev, kind=None, level="total"):
    d = dict(id=id, year=year, body=body, head=head, amount_crore=crore, topics=["municipal_finance"], level=level, basis="BE", status="sourced", source=ev)
    if kind: d["kind"] = kind
    return d
BUDGET_LINES = [
 B("becc_2026_27_total_payments", "2026-27", "Bengaluru East City Corporation", "Total outlay", 3889.98, "print_becc_2026"),
 B("bscc_2026_27_total_payments", "2026-27", "Bengaluru South City Corporation", "Total outlay", 3825.95, "print_bscc_2026"),
 B("bscc_2026_27_total_receipts", "2026-27", "Bengaluru South City Corporation", "Total receipts", 3826.43, "print_bscc_2026", kind="receipt"),
 B("bwcc_2026_27_total_receipts", "2026-27", "Bengaluru West City Corporation", "Total revenue (receipts)", 4732.81, "bwcc_highlights_2026", kind="receipt"),
] + [B(f"gba_2025_26_interim_{k.lower()}", "2025-26", f"Bengaluru {k} City Corporation", "GBA interim allocation", v, "hans_gba_interim_2025", level="category")
     for k, v in dict(East=1766, West=1710.6, North=1599.6, Central=1478.4, South=1423.2).items()]
