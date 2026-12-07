"""Batch 2026-11-28: second set of documents from 27 Nov 2026 (night, US Eastern).

- West City Corporation full budget workbook (function-wise abstract) -> all five corporations comparable by function
- GBA's own 2026-27 budget (Rs 1,767.91 crore; news reports) - separate from the five corporations
- BBMP coded line-item budgets 2016-17, 2019-20, 2020-21 (OpenCity CSVs)
- CEA CO2 Baseline Database v22 (grid factor 2025-26), India GHG Program transport factors (road, rail, air), OWID food footprints
- MoSPI HCES 2023-24 final report: Karnataka urban MPCE fractiles, deciles, category breakdown, cereal quantities
- KPTCL/SLDC snapshot (28 Nov 2026 07:48), KPTCL procedures (FTC, FSDSM, AMR metering), IMD post-monsoon district rainfall
- CAG Report No. 7 of 2026 (Bangalore Metro, confirmed from the CAG press release)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from grid_factor import GRID_KG_PER_KWH
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(ROOT, "data_raw")
BATCH = "2026-11-28-power-household-factors"
U = "uploads/"


def EV(id, title, authors, year, type, grade, key, use, url="", local_file="", peer=False, topics=(), numbers="", place="Karnataka"):
    d = dict(id=id, title=title, authors=authors, year=year, type=type, peer_reviewed=peer, evidence_grade=grade, key_points=key,
             use_note=use, topics=list(topics), place=place, numbers=numbers, batch=BATCH)
    if url: d["url"] = url
    if local_file: d["local_file"] = local_file
    return d


CAG = "Comptroller and Auditor General of India"
EVIDENCE = [
 EV("bwcc_budget_2026_27_workbook", "Bengaluru West City Corporation budget 2026-27 (function-wise abstracts, workbook)", "BWCC (workbook compiled from the budget book, June 2026)", 2026, "dataset", "descriptive",
    "Total payments 2026-27 BE Rs 4,732.7 crore; Public Works Rs 3,270 crore (69%); SWM Rs 515 crore; Social Welfare Rs 209 crore.",
    "Third-party extraction of the budget book (page 6); cross-check against the PDF. 2025-26 columns cover only 2 Sep 2025 to 31 Mar 2026.",
    local_file="data_raw/budgets/bwcc_2026_27.xlsx", topics=["municipal_finance"], place="Bengaluru"),
 EV("gba_budget_2026_27", "Greater Bengaluru Authority budget 2026-27 (approved by the GBA Executive Committee, 20 March 2026)", "GBA (as reported by Deccan Herald)", 2026, "news", "news",
    "GBA's own budget: receipts Rs 1,767.91 crore, expenditure Rs 1,767.55 crore, largely government grants, loans and contributions; separate from the five corporations' budgets.",
    "Get the GBA budget document itself for heads of account.", url="https://www.deccanherald.com/india/karnataka/bengaluru/gba-eyes-rs-1767-crore-revenue-as-new-fiscal-begins-leans-on-govt-support-3959921",
    topics=["municipal_finance", "governance_data"], place="Bengaluru"),
 EV("bbmp_line_items_2016_2021", "BBMP budget line items (department, head, code): 2016-17, 2019-20, 2020-21", "BBMP via OpenCity", 2020, "dataset", "descriptive",
    "Coded payment and receipt lines with accounts, budget and revised estimates (about 1,500 lines a year).", "Long time series by department and work; five of the shared files were the same 2016-17 table.",
    local_file="data_raw/budgets/bbmp_line_items/", topics=["municipal_finance"], place="Bengaluru"),
 EV("cea_v22", "CO2 Baseline Database for the Indian Power Sector, Version 22.0", "Central Electricity Authority", 2026, "dataset", "descriptive",
    "User Guide v22.0 (August 2026), Table S: weighted average grid emission factor including RE and captive, adjusted for cross-border transfers, 0.675 tCO2/MWh in 2025-26 (1189.04 Mt / 1761.28 BU); 0.727 in 2023-24 and 0.710 in 2024-25 (restated). Operating margin 0.963, build margin 0.446, combined margin 0.705. Fossil stations only (excluding RE): 0.818 (0.823 not adjusted). Not adjusted for cross-border transfers (Table 4): 0.678 in 2025-26, combined margin 0.708.",
    "Use the weighted average (incl. RE, adjusted for transfers) for consumption footprints; combined margin for project additionality.",
    url="https://cea.nic.in/api/cdm-report-version/view-pdf/en/82", local_file="data_raw/energy/cea_co2_baseline_v22.xlsx",
    topics=["energy_power", "climate_risk"], place="India"),
 EV("indiaghgp_road_2015", "India Specific Road Transport Emission Factors (Version 1.0)", "India GHG Program (WRI India, CII, TERI)", 2015, "report", "descriptive",
    "Motorcycles 0.029-0.054 kg CO2/km by engine size; scooters 0.033-0.035; CNG auto 0.108 kg CO2/km; petrol hatchback under 1400 cc 0.130; intra-city bus 0.0152 kg CO2/passenger-km.",
    "Tank-to-wheel factors, 2015 fleet; update with newer ARAI fuel efficiency.", local_file=U + "4ca570e7-Road_Transport_Technical_Paper.pdf", topics=["transport_traffic", "climate_risk"], place="India"),
 EV("indiaghgp_rail_2015", "India Specific Rail Transport Emission Factors (Version 1.0)", "India GHG Program", 2015, "report", "descriptive",
    "Indian Railways passenger transport about 0.008 kg CO2/passenger-km (suburban 0.007976, 2014-15).", "Not a metro factor; metro needs BMRCL traction energy and ridership.",
    local_file=U + "c771e7e2-Rail_Transport_Emission.pdf", topics=["transport_traffic"], place="India"),
 EV("indiaghgp_air_2015", "India Specific Air Transport Emission Factors (Version 1.0)", "India GHG Program", 2015, "report", "descriptive",
    "Domestic air passenger and freight factors.", "For high-income household travel footprints.", local_file=U + "e50b0595-AIR_Transport_Emission.pdf", topics=["transport_traffic"], place="India"),
 EV("owid_food_ghg", "Greenhouse gas emissions per kilogram of food product (Poore and Nemecek 2018, via Our World in Data)", "Poore J, Nemecek T; Our World in Data", 2018, "dataset", "modelled",
    "Global median life-cycle emissions (land use to retail) for 37 products, e.g. rice 4.45, milk 3.15, poultry 9.87, lamb and mutton 39.72, eggs 4.67 kg CO2e/kg.",
    "Global medians; the India-specific farm-gate set (Vetter 2017) stays the default and OWID is kept as an alternative.", local_file="data_raw/food/owid_ghg_per_kg_food.csv", peer=True,
    topics=["food_security", "climate_risk"], place="Global"),
 EV("hces_2023_24_report", "Survey on Household Consumption Expenditure: 2023-24 (NSS Report No. 592)", "NSO, MoSPI", 2025, "report", "descriptive",
    "Karnataka urban MPCE Rs 8,076 (Rs 8,169 with imputation); food 37.7% of spending; rent Rs 967, conveyance Rs 674; cereals 7.38 kg/person/month (rice 4.88, wheat 1.36, coarse grains 1.11); Gini 0.290.",
    "Primary source for consumption segments and food basket.", local_file=U + "948ab6c4-Final_Report_HCES_2023-24L.pdf", topics=["poverty_livelihoods", "food_security"]),
 EV("sldc_snapshot_20261128", "Karnataka SLDC live dashboard snapshot, 28 Nov 2026 07:48", "KPTCL State Load Dispatch Centre", 2026, "dataset", "descriptive",
    "State demand 15,381 MW: central generating stations (drawal) 7,486, thermal 2,767, thermal IPP 1,077, hydro 1,206, solar 1,093, wind 960, other NCE 620; BESCOM 6,200 MW of 13,265 MW across ESCOMs (47%).",
    "One morning reading; daily load curves needed for the power model.", url="https://kptclsldc.in/Load_Wind.aspx", topics=["energy_power"]),
 EV("kptcl_ftc_2026", "Circular: First Time Charging (FTC) procedure (KPTCL, 15 June 2026)", "KPTCL", 2026, "policy_document", "descriptive",
    "Procedure under the Karnataka Electricity Grid Code 2025 for energising new or modified grid elements.", "Regulatory context for adding solar, storage and substations.",
    local_file=U + "d3d51f42-Circular_-_FTC.pdf", topics=["energy_power"]),
 EV("kptcl_fsdsm_2026", "Procedure for forecasting, scheduling and deviation settlement of wind and solar generation (2026 regulations)", "KPTCL SLDC", 2026, "policy_document", "descriptive",
    "Forecasting and deviation-settlement rules for wind, solar and hybrid sellers.", "Constraint for renewable integration scenarios.", local_file=U + "e73dd6c6-FSDSM_PROCEDURE.pdf", topics=["energy_power"]),
 EV("kptcl_amr_re", "Procedure for metering, communication, monitoring and reporting of renewable energy plants of obligated entities (AMR)", "KPTCL SLDC", 2024, "policy_document", "descriptive",
    "Metering procedure for captive renewable plants (at least 250 kW) counted towards RPO under KERC regulations.", "Data source path for captive solar.",
    local_file=U + "ff11f2c7-AMR-Procedure_of_Metering_website.pdf", topics=["energy_power"]),
 EV("imd_district_rain_2026_pm", "State-wise distribution of districts by rainfall category, 1 Oct to 27 Nov 2026", "India Meteorological Department", 2026, "dataset", "descriptive",
    "Karnataka: of 31 districts, 14 large deficient, 11 deficient, 6 normal, none excess, in the 2026 post-monsoon season to 27 Nov.", "Drought signal for water and food scenarios.",
    local_file=U + "c022633f-DISTRICT_DISTRIBUTION_STATEWISE_COUNTRY_INDIA_cd.pdf", topics=["climate_risk", "water_supply", "farmer_welfare"]),
 EV("cag_metro_7_2026", "Implementation of Phase 1 and Phase 2 of Bangalore Metro Rail Project by BMRCL (Report No. 7 of 2026)", CAG, 2026, "report", "descriptive",
    "Phase 1 peak-hour peak-direction traffic in 2021 was 6,429-8,852 against projections of about 15,000; land acquisition costs rose Rs 6,603.39 crore; farebox revenue Rs 1,758 crore against Rs 7,737 crore projected; combined bus and metro ridership below earlier bus-only ridership.",
    "Verified from the CAG press release (10 Aug 2026). Download the full report (13 MB) from cag.gov.in.",
    url="https://cag.gov.in/en/audit-report/details/125921", topics=["transport_traffic", "municipal_finance"], place="Bengaluru"),
 EV("energy_atlas", "India Energy Atlas (energymap.in): live state demand, fuel mix, IEX prices; API and MCP connector", "India Energy Atlas (private)", 2026, "website", "descriptive",
    "Karnataka 28 Nov 2026 05:45: demand 12,294 MW, coal 65.8% of modelled in-state mix, 675 gCO2/kWh, importing about 5,450 MW. Free and student keys allow 100 calls a day.",
    "Third-party aggregator of SLDC and CEA data with a public API; cite primary sources where possible.",
    url="https://www.energymap.in/developer/mcp", topics=["energy_power"]),
]

# ---------------- West function lines and the GBA's own budget
import openpyxl
FN = {"Council": ["governance_data"], "General Administration": ["governance_data"], "Revenue": ["municipal_finance"],
      "Town Planning and Regulation": ["housing_informal", "governance_data"], "Public Works": ["roads_infrastructure", "flooding_drainage", "transport_traffic"],
      "Solid Waste Management": ["solid_waste"], "Public Health-General": ["public_health", "stray_animals_onehealth"], "Public Health-Medical": ["public_health"],
      "Horticulture": ["heat_greening"], "Urban Forestry": ["heat_greening"], "Public Education": ["poverty_livelihoods"], "Social Welfare": ["poverty_livelihoods", "food_security"]}
ws = openpyxl.load_workbook(os.path.join(RAW, "budgets", "bwcc_2026_27.xlsx"), read_only=True, data_only=True)["4_Payments_Abstract"]
WEST = {}
for r in ws.iter_rows(values_only=True):
    name = str(r[1] or "").split("  ", 1)[-1].strip()
    if name in FN: WEST[name] = float(r[5])
BUDGET_LINES = [dict(id=f"bwcc_2026_27_fn{i + 1:02d}", year="2026-27", body="Bengaluru West City Corporation", head=h, amount_crore=round(WEST[h] / 100, 2), topics=FN[h],
                     level="function", basis="BE", status="derived", source="bwcc_budget_2026_27_workbook") for i, h in enumerate(FN)]
BUDGET_LINES.append(dict(id="gba_2026_27_total", year="2026-27", body="Greater Bengaluru Authority", head="Total expenditure (GBA's own budget)", amount_crore=1767.55,
                         topics=["governance_data", "municipal_finance"], level="total", basis="BE", status="sourced", source="gba_budget_2026_27"))

# ---------------- factors
FACTOR_UPDATES = {
 "f_grid": dict(value=GRID_KG_PER_KWH, status="sourced", evidence_id="cea_v22", notes="FY 2025-26 weighted average incl. RE and captive, adjusted for cross-border transfers (CEA v22 Table S)"),
 "f_motorcycle": dict(value=0.0324, status="sourced", evidence_id="indiaghgp_road_2015", notes="Motorcycle under 135 cc; range 0.029-0.054 by engine size"),
 "f_car": dict(value=0.130, status="sourced", evidence_id="indiaghgp_road_2015", notes="Petrol hatchback under 1400 cc; SUVs 0.19-0.27"),
 "f_bus": dict(value=0.015161, status="sourced", evidence_id="indiaghgp_road_2015", notes="Intra-city bus per passenger-km"),
 "f_auto": dict(value=0.0718, status="derived", evidence_id="indiaghgp_road_2015", notes="CNG auto 0.10768 kg CO2/km divided by an assumed 1.5 passengers"),
 "f_metro": dict(notes="Placeholder: Indian Railways suburban is 0.008 kg CO2/pkm (indiaghgp_rail_2015) but metro needs BMRCL traction energy x grid factor / ridership"),
}
import csv
OWID_MAP = {"Rice": "Rice", "Wheat & Rye": "Wheat", "Maize": "Maize", "Other Pulses": "Pulses", "Other Vegetables": "Other vegetables", "Other Fruit": "Other fruit",
            "Milk": "Milk", "Poultry Meat": "Poultry", "Lamb & Mutton": "Mutton", "Eggs": "Eggs", "Groundnuts": "Groundnuts", "Cane Sugar": "Cane sugar",
            "Fish (farmed)": "Farmed fish", "Pig Meat": "Pork", "Beef (dairy herd)": "Beef (dairy herd)", "Cheese": "Cheese", "Tomatoes": "Tomatoes", "Potatoes": "Potatoes", "Coffee": "Coffee"}
FACTORS = [dict(id="f_owid_" + v.lower().replace(" ", "_").replace("(", "").replace(")", ""), domain="food", item=v + " (global median)", value=float(r["Greenhouse gas emissions per kilogram"]),
                unit="kg CO2e/kg", scope="lifecycle", status="sourced", evidence_id="owid_food_ghg", region="Global", notes="Land use to retail; alternative to the India farm-gate set")
           for r in csv.DictReader(open(os.path.join(RAW, "food", "owid_ghg_per_kg_food.csv"), encoding="utf-8")) for k, v in OWID_MAP.items() if r["Entity"] == k]

# ---------------- household parameters from HCES 2023-24 (Karnataka urban)
FRACTILES = [(0, 5, 2556), (5, 10, 3400), (10, 20, 4120), (20, 30, 4918), (30, 40, 5648), (40, 50, 6450), (50, 60, 7383), (60, 70, 8472), (70, 80, 9936),
             (80, 90, 12244), (90, 95, 15469), (95, 100, 21748)]
ALL = 8076
def seg(lo, hi):
    rows = [(b - a, m) for a, b, m in FRACTILES if a >= lo and b <= hi]
    return round(sum(w * m for w, m in rows) / sum(w for w, _ in rows) / ALL, 2)
H = "hces_2023_24_report (Karnataka urban)"
PARAM_UPDATES = {
 ("household", "rice_kg"): dict(value=4.879, status="sourced", source=H + ", Statement 5U"),
 ("household", "wheat_kg"): dict(value=1.357, status="sourced", source=H + ", Statement 5U"),
 ("household", "other_cereals_kg"): dict(value=1.144, status="sourced", source=H + ", Statement 5U: coarse grains 1.113 + other cereals 0.031"),
 ("household", "seg_low_share"): dict(value=0.30, status="sourced", source="Definition: bottom 30% of persons by MPCE (" + H + ")"),
 ("household", "seg_mid_share"): dict(value=0.50, status="sourced", source="Definition: 30th-80th percentile by MPCE"),
 ("household", "seg_high_share"): dict(value=0.20, status="sourced", source="Definition: top 20% by MPCE"),
 ("household", "seg_low_mult"): dict(value=seg(0, 30), status="derived", source=H + ", Statement 2U: mean MPCE of bottom 30% / Rs 8,076"),
 ("household", "seg_mid_mult"): dict(value=seg(30, 80), status="derived", source=H + ", Statement 2U: mean MPCE of 30-80% / Rs 8,076"),
 ("household", "seg_high_mult"): dict(value=seg(80, 100), status="derived", source=H + ", Statement 2U: mean MPCE of top 20% / Rs 8,076"),
}
NEW_PARAMETERS = [
 dict(id="mpce_urban", module="household", label="Average monthly per-capita consumption, urban Karnataka", value=8076, unit="Rs/person/month", status="sourced", source=H, low=2556, high=21748),
 dict(id="food_share_urban", module="household", label="Food share of urban spending", value=0.377, unit="fraction", status="sourced", source=H + ", Table 3.6"),
 dict(id="gini_urban", module="household", label="Gini of urban consumption, Karnataka", value=0.290, unit="index", status="sourced", source=H + ", Table 3.16"),
]

# ---------------- data files
CATS = [("cereal", 290.39), ("gram", 13.87), ("pulses", 104.69), ("sugar", 35.10), ("salt", 4.51), ("milk and milk products", 366.70), ("vegetables", 258.37),
        ("fruits (fresh)", 230.82), ("fruits (dry)", 105.87), ("egg, fish and meat", 316.29), ("edible oil", 121.77), ("spices", 182.56),
        ("beverages, processed food etc.", 1010.95), ("pan, tobacco and intoxicants", 234.26), ("fuel and light", 344.73), ("toilet articles", 243.33),
        ("other household consumables", 195.16), ("education", 508.44), ("medical (hospitalisation)", 161.71), ("medical (non-hospitalisation)", 240.82),
        ("conveyance", 673.54), ("consumer services excl. conveyance", 404.46), ("entertainment", 146.46), ("rent", 967.30), ("other taxes and cesses", 31.78),
        ("clothing and bedding", 315.29), ("footwear", 58.93), ("durable goods", 507.50)]
HCES = dict(source="hces_2023_24_report", state="Karnataka", sector="Urban", year="2023-24",
            mpce=dict(without_imputation=8076, with_imputation=8169, rural_without=4903, rural_with=5068, urban_2022_23=7666),
            fractiles=[dict(range=f"{a}-{b}", mpce=m) for a, b, m in FRACTILES],
            deciles=dict(zip(["P10", "P20", "P30", "P40", "P50", "P60", "P70", "P80", "P90"], [3648, 4529, 5289, 5994, 6914, 7899, 9110, 10867, 14033])),
            by_household_type=dict(self_employed=6905, regular_wage_salary=9800, casual_labour=5653, others=10108),
            categories_rs_per_person_month=dict(CATS), food_total=3041.91, nonfood_total=5033.72,
            cereals_kg_per_person_month=dict(rice=4.879, wheat=1.357, coarse_grains=1.113, other=0.031, total=7.380), gini=0.290)
SLDC = dict(source="sldc_snapshot_20261128", time="2026-11-28T07:48+05:30", frequency_hz=50.02, state_demand_mw=15381,
            supply_mw=dict(thermal=2767, thermal_ipp=1077, hydro=1206, wind=960, solar=1093, other_ncep=620, cgs_drawal=7486, pavagada_kspdcl=494),
            escom_mw=dict(BESCOM=6200, HESCOM=2554, GESCOM=1566, CESC=1575, MESCOM=1370))
RAIN = dict(source="imd_district_rain_2026_pm", period="2026-10-01 to 2026-11-27", state="Karnataka", districts=31,
            large_excess=0, excess=0, normal=6, deficient=11, large_deficient=14, no_rain=0, no_data=0)
EXTRA_FILES = {"cities/bengaluru/data/hces_2023_24_karnataka_urban.json": HCES, "cities/bengaluru/data/sldc_snapshot_20261128.json": SLDC,
               "cities/bengaluru/data/imd_district_rain_2026_postmonsoon.json": RAIN}

# ---------------- cases
def _case():
    import sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from contexts import ctx
    return [dict(id="bangalore_metro_ph1_2", title="Namma Metro Phase 1 and 2 (CAG Report No. 7 of 2026)", place=dict(city="Bengaluru", country="India", level="city"),
                 period="2006-2023", topics=["transport_traffic", "municipal_finance"], intervention_type="infrastructure",
                 description="Heavy metro built by BMRCL (50:50 Government of India and Karnataka)",
                 outcome=dict(status="mixed", summary="The network runs and carries riders, but Phase 1 peak traffic in 2021 was about half of projections, land costs rose Rs 6,603 crore, farebox revenue was under a quarter of projections, and combined bus and metro ridership fell below earlier bus ridership", metrics=[]),
                 context=ctx("bengaluru"), preconditions=["dedicated_agency"], mechanism="", cost_class="high", levers=[], evidence_grade="descriptive", sources=[],
                 lessons="Plan metro with a mobility plan, bus integration and land-value capture; ridership forecasts drive the financial case", verification="verified",
                 evidence_ids=["cag_metro_7_2026"], batch=BATCH)]
CASES = _case()
