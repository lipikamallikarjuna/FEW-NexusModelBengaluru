"""Adapters to established open-source models.

Each adapter exposes run(...) with one interface. If the real package is installed it is used; otherwise a built-in
reduced-form model runs and the result says so in its 'engine' field. Install the real packages with
    pip install -r requirements-models.txt
(package installs are blocked in the current workspace, so only the fallbacks have been executed here)."""
import importlib.util

def has(pkg):
    return importlib.util.find_spec(pkg) is not None

ADAPTERS = {  # name: (python package(s), what it does, fallback)
    "power": (["pypsa"], "Hourly least-cost dispatch of Karnataka's grid", "LP dispatch with storage (scipy HiGHS)"),
    "clews": (["otoole"], "OSeMOSYS / CLEWs energy-water-land capacity expansion", "Least-cost LP with water and land use"),
    "flood": (["pyswmm"], "EPA SWMM storm drainage", "Rational-method peak flow vs drain capacity; SWMM .inp writer"),
    "leakage": (["wntr"], "EPANET / WNTR pressure-dependent hydraulics", "FAVAD pressure-leakage relation"),
    "groundwater": (["flopy"], "MODFLOW 6 groundwater flow", "2D finite-difference steady-state aquifer (scipy sparse)"),
    "access": (["osmnx"], "OSMnx street network + GTFS stop access", "Straight-line distance x circuity from GTFS stops"),
    "abm": (["mesa"], "Mesa agent-based household adoption", "Threshold social-influence model on a networkx graph"),
    "sensitivity": (["SALib"], "SALib Sobol global sensitivity", "Saltelli sampling with Jansen estimators (numpy)"),
    "robustness": (["ema_workbench"], "EMA Workbench robust decision making", "Latin hypercube scenarios, regret and satisficing"),
}

def status():
    return {k: dict(packages=v[0], installed=all(has(p) for p in v[0]), real=v[1], fallback=v[2]) for k, v in ADAPTERS.items()}
