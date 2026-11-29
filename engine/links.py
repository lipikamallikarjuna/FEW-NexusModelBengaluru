"""Linked city model: one population path drives water, waste and traffic together, and electric vehicles and water
pumping add to the power system's evening peak. The same equations are in site/js/links.js (tested against this file).

Inputs come from the 'links' parameters plus each module's own parameters.
  population(t)      = population_m x (1 + g)^t
  water demand growth = (1 + g)(1 + per-person water growth) - 1
  vehicle growth      = (1 + g)(1 + vehicles-per-person growth) - 1
  waste               = population path x kg per person
  EV share(t)         rises in a straight line from today's share to the 2035 target, then stays there
  evening EV load MW  = daily EV kWh x share charged in the 4-hour evening peak / 4 h / 1000
  pumping load MW     = water module energy (GWh a year) / 8,760 h x 1,000
  CO2 change          = petrol or diesel avoided - grid electricity used (grid factor from CEA)"""
from .modules import water, waste, traffic

YEARS = range(2026, 2051)


def run(p, W, Wa, T, years=YEARS):
    g = p["pop_growth_pct"] / 100
    W2 = dict(W, demand_growth_pct=((1 + g) * (1 + p["water_percap_growth_pct"] / 100) - 1) * 100)
    Wa2 = dict(Wa, pop_growth_pct=p["pop_growth_pct"])
    T2 = dict(T, vehicle_growth_pct=((1 + g) * (1 + p["vehicles_percap_growth_pct"] / 100) - 1) * 100)
    w, a, t = water.run(W2, years), waste.run(Wa2, years), traffic.run(T2, years)
    rows = []
    for i, y in enumerate(years):
        ramp = min(1.0, i / 9)
        ev2 = p["ev_2w_share_now"] + (p["ev_2w_share_2035"] - p["ev_2w_share_now"]) * ramp
        evb = p["ebus_share_now"] + (p["ebus_share_2035"] - p["ebus_share_now"]) * ramp
        pop = Wa2["population_m"] * (1 + g) ** i
        two_w = pop * 1e6 * p["two_wheelers_per_person"]
        buses = p["buses"] * (1 + g) ** i
        e2, eb = two_w * ev2 / 100, buses * evb / 100
        kwh_day = e2 * p["kwh_per_2w_day"] + eb * p["kwh_per_bus_day"]
        ev_mw = kwh_day * p["evening_charging_share"] / 4 / 1000
        pump_mw = w[i]["energy_gwh"] * 1000 / 8760
        co2_kt = (e2 * (p["petrol_kg_per_2w_day"] - p["kwh_per_2w_day"] * p["grid_kg_per_kwh"])
                  + eb * (p["diesel_kg_per_bus_day"] - p["kwh_per_bus_day"] * p["grid_kg_per_kwh"])) * 365 / 1e6
        rows.append(dict(year=y, population_m=pop, water_demand_mld=w[i]["demand_mld"], groundwater_overuse_mld=w[i]["supply_gap_mld"],
                         waste_tpd=a[i]["waste_tpd"], landfilled_tpd=a[i]["landfilled_tpd"], peak_speed_kmh=t[i]["peak_speed_kmh"],
                         ev_2w_share_pct=ev2, ebus_share_pct=evb, ev_evening_mw=ev_mw, pumping_mw=pump_mw,
                         added_peak_pct=100 * (ev_mw) / p["bescom_peak_mw"], co2_saved_kt=co2_kt))
    return rows
