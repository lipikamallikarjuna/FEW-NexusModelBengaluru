"""Air and carbon: a city carbon pathway, and fine dust (PM2.5) by proportional rollback.

Carbon pathway. The 2019 city inventory (BCAP: 18.73 Mt CO2e) is split into four parts: electricity, other stationary
fuel, transport and waste. Each grows with the business-as-usual rate g. Cuts chosen by the user phase in linearly
from 2026 to 2035 and then hold:
    part(y) = base x share x (1 + g)^(y - 2019) x (1 - cut x phase(y)),  phase = clamp((y - 2025) / 10, 0, 1)
Electricity is cut twice: a cleaner grid (less CO2 per unit) and efficiency (fewer units). Efficiency also cuts
other stationary fuel.

Proportional rollback (the standard first-cut method in air-quality planning): fine dust falls in proportion to the
cut in each source's share. PM2.5 after = PM2.5 now x (1 - sum(share_i x cut_i)). It assumes the share of each source
stays the same across the city and ignores chemistry and dust blown in from outside, so it is a screening estimate.
"""
ID = "air"
METHODS = ["ghg_pathway", "proportional_rollback"]
REQUIRES = ["ghg_2019_mt", "share_electricity_pct", "share_other_energy_pct", "share_transport_pct", "share_waste_pct", "bau_growth_pct",
            "grid_cut_pct", "efficiency_pct", "transport_cut_pct", "waste_cut_pct",
            "pm25_now", "src_vehicle_pct", "src_dust_pct", "src_burning_pct", "cut_vehicle_pct", "cut_dust_pct", "cut_burning_pct"]
PARTS = ["electricity", "other_energy", "transport", "waste"]


def phase(y):
    return min(1.0, max(0.0, (y - 2025) / 10))


def pathway(p, years=range(2019, 2036)):
    rows = []
    for y in years:
        G = (1 + p["bau_growth_pct"] / 100) ** (y - 2019)
        f = phase(y)
        base = {k: p["ghg_2019_mt"] * p[f"share_{k}_pct"] / 100 * G for k in PARTS}
        cut = {"electricity": (1 - p["grid_cut_pct"] / 100 * f) * (1 - p["efficiency_pct"] / 100 * f),
               "other_energy": 1 - p["efficiency_pct"] / 100 * f,
               "transport": 1 - p["transport_cut_pct"] / 100 * f,
               "waste": 1 - p["waste_cut_pct"] / 100 * f}
        parts = {k: base[k] * cut[k] for k in PARTS}
        rows.append(dict(year=y, bau_mt=sum(base.values()), total_mt=sum(parts.values()), **{f"{k}_mt": v for k, v in parts.items()},
                         ))
    return rows


def rollback(p):
    other = 100 - p["src_vehicle_pct"] - p["src_dust_pct"] - p["src_burning_pct"]
    cut = (p["src_vehicle_pct"] * p["cut_vehicle_pct"] + p["src_dust_pct"] * p["cut_dust_pct"] + p["src_burning_pct"] * p["cut_burning_pct"]) / 1e4
    after = p["pm25_now"] * (1 - cut)
    return dict(pm25_now=p["pm25_now"], pm25_after=after, cut_pct=cut * 100, other_pct=other,
                times_who=after / 5, by_source={"vehicles": p["pm25_now"] * p["src_vehicle_pct"] / 100 * (1 - p["cut_vehicle_pct"] / 100),
                                                "dust": p["pm25_now"] * p["src_dust_pct"] / 100 * (1 - p["cut_dust_pct"] / 100),
                                                "burning": p["pm25_now"] * p["src_burning_pct"] / 100 * (1 - p["cut_burning_pct"] / 100),
                                                "other": p["pm25_now"] * other / 100})


def run(p, years=range(2019, 2036)):
    return dict(pathway=pathway(p, years), rollback=rollback(p))
