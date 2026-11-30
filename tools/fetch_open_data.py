"""Fetch free open data and summarise it per ward and for the city.

Runs on GitHub Actions on a schedule (see .github/workflows/open-data.yml) and can be run by hand:

    python3 tools/fetch_open_data.py                # fetch everything
    python3 tools/fetch_open_data.py osm air        # only some sources
    python3 tools/fetch_open_data.py --from-cache   # rebuild summaries from saved raw responses (no network)

Sources (all free, no key):
  osm    OpenStreetMap via the Overpass API: streetlights, roads, footpaths, bus stops and shelters,
         public toilets, parks. Counts only what volunteers have mapped, not everything that exists.
  air    Open-Meteo air-quality API (CAMS model estimates, not ground monitors): PM2.5, PM10, NO2.
  power  NASA POWER (satellite and weather-model estimates): sunshine on the ground, temperature, rain.

Writes cities/bengaluru/data/open/<source>.json (the record) and site/data/open.json (what the website reads).
Only the Python standard library is used, so nothing has to be installed.
"""
from __future__ import annotations

import calendar
import datetime as dt
import json
import math
import sys
import time
import urllib.parse
import urllib.request
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "cities/bengaluru/data/open"
RAW = OUT / "raw"            # raw API answers, kept out of git (see .gitignore) so summaries can be rebuilt offline
SITE = ROOT / "site/data/open.json"
CENTRE = (12.9716, 77.5946)  # lat, lon of the city centre
UA = {"User-Agent": "BengaluruNexusModel/1.0 (+https://github.com/lipikamallikarjuna/FEW-NexusModelBengaluru)"}
OVERPASS = ["https://overpass.private.coffee/api/interpreter", "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
            "https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter"]
TILES = {"roads": 5, "footways": 3}   # split big queries into n x n tiles so public servers don't time out (others: 2 x 2)


# ---------------------------------------------------------------- helpers
def http(url: str, data: bytes | None = None, tries: int = 3, timeout: int = 900) -> bytes:
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001 - report and retry
            last = e
            print(f"  ! {url[:70]}… try {i + 1}: {e}", file=sys.stderr)
            time.sleep(10 * (i + 1))
    raise RuntimeError(f"failed: {url[:80]} ({last})")


def cached(name: str, fetch, from_cache: bool):
    RAW.mkdir(parents=True, exist_ok=True)
    f = RAW / f"{name}.json"
    if from_cache:
        return json.loads(f.read_text())
    obj = fetch()
    f.write_text(json.dumps(obj))
    return obj


def hav_km(a, b) -> float:
    """Distance in km between two (lat, lon) points."""
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(h))


def area_ha(pts) -> float:
    """Area of a closed polygon given as (lat, lon) points, in hectares (local flat projection)."""
    if len(pts) < 4:
        return 0.0
    lat0 = math.radians(sum(p[0] for p in pts) / len(pts))
    xy = [(math.radians(p[1]) * 6371000 * math.cos(lat0), math.radians(p[0]) * 6371000) for p in pts]
    s = sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(xy, xy[1:] + xy[:1]))
    return abs(s) / 2 / 10000


class Wards:
    """Point-in-ward lookup with a coarse grid index (ward rings come from site/data/wards.json)."""

    def __init__(self, wards):
        self.w = []
        self.grid = defaultdict(list)
        for w in wards:
            rings = [[(p[1], p[0]) for p in r] for r in w["rings"]]  # -> (lat, lon)
            lats = [p[0] for r in rings for p in r]
            lons = [p[1] for r in rings for p in r]
            bb = (min(lats), max(lats), min(lons), max(lons))
            i = len(self.w)
            self.w.append((w["no"], rings, bb))
            for gy in range(int(bb[0] * 100), int(bb[1] * 100) + 1):
                for gx in range(int(bb[2] * 100), int(bb[3] * 100) + 1):
                    self.grid[(gy, gx)].append(i)
        all_lat = [b[2][0] for b in self.w] + [b[2][1] for b in self.w]
        all_lon = [b[2][2] for b in self.w] + [b[2][3] for b in self.w]
        self.bbox = (min(all_lat), min(all_lon), max(all_lat), max(all_lon))

    @staticmethod
    def _inside(lat, lon, rings) -> bool:
        c = False
        for r in rings:  # even-odd over all rings handles holes and multi-part wards
            j = len(r) - 1
            for i in range(len(r)):
                yi, xi = r[i]
                yj, xj = r[j]
                if (yi > lat) != (yj > lat) and lon < (xj - xi) * (lat - yi) / (yj - yi) + xi:
                    c = not c
                j = i
        return c

    def find(self, lat, lon):
        for i in self.grid.get((int(lat * 100), int(lon * 100)), []):
            no, rings, bb = self.w[i]
            if bb[0] <= lat <= bb[1] and bb[2] <= lon <= bb[3] and self._inside(lat, lon, rings):
                return no
        return None


# ---------------------------------------------------------------- OpenStreetMap
ROADS = "motorway|trunk|primary|secondary|tertiary|unclassified|residential|living_street"
QUERIES = {
    "lamps": 'node["highway"="street_lamp"]({bb});out;',
    "roads": f'way["highway"~"^({ROADS})(_link)?$"]({{bb}});out tags geom;',
    "footways": 'way["highway"="footway"]["footway"="sidewalk"]({bb});out geom;way["highway"="pedestrian"]({bb});out geom;',
    "bus": 'node["highway"="bus_stop"]({bb});out;nwr["amenity"="shelter"]["shelter_type"="public_transport"]({bb});out center;',
    "toilets": 'nwr["amenity"="toilets"]({bb});out center;',
    "parks": 'way["leisure"="park"]({bb});out geom;relation["leisure"="park"]({bb});out center;',
}


def overpass_tiled(q: str, box, n: int) -> dict:
    """Run one query over an n x n grid of tiles and merge the answers (each element kept once)."""
    s, w, nn, e = box
    seen, out, stamp = set(), [], {}
    for i in range(n):
        for j in range(n):
            bb = f"{s + (nn - s) * i / n:.5f},{w + (e - w) * j / n:.5f},{s + (nn - s) * (i + 1) / n:.5f},{w + (e - w) * (j + 1) / n:.5f}"
            r = overpass(q, bb)
            stamp = stamp or r.get("osm3s", {})
            for el in r["elements"]:
                if (el["type"], el["id"]) not in seen:
                    seen.add((el["type"], el["id"]))
                    out.append(el)
    return {"osm3s": stamp, "elements": out}


def overpass(q: str, bb) -> dict:
    full = f'[out:json][timeout:300][maxsize:1000000000];{q.format(bb=bb)}'
    body = urllib.parse.urlencode({"data": full}).encode()
    last = None
    for ep in OVERPASS:
        try:
            print(f"  overpass {ep.split('/')[2]} …", flush=True)
            return json.loads(http(ep, body, tries=1, timeout=360))
        except Exception as e:  # noqa: BLE001
            last = e
    raise RuntimeError(f"all Overpass servers failed: {last}")


def sidewalk_sides(tags: dict) -> int:
    s = tags.get("sidewalk", "")
    if s == "both":
        return 2
    if s in ("left", "right", "yes"):
        return 1
    n = sum(tags.get(f"sidewalk:{k}") == "yes" for k in ("left", "right"))
    return 2 if tags.get("sidewalk:both") == "yes" else n


def raw_from_geojsonseq(path: str) -> dict:
    """Sort an `osmium export` GeoJSON-sequence file into the same buckets the Overpass queries give.

    The GitHub job downloads Geofabrik's South India extract, cuts out Bengaluru with osmium and exports it,
    because the public Overpass servers often time out on a whole-city request.
    """
    import re
    road_re = re.compile(rf"^({ROADS})(_link)?$")
    raw = {k: {"elements": []} for k in QUERIES}
    pts = lambda cs: [{"lat": c[1], "lon": c[0]} for c in cs]  # noqa: E731

    def centre(g):
        if g["type"] == "Point":
            return {"lat": g["coordinates"][1], "lon": g["coordinates"][0]}
        ring = g["coordinates"][0] if g["type"] == "Polygon" else g["coordinates"][0][0] if g["type"] == "MultiPolygon" else g["coordinates"]
        return {"lat": sum(c[1] for c in ring) / len(ring), "lon": sum(c[0] for c in ring) / len(ring)}

    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip().lstrip("\x1e")
            if not line:
                continue
            ft = json.loads(line)
            g, t = ft.get("geometry") or {}, ft.get("properties") or {}
            kind, hw, am = g.get("type"), t.get("highway", ""), t.get("amenity", "")
            if kind == "Point" and hw == "street_lamp":
                raw["lamps"]["elements"].append({"type": "node", **centre(g)})
            if kind == "LineString":
                if road_re.match(hw):
                    raw["roads"]["elements"].append({"type": "way", "tags": t, "geometry": pts(g["coordinates"])})
                if (hw == "footway" and t.get("footway") == "sidewalk") or hw == "pedestrian":
                    raw["footways"]["elements"].append({"type": "way", "tags": t, "geometry": pts(g["coordinates"])})
            if hw == "bus_stop" or (am == "shelter" and t.get("shelter_type") == "public_transport"):
                el = {"type": "node", "tags": t, **centre(g)} if kind == "Point" else {"type": "way", "tags": t, "center": centre(g)}
                raw["bus"]["elements"].append(el)
            if am == "toilets":
                raw["toilets"]["elements"].append({"type": "node", "tags": t, **centre(g)} if kind == "Point" else {"type": "way", "tags": t, "center": centre(g)})
            if t.get("leisure") == "park" and kind in ("Polygon", "MultiPolygon"):
                polys = [g["coordinates"]] if kind == "Polygon" else g["coordinates"]
                ha = sum(area_ha([(c[1], c[0]) for c in p[0]]) - sum(area_ha([(c[1], c[0]) for c in h]) for h in p[1:]) for p in polys)
                raw["parks"]["elements"].append({"type": "way", "tags": t, "center": centre(g), "area_ha": ha})
    return raw


def osm(W: Wards, from_cache: bool) -> dict:
    import os
    s, w, n, e = W.bbox
    box = (s - .01, w - .01, n + .01, e + .01)
    raw = {}
    seq = os.environ.get("OSM_GEOJSONSEQ")
    if seq and Path(seq).exists() and not from_cache:
        print(f"  reading {seq}", flush=True)
        raw = raw_from_geojsonseq(seq)
        for k, v in raw.items():
            (RAW / f"osm_{k}.json").parent.mkdir(parents=True, exist_ok=True)
            (RAW / f"osm_{k}.json").write_text(json.dumps(v))
    else:
        for k, q in QUERIES.items():
            print(f"  osm {k}", flush=True)
            raw[k] = cached(f"osm_{k}", lambda q=q, k=k: overpass_tiled(q, box, TILES.get(k, 2)), from_cache)
    per = defaultdict(lambda: defaultdict(float))

    def pt(el):
        if "lat" in el:
            return el["lat"], el["lon"]
        c = el.get("center")
        return (c["lat"], c["lon"]) if c else None

    def add_lengths(el, key, mult=1.0):
        g = el.get("geometry") or []
        for a, b in zip(g, g[1:]):
            m = ((a["lat"] + b["lat"]) / 2, (a["lon"] + b["lon"]) / 2)
            no = W.find(*m)
            if no is not None:
                per[no][key] += hav_km((a["lat"], a["lon"]), (b["lat"], b["lon"])) * mult

    for el in raw["lamps"]["elements"]:
        no = W.find(el["lat"], el["lon"])
        if no is not None:
            per[no]["streetlights"] += 1
    for el in raw["roads"]["elements"]:
        add_lengths(el, "road_km")
        sides = sidewalk_sides(el.get("tags", {}))
        if sides:
            add_lengths(el, "footpath_km", sides)
    for el in raw["footways"]["elements"]:
        add_lengths(el, "footpath_km")
    for el in raw["bus"]["elements"]:
        p = pt(el)
        no = W.find(*p) if p else None
        if no is None:
            continue
        t = el.get("tags", {})
        if t.get("highway") == "bus_stop":
            per[no]["bus_stops"] += 1
            if t.get("shelter") == "yes":
                per[no]["bus_shelters"] += 1
        else:
            per[no]["bus_shelters"] += 1
    for el in raw["toilets"]["elements"]:
        p = pt(el)
        no = W.find(*p) if p else None
        if no is not None:
            per[no]["toilets"] += 1
    for el in raw["parks"]["elements"]:
        if "area_ha" in el:
            no = W.find(el["center"]["lat"], el["center"]["lon"])
            if no is not None:
                per[no]["parks"] += 1
                per[no]["park_ha"] += el["area_ha"]
        elif el["type"] == "way" and el.get("geometry"):
            g = [(q["lat"], q["lon"]) for q in el["geometry"]]
            c = (sum(p[0] for p in g) / len(g), sum(p[1] for p in g) / len(g))
            no = W.find(*c)
            if no is not None:
                per[no]["parks"] += 1
                per[no]["park_ha"] += area_ha(g)
        else:
            p = pt(el)
            no = W.find(*p) if p else None
            if no is not None:
                per[no]["parks"] += 1
    keys = ["road_km", "footpath_km", "streetlights", "bus_stops", "bus_shelters", "toilets", "parks", "park_ha"]
    wards = {str(no): {k: round(v.get(k, 0), 2 if k.endswith(("km", "ha")) else None) for k in keys} for no, v in per.items()}
    for no, *_ in W.w:
        wards.setdefault(str(no), {k: 0 for k in keys})
    city = {k: round(sum(v[k] for v in wards.values()), 1) for k in keys}
    stamp = raw["lamps"].get("osm3s", {}).get("timestamp_osm_base", "") or os.environ.get("OSM_DATA_DATE", "")
    return {"source": "OpenStreetMap contributors (ODbL)" + (", Geofabrik South India extract" if seq else ", via the Overpass API"), "osm_data_as_of": stamp,
            "note": "Counts what volunteers have mapped in OpenStreetMap. Streetlights, toilets and footpaths are under-mapped in Bengaluru, so low numbers can mean 'not mapped yet' as well as 'missing'.",
            "fields": {"road_km": "km of public road (main roads to residential lanes)", "footpath_km": "km of footpath (each side counted)",
                       "streetlights": "streetlights mapped", "bus_stops": "bus stops mapped", "bus_shelters": "bus stops with a shelter",
                       "toilets": "public toilets mapped", "parks": "parks mapped", "park_ha": "park area in hectares"},
            "city": city, "wards": wards}


# ---------------------------------------------------------------- air quality
def air(from_cache: bool) -> dict:
    end = (dt.date.today() - dt.timedelta(days=1)).isoformat()

    def fetch():
        base = "https://air-quality-api.open-meteo.com/v1/air-quality"
        q = {"latitude": CENTRE[0], "longitude": CENTRE[1], "hourly": "pm2_5,pm10,nitrogen_dioxide", "timezone": "Asia/Kolkata"}
        try:
            return json.loads(http(base + "?" + urllib.parse.urlencode({**q, "start_date": "2022-08-01", "end_date": end})))
        except Exception:  # noqa: BLE001 - fall back to the last 92 days if the long history is refused
            return json.loads(http(base + "?" + urllib.parse.urlencode({**q, "past_days": 92, "forecast_days": 1})))

    r = cached("air", fetch, from_cache)
    h = r["hourly"]
    months, days = defaultdict(lambda: defaultdict(list)), defaultdict(lambda: defaultdict(list))
    for i, t in enumerate(h["time"]):
        for k in ("pm2_5", "pm10", "nitrogen_dioxide"):
            v = h[k][i]
            if v is not None:
                months[t[:7]][k].append(v)
                days[t[:10]][k].append(v)
    mean = lambda xs: round(sum(xs) / len(xs), 1) if xs else None  # noqa: E731
    monthly = [{"month": m, **{k: mean(v[k]) for k in ("pm2_5", "pm10", "nitrogen_dioxide")}} for m, v in sorted(months.items()) if len(v["pm2_5"]) > 24 * 20]
    daily = [(d, mean(v["pm2_5"])) for d, v in sorted(days.items()) if len(v["pm2_5"]) >= 18]
    last365 = [v for _, v in daily[-365:] if v is not None]
    return {"source": "Open-Meteo air-quality API (Copernicus CAMS model estimates, about 40 km grid). Not ground monitors.",
            "where": "Bengaluru city centre", "units": "µg/m³ (micrograms per cubic metre)",
            "guides": {"who_annual_pm25": 5, "who_24h_pm25": 15, "india_annual_pm25": 40, "india_24h_pm25": 60},
            "last_year": {"pm25_mean": mean(last365), "days_over_who_24h": sum(v > 15 for v in last365),
                          "days_over_india_24h": sum(v > 60 for v in last365), "days": len(last365)},
            "monthly": monthly}


# ---------------------------------------------------------------- NASA POWER
def power(from_cache: bool) -> dict:
    y1 = dt.date.today().year - 1

    def fetch():
        q = {"parameters": "T2M,PRECTOTCORR,ALLSKY_SFC_SW_DWN", "community": "RE", "latitude": CENTRE[0], "longitude": CENTRE[1],
             "start": 1991, "end": y1, "format": "JSON"}
        return json.loads(http("https://power.larc.nasa.gov/api/temporal/monthly/point?" + urllib.parse.urlencode(q)))

    r = cached("nasa_power", fetch, from_cache)
    P = r["properties"]["parameter"]
    years = defaultdict(dict)
    for key, series in P.items():
        by = defaultdict(list)
        for ym, v in series.items():
            if ym[4:] == "13" or v is None or v <= -900:
                continue
            by[int(ym[:4])].append((int(ym[4:]), v))
        for y, ms in by.items():
            if len(ms) < 12:
                continue
            if key == "PRECTOTCORR":  # mm/day -> mm in the year
                years[y]["rain_mm"] = round(sum(v * calendar.monthrange(y, m)[1] for m, v in ms))
            elif key == "T2M":
                years[y]["temp_c"] = round(sum(v for _, v in ms) / 12, 2)
            else:
                years[y]["sun_kwh_m2_day"] = round(sum(v for _, v in ms) / 12, 2)
    rows = [{"year": y, **v} for y, v in sorted(years.items())]
    sun = [r_["sun_kwh_m2_day"] for r_ in rows[-10:] if "sun_kwh_m2_day" in r_]
    return {"source": "NASA POWER (Prediction Of Worldwide Energy Resources), satellite and weather-model estimates, about 50 km grid",
            "where": "Bengaluru city centre", "annual": rows,
            "solar": {"sun_kwh_m2_day_10y": round(sum(sun) / len(sun), 2) if sun else None,
                      "note": "Sunshine reaching the ground. A 1 kW rooftop panel makes roughly this many kWh a day times 0.75 (losses)."}}


# ---------------------------------------------------------------- main
def main(argv):
    from_cache = "--from-cache" in argv
    want = [a for a in argv if not a.startswith("--")] or ["air", "power", "osm"]   # quick ones first
    OUT.mkdir(parents=True, exist_ok=True)
    wards = json.loads((ROOT / "site/data/wards.json").read_text())
    jobs = {"osm": lambda: osm(Wards(wards), from_cache), "air": lambda: air(from_cache), "power": lambda: power(from_cache)}
    site = json.loads(SITE.read_text()) if SITE.exists() else {}
    failed = []
    for k in want:
        print(f"* {k}", flush=True)
        try:
            res = jobs[k]()
        except Exception as e:  # noqa: BLE001 - keep the last good data and carry on
            print(f"  ! {k} failed, keeping previous data: {e}", file=sys.stderr)
            failed.append(k)
            continue
        res["fetched"] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
        (OUT / f"{k}.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
        site[k] = res
        SITE.write_text(json.dumps(site, separators=(",", ":"), ensure_ascii=False))   # save as we go
        print(f"  saved {k}", flush=True)
    SITE.write_text(json.dumps(site, separators=(",", ":"), ensure_ascii=False))
    if failed and len(failed) == len(want):
        sys.exit(1)


if __name__ == "__main__":
    main(sys.argv[1:])
