"""Leakage and pressure management (WNTR/EPANET if installed with a network file; else FAVAD).

FAVAD (fixed and variable area discharge): leakage L1 = L0 (P1/P0)^N1, with N1 about 0.5 (rigid) to 1.5 (plastic pipes).
Returns the new non-revenue-water share for the water module, so pressure management can be borrowed like a case lever."""
from . import has


def favad(p, pressure_after_m):
    L0_share = p["nrw_pct"] / 100 * p["real_loss_share"]           # real losses as share of supply
    L1_share = L0_share * (pressure_after_m / p["avg_pressure_m"]) ** p["favad_n1"]
    nrw_after = p["nrw_pct"] - 100 * (L0_share - L1_share)
    return dict(engine="fallback-favad", real_loss_before_pct=round(100 * L0_share, 1), real_loss_after_pct=round(100 * L1_share, 1),
                nrw_after_pct=round(nrw_after, 1), lever=dict(module="water", parameter="nrw_pct", value=round(nrw_after, 2)))


def run(p, pressure_after_m, inp_path=None, prefer_real=True):
    if prefer_real and has("wntr") and inp_path:
        import wntr
        wn = wntr.network.WaterNetworkModel(inp_path)
        wn.options.hydraulic.demand_model = "PDD"
        res = wntr.sim.WNTRSimulator(wn).run_sim()
        return dict(engine="wntr", mean_pressure_m=float(res.node["pressure"].mean().mean()))
    return favad(p, pressure_after_m)
