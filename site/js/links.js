// Linked city model: the same equations as engine/links.py (checked by tests/test_site_models.mjs).
// One population path drives water, waste and traffic; electric vehicles and water pumping add to the evening power peak.
import { water, waste, traffic, YEARS } from "./models.js";

export function linked(p, W, Wa, T, years = YEARS()) {
  const g = p.pop_growth_pct / 100;
  const W2 = { ...W, demand_growth_pct: ((1 + g) * (1 + p.water_percap_growth_pct / 100) - 1) * 100 };
  const Wa2 = { ...Wa, pop_growth_pct: p.pop_growth_pct };
  const T2 = { ...T, vehicle_growth_pct: ((1 + g) * (1 + p.vehicles_percap_growth_pct / 100) - 1) * 100 };
  const w = water(W2, years), a = waste(Wa2, years), t = traffic(T2, years);
  return years.map((y, i) => {
    const ramp = Math.min(1, i / 9);
    const ev2 = p.ev_2w_share_now + (p.ev_2w_share_2035 - p.ev_2w_share_now) * ramp;
    const evb = p.ebus_share_now + (p.ebus_share_2035 - p.ebus_share_now) * ramp;
    const pop = Wa2.population_m * (1 + g) ** i;
    const twoW = pop * 1e6 * p.two_wheelers_per_person, buses = p.buses * (1 + g) ** i;
    const e2 = twoW * ev2 / 100, eb = buses * evb / 100;
    const kwhDay = e2 * p.kwh_per_2w_day + eb * p.kwh_per_bus_day;
    const evMw = kwhDay * p.evening_charging_share / 4 / 1000, pumpMw = w[i].energy_gwh * 1000 / 8760;
    const co2 = (e2 * (p.petrol_kg_per_2w_day - p.kwh_per_2w_day * p.grid_kg_per_kwh) + eb * (p.diesel_kg_per_bus_day - p.kwh_per_bus_day * p.grid_kg_per_kwh)) * 365 / 1e6;
    return { year: y, population_m: pop, water_demand_mld: w[i].demand_mld, groundwater_overuse_mld: w[i].supply_gap_mld, waste_tpd: a[i].waste_tpd,
      landfilled_tpd: a[i].landfilled_tpd, peak_speed_kmh: t[i].peak_speed_kmh, ev_2w_share_pct: ev2, ebus_share_pct: evb, ev_evening_mw: evMw,
      pumping_mw: pumpMw, added_peak_pct: 100 * evMw / p.bescom_peak_mw, co2_saved_kt: co2 };
  });
}

// Monte Carlo bands: vary every uncertain input (kind 'unknown' or 'both') across its tested range, keep choices fixed.
// Returns {lo, hi} per year for the key k (10th and 90th percentiles). Seeded so bands do not flicker.
export function bands(run, params, state, k, { n = 120, keep = {} } = {}) {
  let s = 12345; const rnd = () => ((s = (s * 1103515245 + 12345) % 2147483648) / 2147483648);
  const vary = Object.entries(params).filter(([id, q]) => q.low != null && q.high != null && q.high > q.low && q.kind !== "lever" && !(id in keep));
  const runs = [];
  for (let j = 0; j < n; j++) {
    const p = { ...state };
    vary.forEach(([id, q]) => { if (q.kind === "both" && state[id] !== q.value) return; p[id] = q.low + rnd() * (q.high - q.low); });
    runs.push(run(p).map((r) => r[k]));
  }
  const len = runs[0].length, lo = [], hi = [];
  for (let i = 0; i < len; i++) { const v = runs.map((r) => r[i]).sort((a, b) => a - b); lo.push(v[Math.floor(0.1 * n)]); hi.push(v[Math.floor(0.9 * n) - 1]); }
  return { lo, hi };
}
