"""Checks the open-data summariser with small made-up API answers (no network needed)."""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("fod", ROOT / "tools/fetch_open_data.py")
fod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fod)
WARDS = json.loads((ROOT / "site/data/wards.json").read_text())


def setup(tmp_path, monkeypatch):
    for k, v in {"OUT": tmp_path, "RAW": tmp_path / "raw", "SITE": tmp_path / "open.json"}.items():
        monkeypatch.setattr(fod, k, v)
    (tmp_path / "raw").mkdir()


def test_ward_lookup_finds_ward_centres():
    W = fod.Wards(WARDS)
    hits = sum(W.find(w["lat"], w["lon"]) == w["no"] for w in WARDS)
    assert hits / len(WARDS) > 0.9          # centres of odd-shaped wards can fall outside them
    assert W.find(13.5, 78.5) is None


def test_osm_summary(tmp_path, monkeypatch):
    setup(tmp_path, monkeypatch)
    w = WARDS[0]
    W = fod.Wards(WARDS)
    assert W.find(w["lat"], w["lon"]) == w["no"]
    la, lo = w["lat"], w["lon"]
    seg = [{"lat": la, "lon": lo - 0.001}, {"lat": la, "lon": lo + 0.001}]   # ~0.217 km east-west
    sq = [{"lat": la - .0005, "lon": lo - .0005}, {"lat": la - .0005, "lon": lo + .0005}, {"lat": la + .0005, "lon": lo + .0005},
          {"lat": la + .0005, "lon": lo - .0005}, {"lat": la - .0005, "lon": lo - .0005}]
    raw = {
        "lamps": {"osm3s": {"timestamp_osm_base": "2026-11-29T00:00:00Z"}, "elements": [{"type": "node", "lat": la, "lon": lo}] * 3},
        "roads": {"elements": [{"type": "way", "tags": {"highway": "residential", "sidewalk": "both"}, "geometry": seg}]},
        "footways": {"elements": [{"type": "way", "tags": {"highway": "footway"}, "geometry": seg}]},
        "bus": {"elements": [{"type": "node", "lat": la, "lon": lo, "tags": {"highway": "bus_stop", "shelter": "yes"}},
                             {"type": "node", "lat": la, "lon": lo, "tags": {"highway": "bus_stop"}}]},
        "toilets": {"elements": [{"type": "way", "center": {"lat": la, "lon": lo}, "tags": {"amenity": "toilets"}}]},
        "parks": {"elements": [{"type": "way", "geometry": sq, "tags": {"leisure": "park"}}]},
    }
    for k, v in raw.items():
        (tmp_path / "raw" / f"osm_{k}.json").write_text(json.dumps(v))
    r = fod.osm(W, from_cache=True)
    x = r["wards"][str(w["no"])]
    assert x["streetlights"] == 3 and x["bus_stops"] == 2 and x["bus_shelters"] == 1 and x["toilets"] == 1 and x["parks"] == 1
    assert abs(x["road_km"] - 0.217) < 0.01
    assert abs(x["footpath_km"] - 3 * 0.217) < 0.02      # two sides from the road tag + one mapped footway
    assert 0.9 < x["park_ha"] < 1.3                       # ~110 m x 108 m
    assert len(r["wards"]) == len(WARDS) and r["city"]["streetlights"] == 3


def test_air_and_power(tmp_path, monkeypatch):
    setup(tmp_path, monkeypatch)
    hours = [f"2026-0{m}-{d:02d}T{h:02d}:00" for m in (1, 2) for d in range(1, 29) for h in range(24)]
    n = len(hours)
    (tmp_path / "raw/air.json").write_text(json.dumps({"hourly": {"time": hours, "pm2_5": [30.0] * n, "pm10": [50.0] * n, "nitrogen_dioxide": [20.0] * n}}))
    a = fod.air(from_cache=True)
    assert [m["month"] for m in a["monthly"]] == ["2026-01", "2026-02"] and a["monthly"][0]["pm2_5"] == 30.0
    assert a["last_year"]["days_over_who_24h"] == 56 and a["last_year"]["days_over_india_24h"] == 0
    par = {"T2M": {}, "PRECTOTCORR": {}, "ALLSKY_SFC_SW_DWN": {}}
    for m in range(1, 13):
        par["T2M"][f"2024{m:02d}"] = 24.0
        par["PRECTOTCORR"][f"2024{m:02d}"] = 2.0
        par["ALLSKY_SFC_SW_DWN"][f"2024{m:02d}"] = 5.5
    par["T2M"]["202413"] = 24.0
    (tmp_path / "raw/nasa_power.json").write_text(json.dumps({"properties": {"parameter": par}}))
    p = fod.power(from_cache=True)
    assert p["annual"] == [{"year": 2024, "temp_c": 24.0, "rain_mm": 732, "sun_kwh_m2_day": 5.5}]
    assert p["solar"]["sun_kwh_m2_day_10y"] == 5.5


def test_geojsonseq_reader(tmp_path, monkeypatch):
    setup(tmp_path, monkeypatch)
    w = WARDS[0]
    la, lo = w["lat"], w["lon"]
    sq = [[lo - .0005, la - .0005], [lo + .0005, la - .0005], [lo + .0005, la + .0005], [lo - .0005, la + .0005], [lo - .0005, la - .0005]]
    feats = [
        {"type": "Feature", "geometry": {"type": "Point", "coordinates": [lo, la]}, "properties": {"highway": "street_lamp"}},
        {"type": "Feature", "geometry": {"type": "LineString", "coordinates": [[lo - .001, la], [lo + .001, la]]}, "properties": {"highway": "residential", "sidewalk": "left"}},
        {"type": "Feature", "geometry": {"type": "LineString", "coordinates": [[lo - .001, la], [lo + .001, la]]}, "properties": {"highway": "service"}},
        {"type": "Feature", "geometry": {"type": "Point", "coordinates": [lo, la]}, "properties": {"highway": "bus_stop", "shelter": "yes"}},
        {"type": "Feature", "geometry": {"type": "Polygon", "coordinates": [sq]}, "properties": {"amenity": "toilets"}},
        {"type": "Feature", "geometry": {"type": "Polygon", "coordinates": [sq]}, "properties": {"leisure": "park"}},
    ]
    f = tmp_path / "blr.geojsonseq"
    f.write_text("".join("\x1e" + json.dumps(x) + "\n" for x in feats))
    monkeypatch.setenv("OSM_GEOJSONSEQ", str(f))
    r = fod.osm(fod.Wards(WARDS), from_cache=False)
    x = r["wards"][str(w["no"])]
    assert x["streetlights"] == 1 and x["bus_shelters"] == 1 and x["toilets"] == 1 and x["parks"] == 1
    assert abs(x["road_km"] - 0.217) < 0.01 and abs(x["footpath_km"] - 0.217) < 0.01   # service road not counted
    assert 0.9 < x["park_ha"] < 1.3 and "Geofabrik" in r["source"]


def test_zonal_helpers():
    import numpy as np
    zones = np.array([[0, 1, 1], [2, 2, 2]])
    vals = np.array([[10, 10, 50], [10, 80, 80]])
    sh, tot = fod.zonal_share(zones, vals, 2, {"tree": [10], "water": [80]})
    assert list(tot) == [1, 2, 3] and sh["tree"][1] == 0.5 and abs(sh["water"][2] - 2 / 3) < 1e-9
    m, c = fod.zonal_mean(zones, np.array([[0., 30, 40], [20, 22, 24]]), 2, np.array([[True, True, True], [True, True, False]]))
    assert m[1] == 35 and m[2] == 21 and list(c) == [1, 2, 2]


def test_openaq_summary(tmp_path, monkeypatch):
    import datetime as dt
    setup(tmp_path, monkeypatch)
    w = WARDS[0]
    d0 = dt.date.today() - dt.timedelta(days=200)
    days = [{"d": (d0 + dt.timedelta(days=i)).isoformat(), "v": 20.0 if i % 2 else 70.0} for i in range(190)]
    (tmp_path / "raw/openaq.json").write_text(json.dumps([{"id": 1, "name": "Silk Board", "lat": w["lat"], "lon": w["lon"], "monitor": True, "provider": "CPCB", "days": days},
                                                         {"id": 2, "name": "Low-cost", "lat": w["lat"], "lon": w["lon"], "monitor": False, "provider": "x", "days": days[:5]}]))
    r = fod.openaq(True, fod.Wards(WARDS))
    st = next(x for x in r["stations"] if x["name"] == "Silk Board")
    assert st["name"] == "Silk Board" and st["ward"] == w["no"] and st["pm25"] == 45.0 and st["over_india"] == 95 and st["over_who"] == 190
    assert r["last_year"]["stations"] == 1 and r["last_year"]["pm25_mean"] == 45.0


def test_link_check_summary():
    import socket
    spec2 = importlib.util.spec_from_file_location("cl", ROOT / "tools/check_links.py")
    cl = importlib.util.module_from_spec(spec2)
    spec2.loader.exec_module(cl)
    old = {"https://a.org": {"s": "ok", "ok": "2026-11-01"}, "https://b.org": {"s": "ok", "ok": "2026-10-01"}}
    r = cl.summarise(old, [("https://a.org", 200, None), ("https://b.org", 403, None), ("https://c.org", 404, None), ("https://d.org", None, socket.gaierror())], "2026-11-30")
    L = r["links"]
    assert L["https://a.org"] == {"s": "ok", "code": 200, "ok": "2026-11-30"}
    assert L["https://b.org"]["s"] == "unknown" and L["https://b.org"]["ok"] == "2026-10-01"   # keeps the last good date
    assert L["https://c.org"]["s"] == "broken" and L["https://d.org"]["s"] == "broken"
    assert r["summary"] == {"total": 4, "ok": 1, "broken": 2, "unknown": 1}
    assert len(cl.urls()) > 100
