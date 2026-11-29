"""CLEWs-style energy-water-land planning (OSeMOSYS via otoole if installed; else a one-year least-cost LP).

Chooses capacity for a target year to meet annual energy and peak demand at least annualised cost, with optional caps
on water use and land use, so trade-offs (e.g. ground solar on farmland vs rooftop solar; coal water use) are explicit.
write_osemosys_csv() exports the same technology set in otoole's CSV layout for a full OSeMOSYS run elsewhere."""
import csv, os
import numpy as np
from . import has

TECH = {  # fixed cost Rs crore per MW-yr, variable cost Rs/kWh, capacity factor, water m3/MWh, land ha/MW, firm credit, t CO2/MWh (placeholders)
    "solar_ground": dict(cost=0.45, var=0.0, cf=0.20, water=0.1, land=1.8, firm=0.05, co2=0.0),
    "solar_rooftop": dict(cost=0.60, var=0.0, cf=0.17, water=0.05, land=0.0, firm=0.05, co2=0.0),
    "agrivoltaic": dict(cost=0.55, var=0.0, cf=0.18, water=0.1, land=0.4, firm=0.05, co2=0.0),
    "wind": dict(cost=0.60, var=0.0, cf=0.30, water=0.0, land=0.3, firm=0.15, co2=0.0),
    "coal": dict(cost=1.20, var=2.5, cf=0.70, water=2.5, land=0.4, firm=0.85, co2=0.95),
    "battery_4h": dict(cost=0.35, var=0.0, cf=0.0, water=0.0, land=0.01, firm=0.90, co2=0.0),
}
def annual_cost(t, carbon_rs_t=0.0):
    d = TECH[t]; mwh = d["cf"] * 8760
    return d["cost"] + mwh * (d["var"] * 1000 + carbon_rs_t * d["co2"]) / 1e7  # crore per MW-yr


def run(p, water_cap_mcm=None, land_cap_ha=None, carbon_rs_t=0.0):
    from scipy.optimize import linprog
    names = list(TECH)
    c = [annual_cost(t, carbon_rs_t) for t in names]
    energy = [-(TECH[t]["cf"] * 8760) for t in names]  # MWh per MW
    firm = [-TECH[t]["firm"] for t in names]
    A, b = [energy, firm], [-p["energy_demand_mwh"], -p["peak_demand_mw"] * p["reserve_margin"]]
    if water_cap_mcm is not None:
        A.append([TECH[t]["water"] * TECH[t]["cf"] * 8760 / 1e6 for t in names]); b.append(water_cap_mcm)
    if land_cap_ha is not None:
        A.append([TECH[t]["land"] for t in names]); b.append(land_cap_ha)
    bounds = [(0, p.get(f"max_{t}_mw")) for t in names]
    r = linprog(c, A_ub=A, b_ub=b, bounds=bounds, method="highs")
    if not r.success:
        return dict(engine="fallback-lp", status=r.message)
    x = dict(zip(names, r.x))
    return dict(engine="fallback-lp" if not has("otoole") else "fallback-lp (otoole installed: use write_osemosys_csv for a full run)",
                capacity_mw={k: round(v) for k, v in x.items()}, cost_crore=round(r.fun),
                water_mcm=round(float(sum(x[t] * TECH[t]["water"] * TECH[t]["cf"] * 8760 for t in names)) / 1e6, 1),
                co2_mt=round(float(sum(x[t] * TECH[t]["co2"] * TECH[t]["cf"] * 8760 for t in names)) / 1e6, 1),
                land_ha=round(float(sum(x[t] * TECH[t]["land"] for t in names))))


def write_osemosys_csv(folder, p, year=2030, region="KA"):
    """Minimal otoole CSV set (sets + key parameters) for the same technologies."""
    os.makedirs(folder, exist_ok=True)
    def w(name, header, rows):
        with open(os.path.join(folder, f"{name}.csv"), "w", newline="") as f:
            cw = csv.writer(f); cw.writerow(header); cw.writerows(rows)
    w("REGION", ["VALUE"], [[region]]); w("YEAR", ["VALUE"], [[year]]); w("FUEL", ["VALUE"], [["ELC"], ["WATER"]])
    w("TECHNOLOGY", ["VALUE"], [[t] for t in TECH])
    w("CapitalCost", ["REGION", "TECHNOLOGY", "YEAR", "VALUE"], [[region, t, year, TECH[t]["cost"] * 1e7 / 1e3] for t in TECH])  # Rs per kW-yr proxy
    w("CapacityFactor", ["REGION", "TECHNOLOGY", "TIMESLICE", "YEAR", "VALUE"], [[region, t, "ALLYEAR", year, TECH[t]["cf"]] for t in TECH])
    w("OutputActivityRatio", ["REGION", "TECHNOLOGY", "FUEL", "MODE_OF_OPERATION", "YEAR", "VALUE"], [[region, t, "ELC", 1, year, 1] for t in TECH])
    w("InputActivityRatio", ["REGION", "TECHNOLOGY", "FUEL", "MODE_OF_OPERATION", "YEAR", "VALUE"],
      [[region, t, "WATER", 1, year, TECH[t]["water"]] for t in TECH if TECH[t]["water"]])
    w("SpecifiedAnnualDemand", ["REGION", "FUEL", "YEAR", "VALUE"], [[region, "ELC", year, p["energy_demand_mwh"]]])
    return sorted(os.listdir(folder))
