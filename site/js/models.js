// Models ported line-by-line from engine/modules/*.py and engine/adapters/flood.py.
// tests/test_site_models.mjs checks them against Python outputs (site/data/model_fixtures.json).

export const YEARS = (a = 2026, b = 2050) => Array.from({ length: b - a + 1 }, (_, i) => a + i);

export function water(p, years = YEARS()) {
  const KWH_GW = 0.6, KWH_REUSE = 1.0;
  return years.map((y) => {
    const demand = p.demand_2026_mld * (1 + p.demand_growth_pct / 100) ** (y - 2026) * (1 - p.demand_cut_pct / 100);
    const piped = p.cauvery_mld + p.stage5_mld * p.stage5_uptake_pct / 100 + (p.stage6_on && y >= 2030 ? p.stage6_mld : 0);
    const delivered = piped * (1 - p.nrw_pct / 100);
    const reuse = 0.8 * Math.min(demand, delivered + p.gw_safe_mld) * p.reuse_pct / 100;
    const gw = Math.max(0, demand - delivered - reuse - p.rwh_mld);
    const overdraft = Math.max(0, gw - p.gw_safe_mld);
    const gwh = (piped * p.kwh_cauvery + gw * KWH_GW + reuse * KWH_REUSE) * 365 / 1000;
    return { year: y, demand_mld: demand, delivered_mld: delivered, reuse_mld: reuse, groundwater_mld: gw, supply_gap_mld: overdraft, energy_gwh: gwh };
  });
}

export function waste(p, years = YEARS()) {
  const POP_GROWTH = 0.02, DOCF = 0.5, F_CH4 = 0.5, OX = 0.1, MCF = 0.8;
  let legacy = p.legacy_mt;
  let legacyD = p.legacy_mt * 1e6 * p.doc_frac * DOCF * MCF * p.legacy_undecayed_frac;
  let ddocm = 0;
  return years.map((y, i) => {
    const pop = p.population_m * (1 + (p.pop_growth_pct ?? POP_GROWTH * 100) / 100) ** i;
    const gen = pop * 1e6 * p.generation_kg_pc / 1000;
    const seg = gen * p.segregation_pct / 100;
    const wet = seg * p.wet_share_pct / 100, dry = seg * (1 - p.wet_share_pct / 100);
    const processed = wet * p.wet_processed_pct / 100 + dry * p.dry_recovery_pct / 100;
    const landfilled = gen - processed;
    const dep = landfilled * 365 * p.doc_frac * DOCF * MCF;
    const decayed = (ddocm + legacyD) * (1 - Math.exp(-p.k_decay));
    const shareNew = ddocm + legacyD ? ddocm / (ddocm + legacyD) : 0;
    ddocm = ddocm - decayed * shareNew + dep;
    legacyD -= decayed * (1 - shareNew);
    const ch4 = decayed * F_CH4 * 16 / 12 * (1 - OX) / 1000;
    const mined = Math.min(legacy, p.biomining_mt_per_yr);
    if (legacy > 0) legacyD *= 1 - mined / legacy;
    legacy -= mined;
    return { year: y, waste_tpd: gen, processed_pct: 100 * processed / gen, landfilled_tpd: landfilled, legacy_waste_mt: legacy, landfill_ch4_kt: ch4 };
  });
}

export function traffic(p, years = YEARS()) {
  const alpha = (p.free_flow_kmh / p.peak_speed_obs_kmh - 1) / p.vc_ratio ** 4;
  const base = p.pt_share_base_pct ?? p.pt_share_pct;
  return years.map((y, i) => {
    const carShare = (100 - p.pt_share_pct) / (100 - base);
    const volume = p.vc_ratio * (1 + p.vehicle_growth_pct / 100) ** i * carShare * (1 - p.pricing_reduction_pct / 100);
    const capacity = (1 + p.capacity_growth_pct / 100) ** i;
    const vcD = volume / capacity, vc = Math.min(vcD, p.vc_max);
    return { year: y, vc_ratio: vc, peak_speed_kmh: p.free_flow_kmh / (1 + alpha * vc ** 4), suppressed_peak_trips_pct: 100 * (1 - vc / vcD) };
  });
}

export function dogs(p, years = YEARS()) {
  let N = +p.dog_population, S = N * p.sterilised_pct / 100;
  const K = p.carrying_capacity * (1 - p.waste_food_cut_pct / 100);
  return years.map((y) => {
    const births = p.birth_rate * (N - S) * Math.max(0, 1 - N / K);
    const dN = p.death_rate * N, dS = p.death_rate * S;
    const ster = Math.min(p.sterilisations_per_yr, Math.max(0, N - S));
    const gone = N * (p.removed_pct_per_yr || 0) / 100, goneS = N ? gone * S / N : 0;
    N = Math.max(0, N + births - dN + (p.inflow_per_yr || 0) - gone);
    S = Math.min(N, Math.max(0, S - dS + ster - goneS));
    return { year: y, dog_population: N, sterilised_pct: N ? 100 * S / N : 0, bites_per_yr: N / 1000 * p.bites_per_1000_dogs, rabies_interrupted: p.vaccination_pct >= 70, births, sterilised_in_year: ster, removed_in_year: gone };
  });
}

// Dog rabies, human deaths and cost: the same equations as engine/modules/rabies.py. p: rabies parameters, d: dogs parameters,
// now: present lever values, which set the starting immunity. When "grows" is true the counts are not a forecast.
export const RABIES_LEVERS = ["campaign_pct_per_yr", "sheltered_pct_per_yr", "sterilisations_per_yr", "inflow_per_yr", "waste_food_cut_pct"];
export const RABIES_STRATEGIES = [
  { id: "present", name: "Present programme continues", set: {} },
  { id: "half", name: "Vaccination campaign halved", set: {}, times: { campaign_pct_per_yr: 0.5 } },
  { id: "mass", name: "Vaccinate 70% of street dogs every year", set: { campaign_pct_per_yr: 70 } },
  { id: "neuter", name: "Neuter 60,000 dogs a year", set: { sterilisations_per_yr: 60000 } },
  { id: "both", name: "Both: vaccinate 70% and neuter 60,000", set: { sterilisations_per_yr: 60000, campaign_pct_per_yr: 70 } },
  { id: "shelter", name: "Move 10% of street dogs to shelters every year", set: { sheltered_pct_per_yr: 10 } },
];
const pick = (base, ch) => { const o = { ...base }; for (const k in ch) if (k in base) o[k] = ch[k]; return o; };
export const rabiesNow = (p, d) => Object.fromEntries(RABIES_LEVERS.map((k) => [k, k in d ? d[k] : p[k]]));
function rabiesStart(p, d) {
  const N = d.dog_population, y1 = dogs(d, [0])[0], enter = (y1.births + d.inflow_per_yr) / N;
  const gain = p.vaccine_take_pct / 100 * (p.campaign_pct_per_yr / 100 + y1.sterilised_in_year / N);
  const v = gain / (gain + enter + 1 / p.immunity_years), re = p.r0 * (1 - v);
  const n = p.imported_rabid_per_yr / N / 365 / Math.max(0.1, 1 - re);
  return [v, n * p.incubation_days, n * p.infectious_days];
}
export function rabies(p, d, years = YEARS(), now = {}) {
  let [v, e, i] = rabiesStart(pick(p, now), pick(d, now)), s = 1 - v - e - i, prev = +d.dog_population, shelter = 0;
  const beta = p.r0 / p.infectious_days, sig = 1 / p.incubation_days, alpha = 1 / p.infectious_days, wane = 1 / p.immunity_years / 365, take = p.vaccine_take_pct / 100;
  return dogs({ ...d, removed_pct_per_yr: p.sheltered_pct_per_yr }, years).map((r) => {
    const N = Math.max(1, (prev + r.dog_population) / 2), enter = (r.births + d.inflow_per_yr) / N / 365, doses = p.campaign_pct_per_yr / 100 * N;
    const dose = take * (doses + r.sterilised_in_year) / N / 365, imp = p.imported_rabid_per_yr / N / 365;
    let rabid = 0, top = 0;
    for (let k = 0; k < 365; k++) {
      const nw = beta * s * i, on = sig * e;
      const s1 = s + enter - nw - dose * s + wane * v, e1 = e + nw - on, i1 = i + on + imp - alpha * i, v1 = v + dose * s - wane * v, t = s1 + e1 + i1 + v1;
      s = s1 / t; e = e1 / t; i = i1 / t; v = v1 / t; rabid += (on + imp) * N; top = Math.max(top, beta / alpha * s);
    }
    const bitten = rabid * p.bitten_per_rabid_dog, entered = shelter; shelter = shelter * (1 - d.death_rate) + r.removed_in_year; prev = r.dog_population;
    return { year: r.year, dog_population: r.dog_population, births: r.births, immune_pct: 100 * v, re: p.r0 * s, rabid_dogs: rabid, people_bitten: bitten, bites: r.bites_per_yr,
      human_deaths: bitten * (1 - p.treated_pct / 100) * p.death_untreated_pct / 100, dogs_in_shelters: shelter, doses,
      cost_cr: (doses * p.cost_dose_rs + r.sterilised_in_year * p.cost_sterilisation_rs + (entered + shelter) / 2 * 12 * p.cost_shelter_month_rs) / 1e7, grows: top >= 1 };
  });
}
export function rabiesTotals(rows) {
  const sum = (k) => rows.reduce((a, r) => a + r[k], 0), z = rows.at(-1);
  return { human_deaths: sum("human_deaths"), rabid_dogs: sum("rabid_dogs"), births: sum("births"), bites: sum("bites"), cost_cr: sum("cost_cr"), dogs_end: z.dog_population,
    re_end: z.re, immune_end: z.immune_pct, shelter_end: z.dogs_in_shelters, grows: rows.some((r) => r.grows) };
}
export function rabiesCompare(p, d, years = YEARS(), now = rabiesNow(p, d)) {
  let b;
  return RABIES_STRATEGIES.map((st) => {
    const ch = { ...st.set }; Object.entries(st.times || {}).forEach(([k, f]) => { ch[k] = f * now[k]; });
    const t = rabiesTotals(rabies(pick(p, ch), pick(d, ch), years, now)); b = b || t;
    const averted = b.human_deaths - t.human_deaths, extra = t.cost_cr - b.cost_cr;
    return { id: st.id, name: st.name, ...t, deaths_averted: averted, extra_cost_cr: extra, cost_per_death_averted_cr: averted > 1e-6 && extra > 0 && !t.grows ? extra / averted : null };
  });
}

export function flood(p, valleys) {
  const i1 = p.design_intensity_mm_h * (1 - p.rwh_capture_share);
  const out = {};
  for (const [v, d] of Object.entries(valleys)) {
    const i = i1 * d.tc_h ** -(p.idf_exponent ?? 0.67);
    const imp = Math.max(0, d.imperv - p.imperv_reduction);
    const C = 0.9 * imp + 0.2 * (1 - imp);
    const Q = C * i * d.area_ha / 360 * p.areal_reduction_factor;
    const cap = d.capacity * (1 + p.drain_capacity_gain);
    out[v] = { intensity_tc_mm_h: i, peak_m3s: Q, capacity_m3s: cap, overflow_ratio: Q / cap, floods: Q > cap };
  }
  return out;
}

// K&C valley routed network: twin of engine/adapters/flood.py kc_valley (five-minute steps, linear reservoirs, street ponding, lake spill).
export function kcValley(p, parts, lakes, dtMin = 5, hours = 24, every = 3) {
  const dt = dtMin * 60, n = Math.floor(hours * 60 / dtMin);
  const rain = p.design_intensity_mm_h * p.areal_reduction_factor * (1 - p.rwh_capture_share);
  const gain = 1 + p.drain_capacity_gain, bank = p.lake_bank_m;
  const S = {}, P = {}, L = {}, o = {}, lo = {}, series = [];
  for (const k in parts) { S[k] = 0; P[k] = 0; o[k] = { peak_in: 0, street_ml: 0, street_peak_ml: 0, hours_over: 0 }; }
  for (const [k, d] of Object.entries(lakes)) { L[k] = -p.lake_drawdown_m * d.area_ha * 1e4; lo[k] = { peak_in: 0, peak_out: 0, rise_m: 0, spill_ml: 0 }; }
  for (let t = 0; t < n; t++) {
    const r = t * dtMin < p.storm_hours * 60 ? rain : 0;
    const inflow = {}, dq = {}, rq = {};
    for (const k in lakes) inflow[k] = 0;
    for (const [k, d] of Object.entries(parts)) {
      const imp = Math.max(0, d.imperv - p.imperv_reduction), C = 0.9 * imp + 0.2 * (1 - imp);
      S[k] += C * r / 1000 / 3600 * d.area_ha * 1e4 * dt;
      const q = S[k] / (d.k_h * 3600); S[k] -= q * dt;
      const cap = d.cap * gain, out = Math.min(cap, q + P[k] / dt);
      P[k] = Math.max(0, P[k] + (q - out) * dt);
      o[k].peak_in = Math.max(o[k].peak_in, q);
      o[k].street_peak_ml = Math.max(o[k].street_peak_ml, P[k] / 1000);
      o[k].street_ml += Math.max(0, q - cap) * dt / 1000;
      if (P[k] > 1) o[k].hours_over += dt / 3600;
      inflow[d.to] += out; dq[k] = out; rq[k] = q;
    }
    for (const [k, d] of Object.entries(lakes)) {
      const A = d.area_ha * 1e4;
      L[k] += inflow[k] * dt;
      const q = Math.min(d.cap * gain, Math.max(0, L[k]) / (d.k_h * 3600));
      L[k] -= q * dt;
      const spill = Math.max(0, L[k] - bank * A);
      L[k] -= spill;
      lo[k].spill_ml += spill / 1000;
      lo[k].peak_in = Math.max(lo[k].peak_in, inflow[k]); lo[k].peak_out = Math.max(lo[k].peak_out, q);
      lo[k].rise_m = Math.max(lo[k].rise_m, L[k] / A);
      if (d.to) inflow[d.to] += q;
    }
    if (t % every === 0) series.push({ h: t * dtMin / 60, k100_runoff: rq.k100, k100_drain: dq.k100, bellandur_in: inflow.bellandur, bellandur_rise_m: L.bellandur / (lakes.bellandur.area_ha * 1e4) });
  }
  const partsOut = {}, lakesOut = {};
  for (const [k, v] of Object.entries(o)) partsOut[k] = { label: parts[k].label, peak_in_m3s: v.peak_in, capacity_m3s: parts[k].cap * gain, street_ml: v.street_ml,
    street_peak_ml: v.street_peak_ml, hours_over: v.hours_over, floods: v.street_ml > 0 };
  for (const [k, v] of Object.entries(lo)) lakesOut[k] = { label: lakes[k].label, peak_in_m3s: v.peak_in, peak_out_m3s: v.peak_out, rise_m: v.rise_m, spill_ml: v.spill_ml, spills: v.spill_ml > 0 };
  const area = Object.values(parts).reduce((a, d) => a + d.area_ha, 0);
  const sum = (O, f) => Object.values(O).reduce((a, v) => a + v[f], 0);
  return { rain_mm_h: rain, rain_ml: rain * p.storm_hours / 1000 * area * 1e4 / 1000, street_ml: sum(partsOut, "street_ml"), lake_spill_ml: sum(lakesOut, "spill_ml"),
    parts: partsOut, lakes: lakesOut, series };
}

const FOOD = { rice_kg: "f_rice", wheat_kg: "f_wheat", other_cereals_kg: "f_other_cereals", pulses_kg: "f_pulses", vegetables_kg: "f_vegetables",
  fruit_kg: "f_fruit", milk_kg: "f_milk", chicken_kg: "f_chicken", mutton_kg: "f_mutton", eggs_kg: "f_eggs", oil_kg: "f_oil" };
const W0 = 0.10;
export const BARRIERS = {
  upfront_capital: { low: 0.1, mid: 0.4, high: 0.9 }, home_ownership: { low: 0.2, mid: 0.4, high: 0.7 }, rooftop: { low: 0.1, mid: 0.3, high: 0.6 },
  own_vehicle: { low: 0.3, mid: 0.7, high: 0.9 }, space: { low: 0.3, mid: 0.6, high: 0.9 }, time: { low: 0.5, mid: 0.7, high: 0.8 },
  food_choice: { low: 0.6, mid: 0.9, high: 1.0 }, nearby_service: { low: 0.6, mid: 0.7, high: 0.8 }, safe_streets: { low: 0.5, mid: 0.5, high: 0.5 },
  physical_ability: { low: 0.85, mid: 0.85, high: 0.85 }, reliable_supply: { low: 0.5, mid: 0.7, high: 0.9 }, information: { low: 0.6, mid: 0.8, high: 0.9 } };

export function footprint(p, F) {
  const hs = p.household_size;
  const farm = Object.entries(FOOD).reduce((s, [k, f]) => s + p[k] * F[f], 0);
  const food = farm * F.f_postfarm_uplift * (1 - F.f_transport_share * p.local_share) * (1 - W0) / (1 - p.food_waste_pct / 100);
  const evKwh = p.two_wheeler_ev ? p.two_wheeler_km * p.ev_kwh_per_km : 0;
  const electricity = (p.electricity_kwh / hs + evKwh) * F.f_grid;
  const cooking = p.lpg_kg / hs * F.f_lpg;
  const water = p.water_lpcd * 30 / 1000 * (F.f_water_kwh + p.home_pump_kwh_m3) * F.f_grid;
  const mobility = p.bus_km * F.f_bus + p.metro_km * F.f_metro + p.auto_km * F.f_auto + p.car_km * F.f_car + (p.two_wheeler_ev ? 0 : p.two_wheeler_km * F.f_scooter);
  const newKg = p.garments_per_year * p.garment_kg * (1 - p.secondhand_share * p.secondhand_displacement);
  const goods = newKg * F.f_clothing_reuse / 12 * (1 - F.f_clothing_life * p.garment_life_extended);
  const wetL = p.wet_kg_day * (1 - p.home_compost_share) * (p.segregates ? 0.5 : 1.0);
  const dryL = p.dry_waste_kg_day * (1 - p.dry_recycled_share);
  const wasteE = wetL * 30 * p.landfill_kgco2e_per_kg_wet;
  const by = { food, electricity, cooking, water, mobility, goods, waste: wasteE };
  const total = Object.values(by).reduce((a, b) => a + b, 0);
  return { kgco2e_month: total, by_domain: by, water_lpcd: p.water_lpcd, waste_to_landfill_kg_day: wetL + dryL + p.sanitary_kg_day };
}

export function applyPractices(p, practices) {
  const q = { ...p };
  for (const pr of practices) for (const e of pr.effects) {
    if (!(e.parameter in q)) continue;
    const k = e.parameter;
    q[k] = e.op === "set" ? e.value : e.op === "add" ? q[k] + e.value : q[k] * e.value;
    q[k] = Math.max(0, q[k]);
  }
  return q;
}

export const feasibility = (pr, seg) => (pr.needs || []).reduce((f, n) => f * ((BARRIERS[n] || {})[seg] ?? 1), 1);

// ---- ward-level calculators (transparent formulas; inputs are city averages unless the ward has data)
export const RAIN_MM = 970; // city average annual rainfall used in the RWH guide (to verify against IMD normals)
export function wardWater({ pop, area }, { lpcd = 150, growth = 1.47, roofShare = 0.35, runoff = 0.8, capture = 0.5 } = {}) {
  const popNow = pop * growth;
  const demandMld = popNow * lpcd / 1e6;
  const roofM2 = area * 1e6 * roofShare;
  const rainM3yr = roofM2 * RAIN_MM / 1000 * runoff;
  const harvestMld = rainM3yr * capture / 365 / 1000;
  return { popNow, demandMld, roofM2, rainM3yr, harvestMld, harvestShare: harvestMld / demandMld };
}
export function wardWaste({ pop }, { growth = 1.47, kgpc = 0.5, seg = 40, processed = 60 } = {}) {
  const tpd = pop * growth * kgpc / 1000;
  const processedT = tpd * seg / 100 * processed / 100;
  return { tpd, processedT, landfilledT: tpd - processedT, trucksPerDay: (tpd - processedT) / 5 };
}
export function wardDogs({ area }, { perKm2 = 392.02, neutered = 71.81 } = {}) {
  const n = area * perKm2;
  return { dogs: n, unneutered: n * (1 - neutered / 100) };
}
// grid: CEA v22 2025-26 factor, kept equal to authoring/grid_factor.py
export function rooftopSolar(kw, { yieldKwhPerKwDay = 4.2, grid = 0.675, subsidy = true } = {}) {
  const kwhMonth = kw * yieldKwhPerKwDay * 30;
  const sub = !subsidy ? 0 : kw >= 3 ? 78000 : kw >= 2 ? 60000 : kw >= 1 ? 30000 * kw : 30000 * kw;
  return { kwhMonth, co2Month: kwhMonth * grid, subsidy: sub };
}

// ---------------------------------------------------------------- air and carbon (twin of engine/modules/air.py)
// Carbon pathway: each sector grows at the business-as-usual rate; cuts phase in linearly 2026-2035 and then hold.
const AIR_PARTS = ["electricity", "other_energy", "transport", "waste"];
const airPhase = (y) => Math.min(1, Math.max(0, (y - 2025) / 10));
export function airPathway(p, years = YEARS(2019, 2035)) {
  return years.map((y) => {
    const G = (1 + p.bau_growth_pct / 100) ** (y - 2019), f = airPhase(y);
    const base = Object.fromEntries(AIR_PARTS.map((k) => [k, p.ghg_2019_mt * p[`share_${k}_pct`] / 100 * G]));
    const cut = { electricity: (1 - p.grid_cut_pct / 100 * f) * (1 - p.efficiency_pct / 100 * f), other_energy: 1 - p.efficiency_pct / 100 * f,
      transport: 1 - p.transport_cut_pct / 100 * f, waste: 1 - p.waste_cut_pct / 100 * f };
    const parts = Object.fromEntries(AIR_PARTS.map((k) => [k, base[k] * cut[k]]));
    const row = { year: y, bau_mt: AIR_PARTS.reduce((s, k) => s + base[k], 0), total_mt: AIR_PARTS.reduce((s, k) => s + parts[k], 0) };
    AIR_PARTS.forEach((k) => (row[`${k}_mt`] = parts[k]));
    return row;
  });
}
// Proportional rollback: PM2.5 falls in proportion to the cut in each source's share (screening estimate).
export function airRollback(p) {
  const other = 100 - p.src_vehicle_pct - p.src_dust_pct - p.src_burning_pct;
  const cut = (p.src_vehicle_pct * p.cut_vehicle_pct + p.src_dust_pct * p.cut_dust_pct + p.src_burning_pct * p.cut_burning_pct) / 1e4;
  const after = p.pm25_now * (1 - cut);
  return { pm25_now: p.pm25_now, pm25_after: after, cut_pct: cut * 100, other_pct: other, times_who: after / 5,
    by_source: { vehicles: p.pm25_now * p.src_vehicle_pct / 100 * (1 - p.cut_vehicle_pct / 100), dust: p.pm25_now * p.src_dust_pct / 100 * (1 - p.cut_dust_pct / 100),
      burning: p.pm25_now * p.src_burning_pct / 100 * (1 - p.cut_burning_pct / 100), other: p.pm25_now * other / 100 } };
}

// Groundwater under the city: the same steady 2D grid as engine/adapters/groundwater.py. The model is linear, so the
// drawdown is the net pumping per square metre x dx² / T x the grid's shape numbers (worked out once in Python: fixtures.groundwater.shape).
export function groundwater(p, shape) {
  const L = p.domain_km * 1000, n = shape.n, dx = L / (n - 1), area = L * L;
  const R = (p.recharge_mld + (p.pipe_leak_recharge_mld || 0)) * 1000 / area;          // m/day over the whole area
  const Q = p.pumping_mld * 1000 / ((n - 2) ** 2 * dx * dx);                            // m/day over the inner cells
  const k = (Q - R) * dx * dx / p.transmissivity_m2_d;
  const dd = k * shape.centre, net = p.pumping_mld - p.recharge_mld - (p.pipe_leak_recharge_mld || 0);
  const out = { drawdown_centre_m: dd, mean_drawdown_m: k * shape.mean, net_overdraft_mld: net, steady_state_feasible: dd < (p.aquifer_thickness_m ?? 150) };
  if (!out.steady_state_feasible) out.implied_decline_m_per_yr = Math.max(0, net) * 1000 * 365 / (area * (p.specific_yield ?? 0.02));
  return out;
}

// The same water as a share of spending in each spending group (twin of engine/nexus.py water_bills_by_group).
export function waterBillsByGroup(s, hh, fractiles) {
  const kl = hh.water_lpcd * hh.household_size * 365 / 12 / 1000;
  return fractiles.map((f) => { const budget = f.mpce * hh.household_size;
    return { group: f.range, mpce: f.mpce, budget_rs: budget, piped_share: kl * s.piped_rs_kl / budget, tanker_share: kl * s.tanker_rs_kl / budget, drought_share: kl * s.tanker_drought_rs_kl / budget }; });
}

// Who each 2050 strategy reaches, by spending fifth (twin of engine/nexus.py who_gains): the share of people in each fifth
// with the survey item, the richest-minus-poorest gap in points, and which way it leans (gaps under gapPts read as even).
export const REACH = [
  { id: "water", item: "piped_home_use" }, { id: "waste", item: "city_garbage_pickup" },
  { id: "energy", item: "own_house_with_roof" }, { id: "trees", item: "sheet_roof" }];
export function whoGains(access, gapPts) {
  return REACH.map((r) => { const f = access.fifths.map((g) => g[r.item]), gap = (f[f.length - 1] - f[0]) * 100;
    return { id: r.id, item: r.item, fifths: f, all: access.all[r.item], gap_pts: gap, lean: Math.abs(gap) < gapPts ? "even" : gap > 0 ? "richer" : "poorer" }; });
}

// Ward food-energy-water ledger: the city's 2026 business-as-usual figures (2050 pathway, engine/pathway.py) shared out
// by the ward's share of people, plus home power and cooking gas per household, and rain on the ward's own roofs.
// r: pathway bau row for 2026; hh: household inputs; popNow, homes, roofM2 from the ward.
export function wardLedger(r, hh, { popNow, homes, roofM2 }) {
  const s = popNow / (r.population_m * 1e6);
  return { share: s, water_mld: r.water_demand_mld * s, overdraft_mld: r.overdraft_mld * s, pump_kwh_day: r.water_energy_gwh * 1e6 / 365 * s,
    home_kwh_day: homes * hh.electricity_kwh / 30, lpg_kg_day: homes * hh.lpg_kg / 30, food_tpd: r.food_bought_tpd * s, food_water_mld: r.food_blue_mld * s,
    food_co2_tpd: r.food_ghg_mt * 1e6 / 365 * s, food_wasted_tpd: r.food_waste_tpd * s, waste_tpd: r.waste_tpd * s, wet_tpd: r.wet_returned_tpd * s,
    roof_rain_mld: roofM2 * RAIN_MM / 1000 * 0.8 / 365 / 1000 };
}

// Eggs in school meals (twin of engine/food.py school_eggs): e = school_eggs inputs, pf = food inputs, F = factors.
// eggs a year = children x share who take the egg x egg days a week x school weeks; cost, feed, water, carbon and land follow per egg or kg.
export function schoolEggs(e, pf, F, children, days) {
  const n = children ?? e.children_city, d = days ?? e.egg_days_wk + e.donor_days_wk;
  const eggs = n * e.uptake * d * e.weeks_yr, kg = eggs * e.egg_g / 1000;
  return { eggs_yr: eggs, cost_cr: eggs * e.rs_per_egg / 1e7, full_cost_cr: eggs * (e.rs_per_egg + e.extra_rs_per_egg) / 1e7, egg_t: kg / 1000,
    protein_t: kg * e.protein_share / 1000, feed_t: kg * e.feed_kg_per_kg / 1000, blue_ml: kg * pf.blue_wf_dairy_eggs / 1e6,
    co2_t: kg * F.f_eggs * F.f_postfarm_uplift / 1000, land_ha: kg * e.protein_share * e.land_m2_per_kg_protein / 1e4,
    protein_g_child_wk: d * e.egg_g * e.protein_share, cost_rs_child_yr: d * e.weeks_yr * e.rs_per_egg };
}
// Eggs eaten at home in the city, million a year.
export const cityEggs = (e, popM) => popM * e.eggs_pp_month * 12;
// The city's school eggs shared out by each ward's share of people (assumption). pops: {ward no: people}.
export function wardEggs(e, pf, F, pops) {
  const tot = Object.values(pops).reduce((a, b) => a + b, 0), c = schoolEggs(e, pf, F);
  return Object.fromEntries(Object.entries(pops).map(([k, p]) => [k, { share: p / tot, children: e.children_city * p / tot, eggs_yr: c.eggs_yr * p / tot, cost_cr: c.cost_cr * p / tot }]));
}

// Project timeline: how late each project is and how far its cost grew (twin of engine/timeline.py; same rules, checked by tests/test_site_models.mjs).
// delay: finished -> year finished - first deadline; unfinished -> max(current deadline or first deadline, this year) - first deadline; never below 0;
// none for shelved or failed projects or without a first deadline. overrun %: (cost now / budget then - 1) x 100 when both are known.
export function timelineDerive(p, asOf) {
  const fd = p.first_deadline, dropped = p.status === "shelved" || p.status === "failed";
  let delay = null, basis = null;
  if (fd != null && !dropped) {
    if (p.completed_year != null) { delay = p.completed_year - fd; basis = "finished"; }
    else { const cur = p.current_deadline; delay = Math.max(cur != null ? cur : fd, asOf) - fd; basis = cur != null && cur > asOf && cur !== fd ? "new deadline" : "still open"; }
    delay = Math.max(0, delay);
  }
  const b = p.budget_cr_then, c = p.cost_cr_now;
  const over = b && c != null ? Math.round((c / b - 1) * 1000) / 10 : null;
  return { delay_years: delay, delay_basis: basis, overrun_pct: over, late: !!(delay && delay > 0) };
}
const median = (xs) => { const s = [...xs].sort((a, b) => a - b), n = s.length; return n ? (n % 2 ? s[(n - 1) / 2] : (s[n / 2 - 1] + s[n / 2]) / 2) : null; };
export function timelineSummary(ps) {
  const late = ps.filter((p) => p.late), both = ps.filter((p) => p.overrun_pct != null);
  const then = both.reduce((s, p) => s + p.budget_cr_then, 0), now = both.reduce((s, p) => s + p.cost_cr_now, 0), r1 = (x) => Math.round(x * 10) / 10;
  return { n: ps.length, n_with_deadline: ps.filter((p) => p.delay_years != null).length, n_late: late.length, median_delay_late: median(late.map((p) => p.delay_years)),
    max_delay: late.length ? Math.max(...late.map((p) => p.delay_years)) : null, n_costed: both.length, budget_then_cr: r1(then), cost_now_cr: r1(now), overrun_cr: r1(now - then),
    overrun_pct: then ? r1((now / then - 1) * 100) : null };
}
