// Checks the website's JavaScript models against the Python twin (site/data/model_fixtures.json).
// Run: node tests/test_site_models.mjs
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import * as M from "../site/js/models.js";
import { linked } from "../site/js/links.js";

const root = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const fx = JSON.parse(fs.readFileSync(path.join(root, "site/data/model_fixtures.json")));
const P = JSON.parse(fs.readFileSync(path.join(root, "site/data/params.json")));
const vals = (m) => Object.fromEntries(Object.entries(P[m]).map(([k, v]) => [k, v.value]));
const years = M.YEARS(2026, 2035);
let fails = 0, checks = 0;
const close = (a, b, label) => { checks++; const ok = Math.abs(a - b) <= 1e-6 * Math.max(1, Math.abs(b)); if (!ok) { fails++; console.log("MISMATCH", label, a, b); } };

for (const [m, fn, keys] of [["water", M.water, ["demand_mld", "delivered_mld", "reuse_mld", "groundwater_mld", "supply_gap_mld", "energy_gwh"]],
  ["waste", M.waste, ["waste_tpd", "processed_pct", "landfilled_tpd", "legacy_waste_mt", "landfill_ch4_kt"]],
  ["traffic", M.traffic, ["vc_ratio", "peak_speed_kmh", "suppressed_peak_trips_pct"]],
  ["dogs", M.dogs, ["dog_population", "sterilised_pct", "bites_per_yr"]]]) {
  const js = fn(vals(m), years);
  fx[m].forEach((row, i) => keys.forEach((k) => close(js[i][k], row[k], `${m} ${row.year} ${k}`)));
}
// dog rabies: yearly rows under several changes, and the strategy comparison
{ const p = vals("rabies"), d = vals("dogs"), now = M.rabiesNow(p, d), put = (q, c) => Object.fromEntries(Object.entries(q).map(([k, v]) => [k, k in c ? c[k] : v]));
  const same = (a, b, tag) => Object.entries(b).forEach(([k, v]) => { if (typeof v === "number") close(a[k], v, `${tag} ${k}`); else { checks++; if (a[k] !== v) { fails++; console.log("MISMATCH", tag, k, a[k], v); } } });
  for (const c of fx.rabies.cases) M.rabies(put(p, c.change), put(d, c.change), years, now).forEach((r, i) => same(r, c.rows[i], `rabies ${JSON.stringify(c.change)} ${r.year}`));
  M.rabiesCompare(p, d, years).forEach((r, i) => same(r, fx.rabies.compare[i], `rabies compare ${r.id}`)); }
const fl = M.flood(vals("flood"), fx.flood_valleys);
const near = (a, b, tol, label) => { checks++; if (Math.abs(a - b) > tol) { fails++; console.log("MISMATCH", label, a, b); } };
for (const [v, o] of Object.entries(fx.flood.valleys)) near(fl[v].overflow_ratio, o.overflow_ratio, 0.005, `flood ${v}`);   // python rounds to 2 dp
for (const c of fx.kc.cases) {   // K&C valley routing: python rounds volumes to 0.1 ML and rises to 0.01 m
  const r = M.kcValley({ ...vals("flood"), ...c.change }, fx.kc.parts, fx.kc.lakes), tag = JSON.stringify(c.change);
  near(r.street_ml, c.street_ml, 0.6, `kc street ${tag}`); near(r.lake_spill_ml, c.lake_spill_ml, 0.6, `kc spill ${tag}`);
  for (const [k, v] of Object.entries(c.parts)) near(r.parts[k].street_ml, v, 0.06, `kc ${k} ${tag}`);
  for (const [k, v] of Object.entries(c.lakes)) near(r.lakes[k].rise_m, v, 0.006, `kc ${k} rise ${tag}`);
}
const hh = M.footprint(vals("household"), fx.factors);
near(hh.kgco2e_month, fx.household.kgco2e_month, 0.051, "household total");          // python rounds to 1 dp
for (const [k, v] of Object.entries(fx.household.by_domain)) near(hh.by_domain[k], v, 0.051, `household ${k}`);
// air and carbon: pathway 2019-2035 and rollback, at defaults and with every lever moved
for (const tweak of [{}, { grid_cut_pct: 40, efficiency_pct: 20, transport_cut_pct: 30, waste_cut_pct: 50, cut_vehicle_pct: 50, cut_dust_pct: 30, cut_burning_pct: 70 }]) {
  const pa = { ...vals("air"), ...tweak }, pw = M.airPathway(pa), rb = M.airRollback(pa);
  if (!Object.keys(tweak).length) {
    fx.air.pathway.forEach((row, i) => ["bau_mt", "total_mt", "electricity_mt", "other_energy_mt", "transport_mt", "waste_mt"].forEach((k) => close(pw[i][k], row[k], `air ${row.year} ${k}`)));
    ["pm25_after", "cut_pct", "times_who"].forEach((k) => close(rb[k], fx.air.rollback[k], `air rollback ${k}`));
  } else { checks++; if (!(pw.at(-1).total_mt < pw.at(-1).bau_mt && rb.pm25_after < rb.pm25_now)) { fails++; console.log("MISMATCH air levers do not cut"); } }
}
const lk = linked(vals("links"), vals("water"), vals("waste"), vals("traffic"), years);
fx.links.forEach((row, i) => ["population_m", "water_demand_mld", "waste_tpd", "peak_speed_kmh", "ev_evening_mw", "pumping_mw", "co2_saved_kt"].forEach((k) => close(lk[i][k], row[k], `links ${row.year} ${k}`)));
// water bills by spending group
{ const city = JSON.parse(fs.readFileSync(path.join(root, "site/data/city.json")));
  const wb = M.waterBillsByGroup(vals("stress"), vals("household"), city.hces.fractiles);
  fx.water_bills.forEach((row, i) => ["budget_rs", "piped_share", "tanker_share", "drought_share"].forEach((k) => close(wb[i][k], row[k], `water bill ${row.group} ${k}`))); }
// who each 2050 strategy reaches, by spending fifth (python result is in pathway.json)
{ const city = JSON.parse(fs.readFileSync(path.join(root, "site/data/city.json"))), pwj = JSON.parse(fs.readFileSync(path.join(root, "site/data/pathway.json")));
  const wg = pwj.equity.who_gains;
  for (const [a, A] of Object.entries(wg.areas)) { const js = M.whoGains(city.water_access[a], vals("stress").reach_gap_pts);
    A.rows.forEach((row, i) => { close(js[i].gap_pts, row.gap_pts, `who gains ${a} ${row.id} gap`); row.fifths.forEach((v, j) => close(js[i].fifths[j], v, `who gains ${a} ${row.id} ${j}`));
      checks++; if (js[i].lean !== row.lean || js[i].id !== row.id) { fails++; console.log("MISMATCH who gains", a, row.id, js[i].lean, row.lean); } }); } }
// groundwater: python rounds drawdowns to 1 dp and the decline to 2 dp
for (const c of fx.groundwater.cases) {
  const g = M.groundwater({ ...vals("groundwater"), ...c.change }, fx.groundwater.shape), o = c.out, tag = `groundwater ${JSON.stringify(c.change)}`;
  near(g.drawdown_centre_m, o.drawdown_centre_m, 0.051, `${tag} centre`); near(g.mean_drawdown_m, o.mean_drawdown_m, 0.051, `${tag} mean`);
  near(g.net_overdraft_mld, o.net_overdraft_mld, 0.51, `${tag} net`); checks++; if (g.steady_state_feasible !== o.steady_state_feasible) { fails++; console.log("MISMATCH", tag, "feasible"); }
  if (o.implied_decline_m_per_yr != null) near(g.implied_decline_m_per_yr, o.implied_decline_m_per_yr, 0.0051, `${tag} decline`);
}
// eggs in school meals: city, state, state-paid days only, other inputs; ward share-out; eggs eaten at home
{ const e = vals("school_eggs"), pf = vals("food"), E = fx.eggs;
  for (const c of E.cases) { const js = M.schoolEggs({ ...e, ...c.change }, pf, fx.factors, c.children ?? undefined, c.days ?? undefined);
    Object.entries(c.out).forEach(([k, v]) => close(js[k], v, `eggs ${JSON.stringify(c.change)} ${c.children ?? ""} ${c.days ?? ""} ${k}`)); }
  const w = M.wardEggs(e, pf, fx.factors, E.pops);
  Object.entries(E.wards).forEach(([no, r]) => Object.entries(r).forEach(([k, v]) => close(w[no][k], v, `eggs ward ${no} ${k}`)));
  close(M.cityEggs(e, 14.0), E.city_eggs_m, "eggs at home"); }
// project timeline: delay and cost overrun for every project and the edge cases, plus the headline summary
{ const T = fx.timeline;
  for (const c of T.cases) { const js = M.timelineDerive(c, T.as_of_year);
    for (const k of ["delay_years", "delay_basis", "overrun_pct", "late"]) { checks++; if (js[k] !== c[k]) { fails++; console.log("MISMATCH timeline", c.id, k, js[k], c[k]); } } }
  const real = T.cases.slice(0, T.summary.n).map((c) => ({ ...c, ...M.timelineDerive(c, T.as_of_year) })), sj = M.timelineSummary(real);
  for (const k of ["n", "n_with_deadline", "n_late", "median_delay_late", "max_delay", "n_costed", "budget_then_cr", "cost_now_cr", "overrun_cr", "overrun_pct"]) {
    checks++; if (sj[k] !== T.summary[k]) { fails++; console.log("MISMATCH timeline summary", k, sj[k], T.summary[k]); } } }
console.log(`${checks - fails}/${checks} checks match the Python models`);
process.exit(fails ? 1 : 0);
