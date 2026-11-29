"""Weather for the dashboard: live forecast fetch (when network is available), parsing, and alerts that point to actions.

Source: Open-Meteo (free, no key, CC-BY 4.0) for forecasts; IMD and KSNDMC remain the official warning sources and are linked.
Thresholds follow IMD's rainfall categories (heavy rain 64.5 mm or more in 24 h; very heavy 115.6 mm or more) and a heat
threshold for Bengaluru's climate. Alerts name the playbooks a ward or household can act on.
The fetch is not run inside this workspace (no network); the frontend or a scheduled job calls it."""
import json
from urllib.parse import urlencode

BENGALURU = dict(lat=12.9716, lon=77.5946, tz="Asia/Kolkata")
DAILY = ["temperature_2m_max", "temperature_2m_min", "precipitation_sum", "precipitation_probability_max", "relative_humidity_2m_max", "uv_index_max"]
OFFICIAL = {"IMD Bengaluru": "https://mausam.imd.gov.in/bengaluru/", "KSNDMC (Varuna Mitra)": "https://www.ksndmc.org/"}
THRESHOLDS = dict(heavy_rain_mm=64.5, very_heavy_rain_mm=115.6, hot_day_c=35.0, warm_night_c=24.0, high_uv=8)


def forecast_url(lat=BENGALURU["lat"], lon=BENGALURU["lon"], days=7, tz=BENGALURU["tz"]):
    return "https://api.open-meteo.com/v1/forecast?" + urlencode(dict(latitude=lat, longitude=lon, daily=",".join(DAILY), timezone=tz, forecast_days=days))


def fetch(lat=BENGALURU["lat"], lon=BENGALURU["lon"], days=7, timeout=10):
    """Live call; raises if there is no network. Returns the raw Open-Meteo JSON."""
    from urllib.request import urlopen
    with urlopen(forecast_url(lat, lon, days), timeout=timeout) as r:
        return json.load(r)


def parse(raw):
    d = raw["daily"]
    return [dict(date=day, tmax=d["temperature_2m_max"][i], tmin=d["temperature_2m_min"][i], rain_mm=d["precipitation_sum"][i],
                 rain_prob=d.get("precipitation_probability_max", [None] * len(d["time"]))[i], uv=d.get("uv_index_max", [None] * len(d["time"]))[i])
            for i, day in enumerate(d["time"])]


def alerts(days, th=THRESHOLDS):
    """Turn a forecast into alerts with the actions (playbook ids) that apply."""
    out = []
    for x in days:
        if x["rain_mm"] is not None and x["rain_mm"] >= th["very_heavy_rain_mm"]:
            out.append(dict(date=x["date"], level="red", kind="very heavy rain", text=f"{x['rain_mm']} mm forecast: flooding likely in low-lying wards and underpasses",
                            actions=["sponge_neighbourhood"], official=OFFICIAL))
        elif x["rain_mm"] is not None and x["rain_mm"] >= th["heavy_rain_mm"]:
            out.append(dict(date=x["date"], level="orange", kind="heavy rain", text=f"{x['rain_mm']} mm forecast: clear drain inlets; check flood hotspots",
                            actions=["sponge_neighbourhood", "rwh_home"], official=OFFICIAL))
        if x["tmax"] is not None and x["tmax"] >= th["hot_day_c"]:
            out.append(dict(date=x["date"], level="orange", kind="heat", text=f"{x['tmax']} °C forecast: shade and water for outdoor workers; check on elderly neighbours",
                            actions=["heat_action_cool_roofs"], official=OFFICIAL))
        if x["tmin"] is not None and x["tmin"] >= th["warm_night_c"]:
            out.append(dict(date=x["date"], level="yellow", kind="warm night", text=f"Night minimum {x['tmin']} °C: homes under tin or concrete roofs stay hot",
                            actions=["heat_action_cool_roofs", "green_building_large_projects"], official=OFFICIAL))
    return out


def summary(raw):
    days = parse(raw)
    return dict(source="Open-Meteo forecast (CC-BY 4.0); official warnings: IMD and KSNDMC", days=days, alerts=alerts(days),
                week_rain_mm=round(sum(x["rain_mm"] or 0 for x in days), 1), week_tmax=max(x["tmax"] for x in days))
