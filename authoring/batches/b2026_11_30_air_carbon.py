"""Batch 2026-11-30: an Air and carbon topic. Inputs for the carbon pathway and fine-dust rollback model, three air options,
and a carbon (and, where it applies, fine-dust) figure on existing options so "Try it" shows more than money.

Carbon figures are kg CO2e a year per plan unit, worked from factors already in the model:
  grid 0.727 kg CO2 per kWh (CEA v20, 2023-24); Cauvery water 2.0 kWh per m3 (water model);
  wet waste kept out of a dump about 0.8 kg CO2e per kg (IPCC 2006 first-order decay defaults used in the waste model:
  DOC 0.15 x 0.5 x MCF 0.8 x 0.5 CH4 x 16/12 x 0.9 = 0.036 kg CH4 x GWP 28 = 1.0, less about 0.18 for composting);
  LPG 2.98 kg CO2 per kg (IPCC), 14.2 kg per cylinder; petrol two-wheeler 1.44 kg CO2 a day vs 0.75 kWh electric (links model).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from methods import M
from b2026_11_28c_playbooks import PB as _PB

BATCH = "2026-11-30-air-carbon"
GRID, KWH_KL, WASTE = 0.727, 2.0, 0.8


def P_(id, label, value, unit, status, low=None, high=None, source="", notes=""):
    d = dict(id=id, module="air", label=label, value=value, unit=unit, status=status, source=source, notes=notes)
    if low is not None: d.update(low=low, high=high)
    return d


NEW_PARAMETERS = [
 P_("ghg_2019_mt", "City greenhouse gas, 2019", 18.73, "Mt CO2e", "sourced", 16, 21, "bcap_summary_2023"),
 P_("share_electricity_pct", "Share from electricity", 59, "%", "sourced", source="bcap_summary_2023"),
 P_("share_other_energy_pct", "Share from other fuel in buildings and industry", 9, "%", "derived", source="bcap_summary_2023", notes="Stationary energy 68% minus electricity 59%"),
 P_("share_transport_pct", "Share from transport", 21, "%", "sourced", source="bcap_summary_2023"),
 P_("share_waste_pct", "Share from waste", 11, "%", "sourced", source="bcap_summary_2023"),
 P_("bau_growth_pct", "Growth in emissions if nothing changes", 3.0, "%/yr", "assumption", 1.5, 5.0, notes="Population about 2%/yr plus rising use per person"),
 P_("grid_cut_pct", "Cleaner grid: cut in CO2 per unit of electricity by 2035", 0, "%", "assumption", 0, 80),
 P_("efficiency_pct", "Energy saved in homes, offices and industry by 2035", 0, "%", "assumption", 0, 50),
 P_("transport_cut_pct", "Cut in transport emissions by 2035 (buses, metro, walking, electric)", 0, "%", "assumption", 0, 80),
 P_("waste_cut_pct", "Cut in waste emissions by 2035 (segregation, composting, no dumping)", 0, "%", "assumption", 0, 90),
 P_("pm25_now", "Fine dust (PM2.5) now, yearly average", 30, "µg/m³", "assumption", 20, 45,
    notes="Replaced on the website by the latest monitor or model average when available"),
 P_("src_vehicle_pct", "Share of PM2.5 from vehicle exhaust", 28, "%", "sourced", 20, 35, "guttikunda_2019_blr_air"),
 P_("src_dust_pct", "Share of PM2.5 from road and construction dust", 23, "%", "sourced", 15, 30, "guttikunda_2019_blr_air"),
 P_("src_burning_pct", "Share of PM2.5 from open waste burning", 14, "%", "sourced", 8, 20, "guttikunda_2019_blr_air"),
 P_("cut_vehicle_pct", "Cut in vehicle exhaust", 0, "%", "assumption", 0, 90),
 P_("cut_dust_pct", "Cut in road and construction dust", 0, "%", "assumption", 0, 90),
 P_("cut_burning_pct", "Cut in open waste burning", 0, "%", "assumption", 0, 100),
]

METHODS = [
 dict(M("ghg_pathway", "Greenhouse-gas pathway from a city inventory", "systems", "model", "GPC / C40 city inventories; BCAP 2023",
        "Grows each sector's emissions and applies cuts phased in over time", ["climate_risk", "air_quality", "energy_power"], twin="in_twin"), batch=BATCH),
 dict(M("proportional_rollback", "Proportional rollback for air quality", "systems", "model", "US EPA screening practice; Guttikunda et al.",
        "Pollution falls in proportion to the cut in each source's share; a quick screening estimate", ["air_quality"], twin="in_twin"), batch=BATCH),
]


def PB(*a, plan=None, economic=(), effect=None, carbon=None, pm=None, **k):
    d = _PB(*a, **k); d["batch"] = BATCH; d["economic"] = list(economic)
    for key, v in (("plan", plan), ("effect", effect), ("carbon", carbon), ("pm", pm)):
        if v: d[key] = v
    return d


def PL(unit, low, high, rule, basis, recurring="one-time", param=None, param_label=None, scope="ward"):
    d = dict(unit=unit, low=low, high=high, rule=rule, recurring=recurring, scope=scope, basis=basis)
    if param is not None: d["param"] = param
    if param_label: d["param_label"] = param_label
    return d


def C(kg, basis, ev=()):
    return dict(kg_per_unit_yr=round(kg), basis=basis, evidence_ids=list(ev))


def PMx(source, cut_pct, note):
    return dict(source=source, cut_pct=cut_pct, note=note)


PLAYBOOKS = [
 PB("dust_control", "Cut road and construction dust", ["air_quality", "roads_infrastructure", "built_environment"],
    "Dust from broken road edges, unpaved shoulders and building sites is about a quarter of the fine dust people breathe.", ["ward", "city"],
    ["GBA roads and engineering", "Builders", "KSPCB", "Ward committee"],
    [("Mechanical sweepers", "Vacuum sweepers on main roads at night"), ("Paved or green shoulders", "Kerbs and plants so tyres do not throw up soil"),
     ("Covered sites", "Screens, covered trucks and wheel washing at building sites"), ("Water sprinkling", "Treated water on hot spots in the dry season")],
    [("Map hot spots", "Use monitors, sensors and complaints to find the dustiest roads and sites.", "KSPCB, GBA"),
     ("Fix the edges", "Pave or plant road shoulders; repair broken edges after digging.", "GBA engineering"),
     ("Site rules", "Enforce screens, covers and wheel washing; fine repeat offenders.", "GBA, KSPCB"),
     ("Sweep and check", "Night mechanical sweeping on main roads; check PM10 before and after.", "GBA")],
    ["Sweepers stir dust if not vacuum type", "Sprinkling uses water in a water-short city"],
    cost="Indicative ₹2-4 lakh per km a year for sweeping and edge repair (to verify)", time="Months", upkeep="Yearly sweeping and repair",
    benefits=["Cleaner air near roads", "Less dust on homes and shops"], examples=["beijing_clean_air", "delhi_smog_towers"], methods=["proportional_rollback"],
    rules=["CPCB construction and demolition dust guidelines", "Construction and Demolition Waste Management Rules 2016"], ev=["guttikunda_2019_blr_air"],
    plan=PL("per km a year", 2e5, 4e5, "road_km_share", "Night vacuum sweeping plus edge repair on main roads (indicative)", recurring="per year", param=0.3, param_label="share of the ward's roads"),
    economic=["Running cost every year", "Sweepers need depots and staff"],
    pm=PMx("dust", 40, "if done on main roads across the city (screening estimate)")),
 PB("stop_open_burning", "Stop open burning of waste and leaves", ["air_quality", "solid_waste"],
    "Burning garbage and dry leaves in the open gives about one-seventh of the fine dust, plus toxic smoke from plastics, close to homes.", ["ward", "city"],
    ["Ward marshals", "Pourakarmikas", "Residents' associations", "KSPCB"],
    [("Collect what gets burnt", "Garden and dry-leaf collection; more dry-waste centres"), ("Report and respond", "A number or app to report fires, with photo and place"),
     ("Fines and checks", "Marshals check known burning spots at dawn and dusk")],
    [("Find the spots", "Map where burning happens from complaints and patrols.", "Ward marshals"),
     ("Fill the gap", "Add collection for leaves and dry waste where people burn.", "GBA"),
     ("Enforce", "Fine repeat burning under the Solid Waste Management Rules.", "Marshals"),
     ("Tell people why", "Show the smoke's health effects to residents and workers.", "RWAs, schools")],
    ["Fines hit poor workers who burn to keep warm or clear waste with no other option"],
    cost="Indicative ₹10-25 lakh per ward a year for marshals and extra collection (to verify)", time="Months", upkeep="Patrols and collection every year",
    benefits=["Less toxic smoke", "Less fine dust in winter mornings"], examples=["deonar_fires"], methods=["proportional_rollback"],
    rules=["Solid Waste Management Rules 2016 (no open burning)"], ev=["guttikunda_2019_blr_air"],
    plan=PL("per ward a year", 1e6, 2.5e6, "fixed", "Marshal patrols plus leaf and dry-waste collection (indicative)", recurring="per year", param=1, param_label="wards"),
    economic=["Collection costs money every year"],
    pm=PMx("burning", 70, "if burning is cut by about 70% across the city (screening estimate)")),
 PB("ward_air_sensors", "A clean-air sensor in every ward", ["air_quality", "governance_data"],
    "Bengaluru has only a few official monitors, so most wards have no measured air data.", ["ward", "city"], ["KSPCB", "Ward committee", "Schools and colleges"],
    [("Low-cost PM sensors", "Laser sensors on schools and ward offices"), ("Calibration", "One sensor placed next to an official monitor to correct the rest"),
     ("Open dashboard", "Live readings online, with daily alerts")],
    [("Place", "Put sensors at a school, a busy junction and a park in each ward.", "Ward committee"),
     ("Calibrate", "Check against the nearest CPCB/KSPCB monitor every few months.", "KSPCB, a college"),
     ("Publish", "Show readings openly and alert schools on bad days.", "GBA")],
    ["Cheap sensors read high in humid weather unless corrected", "Data with no action loses trust"],
    cost="About ₹50,000-1.5 lakh per sensor with power and data (indicative)", time="Weeks", upkeep="Cleaning, calibration and data plans",
    benefits=["Ward-level air data", "Early warning for schools"], examples=["beijing_clean_air"], ev=["guttikunda_2019_blr_air"],
    plan=PL("per sensor", 5e4, 1.5e5, "fixed", "Low-cost PM2.5 sensor with power, mounting and data plan", param=3, param_label="sensors per ward"),
    economic=["Small yearly running cost for data and calibration"]),
]

PLAYBOOK_UPDATES = {
 "rwh_home": dict(carbon=C(78 * KWH_KL * GRID, "78,000 L of piped Cauvery water not pumped (2.0 kWh/m³ × 0.727 kg/kWh)", ["cea_v20_weighted_2024"])),
 "rwh_apartment_campus": dict(carbon=C(20 * KWH_KL * GRID, "20,000 L of piped water not pumped", ["cea_v20_weighted_2024"])),
 "nrw_reduction": dict(carbon=C(18 * KWH_KL * GRID, "18,000 L of leaks not pumped", ["cea_v20_weighted_2024"])),
 "fair_water_tariff": dict(carbon=C(10 * KWH_KL * GRID, "10,000 L of piped water not pumped", ["cea_v20_weighted_2024"])),
 "borewell_registration_fee": dict(carbon=C(300 * 1.5 * GRID, "300,000 L not lifted from deep borewells (about 1.5 kWh/m³, assumption)", ["cea_v20_weighted_2024"])),
 "decentralised_stp_reuse": dict(carbon=C(365000 * 1.6 * GRID, "Reused water replaces Cauvery water (2.0 kWh/m³ less about 0.4 to treat)", ["cea_v20_weighted_2024"])),
 "drip_mulch_periurban": dict(carbon=C(1500 * 1.5 * GRID, "1.5 million L not pumped from farm borewells (about 1.5 kWh/m³, assumption)", ["cea_v20_weighted_2024"])),
 "source_segregation_ward": dict(carbon=C(75 * WASTE, "75 kg of wet waste kept out of the dump (about 0.8 kg CO₂e per kg, IPCC defaults)", ["bcap_summary_2023"]),
                                 pm=PMx("burning", 20, "less mixed waste lying around to be burnt (screening estimate, if citywide)")),
 "home_composting": dict(carbon=C(90 * WASTE, "90 kg of wet waste kept out of the dump (about 0.8 kg CO₂e per kg)", ["bcap_summary_2023"])),
 "compost_to_farms": dict(carbon=C(365000 * WASTE, "365 t a year kept out of the dump", ["bcap_summary_2023"])),
 "biogas_wet_waste": dict(carbon=C(365000 * WASTE + 950 * 14.2 * 2.98, "365 t of wet waste kept out of the dump plus 950 LPG cylinders not burnt", ["bcap_summary_2023"])),
 "rooftop_solar_home": dict(carbon=C(1533 * GRID, "1,533 kWh a year from the sun instead of the grid (0.727 kg/kWh)", ["cea_v20_weighted_2024"])),
 "rooftop_first_solar": dict(carbon=C(1533 * GRID, "1,533 kWh a year from the sun instead of the grid", ["cea_v20_weighted_2024"])),
 "home_energy_efficiency": dict(carbon=C(300 * GRID, "300 kWh a year saved (0.727 kg/kWh)", ["cea_v20_weighted_2024"])),
 "sewage_energy_nutrients": dict(carbon=C(70 * 365 * GRID, "70 kWh a day of biogas power instead of grid power", ["cea_v20_weighted_2024"])),
 "electrification_readiness": dict(carbon=C(6 * 365 * (1.44 - 0.75 * GRID), "6 two-wheeler days a day switched from petrol (1.44 kg) to grid power (0.75 kWh)", ["cea_v20_weighted_2024"]),
                                   pm=PMx("vehicles", 30, "if two-wheelers, autos and buses go largely electric across the city (screening estimate)")),
 "safe_streets_lighting": dict(carbon=C(-33 * 60 * 12 * 365 / 1000 * GRID, "33 new 60 W LED lights a km for 12 hours a night ADD electricity use", ["cea_v20_weighted_2024"])),
 "urban_forest": dict(carbon=C(200 * 20, "200 trees a km² each taking up about 20 kg CO₂ a year once growing (assumption)", ["bcap_summary_2023"])),
 "one_change_a_week": dict(carbon=C(120, "From the household footprint model")),
 "bus_priority": dict(pm=PMx("vehicles", 10, "if bus lanes shift car and two-wheeler trips across the city (screening estimate)")),
 "congestion_pricing_parking": dict(pm=PMx("vehicles", 10, "fewer car trips into the centre (screening estimate)")),
 "complete_streets": dict(pm=PMx("dust", 10, "paved footpaths and kerbs keep soil off the road (screening estimate)")),
 "cnd_waste_recycling": dict(pm=PMx("dust", 10, "debris recycled instead of dumped on road sides (screening estimate)")),
}
