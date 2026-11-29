"""Budget lines for Bengaluru's city governments, from the budget books shared by the student.
Since 2025 the city is governed through the Greater Bengaluru Authority and five city corporations; each body is kept separate.
Amounts in Rs crore (budget books report Rs lakh; 1 crore = 100 lakh)."""
BNCC, BBMP = "Bengaluru North City Corporation", "BBMP"
SRC_N, SRC_J = "bncc_budget_2026_27", "janaagraha2025_bbmp"

def B(id, year, body, head, crore, topics, level, basis="BE", kind=None, status="sourced", source=SRC_N, share=None):
    d = dict(id=id, year=year, body=body, head=head, amount_crore=round(crore, 2), topics=list(topics), level=level, basis=basis, status=status, source=source)
    if kind: d["kind"] = kind
    if share is not None: d["share_pct"] = share
    return d
L = lambda lakh: lakh / 100  # lakh -> crore

# function code -> topics (first topic is the primary one used for allocation shares)
FUNCTION_TOPICS = {
 "01": ("Council", ["governance_data"]), "02": ("General Administration", ["governance_data"]),
 "03": ("Revenue", ["municipal_finance"]), "04": ("Town Planning and Regulation", ["housing_informal", "governance_data"]),
 "05": ("Public Works", ["roads_infrastructure", "flooding_drainage", "transport_traffic"]), "06": ("Solid Waste Management", ["solid_waste"]),
 "07": ("Public Health - General", ["public_health", "stray_animals_onehealth"]), "08": ("Public Health - Medical", ["public_health"]),
 "09": ("Horticulture", ["heat_greening"]), "10": ("Urban Forestry", ["heat_greening"]),
 "11": ("Public Education", ["poverty_livelihoods"]), "12": ("Social Welfare", ["poverty_livelihoods", "food_security"]),
}
BNCC_FUNCTION_PAYMENTS_LAKH = {"01": 547.50, "02": 18411.00, "03": 19097.75, "04": 46573.00, "05": 244376.53, "06": 53888.95,
                               "07": 9176.85, "08": 1395.00, "09": 8207.00, "10": 1166.00, "11": 2291.80, "12": 28989.27}
BUDGET_LINES = [B(f"bncc_2026_27_fn{c}", "2026-27", BNCC, FUNCTION_TOPICS[c][0], L(v), FUNCTION_TOPICS[c][1], "function")
                for c, v in BNCC_FUNCTION_PAYMENTS_LAKH.items()]
BUDGET_LINES += [
 B("bncc_2026_27_total_payments", "2026-27", BNCC, "Total payments", L(434120.64), ["municipal_finance"], "total"),
 # payment categories (budget summary)
 B("bncc_2026_27_establishment", "2026-27", BNCC, "Establishment expenses", L(47697.50), ["governance_data"], "category", kind="revenue"),
 B("bncc_2026_27_admin", "2026-27", BNCC, "Administrative expenses", L(11069.00), ["governance_data"], "category", kind="revenue"),
 B("bncc_2026_27_swm_rev", "2026-27", BNCC, "Solid waste management expenses", L(30127.50), ["solid_waste"], "category", kind="revenue"),
 B("bncc_2026_27_om", "2026-27", BNCC, "Operations and maintenance", L(31210.60), ["roads_infrastructure"], "category", kind="revenue"),
 B("bncc_2026_27_programme", "2026-27", BNCC, "Programme expenses", L(32134.77), ["poverty_livelihoods", "public_health"], "category", kind="revenue"),
 B("bncc_2026_27_cap_own", "2026-27", BNCC, "Capital: BNCC public works", L(88761.53), ["roads_infrastructure"], "category", kind="capital"),
 B("bncc_2026_27_cap_gba", "2026-27", BNCC, "Capital: contribution to B-SMILE and GBA (Premium FAR, ad fees, Brand Bengaluru)", L(64840.00), ["transport_traffic", "roads_infrastructure"], "category", kind="capital"),
 B("bncc_2026_27_cap_goi", "2026-27", BNCC, "Capital: Government of India grant works", L(15329.00), ["roads_infrastructure"], "category", kind="capital"),
 B("bncc_2026_27_cap_gok", "2026-27", BNCC, "Capital: Government of Karnataka grant works", L(78227.00), ["roads_infrastructure"], "category", kind="capital"),
 B("bncc_2026_27_cap_bonds", "2026-27", BNCC, "Capital: municipal bond-financed works", L(20000.00), ["municipal_finance"], "category", kind="capital"),
 # receipts
 B("bncc_2026_27_r_property", "2026-27", BNCC, "Property tax, cess and tax-related receipts", L(111299.38), ["municipal_finance"], "category", kind="receipt"),
 B("bncc_2026_27_r_nontax", "2026-27", BNCC, "Non-tax receipts", L(134279.73), ["municipal_finance"], "category", kind="receipt"),
 B("bncc_2026_27_r_far", "2026-27", BNCC, "Premium FAR fees (new policy)", L(42000.00), ["municipal_finance", "housing_informal"], "line_item", kind="receipt"),
 B("bncc_2026_27_r_ad", "2026-27", BNCC, "Advertisement fee (new policy)", L(5400.00), ["municipal_finance"], "line_item", kind="receipt"),
 B("bncc_2026_27_r_bonds", "2026-27", BNCC, "Borrowing (municipal bonds) and incentives", L(22600.00), ["municipal_finance"], "line_item", kind="receipt"),
 B("bncc_2026_27_r_gok_rev", "2026-27", BNCC, "Karnataka revenue grants", L(10397.00), ["municipal_finance"], "category", kind="receipt"),
 B("bncc_2026_27_r_cap_grants", "2026-27", BNCC, "Capital grants (GoI 153.29 + GoK 782.27 + other 10 crore)", L(94556.00), ["municipal_finance"], "category", kind="receipt"),
 B("bncc_2026_27_total_receipts", "2026-27", BNCC, "Total receipts", L(434255.86), ["municipal_finance"], "total", kind="receipt"),
]
# BBMP 2025-26 BE (Janaagraha analysis of BBMP budget books)
BBMP_FUNCTION_SHARES = {"Public Works": (72, ["roads_infrastructure", "flooding_drainage", "transport_traffic"]), "Solid Waste Management": (12, ["solid_waste"]),
                        "General Administration": (4, ["governance_data"]), "Social Welfare": (4, ["poverty_livelihoods", "food_security"]),
                        "Public Health": (3, ["public_health", "stray_animals_onehealth"]), "Revenue": (3, ["municipal_finance"]),
                        "Horticulture": (2, ["heat_greening"]), "Town Planning and Regulation": (1, ["housing_informal"]),
                        "Public Education": (1, ["poverty_livelihoods"]), "Urban Forestry": (0.3, ["heat_greening"])}
BBMP_TOTAL = 19927
# Janaagraha's function shares (BBMP_FUNCTION_SHARES) are superseded by the BBMP budget-book tables loaded in batch 2026-11-27d.
BUDGET_LINES += [
 B("bbmp_2025_26_total", "2025-26", BBMP, "Total outlay", BBMP_TOTAL, ["municipal_finance"], "total", source=SRC_J),
 B("bbmp_2025_26_dev_works", "2025-26", BBMP, "Development works", 12952.20, ["roads_infrastructure"], "category", kind="capital", source=SRC_J),
 B("bbmp_2025_26_om", "2025-26", BBMP, "Operation and maintenance", 1968.70, ["roads_infrastructure"], "category", kind="revenue", source=SRC_J),
 B("bbmp_2025_26_establishment", "2025-26", BBMP, "Establishment", 1751.23, ["governance_data"], "category", kind="revenue", source=SRC_J),
 B("bbmp_2025_26_swm", "2025-26", BBMP, "Solid waste management expenses", 1400, ["solid_waste"], "category", kind="revenue", source=SRC_J),
 B("bbmp_2025_26_programme", "2025-26", BBMP, "Programme expenses (health, education, welfare)", 857, ["public_health", "poverty_livelihoods"], "category", kind="revenue", source=SRC_J),
 B("bbmp_2025_26_admin", "2025-26", BBMP, "Administrative", 393, ["governance_data"], "category", kind="revenue", source=SRC_J),
 B("bbmp_2025_26_refunds", "2025-26", BBMP, "Refund of deposits and cess", 604, ["municipal_finance"], "category", source=SRC_J),
 B("bbmp_2025_26_r_property", "2025-26", BBMP, "Property tax (BE)", 4100, ["municipal_finance"], "line_item", kind="receipt", source=SRC_J),
 B("bbmp_2025_26_r_grants", "2025-26", BBMP, "Grants from centre and state", 8778.94, ["municipal_finance"], "category", kind="receipt", source=SRC_J),
]
# budget credibility: variance of actuals from estimates (Janaagraha), percent
VARIANCE = [dict(body=BBMP, year=y, receipts_pct=r, expenditure_pct=e, source=SRC_J) for y, r, e in
            [("2019-20", 41, 42), ("2020-21", None, 31), ("2021-22", 5, -12), ("2022-23", None, 13), ("2023-24", 23, 21)]]
# 2020-21 and 2022-23 receipt variances are not stated in the text; read them from the BBMP budget books
