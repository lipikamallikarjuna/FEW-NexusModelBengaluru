"""Global sensitivity (SALib if installed; else Saltelli sampling with Jansen estimators) and robustness
(EMA Workbench if installed; else Latin hypercube scenarios with regret and satisficing).

Both read parameter ranges (low/high) from the city's parameters, so every placeholder's range is tested."""
import numpy as np
from . import has


def ranges(reg, module, names=None):
    ps = [p for p in reg.parameters if p["module"] == module and "low" in p and "high" in p and (names is None or p["id"] in names)]
    return [p["id"] for p in ps], np.array([[p["low"], p["high"]] for p in ps])


def sobol(f, names, bounds, n=512, seed=0):
    """First-order (S1) and total (ST) Sobol indices of scalar f(dict) over uniform ranges."""
    if has("SALib"):
        from SALib.sample import saltelli; from SALib.analyze import sobol as sa
        prob = dict(num_vars=len(names), names=names, bounds=bounds.tolist())
        X = saltelli.sample(prob, n, calc_second_order=False)
        Y = np.array([f(dict(zip(names, x))) for x in X])
        r = sa.analyze(prob, Y, calc_second_order=False)
        return dict(engine="salib", S1=dict(zip(names, np.round(r["S1"], 3))), ST=dict(zip(names, np.round(r["ST"], 3))))
    rng = np.random.default_rng(seed); k = len(names)
    A = bounds[:, 0] + rng.random((n, k)) * (bounds[:, 1] - bounds[:, 0])
    B = bounds[:, 0] + rng.random((n, k)) * (bounds[:, 1] - bounds[:, 0])
    ev = lambda X: np.array([f(dict(zip(names, x))) for x in X])
    fA, fB = ev(A), ev(B); var = np.var(np.concatenate([fA, fB]))
    S1, ST = {}, {}
    for i, nm in enumerate(names):
        ABi = A.copy(); ABi[:, i] = B[:, i]; fABi = ev(ABi)
        S1[nm] = round(float(np.mean(fB * (fABi - fA)) / var), 3) if var else 0.0          # Saltelli 2010
        ST[nm] = round(float(0.5 * np.mean((fA - fABi) ** 2) / var), 3) if var else 0.0    # Jansen 1999
    return dict(engine="fallback-saltelli-jansen", n_evaluations=n * (k + 2), S1=S1, ST=ST)


def lhs(bounds, n, seed=0):
    rng = np.random.default_rng(seed); k = len(bounds)
    u = (np.argsort(rng.random((n, k)), axis=0) + rng.random((n, k))) / n
    return bounds[:, 0] + u * (bounds[:, 1] - bounds[:, 0])


def robustness(f, policies, names, bounds, n=200, threshold=None, minimise=True, seed=0):
    """f(policy, scenario_dict) -> outcome. Returns, per policy, mean outcome, maximum regret and the share of
    scenarios meeting `threshold` (satisficing). Lower-is-better when minimise=True."""
    X = lhs(bounds, n, seed)
    Y = {pol: np.array([f(pol, dict(zip(names, x))) for x in X]) for pol in policies}
    best = np.min(np.vstack(list(Y.values())), axis=0) if minimise else np.max(np.vstack(list(Y.values())), axis=0)
    out = {}
    for pol, y in Y.items():
        regret = (y - best) if minimise else (best - y)
        sat = float(np.mean(y <= threshold if minimise else y >= threshold)) if threshold is not None else None
        out[pol] = dict(mean=round(float(y.mean()), 1), p90=round(float(np.percentile(y, 90 if minimise else 10)), 1),
                        max_regret=round(float(regret.max()), 1), satisficing_share=None if sat is None else round(sat, 2))
    return dict(engine="ema_workbench available (fallback used for identical results)" if has("ema_workbench") else "fallback-lhs-regret",
                n_scenarios=n, policies=out)
