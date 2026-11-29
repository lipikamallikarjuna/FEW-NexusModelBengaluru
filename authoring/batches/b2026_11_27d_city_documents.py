"""Batch 2026-11-27d: documents and data shared by the student on 27 Nov 2026 (evening).

- Budgets: Central (workbook), South and East (budget books), West (financial position), BBMP Budget Book Tables 2024-25 and 2025-26 (with actuals)
- 2023 street-dog survey (report, English and Kannada press notes, zone table)
- BMTC GTFS (Vonter/bmtc-gtfs, 2026) + DataMeet ward maps -> ward-level transit access (precomputed by engine.adapters.access.ward_coverage)
- Comprehensive Mobility Plan 2020 (final report) and the geo-referenced project list (anirudhgovind/bangalore-cmp-2020)
- CAG audits (BMTC, disaster management, PDS, public health, 73rd amendment, KRIDL, IPDS, primary education, monuments, RPWD; Odisha and UP waste)
- Transport and accessibility literature; AI-generated reading lists kept as unverified leads
Raw files are copied to data_raw/ so this batch rebuilds from them."""
import csv, json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(ROOT, "data_raw")
BATCH = "2026-11-27d-city-documents"
U = "uploads/"

def EV(id, title, authors, year, type, grade, key, use, url="", local_file="", peer=False, topics=(), numbers="", place="Karnataka"):
    d = dict(id=id, title=title, authors=authors, year=year, type=type, peer_reviewed=peer, evidence_grade=grade, key_points=key,
             use_note=use, topics=list(topics), place=place, numbers=numbers, batch=BATCH)
    if url: d["url"] = url
    if local_file: d["local_file"] = local_file
    return d

CAG = "Comptroller and Auditor General of India"
EVIDENCE = [
 # budgets
 EV("bccc_budget_2026_27", "Bengaluru Central City Corporation budget 2026-27 (function-wise abstracts, workbook)", "BCCC (workbook compiled from the budget book, June 2026)", 2026, "policy_document", "descriptive",
    "Total payments 2026-27 BE Rs 3,426.6 crore; Public Works Rs 2,077 crore (61%); SWM Rs 357 crore.", "Workbook is a third-party extraction of the budget book; cross-check against the PDF.",
    local_file="data_raw/budgets/bccc_2026_27.xlsx", topics=["municipal_finance"], place="Bengaluru"),
 EV("bscc_budget_2026_27", "Bengaluru South City Corporation: Revised Budget Estimates 2025-26 and Budget Estimates 2026-27", "BSCC", 2026, "policy_document", "descriptive",
    "Total payments 2026-27 BE Rs 3,826.0 crore; Public Works Rs 2,034 crore; SWM Rs 468 crore (function-wise abstract).", "Primary budget book.", local_file=U + "469afa0d-bscc-budget-2026-27-print.pdf",
    topics=["municipal_finance"], place="Bengaluru"),
 EV("becc_budget_2026_27", "Bengaluru East City Corporation: Revised Budget Estimates 2025-26 and Budget Estimates 2026-27", "BECC", 2026, "policy_document", "descriptive",
    "Total payments 2026-27 BE Rs 3,890.0 crore; Public Works Rs 1,928 crore; Town Planning Rs 674 crore; SWM Rs 429 crore.", "Primary budget book.", local_file=U + "3f1b1d49-final_book-becc_bud2627.pdf",
    topics=["municipal_finance"], place="Bengaluru"),
 EV("bwcc_finpos_2026_27", "Bengaluru West City Corporation financial position 2026-27 (budget book p.3, CSV)", "BWCC", 2026, "dataset", "descriptive",
    "Revenue payments Rs 1,739.5 crore, capital payments Rs 2,834.7 crore, extraordinary payments Rs 158.6 crore (2026-27 BE).", "Function-wise abstract still needed for West.",
    local_file="data_raw/budgets/bwcc_financial_position_2026_27.csv", topics=["municipal_finance"], place="Bengaluru"),
 EV("bbmp_budget_tables_2024_25", "BBMP Budget Book Tables 2024-25 (Excel)", "BBMP", 2024, "dataset", "descriptive",
    "Function-wise abstracts with Accounts 2022-23, BE 2023-24, RE 2023-24, BE 2024-25, plus coded line items.", "Source of BE 2023-24 for the variance check.",
    local_file="data_raw/budgets/bbmp_budget_tables_2024_25.xlsx", topics=["municipal_finance"], place="Bengaluru"),
 EV("bbmp_budget_tables_2025_26", "BBMP Budget Book Tables 2025-26 (Excel)", "BBMP", 2025, "dataset", "descriptive",
    "Function-wise abstracts with Accounts 2023-24, BE 2024-25, RE 2024-25, BE 2025-26, plus coded line items.", "Source of actual 2023-24 spending by function.",
    local_file="data_raw/budgets/bbmp_budget_tables_2025_26.xlsx", topics=["municipal_finance"], place="Bengaluru"),
 # dogs
 EV("bbmp_dog_survey_report_2023", "Report on BBMP Street Dog Estimate Survey 2023 (BBMP, WVS and ICAR-NIVEDI)", "BBMP; Worldwide Veterinary Service; ICAR-NIVEDI", 2023, "report", "descriptive",
    "Sight-resight survey of all wards; 2,79,335 dogs (95% CI 2,77,450-2,81,220), 71.8% neutered, 392 dogs per km2; Mahadevapura lowest neutering (59%) and largest count; Dasarahalli densest (763/km2).",
    "Scanned report (OCR needed for ward tables); zone table loaded from CSV.", local_file=U + "a24d3c4b-03083c6e-e3e0-4f26-a7d4-febd6e2ed8fd.pdf", topics=["stray_animals_onehealth"], place="Bengaluru",
    numbers="Zones: East 37,685; West 22,025; South 23,241; Dasarahalli 21,221; RR Nagar 41,266; Bommanahalli 39,183; Yelahanka 36,343; Mahadevapura 58,341"),
 # mobility
 EV("vonter_bmtc_gtfs", "bmtc-gtfs: unofficial GTFS of BMTC services (from the Namma BMTC 2.0 app)", "Vonter (GitHub)", 2026, "dataset", "descriptive",
    "Routes, stops, timetables and fares; 4,655 aggregated stops; the source app has known timetable errors.", "Used for ward-level stop access; treat frequencies as indicative.",
    url="https://github.com/Vonter/bmtc-gtfs", topics=["transport_traffic"], place="Bengaluru"),
 EV("datameet_wards", "Municipal Spatial Data: Bangalore ward maps (2012 wards with Census 2011 population; 2022 delimitation)", "DataMeet", 2022, "dataset", "descriptive",
    "198 wards (2012) with Census 2011 population, SC/ST counts and area; 243 wards (2022) from KGIS.", "Population base for access analysis (2011 counts; update with current estimates).",
    url="https://github.com/datameet/Municipal_Spatial_Data", topics=["governance_data"], place="Bengaluru"),
 EV("dult_cmp_2020_final", "Comprehensive Mobility Plan for Bengaluru, Final Report 2020", "DULT, Government of Karnataka", 2020, "report", "descriptive",
    "Base year 2015: public transport 48% of motorised peak-hour trips, two-wheelers 24%, car/taxi 21%, auto 8%; trip rate 1.24 (incl. walk); average trip length 2W 9.8 km, car 10.2 km, bus 12 km; BAU 2031 public transport falls to 36%.",
    "Primary source for mode shares and trip lengths.", local_file=U + "64e6a9f3-538f7e60-4546-4573-aafb-0a1da8787293.pdf", topics=["transport_traffic"], place="Bengaluru"),
 EV("govind_cmp_tracker", "Understanding the Comprehensive Mobility Plan for Bengaluru 2020 (project geo-referencing)", "Govind A (GitHub)", 2021, "dataset", "descriptive",
    "172 CMP projects geo-referenced and 218 queued (Dec 2021): junctions, foot-over-bridges, interchanges, parking, station access.", "Use to track CMP implementation spatially.",
    url="https://github.com/anirudhgovind/bangalore-cmp-2020", topics=["transport_traffic"], place="Bengaluru"),
 # CAG audits (Karnataka)
 EV("cag_bmtc_pa", "Performance Audit on Functioning of Bengaluru Metropolitan Transport Corporation (2017-18 to 2021-22)", CAG, 2024, "report", "descriptive",
    "6,799 buses and 5,547 schedules (2022); ridership fell from 44.37 lakh/day (2017-18) to 33.10 lakh (2019-20) before COVID; unscientific schedule planning, 12.6-29.1% overaged buses, excess dead kilometres; operating cost ratio rose from 134% to 223%; no fare revision since 2014-15; 62% of BMTC land vacant over 15 years.",
    "Documented decline of the bus system; inputs for the transport module.", local_file=U + "de9d1a1a-BMTC-CAG-Report-English-0675eb03cefc943.49495445_1.pdf", topics=["transport_traffic", "municipal_finance"], place="Bengaluru"),
 EV("cag_dm_2025", "Disaster Management in Karnataka (Report No. 8 of 2025, period 2018-23)", CAG, 2025, "report", "descriptive",
    "Floods every year 2018-22; all 31 districts drought-declared in 2023 with estimated crop loss Rs 65,594 crore; response force vacancies 67-96%; 43-52% of telemetric rain gauges/weather stations defective; flood-forecasting investment of Rs 2.45 crore ineffective.",
    "Failures in climate-risk preparedness.", local_file=U + "901128b9-REPORT-8-OF-2025---ENGLISH-0694389fd547e10.69426873_1.pdf", topics=["climate_risk", "flooding_drainage", "farmer_welfare"]),
 EV("cag_pds_2024", "Supply Chain Management of the Public Distribution System, Karnataka (Report No. 5 of 2024)", CAG, 2024, "report", "descriptive",
    "PDS serves 5.26 crore beneficiaries under 1.53 crore ration cards with 26.04 lakh MT of grain a year.", "Read for leakage and storage findings.", local_file=U + "6f73ad47-Public-Distribution-System-Report-5-English-0675bfdfa295c34.77186163.pdf", topics=["food_security"]),
 EV("cag_public_health_2024", "Public Health Infrastructure and Management of Health Services, Karnataka (Report No. 8 of 2024)", CAG, 2024, "report", "descriptive",
    "Shortage of about 45-53% of doctors/specialists in places; buildings worth Rs 228 crore not completed or handed over; health budget averaged about 4.3% of the state budget.",
    "Health-system capacity gaps.", local_file="uploads/PUBLIC-HEALTH-Report-No_-8-Eng-0675bff96bd2ca2_88544443.pdf", topics=["public_health"]),
 EV("cag_73rd_2024", "Implementation of the 73rd Constitutional Amendment Act, Karnataka (Report No. 10 of 2024)", CAG, 2024, "report", "descriptive",
    "Audit of decentralisation to rural local bodies (functions, funds, functionaries).", "Governance precondition evidence (rural; urban counterpart is the 74th amendment).",
    local_file="uploads/Constitutional-Amendment-Act-Eng-Report-10-compressed-0675c042be230e3_76713805.pdf", topics=["governance_data"]),
 EV("cag_kridl", "Performance Audit on Karnataka Rural Infrastructure Development Limited", CAG, 2022, "report", "descriptive",
    "Only 24,014 works (28%) completed; works split to stay under Rs 2 crore; unspent funds accumulated to Rs 17,320 crore by end of 2020-21.", "Failure of a state works agency.",
    local_file=U + "cf4246c7-CAG-Report-on-Performance-Audit-on-Karnataka-Rural-Infrastructure-Development-Limited-063f87d42028da6.60340196.pdf", topics=["roads_infrastructure", "governance_data"]),
 EV("cag_ipds_karnataka", "Implementation of the Integrated Power Development Scheme, Karnataka", CAG, 2024, "report", "descriptive",
    "Approved project cost Rs 1,378 crore, awarded Rs 1,721 crore, spent Rs 1,489 crore by ESCOMs (60% GoI grant, 30% loans, 10% own funds).", "Urban distribution upgrade outcomes.",
    local_file=U + "4afa9620-FINAL-IPADS-ENG-FOR-PRINT-069451e728f3563.16713623.pdf", topics=["energy_power"]),
 EV("cag_primary_education_2024", "Functioning of Primary Educational Institutions in Karnataka (Report No. 6 of 2024)", CAG, 2024, "report", "descriptive",
    "Audit of primary schools: infrastructure, teachers, outcomes.", "Social infrastructure context.", local_file=U + "6db504a1-PRIMARY-EDUATION-Report-No.-6-Eng-0675bfc96174733.79140937.pdf", topics=["poverty_livelihoods"]),
 EV("cag_monuments", "Preservation and Conservation of State Protected Historical Monuments and Antiquities in Karnataka", CAG, 2024, "report", "descriptive",
    "1,453 notified protected monuments (844 state-protected) as of March 2022.", "Heritage and traditional infrastructure (kalyanis, tanks).", local_file=U + "a4396364-Performance-Audit-on-Archeology-English-0675eb4ce3d13d2.13618931.pdf", topics=["traditional_knowledge"]),
 EV("cag_rpwd", "Implementation of the Rights of Persons with Disabilities Act 2016, Karnataka", CAG, 2024, "report", "descriptive",
    "Audit of disability rights implementation (accessibility of buildings and transport).", "Accessibility dimension for transport and public space.", local_file=U + "dba19b35-Full-Report-English-0669f99609b85c9.31581287.pdf", topics=["transport_traffic", "public_health"]),
 EV("cag_odisha_wmua", "Performance Audit on Waste Management in Urban Areas, Odisha (year ended March 2021)", CAG, 2022, "report", "descriptive",
    "State-level urban waste audit (comparator state).", "Failure and practice evidence for the waste registry.", local_file=U + "31ee7703-AR_PA_WMUA_3822_Press_ENGLISH-06389b99513da66.36402405.pdf", topics=["solid_waste"], place="Odisha"),
 EV("cag_up_swm_2025", "Solid Waste Management in Urban Areas, Uttar Pradesh (Report No. 1 of 2025)", CAG, 2025, "report", "descriptive",
    "State-level urban SWM audit (comparator state).", "Failure and practice evidence for the waste registry.", local_file=U + "a4e5d46c-Report-No.-1-UP-Solid-Waste-Mgt_English-_signed_20-06-2025-0689b2a336d2085.44753065.pdf", topics=["solid_waste"], place="Uttar Pradesh"),
 # literature and reports
 EV("msw_deep_dive", "Municipal Solid Waste Management in India: Policy and Technology Pathways for Climate Action (Deep Dive Report)", "(see report)", 2025, "report", "descriptive",
    "Policy and technology pathways for municipal waste and climate.", "Mine for processing technologies, costs and emission factors.", local_file=U + "d85fdc59-Deep-Dive-Report_for-Municipal_Solid_Waste.pdf", topics=["solid_waste", "climate_risk"], place="India"),
 EV("itf_income_inequality_mobility", "Income Inequality, Social Inclusion and Mobility", "International Transport Forum (OECD)", 2017, "report", "descriptive",
    "Lower-income groups face fewer transport options, worse service and worse travel conditions.", "Equity framing for transport and the access analysis.", local_file=U + "a2480221-income-inequality-social-inclusion-mobility.pdf", topics=["transport_traffic", "poverty_livelihoods"], place="Global"),
 EV("xvfc_urban_infra", "Study for the XV Finance Commission on Urban Infrastructure and Resilience (draft final report)", "XV Finance Commission study", 2020, "report", "descriptive",
    "Urban infrastructure investment needs and resilience building by ULBs.", "Benchmarks for budget-against-need.", local_file=U + "a6c25395-Urban_infrastructure_development_and_resilience_building_by_ULBs.pdf", topics=["municipal_finance", "climate_risk"], place="India"),
 EV("thomsen_drt_2026", "Reimagining rural transit: model-based insights into demand-responsive transportation", "Thomsen N, Liedtke G, et al.", 2026, "paper", "modelled",
    "Model-based assessment of demand-responsive transport for rural areas.", "Method for peripheral wards with poor bus coverage.", local_file=U + "e40bcc99-s11116-026-10746-6.pdf", peer=True, topics=["transport_traffic"], place="Germany"),
 EV("newmark_gtfs_accuracy", "Assessing GTFS Accuracy (Project 2017)", "Newmark GL (Mineta Transportation Institute)", 2024, "report", "descriptive",
    "Methods to assess how well GTFS schedules match operations.", "Validation method for the BMTC feed.", local_file=U + "b96b67fb-2017-Newmark-Public-Transit-Statistical-Analysis.pdf", topics=["transport_traffic"], place="USA"),
 EV("kuriakose_metro_access", "Developing Metro Rail-Based Accessibility in India: Existing Challenges and Prospects", "Kuriakose PN", 2025, "paper", "descriptive",
    "Metro accessibility challenges across Indian cities (Transportation Research Procedia 82).", "Context for metro last-mile analysis.", local_file=U + "ef77d5c2-1-s2.0-S2352146524003624-main.pdf", peer=True, topics=["transport_traffic"], place="India"),
 EV("kapai_nagpur_2sfca", "Measuring Service Gaps and Spatial Inequalities in Public Transit Access to Essential Urban Services: Evidence from Nagpur, India", "Kapai NA, Bahadure P", 2026, "paper", "modelled",
    "Transit-network floating-catchment framework on hexagonal grids; central areas well served, periphery deficient; inequality highest for higher education and green space.",
    "Method template for Bengaluru service access (health, schools, parks).", url="https://doi.org/10.1177/03611981261491709", peer=True, topics=["transport_traffic", "public_health"], place="Nagpur"),
 EV("liu_gtfs2stn", "Analyzing Transit Systems Using GTFS by Generating Spatiotemporal Transit Networks (GTFS2STN)", "Liu D, Guo J, Gu Y, ..., Brakewood C", 2025, "paper", "modelled",
    "Open tool converting GTFS into spatiotemporal networks for isochrones and travel-time variability; journey times within ~12% MAPE of Google Maps.", "Method for time-based access in Bengaluru.",
    url="https://doi.org/10.3390/info16010024", peer=True, topics=["transport_traffic"], place="Nashville"),
 EV("prakash2025_water", "Building Bengaluru's water future: identifying challenges and a strategic blueprint for sustainable management", "Prakash A", 2025, "paper", "descriptive",
    "Bengaluru water challenges and a strategic blueprint (Water Policy).", "Verified from the AI-generated list (title differs slightly); fetch full text.",
    url="https://doi.org/10.2166/wp.2025.086", peer=True, topics=["water_supply"], place="Bengaluru"),
 EV("cag_ngo_chennai_swm", "Solid Waste Management programme (Citizen consumer and civic Action Group, Chennai)", "CAG (Chennai NGO; not the auditor)", 2026, "website", "expert_opinion",
    "Advocacy for decentralised zero-waste, waste-picker inclusion, EPR and the plastics treaty; opposes incineration.", "NGO perspective; different organisation from the Comptroller and Auditor General.",
    url="https://www.cag.org.in", topics=["solid_waste"], place="Chennai"),
 EV("auditindia_index", "AuditIndia: index of CAG reports", "AuditIndia (third-party site)", 2026, "website", "news",
    "Index of CAG reports with summaries; 72 opened and page-cited, 1,391 records marked imported and unverified.", "Use only to find reports; cite the CAG originals (cag.gov.in). Some summaries look machine-generated.",
    local_file=U + "a0d9e5e4-attachment.txt", topics=["governance_data"], place="India"),
]

# ---------------- budget lines
def L(x): return round(float(x) / 100, 2)
FN = {"Council": ["governance_data"], "General Administration": ["governance_data"], "Revenue": ["municipal_finance"],
      "Town Planning and Regulation": ["housing_informal", "governance_data"], "Public Works": ["roads_infrastructure", "flooding_drainage", "transport_traffic"],
      "Solid Waste Management": ["solid_waste"], "Public Health-General": ["public_health", "stray_animals_onehealth"], "Public Health-Medical": ["public_health"],
      "Horticulture": ["heat_greening"], "Urban Forestry": ["heat_greening"], "Public Education": ["poverty_livelihoods"], "Social Welfare": ["poverty_livelihoods", "food_security"]}
ORDER = list(FN)

def B(id, year, body, head, crore, topics, level, source, basis="BE", status="sourced", kind=None):
    d = dict(id=id, year=year, body=body, head=head, amount_crore=round(crore, 2), topics=topics, level=level, basis=basis, status=status, source=source)
    if kind: d["kind"] = kind
    return d

def fn_lines(prefix, body, year, lakhs, source, status="sourced", basis="BE"):
    return [B(f"{prefix}_fn{i + 1:02d}", year, body, h, L(v), FN[h], "function", source, basis=basis, status=status) for i, (h, v) in enumerate(zip(ORDER, lakhs))]

SOUTH = [619.50, 17614.00, 24876.00, 44823.00, 203362.62, 46820.00, 8238.00, 1057.00, 5835.00, 1315.00, 1448.50, 26586.71]   # p. 'Function wise abstract - payments'
EAST = [507.35, 19055.07, 27444.52, 67377.70, 192783.51, 42879.10, 7349.10, 500.00, 5844.85, 439.50, 60.15, 24757.59]

def central():
    import openpyxl
    ws = openpyxl.load_workbook(os.path.join(RAW, "budgets", "bccc_2026_27.xlsx"), read_only=True, data_only=True)["4_Payments_Abstract"]
    vals = {r[1]: r[5] for r in ws.iter_rows(values_only=True) if r[1] in FN}
    return [float(vals[h]) for h in ORDER]

def bbmp_fn(fname, col):
    import openpyxl
    ws = openpyxl.load_workbook(os.path.join(RAW, "budgets", fname), read_only=True, data_only=True)["Table 5"]
    out = []
    for r in ws.iter_rows(values_only=True):
        if isinstance(r[0], int) and 1 <= r[0] <= 12: out.append(float(r[col]))
    return out

def west():
    rows = {r["Ref"]: r for r in csv.DictReader(open(os.path.join(RAW, "budgets", "bwcc_financial_position_2026_27.csv"), encoding="utf-8")) if r.get("Ref")}
    col = [k for k in next(iter(rows.values())) if k.startswith("Budget Estimate\n2026-27") or k.replace("\n", " ").startswith("Budget Estimate 2026-27")][0]
    return {ref: float(rows[ref][col]) for ref in ("B2", "C2", "D2")}

W = west()
CEN = central()
BBMP_ACT_2324 = bbmp_fn("bbmp_budget_tables_2025_26.xlsx", 2)   # Accounts 2023-24
BBMP_BE_2425 = bbmp_fn("bbmp_budget_tables_2025_26.xlsx", 3)
BBMP_ACT_2223 = bbmp_fn("bbmp_budget_tables_2024_25.xlsx", 2)   # Accounts 2022-23
BBMP_BE_2324 = bbmp_fn("bbmp_budget_tables_2024_25.xlsx", 3)
BBMP_BE_2526 = bbmp_fn("bbmp_budget_tables_2025_26.xlsx", 7)
BUDGET_LINES = (fn_lines("bscc_2026_27", "Bengaluru South City Corporation", "2026-27", SOUTH, "bscc_budget_2026_27")
                + fn_lines("becc_2026_27", "Bengaluru East City Corporation", "2026-27", EAST, "becc_budget_2026_27")
                + fn_lines("bccc_2026_27", "Bengaluru Central City Corporation", "2026-27", CEN, "bccc_budget_2026_27", status="derived")
                + fn_lines("bbmp_2023_24_act", "BBMP", "2023-24", BBMP_ACT_2324, "bbmp_budget_tables_2025_26", basis="actual")
                + fn_lines("bbmp_2023_24_be", "BBMP", "2023-24 (BE)", BBMP_BE_2324, "bbmp_budget_tables_2024_25")
                + fn_lines("bbmp_2022_23_act", "BBMP", "2022-23", BBMP_ACT_2223, "bbmp_budget_tables_2024_25", basis="actual")
                + fn_lines("bbmp_2024_25_be", "BBMP", "2024-25", BBMP_BE_2425, "bbmp_budget_tables_2025_26")
                + [B("bwcc_2026_27_rev_pay", "2026-27", "Bengaluru West City Corporation", "Revenue payments", L(W["B2"]), ["municipal_finance"], "category", "bwcc_finpos_2026_27", kind="revenue"),
                   B("bwcc_2026_27_cap_pay", "2026-27", "Bengaluru West City Corporation", "Capital payments", L(W["C2"]), ["roads_infrastructure"], "category", "bwcc_finpos_2026_27", kind="capital"),
                   B("bwcc_2026_27_xo_pay", "2026-27", "Bengaluru West City Corporation", "Extra-ordinary payments", L(W["D2"]), ["municipal_finance"], "category", "bwcc_finpos_2026_27"),
                   B("bwcc_2026_27_total_payments", "2026-27", "Bengaluru West City Corporation", "Total payments", L(W["B2"] + W["C2"] + W["D2"]), ["municipal_finance"], "total", "bwcc_finpos_2026_27")])
# BBMP 2025-26 function shares from Janaagraha are replaced by the budget-book figures
BUDGET_LINES += fn_lines("bbmp_2025_26_book", "BBMP", "2025-26 (book)", BBMP_BE_2526, "bbmp_budget_tables_2025_26")

# function-level budget credibility: actual 2023-24 vs BE 2023-24
FUNCTION_VARIANCE = [dict(body="BBMP", year="2023-24", function=h, budget_crore=L(be), actual_crore=L(a), variance_pct=round(100 * (a - be) / be, 1) if be else None,
                          source="bbmp_budget_tables_2024_25 (BE) and bbmp_budget_tables_2025_26 (actuals)")
                     for h, be, a in zip(ORDER, BBMP_BE_2324, BBMP_ACT_2324)]
FUNCTION_VARIANCE.append(dict(body="BBMP", year="2023-24", function="TOTAL", budget_crore=L(sum(BBMP_BE_2324)), actual_crore=L(sum(BBMP_ACT_2324)),
                              variance_pct=round(100 * (sum(BBMP_ACT_2324) - sum(BBMP_BE_2324)) / sum(BBMP_BE_2324), 1), source="BBMP budget tables"))

# ---------------- dog census by zone, transit access by ward
DOG_ZONES = [dict(zone=r["BBMP Zone"], dogs=int(r["Population"]), ci95=r["95% Confidence Interval (CI)"], neutered_pct=float(r["Neutered (%)"]),
                  area_km2=float(r["Area"]), dogs_per_km2=float(r["Dogs per sq. km"]), source="bbmp_dog_survey_report_2023")
             for r in csv.DictReader(open(os.path.join(RAW, "dogs", "dog_census_2023_zones.csv"), encoding="utf-8"))]
_acc = os.path.join(RAW, "gtfs", "ward_access_results.json")
ACCESS = json.load(open(_acc)) if os.path.exists(_acc) else {}

PARAM_UPDATES = {
 ("household", "two_wheeler_km"): dict(value=64, status="derived", source="dult_cmp_2020_final: 0.91 motorised trips/person/day x 24% two-wheeler share x 9.8 km x 30 days (city average, base year 2015)", low=30, high=300),
 ("household", "car_km"): dict(value=58, status="derived", source="dult_cmp_2020_final: 0.91 x 21% car/taxi x 10.2 km x 30 (city average)", low=20, high=600),
 ("household", "bus_km"): dict(value=140, status="derived", source="dult_cmp_2020_final: 0.91 x 48% public transport x 12 km x 30, minus metro share (city average, 2015)", low=50, high=400),
 ("household", "metro_km"): dict(value=17, status="assumption", source="Split of public-transport km to metro; update with BMRCL ridership", low=5, high=150),
 ("household", "auto_km"): dict(value=8, status="derived", source="dult_cmp_2020_final: 0.91 x 8% auto x 3.7 km x 30", low=4, high=60),
 ("traffic", "pt_share_pct"): dict(value=32, status="sourced", source="greenpeace_blr_mobility (draft CMP, all trips) — CMP 2020 final gives 48% of motorised peak-hour trips for 2015 (dult_cmp_2020_final); CAG shows BMTC ridership falling 2017-20", low=32, high=48),
}
NEW_PARAMETERS = [
 dict(id="pop_within_500m_any_stop", module="access", label="Population within 500 m of any bus stop", value=ACCESS.get("all_500m", {}).get("population_weighted_share", 0.914),
      unit="fraction", status="derived", source="engine.adapters.access.ward_coverage on vonter_bmtc_gtfs stops and datameet_wards (Census 2011 population)"),
 dict(id="pop_within_500m_frequent_stop", module="access", label="Population within 500 m of a stop with 100+ trips a day", value=ACCESS.get("frequent100_500m", {}).get("population_weighted_share", 0.732),
      unit="fraction", status="derived", source="as above, stops filtered by daily trip count"),
]

def CS(id, title, period, topics, itype, desc, status, summary, ev, lessons="", grade="descriptive", place=("Bengaluru", "bengaluru"), country="India", level="city", pre=()):
    from contexts import ctx
    return dict(id=id, title=title, place=dict(city=place[0], country=country, level=level), period=period, topics=topics, intervention_type=itype,
                description=desc, outcome=dict(status=status, summary=summary, metrics=[]), context=ctx(place[1]), preconditions=list(pre), mechanism="",
                lessons=lessons, cost_class="high", levers=[], evidence_grade=grade, sources=[], verification="verified", evidence_ids=ev, batch=BATCH)
CASES = [
 CS("bmtc_decline_2017_22", "BMTC bus service decline (CAG audit 2017-22)", "2017-2022", ["transport_traffic", "municipal_finance"], "institution",
    "Operation of the city bus system by BMTC", "failed",
    "Daily ridership fell from 44.37 lakh (2017-18) to 33.10 lakh (2019-20) even before COVID; operating cost ratio rose from 134% to 223%; unscientific schedules, overaged fleet, excess dead km, no fare revision since 2014-15",
    ["cag_bmtc_pa"], "Bus service quality and finances decline together without schedule planning and compensation for social fares", pre=["dedicated_agency"]),
 CS("karnataka_dm_preparedness", "Karnataka disaster preparedness (CAG audit 2018-23)", "2018-2023", ["climate_risk", "flooding_drainage", "farmer_welfare"], "institution",
    "State disaster management framework for floods and drought", "failed",
    "Response force vacancies 67-96%; 43-52% of rain gauges and weather stations defective; flood forecasting investment ineffective; 2023 drought crop loss estimated at Rs 65,594 crore",
    ["cag_dm_2025"], "Early-warning hardware without maintenance and staffing fails", place=("Karnataka", "karnataka"), level="state"),
 CS("kridl_works", "Karnataka Rural Infrastructure Development Limited works delivery (CAG)", "2016-2021", ["roads_infrastructure", "governance_data"], "institution",
    "State agency executing rural and urban works on nomination", "failed",
    "Only 28% of works completed; works split to avoid tendering thresholds; Rs 17,320 crore of unspent funds accumulated",
    ["cag_kridl"], "Nomination-based execution without completion tracking leaks money and time", place=("Karnataka", "karnataka"), level="state"),
]
METHODS = []
def _M():
    import sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from methods import M
    return [dict(M("floating_catchment_2sfca", "Two-step floating catchment area (2SFCA and variants)", "spatial", "method", "Luo and Wang (2003); Kapai and Bahadure (2026)",
                   "Accessibility combining supply, demand and distance decay; used for health, schools, parks via transit", ["transport_traffic", "public_health", "heat_greening"]), evidence_ids=["kapai_nagpur_2sfca"], batch=BATCH),
            dict(M("gtfs_spatiotemporal", "GTFS spatiotemporal transit networks (GTFS2STN)", "spatial", "tool", "Liu et al. (2025)", "Time-expanded transit network for isochrones and travel-time variability",
                   ["transport_traffic"]), evidence_ids=["liu_gtfs2stn"], batch=BATCH),
            dict(M("gtfs_accuracy", "GTFS accuracy assessment", "statistics", "method", "Newmark (2024)", "Compare scheduled GTFS with observed operations", ["transport_traffic", "governance_data"]),
                 evidence_ids=["newmark_gtfs_accuracy"], batch=BATCH),
            dict(M("drt_model", "Demand-responsive transport modelling", "simulation", "model", "Thomsen et al. (2026)", "Agent/model-based design of on-demand services for low-density areas",
                   ["transport_traffic", "poverty_livelihoods"]), evidence_ids=["thomsen_drt_2026"], batch=BATCH),
            dict(M("ward_stop_coverage", "Population-weighted ward coverage of transit stops", "spatial", "method", "This project (DataMeet wards + BMTC GTFS)",
                   "Share of each ward within walking distance of any / frequent stops, weighted by population", ["transport_traffic", "poverty_livelihoods"], twin="in_twin"),
                 evidence_ids=["vonter_bmtc_gtfs", "datameet_wards"], batch=BATCH)]
METHODS = _M()

LEADS = [dict(title=t, ai_summary=s, source="Google AI Mode list pasted by the student (AI-generated)", status="unverified",
              note="Spot check (27 Nov 2026): 1 of 4 sampled titles found (with different wording); treat every title as a search lead")
         for t, s in json.load(open(os.path.join(RAW, "docs", "ai_generated_paper_leads.json")))]
LEADS += json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "leads_extra.json")))
EXTRA_FILES = {"cities/bengaluru/budget_function_variance.json": FUNCTION_VARIANCE, "cities/bengaluru/data/dog_census_2023_zones.json": DOG_ZONES,
               "cities/bengaluru/data/ward_transit_access.json": ACCESS, "registry/leads.json": LEADS}
