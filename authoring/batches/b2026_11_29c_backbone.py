"""Batch 2026-11-29c: a stronger backbone. Inputs for the linked city model (population, electric vehicles, evening peak),
a shared population growth for the waste model, calibration of Stage V uptake to the recorded Cauvery draw, and sources
for the checks against the past (TomTom Traffic Index, traffic-police speeds, Cornell Lake Source Cooling)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from grid_factor import GRID_KG_PER_KWH

BATCH = "2026-11-29c-backbone"


def P(id, label, value, unit, status, low=None, high=None, source="", notes="", module="links"):
    d = dict(id=id, module=module, label=label, value=value, unit=unit, status=status, source=source, notes=notes)
    if low is not None: d.update(low=low, high=high)
    return d


NEW_PARAMETERS = [
 P("pop_growth_pct", "Population growth", 2.0, "%/yr", "assumption", 1.0, 3.5, notes="Shared by water, waste and traffic in the linked model"),
 P("water_percap_growth_pct", "Growth in water use per person", 0.5, "%/yr", "assumption", 0.0, 1.5),
 P("vehicles_percap_growth_pct", "Growth in vehicles per person", 3.0, "%/yr", "assumption", 0.0, 6.0),
 P("two_wheelers_per_person", "Two-wheelers per person", 0.5, "per person", "assumption", 0.4, 0.6, notes="Bengaluru has roughly 75 lakh two-wheelers for about 1.4 crore people (to verify)"),
 P("ev_2w_share_now", "Electric share of two-wheelers today", 6, "%", "assumption", 3, 10),
 P("ev_2w_share_2035", "Electric share of two-wheelers by 2035", 30, "%", "assumption", 0, 100),
 P("buses", "City buses", 6800, "buses", "sourced", source="cag_bmtc_pa (6,799 buses, 2022)"),
 P("ebus_share_now", "Electric share of city buses today", 20, "%", "assumption", 10, 30),
 P("ebus_share_2035", "Electric share of city buses by 2035", 60, "%", "assumption", 0, 100),
 P("kwh_per_2w_day", "Electricity per electric two-wheeler a day", 0.75, "kWh", "derived", 0.5, 1.0, notes="25 km a day x 0.03 kWh/km"),
 P("kwh_per_bus_day", "Electricity per electric bus a day", 260, "kWh", "derived", 200, 300, notes="200 km a day x 1.3 kWh/km"),
 P("evening_charging_share", "Share of charging in the 6-10 pm peak", 0.4, "share", "assumption", 0.2, 0.7),
 P("bescom_peak_mw", "BESCOM demand (reference)", 6200, "MW", "sourced", source="sldc_snapshot_20261128 (one November morning; the true annual peak is higher)"),
 P("grid_kg_per_kwh", "Grid emission factor", GRID_KG_PER_KWH, "kg CO2/kWh", "sourced", source="cea_v22 (CEA CO2 baseline database v22, FY 2025-26)"),
 P("petrol_kg_per_2w_day", "Petrol two-wheeler CO2 a day", 1.44, "kg", "derived", 1.1, 1.8, notes="25 km at 40 km/L x 2.3 kg CO2/L"),
 P("diesel_kg_per_bus_day", "Diesel bus CO2 a day", 134, "kg", "derived", 110, 160, notes="200 km at 4 km/L x 2.68 kg CO2/L"),
 P("pop_growth_pct", "Population growth", 2.0, "%/yr", "assumption", 1.0, 3.5, module="waste"),
]

PARAM_UPDATES = {
 ("water", "stage5_uptake_pct"): dict(value=100, status="derived", source="cw_bwssb_ufw: the city draws about 2,275 MLD after Stage V, which implies full use of Stage V (calibration)"),
}

EVIDENCE = [
 dict(id="tomtom_index_2025", title="TomTom Traffic Index 2025: Bengaluru", authors="TomTom", year=2026, type="dataset", peer_reviewed=False, evidence_grade="descriptive",
      key_points="Average congestion 74.4%; 10 km takes about 36 min on average and 45 min in the evening rush; rush-hour speed about 13.9 km/h, about 1 km/h slower than 2024.",
      use_note="Calibration target for the traffic model (level and yearly slowdown).", url="https://www.tomtom.com/traffic-index/bengaluru-traffic", topics=["transport_traffic"], place="Bengaluru", batch=BATCH),
 dict(id="dh_btp_speed_2025", title="Slow traffic: Bengaluru cops counter TomTom traffic index numbers (Deccan Herald, 2026)", authors="Deccan Herald", year=2026, type="news", peer_reviewed=False,
      evidence_grade="news", key_points="Traffic police: 34.5 minutes for 10 km at peak and an average rush-hour speed of 18.2 km/h in 2025, against TomTom's 38 minutes and 15.8 km/h.",
      use_note="Second calibration target; shows how measurement differs.", url="https://www.deccanherald.com/india/karnataka/bengaluru/slow-traffic-bengaluru-cops-counter-tomtom-traffic-index-survey-numbers-3902490",
      topics=["transport_traffic"], place="Bengaluru", batch=BATCH),
]

CASE_UPDATES = {"cornell_lake_source_cooling": dict(verification="verified", evidence_ids=["cornell_lsc"],
                outcome=dict(status="worked", summary="About 85-86% less energy for campus cooling; saves over 29 million kWh a year (Cornell)", metrics=[]))}
