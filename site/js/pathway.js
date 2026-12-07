// Bengaluru 2026 -> 2050: the same equations as engine/pathway.py (checked by tests/test_pathway.mjs).
// Two runs of the same models: business as usual, and with six strategies phased in by the full year.
import { water } from "./models.js";
import { linked } from "./links.js";

const DOCF = 0.5, F_CH4 = 0.5, OX = 0.1, MCF = 0.8, KWH_PER_KW_YR = 1533;
const YRS = Array.from({ length: 25 }, (_, i) => 2026 + i);
const phase = (y, full) => Math.min(1, Math.max(0, (y - 2026) / (full - 2026)));

// strategies: [{id, levers:[{module, input, change}]}] as in site/data/pathway.json
function setYear(P, strategies, strength, y, full) {
  const out = Object.fromEntries(Object.entries(P).map(([m, v]) => [m, { ...v }]));
  for (const s of strategies) {
    const k = strength[s.id] ?? 0;
    for (const lv of s.levers) {
      if (lv.module === "solar" || lv.module === "trees" || lv.change == null) continue;
      const f = lv.module === "links" ? 1 : phase(y, full);
      out[lv.module][lv.input] = P[lv.module][lv.input] + lv.change * k * f;
    }
  }
  if (P.food) {   // food not wasted at home is waste not made
    const cut = (out.food.food_waste_cut_pct - P.food.food_waste_cut_pct) / 100;
    out.waste.generation_kg_pc = P.waste.generation_kg_pc - P.food.household_waste_kg_yr / 365 * cut;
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
export function foodCity(pf, hh, F, popM) {
  const base = Object.fromEntries(Object.keys(FOODS).map((k) => [k, hh[k] / DAYS]));
  const s = pf.rice_to_millet_pct / 100, c = pf.food_waste_cut_pct / 100;
  const d = { ...base, rice_kg: base.rice_kg * (1 - s), other_cereals_kg: base.other_cereals_kg + base.rice_kg * s };
  const bought = Object.values(base).reduce((a, b) => a + b, 0), waste = pf.household_waste_kg_yr / 365;
  const k = 1 - waste * c * pf.waste_edible_share / bought, rest = five(base, pf) * (1 / pf.blue_covered_share - 1);
  const blue = k * (five(d, pf) + rest + base.rice_kg * s * pf.blue_wf_rice * pf.millet_vs_rice_blue);
  const co2 = k * Object.entries(FOODS).reduce((a, [f, id]) => a + d[f] * F[id], 0) * F.f_postfarm_uplift;
  return { food_blue_mld: blue * popM, food_ghg_mt: co2 * popM * 365 / 1000, food_waste_tpd: waste * (1 - c) * popM * 1000,
    food_bought_tpd: bought * k * popM * 1000, food_blue_lpcd: blue };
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

function physical(P, S, strength, years, sol, full) {
  const L = P.links, g = L.pop_growth_pct / 100;
  const yearly = years.map((y) => setYear(P, S, strength, y, full));
  const w = years.map((y, i) => water({ ...yearly[i].water, demand_growth_pct: ((1 + g) * (1 + L.water_percap_growth_pct / 100) - 1) * 100 }, [y])[0]);
  const Pw = { ...P.waste, pop_growth_pct: L.pop_growth_pct };
  const a = wasteYears(Pw, yearly.map((r) => r.waste), years);
  const lk = linked(yearly[0].links, P.water, Pw, P.traffic, years);
  return { w, a, lk, s: solarPath(sol, strength.energy ?? 0, years), yearly };
}

// P: {links, water, waste, air, traffic, food, household, factors} (food, household and factors from pw.food_inputs); pw: site/data/pathway.json (strategies, solar, full_year); strength: {id: 0..1}
export function pathway(P, pw, strength = {}, years = YRS) {
  const S = pw.strategies, sol = pw.solar, full = pw.full_year, A = P.air, grid = P.links.grid_kg_per_kwh;
  const b = physical(P, S, {}, years, sol, full), x = physical(P, S, strength, years, sol, full);
  const t0 = treePath(pw.trees, 0, years), t1 = treePath(pw.trees, strength.trees ?? 0, years);
  return years.map((y, i) => {
    const G = (1 + A.bau_growth_pct / 100) ** (y - 2019);
    const base = Object.fromEntries(["electricity", "other_energy", "transport", "waste"].map((k) => [k, A.ghg_2019_mt * A[`share_${k}_pct`] / 100 * G]));
    const eff = x.yearly[i].air.efficiency_pct / 100;
    const waterKt = (b.w[i].energy_gwh - x.w[i].energy_gwh) * grid, solarKt = (x.s[i] - b.s[i]) * KWH_PER_KW_YR / 1000 * grid;
    const evKt = x.lk[i].co2_saved_kt - b.lk[i].co2_saved_kt;
    const parts = { electricity: Math.max(0, base.electricity * (1 - eff) - (waterKt + solarKt) / 1000), other_energy: base.other_energy * (1 - eff),
      transport: Math.max(0, base.transport - evKt / 1000), waste: base.waste * (b.a[i].ch4_kt ? x.a[i].ch4_kt / b.a[i].ch4_kt : 1) };
    const pop = x.lk[i].population_m, w = x.w[i], a = x.a[i];
    const fd = P.food ? foodCity(x.yearly[i].food, P.household, P.factors, pop) : {};
    const ghg = parts.electricity + parts.other_energy + parts.transport + parts.waste - (t1[i].tree_sink_mt - t0[i].tree_sink_mt);
    return { year: y, population_m: pop, water_demand_mld: w.demand_mld, piped_mld: w.delivered_mld, reuse_mld: w.reuse_mld, rwh_mld: x.yearly[i].water.rwh_mld,
      groundwater_mld: w.groundwater_mld, overdraft_mld: w.supply_gap_mld, water_energy_gwh: w.energy_gwh,
      waste_tpd: a.waste_tpd, wet_returned_tpd: a.wet_returned_tpd, landfilled_tpd: a.landfilled_tpd, legacy_mt: a.legacy_mt, ch4_kt: a.ch4_kt,
      solar_mw: x.s[i], solar_gwh: x.s[i] * KWH_PER_KW_YR / 1000, ev_evening_mw: x.lk[i].ev_evening_mw, pumping_mw: w.energy_gwh * 1000 / 8760,
      ghg_mt: ghg, ghg_bau_mt: base.electricity + base.other_energy + base.transport + base.waste, ghg_t_per_person: ghg / pop,
      electricity_mt: parts.electricity, other_energy_mt: parts.other_energy, transport_mt: parts.transport, waste_mt: parts.waste, ...t1[i], ...fd };
  });
}
