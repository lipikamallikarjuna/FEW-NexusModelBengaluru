"""Batch 2026-11-27c: adapters to open-source models (PyPSA, OSeMOSYS/CLEWs, SWMM, EPANET/WNTR, MODFLOW/FloPy,
OSMnx+GTFS, Mesa, SALib, EMA Workbench). Parameters feeding the adapters; most are placeholders to replace with data."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from methods import M
BATCH = "2026-11-27c-model-adapters"

def P(id, module, label, value, unit, status, source="", low=None, high=None):
    d = dict(id=id, module=module, label=label, value=value, unit=unit, status=status, source=source)
    if low is not None: d["low"] = low
    if high is not None: d["high"] = high
    return d

V01 = "Installed capacity carried over from the v0.1 site (Feb 2026); re-check against CEA/KPTCL installed-capacity reports"
NEW_PARAMETERS = [
 # power (Karnataka grid, typical dry-season day)
 P("cap_solar_mw", "power", "Solar capacity", 11030, "MW", "sourced", V01), P("cap_wind_mw", "power", "Wind capacity", 8501, "MW", "sourced", V01),
 P("cap_hydro_mw", "power", "Large hydro capacity", 3689, "MW", "sourced", V01), P("cap_small_hydro_mw", "power", "Small hydro capacity", 1285, "MW", "sourced", V01),
 P("cap_bio_mw", "power", "Biomass and cogeneration capacity", 1917, "MW", "sourced", V01), P("cap_thermal_mw", "power", "Thermal capacity", 10815, "MW", "sourced", V01),
 P("cap_nuclear_mw", "power", "Nuclear capacity", 698, "MW", "sourced", V01), P("cap_imports_mw", "power", "Import limit", 3000, "MW", "assumption", "", 0, 6000),
 P("peak_demand_mw", "power", "Peak demand", 18000, "MW", "placeholder", "SLDC/KPTCL daily reports", 15000, 21000),
 P("solar_cf_peak", "power", "Solar output at noon as share of capacity", 0.75, "fraction", "placeholder", "", 0.6, 0.85),
 P("wind_cf_mean", "power", "Mean wind capacity factor (day)", 0.20, "fraction", "placeholder", "NIWE / SLDC", 0.08, 0.45),
 P("thermal_avail", "power", "Thermal availability", 0.80, "fraction", "placeholder", "", 0.6, 0.9),
 P("hydro_avail", "power", "Hydro availability (reservoir-limited)", 0.50, "fraction", "placeholder", "KPCL reservoir levels", 0.2, 0.9),
 P("thermal_min_load", "power", "Thermal minimum stable load", 0.40, "fraction", "assumption", "", 0.3, 0.55),
 P("battery_mw", "power", "Battery power", 0, "MW", "assumption", "", 0, 5000), P("battery_mwh", "power", "Battery energy", 0, "MWh", "assumption", "", 0, 20000),
 P("battery_eff", "power", "Battery round-trip efficiency", 0.85, "fraction", "assumption"),
 # clews (one planning year)
 P("energy_demand_mwh", "clews", "Annual electricity demand (target year)", 9.0e7, "MWh", "placeholder", "CEA 20th EPS for Karnataka", 7.5e7, 1.1e8),
 P("peak_demand_mw", "clews", "Peak demand (target year)", 22000, "MW", "placeholder", "CEA EPS", 18000, 26000),
 P("reserve_margin", "clews", "Planning reserve margin", 1.15, "x", "assumption"),
 P("max_solar_rooftop_mw", "clews", "Rooftop solar potential", 6000, "MW", "placeholder", "rooftop potential studies", 3000, 12000),
 P("max_wind_mw", "clews", "Wind deployable by the target year", 18000, "MW", "placeholder", "NIWE potential and build rates", 12000, 30000),
 P("max_solar_ground_mw", "clews", "Ground-mounted solar deployable by the target year", 25000, "MW", "placeholder", "", 15000, 40000),
 P("max_agrivoltaic_mw", "clews", "Agrivoltaic potential", 5000, "MW", "placeholder", "", 0, 15000),
 # flood
 P("design_intensity_mm_h", "flood", "Design storm intensity (1-hour)", 60, "mm/h", "placeholder", "IMD / KSNDMC IDF curves for Bengaluru", 40, 100),
 P("areal_reduction_factor", "flood", "Areal reduction and routing attenuation", 0.6, "fraction", "assumption", "", 0.4, 0.8),
 P("rwh_capture_share", "flood", "Share of storm captured by rainwater harvesting and sponge measures", 0.0, "fraction", "assumption", "", 0, 0.3),
 P("imperv_reduction", "flood", "Reduction in impervious share from permeable surfaces", 0.0, "fraction", "assumption", "", 0, 0.15),
 P("drain_capacity_gain", "flood", "Increase in primary drain capacity", 0.0, "fraction", "assumption", "", 0, 0.5),
 # leakage
 P("real_loss_share", "leakage", "Share of NRW that is physical leakage", 0.6, "fraction", "placeholder", "BWSSB water audit (IWA balance)", 0.4, 0.8),
 P("avg_pressure_m", "leakage", "Average network pressure", 15, "m", "placeholder", "BWSSB", 8, 25),
 P("favad_n1", "leakage", "FAVAD leakage exponent N1", 1.15, "-", "assumption", "Typical mixed-material networks (May 1994; Thornton & Lambert)", 0.5, 1.5),
 # groundwater (hard-rock aquifer, Bengaluru)
 P("domain_km", "groundwater", "Model domain width", 30, "km", "assumption"),
 P("transmissivity_m2_d", "groundwater", "Aquifer transmissivity", 400, "m2/day", "placeholder", "CGWB aquifer mapping (NAQUIM) Bengaluru Urban", 50, 1500),
 P("recharge_mld", "groundwater", "Total recharge over the domain", 400, "MLD", "placeholder", "CGWB dynamic groundwater resources", 200, 800),
 P("pumping_mld", "groundwater", "Groundwater pumping in the urban core", 1150, "MLD", "derived", "Water module 2026 groundwater draw (WELL Labs ~1,372 MLD total use)", 650, 1400),
 P("boundary_head_m", "groundwater", "Head at domain boundary", 880, "m above sea level", "placeholder", "", 860, 900),
 P("pipe_leak_recharge_mld", "groundwater", "Recharge from leaking water pipes and sewers", 300, "MLD", "derived", "About real losses of the piped supply (water and leakage modules)", 150, 450),
 P("aquifer_thickness_m", "groundwater", "Saturated thickness (weathered and fractured zone)", 150, "m", "placeholder", "CGWB NAQUIM", 60, 250),
 P("specific_yield", "groundwater", "Specific yield", 0.02, "fraction", "placeholder", "Hard-rock aquifers typically 0.01-0.03", 0.01, 0.04),
 P("idf_exponent", "flood", "IDF duration exponent", 0.67, "-", "assumption", "Typical Indian IDF relations; fit from IMD data", 0.5, 0.8),
]

def MM(*a, **k):
    m = M(*a, **k); m["batch"] = BATCH; return m
METHODS = [
 MM("osmnx_gtfs_access", "OSMnx network access to GTFS stops", "spatial", "tool", "Boeing (OSMnx); GTFS", "Share of people within walking distance of public transport", ["transport_traffic", "poverty_livelihoods"], twin="in_twin", access="open source"),
 MM("mesa_abm", "Mesa agent-based modelling", "simulation", "tool", "Mesa project (Python)", "Agent models of households, adoption and behaviour", ["household_action", "solid_waste", "energy_power"], twin="in_twin", access="open source"),
 MM("salib", "SALib global sensitivity analysis", "statistics", "tool", "Herman & Usher (2017)", "Sobol, Morris and FAST indices for model inputs", ["climate_risk", "governance_data", "water_supply", "solid_waste"], twin="in_twin", access="open source"),
 MM("ema_workbench", "EMA Workbench (exploratory modelling and analysis)", "optimisation", "tool", "Kwakkel (2017)", "Scenario discovery and robust decision making under deep uncertainty", ["climate_risk", "governance_data", "water_supply"], twin="in_twin", access="open source"),
 MM("rational_method", "Rational method for peak runoff", "hydrology", "method", "Kuichling (1889); IRC/CPHEEO practice", "Q = C i A for small to medium catchments", ["flooding_drainage"], twin="in_twin"),
 MM("favad", "FAVAD pressure-leakage relation", "engineering", "method", "May (1994); Thornton and Lambert", "Leakage scales with pressure to the power N1; basis of pressure management", ["water_supply"], twin="in_twin"),
 MM("lp_dispatch", "Least-cost hourly dispatch (linear programme)", "optimisation", "model", "Standard power-systems practice", "Meets hourly demand from available plants and storage at least cost", ["energy_power"], twin="in_twin"),
 MM("fd_groundwater", "Finite-difference groundwater flow", "hydrology", "model", "Standard numerical hydrogeology (as in MODFLOW)", "Solves steady head under recharge and pumping on a grid", ["groundwater_lakes"], twin="in_twin"),
]
METHOD_UPDATES = {m: dict(twin_status="to_couple") for m in ("pypsa", "osemosys", "swmm", "epanet", "modflow")}
METHOD_UPDATES.update({"sobol": dict(twin_status="in_twin"), "rdm": dict(twin_status="in_twin"), "abm": dict(twin_status="in_twin")})
