"""Access to public transport: share of people within walking distance of a stop.

Real engine: OSMnx walking network distances from population points to GTFS stops.
Fallback: straight-line (haversine) distance x circuity factor. Inputs are a GTFS stops.txt and a CSV of population points
(lat, lon, population), e.g. ward centroids from the GBA ward map and Census/WorldPop counts."""
import csv, math
import numpy as np
from . import has


def read_stops(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return [(float(r["stop_lat"]), float(r["stop_lon"])) for r in csv.DictReader(f)]


def read_points(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return [(float(r["lat"]), float(r["lon"]), float(r["population"])) for r in csv.DictReader(f)]


def _haversine_m(lat1, lon1, lat2, lon2):
    R = 6371000.0
    p1, p2 = np.radians(lat1), np.radians(lat2); dphi = p2 - p1; dl = np.radians(lon2 - lon1)
    a = np.sin(dphi / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 2 * R * np.arcsin(np.sqrt(a))


def run(stops, points, walk_m=500, circuity=1.3, prefer_real=True):
    if prefer_real and has("osmnx"):
        pass  # network version: build ox.graph_from_bbox(..., network_type='walk') and use nearest_nodes + shortest paths
    s = np.array(stops); covered = 0.0; total = 0.0; dists = []
    for lat, lon, pop in points:
        d = _haversine_m(lat, lon, s[:, 0], s[:, 1]).min() * circuity
        dists.append(d); total += pop; covered += pop if d <= walk_m else 0
    return dict(engine="fallback-haversine-circuity", walk_m=walk_m, share_within=round(covered / total, 3) if total else None,
                median_distance_m=round(float(np.median(dists)), 0) if dists else None, n_points=len(points), n_stops=len(stops))


# ---------------- ward-level coverage (population-weighted), no GIS packages needed
def _rings(geom):
    polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    return [np.array(ring) for poly in polys for ring in poly[:1]]  # outer rings only


def _inside(px, py, ring):
    x, y = ring[:, 0], ring[:, 1]; x2, y2 = np.roll(x, -1), np.roll(y, -1)
    res = np.zeros(px.shape, bool)
    for a, b, c, d in zip(x, y, x2, y2):
        cond = ((b > py) != (d > py)) & (px < (c - a) * (py - b) / (d - b + 1e-15) + a)
        res ^= cond
    return res


def ward_coverage(stops_lonlat, wards_geojson, radius_m=500, samples=400, min_trips=None, trips=None, seed=0):
    """For each ward, the share of (uniformly sampled) area within radius_m of a stop, weighted by ward population.
    stops_lonlat: array (n, 2) lon, lat; trips: optional array of daily trips per stop to filter frequent stops."""
    from scipy.spatial import cKDTree
    rng = np.random.default_rng(seed)
    S = np.asarray(stops_lonlat, float)
    if min_trips is not None and trips is not None: S = S[np.asarray(trips) >= min_trips]
    lat0 = np.radians(12.97); kx, ky = 111320 * np.cos(lat0), 110540
    tree = cKDTree(np.c_[S[:, 0] * kx, S[:, 1] * ky])
    out = []
    for f in wards_geojson["features"]:
        rings = _rings(f["geometry"]); allp = np.vstack(rings)
        lo, hi = allp.min(0), allp.max(0)
        pts = np.empty((0, 2))
        while len(pts) < samples:
            c = lo + rng.random((samples * 3, 2)) * (hi - lo)
            m = np.zeros(len(c), bool)
            for r in rings: m |= _inside(c[:, 0], c[:, 1], r)
            pts = np.vstack([pts, c[m]])
        pts = pts[:samples]
        d, _ = tree.query(np.c_[pts[:, 0] * kx, pts[:, 1] * ky])
        p = f["properties"]
        out.append(dict(ward=p.get("WARD_NAME") or p.get("KGISWardName"), ward_no=p.get("WARD_NO") or p.get("KGISWardNo"),
                        population=p.get("POP_TOTAL"), sc_st_share=((p.get("POP_SC", 0) + p.get("POP_ST", 0)) / p["POP_TOTAL"]) if p.get("POP_TOTAL") else None,
                        area_km2=p.get("AREA_SQ_KM"), covered_share=round(float((d <= radius_m).mean()), 3), median_dist_m=round(float(np.median(d)))))
    pop = sum(w["population"] or 0 for w in out)
    city = sum((w["population"] or 0) * w["covered_share"] for w in out) / pop if pop else None
    return dict(engine="fallback-kdtree-polygon-sampling", radius_m=radius_m, n_stops=len(S), n_wards=len(out),
                population_weighted_share=round(city, 3) if city is not None else None, wards=out)
