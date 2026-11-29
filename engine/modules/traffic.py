"""Traffic: peak speed from the BPR volume-delay function, t = t0 (1 + alpha (v/c)^4).

alpha is calibrated so the base year reproduces the observed peak speed (the textbook 0.15 is for highways).
Peak car volume grows with trips, falls with public-transport mode shift and road pricing; capacity grows slowly.
Demand above vc_max is not served in the peak: it shifts in time or mode, or the trip is dropped (reported as suppressed)."""
ID = "traffic"
METHODS = ["bpr", "congestion_pricing"]
REQUIRES = ["free_flow_kmh", "peak_speed_obs_kmh", "vc_ratio", "vc_max", "vehicle_growth_pct", "pt_share_pct",
            "pricing_reduction_pct", "capacity_growth_pct"]


def run(p, years=range(2026, 2051)):
    alpha = (p["free_flow_kmh"] / p["peak_speed_obs_kmh"] - 1) / p["vc_ratio"] ** 4
    rows = []
    for i, y in enumerate(years):
        car_share_factor = (100 - p["pt_share_pct"]) / (100 - p.get("pt_share_base_pct", p["pt_share_pct"]))
        volume = p["vc_ratio"] * (1 + p["vehicle_growth_pct"] / 100) ** i * car_share_factor * (1 - p["pricing_reduction_pct"] / 100)
        capacity = (1 + p["capacity_growth_pct"] / 100) ** i
        vc_demand = volume / capacity
        vc = min(vc_demand, p["vc_max"])
        speed = p["free_flow_kmh"] / (1 + alpha * vc ** 4)
        rows.append(dict(year=y, vc_ratio=vc, peak_speed_kmh=speed, pt_share_pct=p["pt_share_pct"],
                         suppressed_peak_trips_pct=100 * (1 - vc / vc_demand), bpr_alpha=alpha))
    return rows
