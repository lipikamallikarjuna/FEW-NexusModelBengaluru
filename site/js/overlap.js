// Where needs overlap: for every ward, how many measured indicators place it among the 20% of the city's wards with the greatest need.
// Who lives in a ward is not a need: the share of Scheduled Caste and Scheduled Tribe residents is kept out of the count and used
// only to ask whether needs fall more heavily on those communities.
// The count gives every indicator equal weight and uses no assumed weights, so it is easy to check; it shows where several
// needs coincide, not how severe any one of them is. Only indicators measured or mapped ward by ward are used.
import { D } from "./util.js";
import { floodCount } from "./util.js";

const osm = (w) => D.open?.osm?.wards?.[w.no] || null;
const land = (w) => D.open?.land?.wards?.[w.no] || null;
const heat = (w) => D.open?.heat?.wards?.[w.no] || null;
const people = (w) => w.pop * (D.growth || 1);

// worse: "high" when a larger value means greater need. src: where the measure comes from (shown on the page).
export const INDICATORS = [
  { id: "bus", topic: "traffic", label: "Share of residents within 500 m of a frequent bus stop", worse: "low", get: (w) => w.covf100, f: "pct", src: "BMTC timetable (GTFS)" },
  { id: "flood", topic: "flooding", label: "Flood-prone locations on the city's list", worse: "high", get: (w) => floodCount(w), f: "int", src: "BBMP storm-water drain department, 2020", minHit: 1 },
  { id: "heat", topic: "greening", label: "Land-surface temperature in the hot season (°C)", worse: "high", get: (w) => heat(w)?.lst_c, f: "c1", src: "Landsat 8/9 surface temperature, March–May 2026" },
  { id: "trees", topic: "greening", label: "Share of the ward under tree cover", worse: "low", get: (w) => land(w)?.tree, f: "pct", src: "ESA WorldCover, 2021" },
  { id: "built", topic: "buildings", label: "Share of the ward that is built up", worse: "high", get: (w) => land(w)?.built, f: "pct", src: "ESA WorldCover, 2021" },
  { id: "crowd", topic: "underserved", label: "Population density, 2011 (people per km²)", worse: "high", get: (w) => w.density, f: "int", src: "Census 2011 ward populations" },
  { id: "scst", topic: "underserved", label: "Share of residents belonging to Scheduled Castes or Scheduled Tribes", worse: "high", get: (w) => w.scst, f: "pct", src: "Census ward tables", social: true, overlap: false },
  { id: "footpath", topic: "roads", label: "Kilometres of mapped footpath per kilometre of road", worse: "low", get: (w) => { const o = osm(w); return o && o.road_km ? o.footpath_km / o.road_km : null; }, f: "r2", src: "OpenStreetMap" },
  { id: "toilets", topic: "underserved", label: "Mapped public toilets per 10,000 residents", worse: "low", get: (w) => { const o = osm(w); return o ? 1e4 * (o.toilets || 0) / people(w) : null; }, f: "r1", src: "OpenStreetMap", overlap: false },   // 41% of wards have none mapped, which reflects mapping gaps as much as real absence
  { id: "parks", topic: "greening", label: "Share of the ward that is park", worse: "low", get: (w) => { const o = osm(w); return o ? (o.park_ha || 0) / (w.area * 100) : null; }, f: "pct", src: "OpenStreetMap" },
];

// Topics with no ward-level measure yet (named on the page so the gap is visible).
export const NO_WARD_DATA = ["water", "food", "power", "waste", "air", "animals", "crime", "womens_safety", "road_safety", "budget"];

export function overlap(wards = D.wards, use = INDICATORS.filter((I) => I.overlap !== false)) {
  const cut = {};
  use.forEach((I) => {
    const v = wards.map(I.get).filter((x) => x != null && Number.isFinite(x)).sort((a, b) => a - b);
    if (!v.length) return;
    const q = (p) => v[Math.min(v.length - 1, Math.floor(p * v.length))];
    cut[I.id] = I.worse === "high" ? Math.max(q(0.8), I.minHit ?? -Infinity) : q(0.2);
  });
  const out = {};
  wards.forEach((w) => {
    const hits = [], have = [];
    use.forEach((I) => { const x = I.get(w); if (x == null || !Number.isFinite(x) || cut[I.id] == null) return; have.push(I.id);
      if (I.worse === "high" ? x >= cut[I.id] : x <= cut[I.id]) hits.push(I.id); });
    out[w.no] = { n: hits.length, hits, measured: have.length };
  });
  return { byWard: out, cut };
}
