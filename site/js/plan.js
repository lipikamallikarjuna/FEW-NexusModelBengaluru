// Ward plans: indicative costs for each solution guide, scaled to a ward's size, and a plan that can be shared by link.
import * as M from "./models.js";
import { D } from "./util.js";

export const ROAD_KM_PER_KM2 = 15;     // assumption: Bengaluru has roughly 11,000-14,000 km of roads over about 740-800 km²
export const PEOPLE_PER_HOME = 4;      // assumption (Census 2011 average household size in Bengaluru is about 3.9)
export const CITY_BUDGET_CR = 20217;   // five corporations' 2026-27 budget estimates, ₹ crore

export function wardQty(w) {
  const pop = w.pop * D.growth, homes = pop / PEOPLE_PER_HOME;
  const roofShare = Math.min(0.6, Math.max(0.05, 0.6 * w.density / 25000));
  const wa = M.wardWaste(w, { growth: D.growth, kgpc: D.params.waste.generation_kg_pc.value });
  const dg = M.wardDogs(w);
  return { pop, homes, area: w.area, roadKm: w.area * ROAD_KM_PER_KM2, roofM2: w.area * 1e6 * roofShare, wasteTpd: wa.tpd, dogsUnneutered: dg.unneutered,
           popShare: w.pop / D.pop2011 };
}

// Cost of one guide for one ward: {lo, hi, qty, qtyLabel, recurring, cityShare}
export function costFor(pb, w) {
  const p = pb.plan; if (!p) return null;
  const q = wardQty(w), k = p.param ?? 1;
  const n = {
    fixed: [k, `${k === 1 ? "" : fmtN(k) + " × "}${p.unit}`],
    households_share: [q.homes * k, `${fmtN(q.homes * k)} homes (${Math.round(k * 100)}% of about ${fmtN(q.homes)})`],
    area_rate: [q.area, `${q.area.toFixed(1)} km²`],
    dogs_unneutered: [q.dogsUnneutered, `${fmtN(q.dogsUnneutered)} dogs not yet neutered (estimate)`],
    waste_tpd_share: [q.wasteTpd * k, `${(q.wasteTpd * k).toFixed(1)} t/day of capacity`],
    road_km_share: [q.roadKm * k, `${(q.roadKm * k).toFixed(1)} km of road (${Math.round(k * 100)}% of about ${Math.round(q.roadKm)} km)`],
    solar_kw: [q.homes * k * 3, `${fmtN(q.homes * k * 3)} kW (${Math.round(k * 100)}% of homes × 3 kW)`],
    meals_per_day: [q.pop / 1000 * k * 365, `${fmtN(q.pop / 1000 * k)} meals a day for a year`],
    roof_m2_share: [q.roofM2 * k, `${fmtN(q.roofM2 * k)} m² of roof`],
    people_share: [q.pop * k, `${fmtN(q.pop * k)} people`],
  }[p.rule] || [1, p.unit];
  const city = p.scope === "city";
  const f = city ? q.popShare : 1;
  return { lo: p.low * n[0] * f, hi: p.high * n[0] * f, qtyLabel: city ? `city-wide item; this ward's share by population (${(q.popShare * 100).toFixed(2)}%)` : n[1],
           recurring: p.recurring === "per year", city, basis: p.basis };
}
const fmtN = (x) => Math.round(x).toLocaleString("en-IN");

export function wardBudget(w) { return CITY_BUDGET_CR * 1e7 * (w.pop / D.pop2011); }

// Plan store: one plan per ward, kept in the address so it can be shared, and in the browser for convenience.
const KEY = (no) => `bnm-plan-${no}`;
export function loadPlan(no) {
  const m = location.hash.match(/[?&]plan=([^&]+)/);
  if (m) return new Set(decodeURIComponent(m[1]).split(",").filter((x) => D.pb[x]));
  try { return new Set(JSON.parse(localStorage.getItem(KEY(no)) || "[]").filter((x) => D.pb[x])); } catch { return new Set(); }
}
export function savePlan(no, set) {
  try { localStorage.setItem(KEY(no), JSON.stringify([...set])); } catch { /* storage may be unavailable */ }
  const base = `#/ward/${no}`, url = set.size ? `${base}?plan=${[...set].join(",")}` : base;
  history.replaceState(null, "", url);
  return location.href;
}
