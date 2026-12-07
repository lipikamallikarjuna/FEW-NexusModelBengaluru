"""Power: 24-hour least-cost dispatch for Karnataka (PyPSA if installed, else an LP with scipy/HiGHS).

Inputs come from the 'power' parameters: installed capacity by technology (Feb 2026, as in the v0.1 site), a demand
shape scaled to the peak, solar/wind hourly shapes, battery storage and an import limit. Output: unserved energy,
curtailment, thermal generation, CO2 and the hourly dispatch."""
import math
import numpy as np
from . import has

TECHS = ["nuclear", "thermal", "hydro", "small_hydro", "bio", "wind", "solar", "imports"]
COST = {"nuclear": 1.0, "thermal": 3.5, "hydro": 0.5, "small_hydro": 0.5, "bio": 3.0, "wind": 0.0, "solar": 0.0, "imports": 6.0}  # Rs/kWh, placeholders
EF = {"thermal": 0.95, "imports": 0.675}  # t CO2/MWh (coal fleet placeholder; imports at grid average, CEA v22 2025-26, as in authoring/grid_factor.py)


def shapes(p):
    h = np.arange(24)
    solar = np.clip(np.sin((h - 6) / 12 * math.pi), 0, None) * p["solar_cf_peak"]
    wind = p["wind_cf_mean"] * (1 + 0.35 * np.cos((h - 3) / 24 * 2 * math.pi))
    demand = p["peak_demand_mw"] * (0.72 + 0.10 * np.sin((h - 6) / 24 * 2 * math.pi) + 0.18 * np.exp(-((h - 19.5) ** 2) / 4))
    demand = demand / demand.max() * p["peak_demand_mw"]
    return demand, solar, wind


def _fallback(p):
    from scipy.optimize import linprog
    D, S, W = shapes(p)
    cap = {t: p[f"cap_{t}_mw"] for t in TECHS}
    T, nT = 24, len(TECHS)
    # variables: gen[t,h] (nT*24), charge[h], discharge[h], soc[h], unserved[h], curtail-free (renewables <= available)
    n = nT * T + 4 * T
    gi = lambda t, h: TECHS.index(t) * T + h
    ch, dis, soc, uns = nT * T, nT * T + T, nT * T + 2 * T, nT * T + 3 * T
    c = np.zeros(n)
    for t in TECHS:
        for h in range(T): c[gi(t, h)] = COST[t]
    c[uns:uns + T] = 50.0  # value of lost load placeholder
    bounds = []
    for t in TECHS:
        for h in range(T):
            avail = cap[t] * (S[h] if t == "solar" else W[h] if t == "wind" else p["thermal_avail"] if t == "thermal" else p["hydro_avail"] if t in ("hydro", "small_hydro") else 1.0)
            lo = cap[t] * p["thermal_min_load"] if t == "thermal" else (cap[t] if t == "nuclear" else 0)
            bounds.append((min(lo, avail), avail))
    P, E, eta = p["battery_mw"], p["battery_mwh"], p["battery_eff"]
    bounds += [(0, P)] * T + [(0, P)] * T + [(0, E)] * T + [(0, None)] * T
    A_eq, b_eq = [], []
    for h in range(T):  # balance
        row = np.zeros(n)
        for t in TECHS: row[gi(t, h)] = 1
        row[ch + h] = -1; row[dis + h] = 1; row[uns + h] = 1
        A_eq.append(row); b_eq.append(D[h])
        row = np.zeros(n)  # storage
        row[soc + h] = 1; row[soc + (h - 1) % T] -= 1; row[ch + h] = -math.sqrt(eta); row[dis + h] = 1 / math.sqrt(eta)
        A_eq.append(row); b_eq.append(0)
    r = linprog(c, A_eq=np.array(A_eq), b_eq=b_eq, bounds=bounds, method="highs")
    x = r.x
    gen = {t: x[TECHS.index(t) * T:(TECHS.index(t) + 1) * T] for t in TECHS}
    avail_re = cap["solar"] * S + cap["wind"] * W
    curtail = float((avail_re - gen["solar"] - gen["wind"]).sum())
    co2 = sum(float(gen[t].sum()) * EF.get(t, 0) for t in TECHS)
    return dict(engine="fallback-linprog-highs", status=r.message, unserved_mwh=round(float(x[uns:uns + T].sum()), 1),
                curtailed_mwh=round(curtail, 1), thermal_mwh=round(float(gen["thermal"].sum()), 1), imports_mwh=round(float(gen["imports"].sum()), 1),
                co2_t=round(co2, 0), peak_unserved_mw=round(float(x[uns:uns + T].max()), 1),
                hourly={t: [round(v, 1) for v in gen[t]] for t in TECHS} | {"demand": [round(v, 1) for v in D]})


def _pypsa(p):
    import pypsa, pandas as pd
    D, S, W = shapes(p)
    n = pypsa.Network(); n.set_snapshots(pd.RangeIndex(24)); n.add("Bus", "KA")
    n.add("Load", "demand", bus="KA", p_set=D)
    for t in TECHS:
        pmax = S if t == "solar" else W if t == "wind" else 1.0
        n.add("Generator", t, bus="KA", p_nom=p[f"cap_{t}_mw"], marginal_cost=COST[t], p_max_pu=pmax)
    n.add("Generator", "unserved", bus="KA", p_nom=1e6, marginal_cost=50.0)
    n.add("StorageUnit", "battery", bus="KA", p_nom=p["battery_mw"], max_hours=p["battery_mwh"] / max(p["battery_mw"], 1), cyclic_state_of_charge=True)
    n.optimize(solver_name="highs")
    g = n.generators_t.p
    return dict(engine="pypsa", unserved_mwh=round(float(g["unserved"].sum()), 1), thermal_mwh=round(float(g["thermal"].sum()), 1),
                co2_t=round(float(g["thermal"].sum() * EF["thermal"] + g["imports"].sum() * EF["imports"]), 0))


def run(p, prefer_real=True):
    return _pypsa(p) if prefer_real and has("pypsa") else _fallback(p)
