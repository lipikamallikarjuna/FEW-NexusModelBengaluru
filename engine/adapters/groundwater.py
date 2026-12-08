"""Groundwater: steady-state 2D aquifer (FloPy/MODFLOW 6 if installed; else a finite-difference solver).

Single confined-equivalent layer on an n x n grid, constant head on the boundary, recharge (rain plus pipe and sewer leakage)
and pumping spread over the interior. If the computed drawdown exceeds the saturated thickness, the steady state is not
physically reachable: the aquifer is being mined from storage, and the result reports the implied annual decline instead. Solves T (d2h/dx2 + d2h/dy2) = -(R - Q) with scipy sparse. Output: drawdown at the centre and mean head.
Use for 'what if recharge rises by X MLD or pumping falls by Y MLD' before a calibrated MODFLOW model exists."""
import numpy as np
from . import has


def _fallback(p, n=41):
    from scipy.sparse import lil_matrix
    from scipy.sparse.linalg import spsolve
    L = p["domain_km"] * 1000; dx = L / (n - 1); T = p["transmissivity_m2_d"]
    area = (p["domain_km"] * 1000) ** 2
    R = (p["recharge_mld"] + p.get("pipe_leak_recharge_mld", 0)) * 1000 / area   # m/day over the domain
    core = np.zeros((n, n)); core[1:-1, 1:-1] = 1
    Q = p["pumping_mld"] * 1000 / (core.sum() * dx * dx)  # m/day over interior cells
    N = n * n; A = lil_matrix((N, N)); b = np.zeros(N)
    idx = lambda i, j: i * n + j
    for i in range(n):
        for j in range(n):
            k = idx(i, j)
            if i in (0, n - 1) or j in (0, n - 1):
                A[k, k] = 1; b[k] = p["boundary_head_m"]; continue
            A[k, k] = -4 * T / dx ** 2
            for a, bb in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)): A[k, idx(a, bb)] = T / dx ** 2
            b[k] = -(R - Q * core[i, j])
    h = spsolve(A.tocsr(), b).reshape(n, n)
    dd = float(p["boundary_head_m"] - h[n // 2, n // 2])
    net_mld = p["pumping_mld"] - p["recharge_mld"] - p.get("pipe_leak_recharge_mld", 0)
    out = dict(engine="fallback-fd-steady", drawdown_centre_m=round(dd, 1), mean_drawdown_m=round(float(p["boundary_head_m"] - h.mean()), 1),
               net_overdraft_mld=round(net_mld, 0), steady_state_feasible=dd < p.get("aquifer_thickness_m", 150))
    if not out["steady_state_feasible"]:
        out["implied_decline_m_per_yr"] = round(max(0.0, net_mld) * 1000 * 365 / (area * p.get("specific_yield", 0.02)), 2)
    return out


def shape(n=41):
    """The same grid with a unit source in every interior cell and zero head on the edge: the head it gives at the centre and
    on average. The model is linear, so drawdown = (pumping - recharge per m2 per day) x dx^2 / T x these numbers. The website
    uses them (site/js/models.js groundwater) instead of solving the grid in the browser."""
    from scipy.sparse import lil_matrix
    from scipy.sparse.linalg import spsolve
    N = n * n; A = lil_matrix((N, N)); b = np.zeros(N)
    for i in range(n):
        for j in range(n):
            k = i * n + j
            if i in (0, n - 1) or j in (0, n - 1): A[k, k] = 1; continue
            A[k, k] = -4
            for a, bb in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)): A[k, a * n + bb] = 1
            b[k] = -1
    phi = spsolve(A.tocsr(), b).reshape(n, n)
    return dict(n=n, centre=float(phi[n // 2, n // 2]), mean=float(phi.mean()))


def build_flopy(p, workspace):
    """MODFLOW 6 model with the same geometry (written; not run here)."""
    import flopy
    n = 41; L = p["domain_km"] * 1000; d = L / n
    sim = flopy.mf6.MFSimulation(sim_name="blr", sim_ws=workspace); flopy.mf6.ModflowTdis(sim); flopy.mf6.ModflowIms(sim)
    gwf = flopy.mf6.ModflowGwf(sim, modelname="blr")
    flopy.mf6.ModflowGwfdis(gwf, nlay=1, nrow=n, ncol=n, delr=d, delc=d, top=p["boundary_head_m"] + 30, botm=p["boundary_head_m"] - 100)
    flopy.mf6.ModflowGwfnpf(gwf, k=p["transmissivity_m2_d"] / 100); flopy.mf6.ModflowGwfic(gwf, strt=p["boundary_head_m"])
    chd = [[(0, i, j), p["boundary_head_m"]] for i in range(n) for j in range(n) if i in (0, n - 1) or j in (0, n - 1)]
    flopy.mf6.ModflowGwfchd(gwf, stress_period_data=chd)
    flopy.mf6.ModflowGwfrcha(gwf, recharge=p["recharge_mld"] * 1000 / L ** 2)
    sim.write_simulation(); return sim


def run(p, prefer_real=True, workspace=None):
    if prefer_real and has("flopy") and workspace:
        sim = build_flopy(p, workspace); ok, _ = sim.run_simulation()
        return dict(engine="modflow6", success=bool(ok))
    return _fallback(p)
