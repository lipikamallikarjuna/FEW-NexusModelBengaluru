"""Bengaluru water balance: supply by source vs demand, groundwater overdraft, pumping energy."""
ID = "water"
METHODS = ["urban_water_balance", "iwa_water_audit"]
REQUIRES = ["demand_2026_mld", "cauvery_mld", "stage5_mld", "stage5_uptake_pct", "stage6_mld", "stage6_on", "demand_growth_pct",
            "demand_cut_pct", "nrw_pct", "reuse_pct", "rwh_mld", "gw_safe_mld", "kwh_cauvery"]
KWH_GW, KWH_REUSE = 0.6, 1.0  # placeholders, kWh/m3


def run(p, years=range(2026, 2051)):
    rows = []
    for y in years:
        demand = p["demand_2026_mld"] * (1 + p["demand_growth_pct"] / 100) ** (y - 2026) * (1 - p["demand_cut_pct"] / 100)
        piped = p["cauvery_mld"] + p["stage5_mld"] * p["stage5_uptake_pct"] / 100 + (p["stage6_mld"] if p["stage6_on"] and y >= 2030 else 0)
        delivered = piped * (1 - p["nrw_pct"] / 100)
        reuse = 0.8 * min(demand, delivered + p["gw_safe_mld"]) * p["reuse_pct"] / 100
        gw = max(0.0, demand - delivered - reuse - p["rwh_mld"])
        overdraft = max(0.0, gw - p["gw_safe_mld"])
        gwh = (piped * p["kwh_cauvery"] + gw * KWH_GW + reuse * KWH_REUSE) * 365 / 1000
        rows.append(dict(year=y, demand_mld=demand, delivered_mld=delivered, reuse_mld=reuse, groundwater_mld=gw,
                         supply_gap_mld=overdraft, nrw_pct=p["nrw_pct"], energy_gwh=gwh,
                         water_energy_kwh_m3=gwh * 1e6 / max(1, (delivered + reuse + gw) * 365 * 1000)))
    return rows
