// Bengaluru 2026 -> 2050: the same equations as engine/pathway.py (checked by tests/test_pathway.mjs).
// Two runs of the same models: business as usual, and with six strategies phased in by the full year.
import { water, schoolEggs, cityEggs } from "./models.js";
import { linked } from "./links.js";

const DOCF = 0.5, F_CH4 = 0.5, OX = 0.1, MCF = 0.8, KWH_PER_KW_YR = 1533;
const YRS = Array.from({ length: 25 }, (_, i) => 2026 + i);
const phase = (y, full) => Math.min(1, Math.max(0, (y - 2026) / (full - 2026)));

// strategies: [{id, levers:[{module, input, change}]}] as in site/data/pathway.json
function setYear(P, strategies, strength, y, full, drought = false) {
  const out = Object.fromEntries(Object.entries(P).map(([m, v]) => [m, { ...v }]));
  for (const s of strategies) {
    const k = strength[s.id] ?? 0;
    for (const lv of s.levers) {
      if (lv.module === "solar" || lv.module === "trees" || lv.change == null) continue;
      const f = lv.module === "links" || lv.module === "school_eggs" ? 1 : phase(y, full);
      out[lv.module][lv.input] = P[lv.module][lv.input] + lv.change * k * f;
    }
  }
  if (P.food) {   // food not wasted at home is waste not made
    const cut = (out.food.food_waste_cut_pct - P.food.food_waste_cut_pct) / 100;
    out.waste.generation_kg_pc = P.waste.generation_kg_pc - P.food.household_waste_kg_yr / 365 * cut;
  }
  if (drought) {   // stress test: a drought year like 2024, after the strategies
    const S = P.stress, w = out.water;
    for (const k of ["cauvery_mld", "stage5_mld", "stage6_mld"]) w[k] *= 1 - S.drought_cauvery_cut_pct / 100;
    w.gw_safe_mld *= 1 - S.drought_gw_cut_pct / 100; w.rwh_mld *= 1 - S.drought_rain_cut_pct / 100;
  }
  return out;
}

function wasteYears(Pw, byYear, years) {
  let legacy = Pw.legacy_mt, legacyD = Pw.legacy_mt * 1e6 * Pw.doc_frac * DOCF * MCF * Pw.legacy_undecayed_frac, ddocm = 0;
  return years.map((y, i) => {
    const p = byYear[i];
    const pop = Pw.population_m * (1 + Pw.pop_growth_pct / 100) ** i, gen = pop * 1e6 * p.generation_kg_pc / 1000;
    const seg = gen * p.segregation_pct / 100, wet = seg * p.wet_share_pct / 100, dry = seg * (1 - p.wet_share_pct / 100);
    const wetRet = wet * p.wet_processed_pct / 100, landfilled = gen - wetRet - dry * p.dry_recovery_pct / 100;
    const dep = landfilled * 365 * p.doc_frac * DOCF * MCF;
    const decayed = (ddocm + legacyD) * (1 - Math.exp(-p.k_decay));
    const shareNew = ddocm + legacyD ? ddocm / (ddocm + legacyD) : 0;
    ddocm = ddocm - decayed * shareNew + dep; legacyD -= decayed * (1 - shareNew);
    const ch4 = decayed * F_CH4 * 16 / 12 * (1 - OX) / 1000;
    const mined = Math.min(legacy, p.biomining_mt_per_yr);
    if (legacy > 0) legacyD *= 1 - mined / legacy;
    legacy -= mined;
    return { waste_tpd: gen, wet_returned_tpd: wetRet, landfilled_tpd: landfilled, legacy_mt: legacy, ch4_kt: ch4 };
  });
}

// Food, as engine/food.py: irrigation water and carbon to grow what the city eats, and food wasted at home.
const DAYS = 365 / 12, FOODS = { rice_kg: "f_rice", wheat_kg: "f_wheat", other_cereals_kg: "f_other_cereals", pulses_kg: "f_pulses", vegetables_kg: "f_vegetables",
  fruit_kg: "f_fruit", milk_kg: "f_milk", chicken_kg: "f_chicken", mutton_kg: "f_mutton", eggs_kg: "f_eggs", oil_kg: "f_oil" };
const five = (d, f) => d.rice_kg * f.blue_wf_rice + d.wheat_kg * f.blue_wf_wheat + (d.milk_kg + d.eggs_kg) * f.blue_wf_dairy_eggs
  + (d.vegetables_kg + d.fruit_kg) * f.blue_wf_fruit_veg + d.oil_kg * f.blue_wf_oil;
export function foodCity(pf, hh, F, popM, rw = 1, rc = 1) {
  const base = Object.fromEntries(Object.keys(FOODS).map((k) => [k, hh[k] / DAYS]));
  const s = pf.rice_to_millet_pct / 100, c = pf.food_waste_cut_pct / 100;
  const d = { ...base, rice_kg: base.rice_kg * (1 - s), other_cereals_kg: base.other_cereals_kg + base.rice_kg * s };
  const bought = Object.values(base).reduce((a, b) => a + b, 0), waste = pf.household_waste_kg_yr / 365;
  const k = 1 - waste * c * pf.waste_edible_share / bought, rest = five(base, pf) * (1 / pf.blue_covered_share - 1);
  const blue = k * (five(d, pf) - d.rice_kg * pf.blue_wf_rice * (1 - rw) + rest + base.rice_kg * s * pf.blue_wf_rice * pf.millet_vs_rice_blue);
  const co2 = k * (Object.entries(FOODS).reduce((a, [f, id]) => a + d[f] * F[id], 0) - d.rice_kg * F.f_rice * (1 - rc)) * F.f_postfarm_uplift;
  return { food_blue_mld: blue * popM, food_ghg_mt: co2 * popM * 365 / 1000, food_waste_tpd: waste * (1 - c) * popM * 1000,
    food_bought_tpd: bought * k * popM * 1000, food_blue_lpcd: blue };
}

// The nexus beyond the city's pipes and bins, as engine/nexus.py: farms that feed it, energy from waste, sewage and dung, who pays.
const GWP_CH4 = 27, GWP_N2O = 273;
export const riceFactors = (h) => { const a = h.awd_share_pct / 100; return [1 - a * h.awd_water_cut_pct / 100, 1 - a * (h.awd_ch4_cut_pct / 100 * h.rice_ch4_share - h.awd_n2o_rise_pct / 100 * h.rice_n2o_share)]; };
// cleaner grid (CEA plan): from today's factor in 2026 to the 2029-30 factor in 2030, then held (no source for later years)
export const gridAt = (L, y, clean) => clean ? L.grid_kg_per_kwh + (L.grid_2030_kg_per_kwh - L.grid_kg_per_kwh) * Math.min(1, Math.max(0, (y - 2026) / 4)) : L.grid_kg_per_kwh;
const evKwhYr = (L, r) => r.ev_evening_mw * 4 * 1000 / L.evening_charging_share * 365;
const kwhM3 = (h) => 9.81 * h.pump_head_m / (3600 * h.pump_eff);
export function hinterland(h, foodBlue, spare, grid) {
  const gw = foodBlue * h.gw_share, gwh = gw * kwhM3(h) * 365 / 1000, agri = h.agrivoltaic_mw * KWH_PER_KW_YR / 1000, land = h.agrivoltaic_mw * h.ha_per_mw;
  return { farm_gw_mld: gw, farm_pump_gwh: gwh, farm_pump_co2_mt: gwh * (1 - h.solar_pump_pct / 100) * grid / 1000,
    farm_reuse_mld: Math.max(0, Math.min(h.farm_reuse_mld, spare)), agri_gwh: agri, agri_co2_mt: agri * grid / 1000, agri_land_ha: land, agri_rent_cr: land * 2.471 * h.rent_rs_acre_yr / 1e7 };
}
const treatedMld = (b, used, y) => Math.min(0.8 * used, b.stp_cap_2026_mld + (b.stp_cap_2029_mld - b.stp_cap_2026_mld) * Math.min(1, Math.max(0, (y - 2026) / 3)));
export function bioenergy(b, wet, treated, grid) {
  const s = b.biogas_share_pct / 100, cbg = wet * s * b.cbg_yield;
  const ch4 = wet * (s * b.ad_ch4_g_kg + (1 - s) * b.compost_ch4_g_kg) / 1000, n2o = wet * (1 - s) * b.compost_n2o_g_kg / 1000;
  const sludge = treated * b.stp_kwh_m3 * b.sludge_selfsuff * b.sludge_digester_pct / 100 * 365 / 1000;
  return { cbg_tpd: cbg, cbg_co2_mt: cbg * 365 * b.cbg_gj_per_t * b.gas_kg_co2_per_gj / 1e9, wet_process_mt: (ch4 * GWP_CH4 + n2o * GWP_N2O) * 365 / 1e6,
    sewage_treated_mld: treated, sludge_gwh: sludge, sludge_co2_mt: sludge * grid / 1000 };
}
export function dairy(d, milkPpd, popM) {
  const milk = milkPpd * popM * 1000, yld = d.crossbred_share * d.yield_crossbred + (1 - d.crossbred_share) * d.yield_indigenous, herd = milk * 1000 / yld;
  const m3 = herd * d.dung_kg_day * d.dung_biogas_pct / 100 * d.biogas_m3_kg;
  return { milk_tpd: milk, dairy_herd_k: herd / 1000, dung_biogas_m3pd: m3, dung_co2_mt: m3 * d.biogas_mj_m3 * 365 / 1000 * d.lpg_kg_co2_per_gj / 1e9 };
}

// Eggs in school meals, as engine/pathway.py: the donor's days end after its last year; never more than six days a week.
export const eggDays = (e, y, endYear, max) => Math.min(max, e.egg_days_wk + (y <= endYear ? e.donor_days_wk : 0));
function eggRow(e, pf, F, pop, y, pw) {
  const d = eggDays(e, y, pw.donor_end_year, pw.egg_days_max), s = schoolEggs(e, pf, F, undefined, d);
  return { school_egg_days: d, school_eggs_m: s.eggs_yr / 1e6, school_egg_cost_cr: s.cost_cr, school_egg_feed_t: s.feed_t, school_egg_blue_ml: s.blue_ml,
    school_egg_co2_t: s.co2_t, home_eggs_m: cityEggs(e, pop) };
}

function solarPath(sol, k, years) {
  const g = sol.bau_growth_pct / 100, extra = Math.max(0, sol.mw_2050_target - sol.mw_2026 * (1 + g) ** 24) * k;
  return years.map((y) => sol.mw_2026 * (1 + g) ** (y - 2026) + extra * (y - 2026) / 24);
}

// Tree cover (%), hot-season ground temperature (C) and CO2 taken up by trees (Mt a year), as engine/pathway.py _trees
function treePath(tr, k, years) {
  const c0 = tr.cover_2026_pct;
  return years.map((y) => {
    const cover = c0 + tr.bau_change_pp_yr * (y - 2026) + tr.add_pp_2050 * k * (y - 2026) / 24;
    return { tree_cover_pct: cover, surface_c: tr.surface_c_2026 - tr.cooling_c_per_pp * (cover - c0), tree_sink_mt: tr.sink_mt_2026 * cover / c0 };
  });
}

function physical(P, S, strength, years, sol, full, drought) {
  const L = P.links, g = L.pop_growth_pct / 100;
  const yearly = years.map((y) => setYear(P, S, strength, y, full, drought));
  const w = years.map((y, i) => water({ ...yearly[i].water, demand_growth_pct: ((1 + g) * (1 + L.water_percap_growth_pct / 100) - 1) * 100 }, [y])[0]);
  const Pw = { ...P.waste, pop_growth_pct: L.pop_growth_pct };
  const a = wasteYears(Pw, yearly.map((r) => r.waste), years);
  const lk = linked(yearly[0].links, P.water, Pw, P.traffic, years);
  return { w, a, lk, s: solarPath(sol, strength.energy ?? 0, years), yearly };
}

// P: {links, water, waste, air, traffic, food, household, factors, hinterland, bioenergy, dairy, stress} (from pw.food_inputs and pw.nexus_inputs);
// pw: site/data/pathway.json (strategies, solar, full_year); strength: {id: 0..1}; drought: every year a drought year
export function pathway(P, pw, strength = {}, years = YRS, drought = false, cleanGrid = false) {
  const S = pw.strategies, sol = pw.solar, full = pw.full_year, A = P.air, grid0 = P.links.grid_kg_per_kwh;
  const b = physical(P, S, {}, years, sol, full, drought), x = physical(P, S, strength, years, sol, full, drought);
  const t0 = treePath(pw.trees, 0, years), t1 = treePath(pw.trees, strength.trees ?? 0, years);
  return years.map((y, i) => {
    const G = (1 + A.bau_growth_pct / 100) ** (y - 2019);
    const grid = gridAt(P.links, y, cleanGrid);
    const base = Object.fromEntries(["electricity", "other_energy", "transport", "waste"].map((k) => [k, A.ghg_2019_mt * A[`share_${k}_pct`] / 100 * G * (k === "electricity" ? grid / grid0 : 1)]));
    const eff = x.yearly[i].air.efficiency_pct / 100;
    const waterKt = (b.w[i].energy_gwh - x.w[i].energy_gwh) * grid, solarKt = (x.s[i] - b.s[i]) * KWH_PER_KW_YR / 1000 * grid;
    const evKt = x.lk[i].co2_saved_kt - b.lk[i].co2_saved_kt + (grid0 - grid) * (evKwhYr(P.links, x.lk[i]) - evKwhYr(P.links, b.lk[i])) / 1e6;
    const tr0 = treatedMld(b.yearly[i].bioenergy, b.w[i].delivered_mld + b.w[i].groundwater_mld, y), tr1 = treatedMld(x.yearly[i].bioenergy, x.w[i].delivered_mld + x.w[i].groundwater_mld, y);
    const b0 = bioenergy(b.yearly[i].bioenergy, b.a[i].wet_returned_tpd, tr0, grid), b1 = bioenergy(x.yearly[i].bioenergy, x.a[i].wet_returned_tpd, tr1, grid);
    const parts = { electricity: Math.max(0, base.electricity * (1 - eff) - (waterKt + solarKt) / 1000 - (b1.sludge_co2_mt - b0.sludge_co2_mt)),
      other_energy: Math.max(0, base.other_energy * (1 - eff) - (b1.cbg_co2_mt - b0.cbg_co2_mt)),
      transport: Math.max(0, base.transport - evKt / 1000), waste: base.waste * (b.a[i].ch4_kt ? x.a[i].ch4_kt / b.a[i].ch4_kt : 1) + b1.wet_process_mt - b0.wet_process_mt };
    const pop = x.lk[i].population_m, w = x.w[i], a = x.a[i];
    const [rw, rc] = riceFactors(x.yearly[i].hinterland);
    const fd = foodCity(x.yearly[i].food, P.household, P.factors, pop, rw, rc);
    const hl = hinterland(x.yearly[i].hinterland, fd.food_blue_mld, tr1 - w.reuse_mld, grid), dy = dairy(x.yearly[i].dairy, P.household.milk_kg / DAYS, pop);
    const tanker = w.supply_gap_mld * 1000 * (drought ? P.stress.tanker_drought_rs_kl : P.stress.tanker_rs_kl) * 365 / 1e7;
    const ghg = parts.electricity + parts.other_energy + parts.transport + parts.waste - (t1[i].tree_sink_mt - t0[i].tree_sink_mt);
    return { year: y, population_m: pop, water_demand_mld: w.demand_mld, piped_mld: w.delivered_mld, reuse_mld: w.reuse_mld, rwh_mld: x.yearly[i].water.rwh_mld,
      groundwater_mld: w.groundwater_mld, overdraft_mld: w.supply_gap_mld, water_energy_gwh: w.energy_gwh,
      waste_tpd: a.waste_tpd, wet_returned_tpd: a.wet_returned_tpd, landfilled_tpd: a.landfilled_tpd, legacy_mt: a.legacy_mt, ch4_kt: a.ch4_kt,
      solar_mw: x.s[i], solar_gwh: x.s[i] * KWH_PER_KW_YR / 1000, ev_evening_mw: x.lk[i].ev_evening_mw, pumping_mw: w.energy_gwh * 1000 / 8760,
      ghg_mt: ghg, ghg_bau_mt: base.electricity + base.other_energy + base.transport + base.waste, ghg_t_per_person: ghg / pop,
      grid_kg_per_kwh: grid, electricity_mt: parts.electricity, other_energy_mt: parts.other_energy, transport_mt: parts.transport, waste_mt: parts.waste, ...t1[i], ...fd, ...hl, ...b1, ...dy,
      ...(P.school_eggs ? eggRow(x.yearly[i].school_eggs, x.yearly[i].food, P.factors, pop, y, pw) : {}), tanker_value_cr: tanker };
  });
}
