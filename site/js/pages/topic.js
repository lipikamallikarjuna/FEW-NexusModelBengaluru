import * as M from "../models.js";
import { lineChart, barChart } from "../charts.js";
import { wardMap } from "../map.js";
import { floodCount } from "../util.js";
import { D, $, esc, node, fmt, pct, vals, inr, rs, gl, icon, tstyle, statusChip, srcLinks, srcNote, issueURL, setNav, crumbs, more, g } from "../util.js";
import { T, SIMS, CASE_TRY, TECH, LAWS, DIAGRAMS, REPO, INVENTIONS } from "../config.js";
import { rabiesCard } from "../rabies.js";
import { modelsStrip, TOPIC_MODELS, COMMON } from "../explain.js";
import { calibrationBlock, simulator, sliderBlock, sensitivityChart, optionCard, caseCard, projectsList, traditionsList, factsList, spendBlock, topicTrends, keyTiles, explainModel } from "../widgets.js";

const MOD = { water: "water", waste: "waste", traffic: "traffic", animals: "dogs", flooding: "flood", food: "household_food", power: "power" };
const KIND_ICON = { app: "📱", service: "☎", tech: "⚙", data: "📊", product: "🛒", practice: "🤝", tool: "🧰" };

export function pageTopic(app, id) {
  const t = T[id], b = D.byIssue[id]; if (!t || !b) { location.hash = "#/"; return; }
  setNav("topic-" + id);
  const diag = Object.values(DIAGRAMS).filter((d) => d.topic === id);
  app.innerHTML = `<div style="${tstyle(id)}">${crumbs("Topics", esc(t.name))}
    <section class="hero" style="${tstyle(id)}"><div class="hero-t">${icon(id, 40)}<div><h1>${esc(t.name)}</h1><p>${esc(t.intro || t.blurb)}</p></div></div><div class="tl"></div></section>
    <nav class="jump"><a href="#s-trend">Trends</a><a href="#s-try">Simulator</a>${id === "animals" ? `<a href="#s-rabies">Rabies</a>` : ""}<a href="#s-opt">Interventions</a><a href="#s-else">Other cities</a><a href="#s-now">Current projects</a><a href="#s-money">Budget</a><a href="#s-inv">Inventions</a><a href="#s-tech">Tools and services</a>${LAWS[id] ? `<a href="#s-law">Laws</a>` : ""}<a href="#s-facts">Sources</a></nav>
    <div class="card" id="s-trend"><h2>Recent trends</h2><div class="trends g2"></div></div>
    <div class="card" id="s-try"><h2>Simulator</h2><div class="sc"></div>${MOD[id] && explainModel(MOD[id] === "household_food" ? "" : MOD[id]) ? more("How this simulator works", explainModel(MOD[id])) : ""}${modelsStrip([...(TOPIC_MODELS[id] || []), ...COMMON])}</div>
    ${id === "water" ? `<div class="card" id="s-gw"><h2>Groundwater beneath the city</h2><div class="gw"></div>${modelsStrip(["groundwater"], "How this works")}</div>` : ""}
    ${id === "flooding" ? `<div class="card" id="s-kc"><h2>A storm routed through one valley: Koramangala–Challaghatta</h2><div class="kc"></div>${modelsStrip(["kc_valley"], "How this works")}</div>` : ""}
    ${id === "food" ? `<div class="card" id="s-eggs"><h2>Eggs in school meals: cost and supply for Bengaluru and its wards</h2><div class="eggs"></div>${modelsStrip(["school_eggs"], "How this works")}</div>` : ""}
    ${id === "traffic" ? `<div class="card" id="s-commute"><h2>Commuting time: why a 5 km trip can take 45 minutes</h2><div class="commute"></div>${modelsStrip(["commute"], "How this works")}</div>` : ""}
    ${id === "animals" ? `<div class="card" id="s-rabies"><h2>Rabies: vaccination, neutering and sheltering compared</h2><div class="rab"></div>${modelsStrip(["rabies"], "How this works")}</div>` : ""}
    <div class="card"><h2>Validation against past records</h2><p class="small muted">The simulator was run from an earlier year using only the information available at that time, and its results are compared here with what was later recorded.</p><div class="calh"></div></div>
    <div class="card mapc" hidden><h2>Variation across wards</h2><div class="mc"></div></div>
    <div class="card" id="s-opt"><h2>Interventions</h2><p class="small muted">Each intervention links to a guide that sets out the steps, the agencies responsible and an indicative cost. On a ward page, several interventions can be combined into a costed plan for that ward.</p><div class="opts"></div>
      <p class="small"><a href="${issueURL("8_model_or_method.yml", "New method for " + t.name + ": ")}" target="_blank">+ Suggest another intervention or model</a></p></div>
    ${diag.map((d) => `<div class="card"><h2>A comparison with another city: ${esc(d.title)}</h2>${tapsDiagram(d, t)}<p>${esc(d.lesson)}</p>${CASE_TRY[d.caseId] ? `<button class="try diag-try" data-case="${d.caseId}">Apply this model to Bengaluru ▸</button>` : ""}</div>`).join("")}
    <div class="card" id="s-else"><h2>Evidence from other cities</h2><p class="small muted">Cases are ranked by how closely their conditions match Bengaluru's. “Apply here” enters the reported effect into the simulator above, scaled down according to the degree of fit.</p><div class="cases"></div>
      ${more("Interventions that failed elsewhere, and why", `<div class="cases fail"></div>`)}<p class="small"><a href="${issueURL("1_solution_or_case.yml", "Case (" + t.name + "): ")}" target="_blank">+ Add a case</a></p></div>
    <div class="g2"><div class="card" id="s-now"><h2>Current projects in Bengaluru</h2>${projectsList(b)}</div><div class="card" id="s-money"><h2>Budget</h2><div class="sp"></div></div></div>
    <div class="card" id="s-inv"><h2>Inventions and new technologies</h2><p class="small muted">These are materials, devices and techniques that could replace, remove or repair something rather than merely manage it. Each is labelled by how far it has been developed, from laboratory work to use at scale, and most claims come from the developers or the press.</p>
      <div class="invs">${(INVENTIONS[id] || []).map(([n, st, what, here, u, s]) => `<div class="inv"><div class="inv-h"><b>${esc(n)}</b><span class="stage st-${st.replace(/ /g, "-")}">${esc(st)}</span></div><p class="small">${esc(what)}</p><p class="small"><b>For Bengaluru.</b> ${esc(here)}</p><p class="src">Source: <a href="${esc(u)}" target="_blank" rel="noopener">${esc(s)} ↗</a></p></div>`).join("") || `<p class="muted">No invention has been recorded for this topic yet.</p>`}</div>
      <p class="small"><a href="${issueURL("1_solution_or_case.yml", "Invention or technology for " + t.name + ": ")}" target="_blank">+ Suggest an invention, a new material or a technology</a></p></div>
    <div class="card" id="s-tech"><h2>Tools and services</h2><div class="tech">${(TECH[id] || []).map(([n, k, d]) => `<div class="techi"><span class="tk">${KIND_ICON[k] || "•"} ${esc(k)}</span><b>${esc(n)}</b><span class="small">${esc(d)}</span></div>`).join("") || `<p class="muted">None has been listed yet.</p>`}</div>
      <p class="small muted">These are listed for information and are not endorsements. <a href="${issueURL("1_solution_or_case.yml", "Tech or app for " + t.name + ": ")}" target="_blank">Suggest one</a>.</p></div>
    ${LAWS[id] ? `<div class="card" id="s-law"><h2>Laws and rules</h2><div class="laws">${LAWS[id].map(([n, d, s, u]) => `<div class="law"><b>${u ? `<a href="${esc(u)}" target="_blank" rel="noopener">${esc(n)} ↗</a>` : esc(n)}</b><p class="small">${esc(d)}</p>${s ? srcNote(s) : ""}</div>`).join("")}</div><p class="small muted">These are plain-language summaries and not legal advice.</p></div>` : ""}
    <div class="card">${more("Traditional practices", traditionsList(b.traditions))}${more(`<span id="s-facts">Key facts and sources</span>`, factsList(b))}${more("Sensitivity and confidence", `<div class="sens"></div>${b.trust.parameters ? `<p class="small muted">${b.trust.sourced_or_derived} of ${b.trust.parameters} simulator inputs are drawn from data, and the remainder are assumptions that should be replaced as data become available.</p>` : ""}`)}</div></div>`;
  app.querySelectorAll(".jump a").forEach((a) => (a.onclick = (e) => { e.preventDefault(); const el = app.querySelector(a.getAttribute("href")); if (!el) return;
    const d = el.closest("details"); if (d) d.open = true; el.scrollIntoView({ behavior: "smooth", block: "start" }); }));
  keyTiles($(".tl", app), t);
  spendBlock($(".sp", app), b, "var(--ink)");
  const trs = topicTrends(id), th = $(".trends", app);
  if (!trs.length) th.innerHTML = `<p class="muted">No historical series is available for this topic yet. <a href="${issueURL("5_data_source.yml", "Data for " + t.name + ": ")}" target="_blank">Share data</a>.</p>`;
  trs.forEach(([title, fn]) => { const d = node(`<figure class="fig"><h3>${esc(title)}</h3><div></div></figure>`); th.appendChild(d); fn(d.lastElementChild); });
  const sim = topicSim($(".sc", app), id, { ...t, ink: "var(--ink)" });
  if (id === "water") groundwaterSim($(".gw", app), { ...t, ink: "var(--ink)" });
  if (id === "flooding") kcValleySim($(".kc", app), { ...t, ink: "var(--ink)" });
  if (id === "traffic") commuteCalc($(".commute", app), { ...t, ink: "var(--ink)" });
  const rab = id === "animals" ? rabiesCard($(".rab", app)) : null;
  if (id === "food") schoolEggsCard($(".eggs", app), { ...t, ink: "var(--ink)" });
  // options
  const oh = $(".opts", app); b.playbooks.map((p) => D.pb[p]).filter(Boolean).forEach((p) => oh.appendChild(optionCard(p, { topic: id })));
  if (!b.playbooks.length) oh.innerHTML = `<p class="muted">No guides have been written yet.</p>`;
  // cases
  const onTry = sim && sim.apply ? (c, tr) => tryCase(tr.module === "rabies" ? rab : sim, c, tr) : null;
  const ch = $(".cases", app); b.elsewhere.transferable.slice(0, 8).forEach((c) => ch.appendChild(caseCard({ ...c, id: c.case }, { onTry: tr0(onTry, id) })));
  if (!b.elsewhere.transferable.length) ch.innerHTML = `<p class="muted">No cases have been recorded yet.</p>`;
  const fh = $(".cases.fail", app); b.elsewhere.failures.forEach((c) => fh.appendChild(caseCard({ ...c, id: c.case })));
  if (!b.elsewhere.failures.length) fh.innerHTML = `<p class="muted">No failed cases have been recorded yet, and contributions are welcome.</p>`;
  app.querySelectorAll(".diag-try").forEach((bt) => (bt.onclick = () => { const c = D.cs[bt.dataset.case]; tryCase(sim, { ...c, promise: 50 }, CASE_TRY[bt.dataset.case]); }));
  sensitivityChart($(".sens", app), MOD[id]);
  calibrationBlock($(".calh", app), id);
  topicMap($(".mc", app), id, $(".mapc", app));
}
const tr0 = (f, id) => f && ((c, tr) => (SIMS[id] && (SIMS[id].module === tr.module || (id === "animals" && tr.module === "rabies")) ? f(c, tr) : null));

function tryCase(sim, c, tr) {
  if (!sim || !sim.apply) return;
  const share = 0.5 + 0.5 * Math.min(1, (c.promise ?? 50) / 60);  // a better fit transfers more of the effect
  const both = tr.module === "rabies" ? ["dogs", "rabies"] : [tr.module];  // the rabies simulator also moves neutering
  const p = Object.assign({}, ...both.map((m) => D.params[m])), today = Object.assign({}, ...both.map(vals)), set = {};
  Object.entries(tr.set).forEach(([k, v]) => { set[k] = today[k] + (v - today[k]) * share; });
  const clamp = Object.entries(tr.set).some(([k, v]) => p[k] && (v > p[k].high || v < p[k].low));
  sim.apply(set, `<b>${esc(c.title)}</b>: ${esc(tr.note)}. Set to ${Math.round(share * 100)}% of that change, because Bengaluru is not ${esc(c.place?.city || c.place)}${clamp ? "; some values are capped at the range this simulator was tested on" : ""}.`);
}

function topicSim(host, id, t) {
  if (SIMS[id]) {
    const past = id === "animals" ? (k) => k === "dog_population" ? { name: "Counted", points: D.trends.dogs.points.map((p) => [p.year, p.value]) } : k === "sterilised_pct" ? { name: "Counted", points: D.trends.dogs.points.map((p) => [p.year, p.neutered]) } : null : null;
    return simulator(host, SIMS[id], { past, ink: "var(--ink)" });
  }
  const f = { air: airSim, flooding: floodSim, food: foodSim, power: buildingSim, buildings: buildingSim, weather: weatherLive, budget: budgetCompare, underserved: segmentView,
    road_safety: roadSafetyCalc, roads: potholesView, womens_safety: lightingCalc, crime: lightingCalc }[id];
  if (f) return f(host, t);
  host.innerHTML = `<p class="muted">No simulator has been built for this topic yet; the interventions below set out the steps.</p>`;
}

// Air and carbon: carbon pathway to 2035 and fine dust by proportional rollback (models.js airPathway / airRollback).
function airSim(host, t) {
  const base = vals("air"), O = D.open || {};
  const measured = O.openaq?.last_year?.pm25_mean ?? O.air?.last_year?.pm25_mean;
  if (measured) base.pm25_now = measured;
  const st = { ...base };
  const src = O.openaq?.last_year?.pm25_mean ? "the city's monitors over the last year" : O.air?.last_year?.pm25_mean ? "the satellite-and-model estimate for the last year" : "an assumed yearly average";
  host.innerHTML = `<div class="grid-sim"><div><h3>Emission reductions by 2035</h3><div class="sl1"></div><h3>Reductions in PM2.5 by source</h3><div class="sl2"></div></div>
    <div><div class="out"></div><h3>Greenhouse-gas emissions of the city (million tonnes CO₂e per year)</h3><div class="ch1"></div><h3>PM2.5 concentration by source (µg/m³)</h3><div class="ch2"></div>
    <p class="small muted">Emissions start from the 2019 city inventory (18.7 million t) and grow by ${fmt(st.bau_growth_pct, 1)}% per year in the absence of action; the reductions selected here are phased in between 2026 and 2035. PM2.5 starts from ${src} (${fmt(base.pm25_now, 0)} µg/m³) and falls in proportion to the reduction in each source's share. Both results are screening estimates.</p></div></div>`;
  const draw = () => {
    const P0 = M.airPathway(base), P1 = M.airPathway(st), R = M.airRollback(st), e = P1.at(-1), e0 = P0.at(-1);
    $(".out", host).innerHTML = `<div class="o ${e.total_mt < e0.total_mt ? "good" : ""}"><span>Greenhouse gas in 2035</span><b>${fmt(e.total_mt, 1)} <small>million t</small></b><em>${e.total_mt < e0.total_mt ? fmt(e0.total_mt - e.total_mt, 1) + " million t less than doing nothing; " : ""}${e.total_mt >= P1[0].total_mt ? "+" : ""}${fmt(100 * (e.total_mt / P1[0].total_mt - 1), 0)}% vs 2019</em></div>
      <div class="o ${R.pm25_after < R.pm25_now ? "good" : ""}"><span>Fine dust (PM2.5)</span><b>${fmt(R.pm25_after, 0)} <small>µg/m³</small></b><em>${fmt(R.times_who, 1)}× the WHO yearly guideline (5); India's limit is 40</em></div>`;
    lineChart($(".ch1", host), { series: [{ name: "If nothing changes", points: P0.map((r) => [r.year, r.bau_mt]), color: "var(--s2)" }, { name: "With your cuts", points: P1.map((r) => [r.year, r.total_mt]), color: t.ink }], unit: "million t", yMin: 0, decimals: 1 });
    const L = { vehicles: "Vehicle exhaust", dust: "Road and building dust", burning: "Burning waste", other: "Everything else (industry, generators, cooking, blown in)" };
    barChart($(".ch2", host), { bars: Object.entries(R.by_source).map(([k, v]) => ({ label: L[k], value: v, color: k === "other" ? "var(--s2)" : t.ink, note: k === "other" ? "not changed here" : `was ${fmt(base.pm25_now * base[`src_${k === "vehicles" ? "vehicle" : k}_pct`] / 100, 1)}` })), unit: "µg/m³", decimals: 1 });
  };
  sliderBlock($(".sl1", host), "air", ["grid_cut_pct", "efficiency_pct", "transport_cut_pct", "waste_cut_pct", "bau_growth_pct"], st, draw);
  sliderBlock($(".sl2", host), "air", ["cut_vehicle_pct", "cut_dust_pct", "cut_burning_pct"], st, draw);
  draw();
}

function floodSim(host, t) {
  const base = vals("flood"), st = { ...base }, V = D.model_fixtures.flood_valleys;
  host.innerHTML = `<div class="grid-sim"><div class="sl"></div><div><div class="ch"></div><p class="small muted">Each bar shows the storm water reaching the main drain of a valley as a percentage of the drain's capacity, so a value above 100% indicates overflow. Valley areas are approximate until drain maps are published.</p></div></div>`;
  const draw = () => { const r = M.flood(st, V), r0 = M.flood(base, V);
    barChart($(".ch", host), { bars: Object.entries(r).map(([v, o]) => ({ label: v.replace(/_/g, " "), value: o.overflow_ratio * 100, color: o.floods ? "var(--s2)" : t.ink, note: `before your changes: ${fmt(r0[v].overflow_ratio * 100)}%` })), unit: "% of drain capacity", refValue: 100, refLabel: "drain full", valueFmt: (x) => x.toFixed(0) + "%" }); };
  sliderBlock($(".sl", host), "flood", ["design_intensity_mm_h", "rwh_capture_share", "imperv_reduction", "drain_capacity_gain"], st, draw); draw();
}

function foodSim(host, t) {
  const base = vals("household"), st = { ...base }, F = D.model_fixtures.factors;
  host.innerHTML = `<div class="grid-sim"><div><h3>One person's diet over a month</h3><div class="sl"></div></div><div><div class="out"></div><div class="ch"></div><p class="small muted">The estimate covers only the climate impact of food and does not measure nutrition or cost. Quantities of rice and other cereals start from survey averages for urban Karnataka, and the remaining quantities are estimates.</p></div></div>`;
  const items = { rice_kg: "f_rice", wheat_kg: "f_wheat", other_cereals_kg: "f_other_cereals", pulses_kg: "f_pulses", vegetables_kg: "f_vegetables", fruit_kg: "f_fruit", milk_kg: "f_milk", chicken_kg: "f_chicken", mutton_kg: "f_mutton", eggs_kg: "f_eggs", oil_kg: "f_oil" };
  const draw = () => { const a = M.footprint(base, F).by_domain.food, b = M.footprint(st, F).by_domain.food;
    $(".out", host).innerHTML = `<div class="o ${b < a ? "good" : b > a ? "bad" : ""}"><span>Food footprint</span><b>${fmt(b)} <small>kg ${g("CO₂e")} a month</small></b><em>${fmt(b - a)} vs the average</em></div>`;
    const k = F.f_postfarm_uplift * (1 - F.f_transport_share * st.local_share) * 0.9 / (1 - st.food_waste_pct / 100);
    barChart($(".ch", host), { bars: Object.entries(items).map(([p, f]) => ({ label: D.params.household[p].label.replace(" per person per month", ""), value: st[p] * F[f] * k, color: t.ink })).sort((x, y) => y.value - x.value), unit: "kg CO₂e a month" }); };
  sliderBlock($(".sl", host), "household", ["rice_kg", "other_cereals_kg", "milk_kg", "chicken_kg", "mutton_kg", "pulses_kg", "food_waste_pct", "local_share"], st, draw); draw();
}

function buildingSim(host) {
  host.innerHTML = `<div class="g2"><div><h3>Rooftop solar</h3><div class="slider"><label><span>System size</span><b><span class="kw">3</span> kW</b></label><input type="range" min="0.5" max="10" step="0.5" value="3"></div><div class="o1 out"></div><p class="small muted">Note: each kW requires about 8–10 m² of unshaded roof and is assumed to generate 4.2 kWh per day. The subsidy is the amount published under PM Surya Ghar.</p></div>
    <div><h3>Rooftop rainwater harvesting</h3><div class="slider"><label><span>Roof area</span><b><span class="ra">100</span> m²</b></label><input type="range" min="20" max="2000" step="10" value="100"></div><div class="o2 out"></div><p class="small muted">Note: the volume collected is the roof area multiplied by ${M.RAIN_MM} mm of annual rainfall and by 0.8, the share that runs off a concrete roof.</p></div></div>`;
  const [s1, s2] = host.querySelectorAll("input[type=range]");
  const d1 = () => { const kw = +s1.value, r = M.rooftopSolar(kw); $(".kw", host).textContent = kw; $(".o1", host).innerHTML = `<div class="o"><span>Electricity generated</span><b>${fmt(r.kwhMonth)} <small>kWh per month</small></b></div><div class="o"><span>CO₂ avoided</span><b>${fmt(r.co2Month)} <small>kg per month</small></b></div><div class="o"><span>Subsidy</span><b>${inr(r.subsidy)}</b></div>`; };
  const d2 = () => { const a = +s2.value, l = a * M.RAIN_MM * 0.8; $(".ra", host).textContent = a; $(".o2", host).innerHTML = `<div class="o"><span>Rainwater collected</span><b>${fmt(l / 1000)} <small>m³ per year</small></b></div><div class="o"><span>Tanker loads replaced</span><b>${fmt(l / 6000)}</b><em>of 6,000 L each</em></div><div class="o"><span>Days of supply for a household of four</span><b>${fmt(l / 540)}</b></div>`; };
  s1.oninput = d1; s2.oninput = d2; d1(); d2();
}

function roadSafetyCalc(host, t) {
  // Deaths fall roughly with the 4th power of speed (Nilsson's power model).
  host.innerHTML = `<div class="grid-sim"><div><div class="slider"><label><span>Reduction in average speed</span><b><span class="v">10</span>%</b></label><input type="range" min="0" max="30" step="1" value="10"></div>
    <div class="slider"><label><span>Black spots remedied (of 64)</span><b><span class="v2">10</span></b></label><input type="range" min="0" max="64" step="1" value="10"></div></div><div class="out"></div></div>
    <p class="small muted">Note: the estimate applies Nilsson's power model, under which deaths vary with roughly the fourth power of average speed. Each black spot is assumed to cause one death per year, and remedial work is assumed to halve that figure. The baseline is about 900 deaths per year.</p>`;
  const [a, b] = host.querySelectorAll("input");
  const go = () => { const s = +a.value / 100, n = +b.value; $(".v", host).textContent = a.value; $(".v2", host).textContent = n;
    const base = 900, afterSpeed = base * (1 - s) ** 4, saved = base - afterSpeed + n * 0.5;
    $(".out", host).innerHTML = `<div class="o good"><span>Deaths avoided per year (estimate)</span><b>${fmt(saved, 0)}</b><em>from a baseline of ${base}</em></div><div class="o"><span>Attributable to lower speeds</span><b>${fmt(base - afterSpeed, 0)}</b></div><div class="o"><span>Attributable to black-spot work</span><b>${fmt(n * 0.5, 0)}</b></div>`; };
  a.oninput = b.oninput = go; go();
}

// Your commute: real speed from distance and time, against the city's averages; hours and carbon a year.
const MODES = { two_wheeler: ["Two-wheeler (petrol)", "f_scooter"], car: ["Car (petrol)", "f_car"], bus: ["Bus", "f_bus"], metro: ["Metro", "f_metro"], auto: ["Auto", "f_auto"] };
function commuteCalc(host, t) {
  const C = vals("commute"), F = D.model_fixtures.factors, ff = D.params.traffic?.free_flow_kmh?.value ?? 40;
  const avg = 600 / C.tomtom_10km_min, rush = 600 / C.tomtom_10km_rush_min;
  host.innerHTML = `<div class="grid-sim"><div>
      <div class="slider"><label><span>Distance one way</span><b><span class="v1">5</span> km</b></label><input type="range" min="1" max="40" step="0.5" value="5"></div>
      <div class="slider"><label><span>Your usual time one way</span><b><span class="v2">45</span> min</b></label><input type="range" min="5" max="150" step="1" value="45"></div>
      <div class="slider"><label><span>Days a year you make the trip</span><b><span class="v3">${C.work_days_yr}</span></b></label><input type="range" min="20" max="365" step="5" value="${C.work_days_yr}"></div>
      <label class="small">How you travel <select class="mode">${Object.entries(MODES).map(([k, [n]]) => `<option value="${k}">${esc(n)}</option>`).join("")}</select></label></div>
    <div><div class="out"></div><h3>The same trip at different speeds, minutes</h3><div class="ch"></div></div></div>
    <p class="small muted">City speeds: TomTom 2025, 10 km in ${fmt(C.tomtom_10km_min)} minutes on an average day and ${fmt(C.tomtom_10km_rush_min)} in the evening rush (${srcLinks("tomtom_index_2025")}); traffic police ${fmt(C.police_rush_kmh, 1)} km/h at rush hour (${srcLinks("dh_btp_speed_2025")}). TomTom puts the time lost at ${fmt(C.hours_lost_yr)} hours a year per commuter (${srcLinks("dc_tomtom_2025")}). These are city averages: the most congested junctions and stretches are much slower, which is how 5 km can take 45 minutes. ${g("Free-flow speed")} ${fmt(ff)} km/h is a placeholder. Carbon: kg CO₂ per km for each mode, as on the You &amp; home page; bus, metro and auto are per passenger.</p>`;
  const [a, b, c] = host.querySelectorAll("input[type=range]"), m = $(".mode", host);
  const go = () => {
    const km = +a.value, min = +b.value, days = +c.value, sp = km / (min / 60);
    $(".v1", host).textContent = km; $(".v2", host).textContent = min; $(".v3", host).textContent = days;
    const hrs = 2 * days * min / 60, lost = Math.max(0, 2 * days * (min - km / ff * 60) / 60), kg = 2 * km * days * F[MODES[m.value][1]];
    $(".out", host).innerHTML = `<div class="o ${sp < rush ? "bad" : sp > avg ? "good" : ""}"><span>Your speed</span><b>${fmt(sp, 1)} <small>km/h</small></b><em>${sp < rush ? "slower than the city's evening-rush average" : sp > avg ? "faster than the city's average day" : "between the city's rush-hour and average speeds"}</em></div>
      <div class="o"><span>Time on this trip a year</span><b>${fmt(hrs)} <small>hours</small></b><em>about ${fmt(hrs / 24, 1)} full days</em></div>
      <div class="o ${lost > C.hours_lost_yr ? "bad" : ""}"><span>Lost to traffic a year</span><b>${fmt(lost)} <small>hours</small></b><em>compared with an empty road; TomTom's city average is ${fmt(C.hours_lost_yr)}</em></div>
      <div class="o"><span>Carbon a year</span><b>${fmt(kg)} <small>kg CO₂</small></b><em>by ${esc(MODES[m.value][0].toLowerCase())}</em></div>`;
    barChart($(".ch", host), { bars: [["Your trip", sp, true], ["City, evening rush (TomTom)", rush], ["Police, rush-hour average", C.police_rush_kmh], ["City, average day (TomTom)", avg], ["Empty road (placeholder)", ff]]
      .map(([label, v, me]) => ({ label, value: km / v * 60, color: me ? "var(--s2)" : t.ink, note: `${fmt(v, 1)} km/h` })), unit: "minutes" });
  };
  a.oninput = b.oninput = c.oninput = m.onchange = go; go();
}

// Eggs in school meals (models.js schoolEggs / wardEggs, twins of engine/food.py): the city, the state and each ward.
function schoolEggsCard(host, t) {
  const base = vals("school_eggs"), st = { ...base }, pf = vals("food"), F = D.model_fixtures.factors;
  const pop = D.pathway?.bau?.[0]?.population_m ?? 14, pops = Object.fromEntries(D.wards.map((w) => [w.no, w.pop]));
  const big = (n) => n >= 1e7 ? `${fmt(n / 1e7, 1)} <small>crore</small>` : `${fmt(n / 1e5, 1)} <small>lakh</small>`;
  host.innerHTML = `<p class="small">Since 2024, children in Classes 1–10 of Karnataka's government and aided schools are offered an egg with their school meal six days a week (a banana or chikki if they do not eat eggs). The state pays for two days and the Azim Premji Foundation for four, for about three years. In seven northern districts, where eggs began in 2021, a state study reported Class 8 girls gaining up to 71% more weight. What would it take to keep this going in Bengaluru, and where would the eggs go?</p>
    <div class="grid-sim"><div><div class="sl"></div><p class="small muted">Children in the city and the share who take the egg are <b>placeholders</b>: no count for Bengaluru or its wards was found. Move them to see how much they matter.</p></div>
    <div><div class="out"></div><div class="state small"></div></div></div>
    <h3>Ward by ward</h3><p class="small">Each ward's share of the city's eggs and egg budget, by its share of people (an assumption: lower-income wards likely have more children in government schools). Click a ward on the map, or pick one.</p>
    <div class="row-f"><input type="search" class="ew" placeholder="Find a ward…" list="ewl"><datalist id="ewl">${D.wards.map((w) => `<option value="${esc(w.name)}">`).join("")}</datalist></div>
    <div class="wone small"></div><div class="g2"><div class="emap"></div><div><h3>The ten wards that would need the most</h3><div class="ech"></div></div></div>
    <p class="small muted">Price of an egg: ₹${fmt(base.rs_per_egg)}, what the state pays (news reports, 2024; to verify). Schools say they add ₹${fmt(base.extra_rs_per_egg, 2)} more to buy at market prices. Water and carbon per egg use the same figures as eggs eaten at home (Harris et al. 2017; Vetter et al. 2017), for a ${fmt(base.egg_g)} g egg (assumption). Feed per kg of eggs is an assumption for commercial hens; backyard hens eat about twice as much.</p>${srcNote("deb6_fortification; udayavani_eggs_2024; dh_preprimary_eggs_2025; dh_egg_headmasters_2024; bahs2025")}`;
  let pick = null;
  const wardText = (W) => { if (!pick) { $(".wone", host).innerHTML = ""; return; } const w = D.wards.find((x) => x.no === pick), r = W[pick];
    $(".wone", host).innerHTML = `<p><b>${esc(w.name)}</b> (ward ${w.no}): about <b>${fmt(r.children)}</b> children in government and aided schools, <b>${big(r.eggs_yr)}</b> eggs a year, <b>${inr(r.cost_cr * 1e7)}</b> a year: <b>${fmt(r.share * 100, 2)}%</b> of the city's egg budget. <a href="#/ward/${w.no}">Open the ward</a></p>`; };
  const draw = () => {
    const c = M.schoolEggs(st, pf, F), s = M.schoolEggs(st, pf, F, st.children_state), home = M.cityEggs(st, pop) * 1e6, days = st.egg_days_wk + st.donor_days_wk;
    const two = M.schoolEggs(st, pf, F, undefined, st.egg_days_wk);
    $(".out", host).innerHTML = `<div class="o"><span>Eggs a year in Bengaluru's schools</span><b>${big(c.eggs_yr)}</b><em>${fmt(days)} days a week × ${fmt(st.weeks_yr)} weeks; ${fmt(100 * c.eggs_yr / home, 1)}% of the eggs the city eats at home (${big(home)}, placeholder)</em></div>
      <div class="o"><span>Cost a year</span><b>${inr(c.cost_cr * 1e7)}</b><em>${inr(c.full_cost_cr * 1e7)} at market prices; ₹${fmt(c.cost_rs_child_yr)} per child a year. If only the state's ${fmt(st.egg_days_wk)} days are kept: ${inr(two.cost_cr * 1e7)}</em></div>
      <div class="o good"><span>Protein per child a week</span><b>${fmt(c.protein_g_child_wk, 0)} <small>g</small></b><em>from eggs alone</em></div>
      <div class="o"><span>Behind those eggs, on farms</span><b>${fmt(c.feed_t)} <small>t feed</small></b><em>${fmt(c.blue_ml)} million litres of irrigation water, ${fmt(c.co2_t)} t CO₂e, ${fmt(c.land_ha)} ha of land a year</em></div>`;
    $(".state", host).innerHTML = `<p><b>Across Karnataka</b> (${fmt(st.children_state / 1e5)} lakh children, same settings): ${big(s.eggs_yr)} eggs and ${inr(s.cost_cr * 1e7)} a year; ${fmt(s.feed_t / 1000)} thousand t of feed, ${fmt(s.blue_ml / 1000, 1)} billion litres of irrigation water, ${fmt(s.co2_t / 1000)} thousand t CO₂e. Karnataka lays 6.67% of India's eggs.</p>`;
    const W = M.wardEggs(st, pf, F, pops);
    wardMap($(".emap", host), D.wards, { value: (w) => W[w.no].cost_cr * 1e7, fmt: (v) => inr(v), label: "School eggs, ₹ a year", note: "Shared out by people (estimate)", onClick: (w) => { pick = w.no; wardText(W); } });
    const top = D.wards.map((w) => [w, W[w.no]]).sort((a, b) => b[1].cost_cr - a[1].cost_cr).slice(0, 10);
    barChart($(".ech", host), { bars: top.map(([w, r]) => ({ label: w.name, value: r.cost_cr * 100, color: t.ink, note: `${fmt(r.share * 100, 2)}% of the budget, ${big(r.eggs_yr).replace(/<\/?small>/g, "")} eggs` })), unit: "₹ lakh a year", decimals: 1 });
    wardText(W);
  };
  $(".ew", host).onchange = (e) => { const w = D.wards.find((x) => x.name.toLowerCase() === e.target.value.toLowerCase()); if (w) { pick = w.no; draw(); } };
  sliderBlock($(".sl", host), "school_eggs", ["children_city", "uptake", "egg_days_wk", "donor_days_wk", "weeks_yr", "rs_per_egg"], st, draw); draw();
}

// Groundwater: steady 2D aquifer under the city (models.js groundwater, the twin of engine/adapters/groundwater.py).
function groundwaterSim(host, t) {
  const base = vals("groundwater"), st = { ...base }, shape = D.model_fixtures.groundwater.shape;
  host.innerHTML = `<div class="grid-sim"><div class="sl"></div><div><div class="out"></div><h3>How far the water table drops, metres</h3><div class="ch"></div></div></div>
    <p class="small muted">The city is treated as one hard-rock aquifer, ${fmt(base.domain_km)} km across, held at its natural level at the edges. Water comes in from rain and from leaking pipes and goes out through borewells. If the drop in the middle is deeper than the water-bearing rock, the level cannot settle: the aquifer is being used up, and the drop each year is shown instead. Almost every input here is a placeholder until the CGWB aquifer maps for Bengaluru Urban are added, so read the direction of change, not the exact metres.</p>`;
  const draw = () => {
    const r = M.groundwater(st, shape), r0 = M.groundwater(base, shape);
    $(".out", host).innerHTML = `<div class="o ${r.net_overdraft_mld > 0 ? "bad" : "good"}"><span>Pumped beyond what comes back</span><b>${fmt(r.net_overdraft_mld)} <small>MLD</small></b><em>${r.net_overdraft_mld > 0 ? "more out than in" : "recharge keeps up"}</em></div>
      <div class="o ${r.steady_state_feasible ? "" : "bad"}"><span>${r.steady_state_feasible ? "Water table drop in the middle" : "Being used up"}</span><b>${r.steady_state_feasible ? `${fmt(r.drawdown_centre_m)} <small>m</small>` : `${fmt(r.implied_decline_m_per_yr, 1)} <small>m a year</small>`}</b><em>${r.steady_state_feasible ? `average ${fmt(r.mean_drawdown_m)} m; was ${fmt(r0.drawdown_centre_m)} m` : "the drop would be deeper than the water-bearing rock"}</em></div>`;
    barChart($(".ch", host), { bars: [{ label: "Middle of the city", value: Math.max(0, r.drawdown_centre_m), color: r.steady_state_feasible ? t.ink : "var(--s2)" }, { label: "Average", value: Math.max(0, r.mean_drawdown_m), color: t.ink },
      { label: "Water-bearing rock", value: st.aquifer_thickness_m, color: "var(--text-2)", note: "if the drop goes past this, the aquifer is used up" }], unit: "m" });
  };
  sliderBlock($(".sl", host), "groundwater", ["pumping_mld", "recharge_mld", "pipe_leak_recharge_mld", "transmissivity_m2_d", "aquifer_thickness_m", "specific_yield"], st, draw); draw();
}

// K&C valley: a storm routed through drains and lakes, five minutes at a time (twin of engine/adapters/flood.py kc_valley).
const STORMS = [["Light shower", 30, 1], ["Old drain design", 75, 1], ["May 2022 (about 100 mm in 1½ h)", 67, 1.5], ["Recent peak", 125, 1]];
function kcValleySim(host, t) {
  const base = vals("flood"), st = { ...base }, K = D.model_fixtures.kc;
  host.innerHTML = `<p>Rain on the paved centre runs into the <b>K-100</b> and <b>Challaghatta</b> drains, through <b>Madiwala</b> and <b>Agara</b> lakes into <b>Bellandur</b>, then <b>Varthur</b> and out of the city. This model follows a storm through that chain every five minutes.</p>
    <ol class="flow"><li>Rain on roofs and roads</li><li>Main drains (K-100, Challaghatta, ORR, Whitefield)</li><li>Madiwala → Agara</li><li>Bellandur lake</li><li>Varthur lake</li><li>Out to the Dakshina Pinakini</li></ol>
    <div class="row-btns storms">${STORMS.map(([l, i, h], n) => `<button type="button" class="chip" data-n="${n}">${esc(l)}: ${i} mm/h for ${h} h</button>`).join(" ")}</div>
    <div class="grid-sim"><div class="sl"></div><div><div class="out"></div><h3>Water the drains could not carry, by part of the valley (million litres)</h3><div class="ch1"></div>
      <h3>How high the lakes rise (metres; they spill onto land at ${fmt(base.lake_bank_m, 1)} m)</h3><div class="ch2"></div></div></div>
    <h3>The storm over time: K-100 drain</h3><div class="ch3"></div>
    <p class="small muted">Valley and lake sizes are from IISc, CSE and Citizen Matters (${srcLinks("iisc_etr116_bellandur; cse_bellandur_catchment; cm_k100_drain; iisc_madiwala_lake; wiki_lakes_blr")}). How much each drain and lake outlet can carry is a placeholder, sized from IISc's estimate for a restored Koramangala drain (${srcLinks("iisc_etr131_koramangala")}), because the city's drain survey is not published. Drains were built for about 75 mm an hour; recent storms have reached about 125 (${srcLinks("dh_drains_75mm")}). Water the drains cannot carry stands on streets or flows over land; the model does not say which street. Read it for which part floods first and what helps, not for exact volumes. 1 million litres fills about 0.4 of an Olympic pool.</p>`;
  host.querySelectorAll(".storms button").forEach((b) => b.addEventListener("click", () => { const [, i, h] = STORMS[+b.dataset.n]; st.design_intensity_mm_h = i; st.storm_hours = h; ctl.design_intensity_mm_h?.(i); ctl.storm_hours?.(h); draw(); }));
  const draw = () => {
    const r = M.kcValley(st, K.parts, K.lakes), r0 = M.kcValley(base, K.parts, K.lakes), B = r.lakes.bellandur;
    $(".out", host).innerHTML = `<div class="o"><span>Rain reaching the ground</span><b>${fmt(r.rain_ml, 0)} <small>million litres</small></b><em>over ${fmt(Object.values(K.parts).reduce((a, d) => a + d.area_ha, 0) / 100, 0)} sq km</em></div>
      <div class="o ${r.street_ml > 0 ? "bad" : "good"}"><span>More than the drains could carry</span><b>${fmt(r.street_ml, 0)} <small>million litres</small></b><em>before your changes: ${fmt(r0.street_ml, 0)}</em></div>
      <div class="o ${r.lake_spill_ml > 0 ? "bad" : "good"}"><span>Spilled from lakes onto land</span><b>${fmt(r.lake_spill_ml, 0)} <small>million litres</small></b><em>before your changes: ${fmt(r0.lake_spill_ml, 0)}</em></div>
      <div class="o"><span>Bellandur rises by</span><b>${fmt(B.rise_m, 2)} <small>m</small></b><em>peak inflow ${fmt(B.peak_in_m3s, 0)} m³/s</em></div>`;
    barChart($(".ch1", host), { bars: Object.values(r.parts).map((o) => ({ label: o.label, value: o.street_ml, color: o.floods ? "var(--s2)" : t.ink,
      note: `peak ${fmt(o.peak_in_m3s, 0)} m³/s into a drain that carries ${fmt(o.capacity_m3s, 0)}; streets wet for ${fmt(o.hours_over, 1)} h` })), unit: "million litres", valueFmt: (x) => fmt(x, 0) });
    barChart($(".ch2", host), { bars: Object.values(r.lakes).map((o) => ({ label: o.label, value: Math.max(0, o.rise_m), color: o.spills ? "var(--s2)" : t.ink,
      note: o.spills ? `spills ${fmt(o.spill_ml, 0)} million litres` : `lets out up to ${fmt(o.peak_out_m3s, 0)} m³/s` })), unit: "m", refValue: st.lake_bank_m, refLabel: "spills", valueFmt: (x) => x.toFixed(2) });
    const cap = K.parts.k100.cap * (1 + st.drain_capacity_gain);
    lineChart($(".ch3", host), { series: [{ name: "Water arriving from the streets", points: r.series.map((x) => [x.h, x.k100_runoff]), color: "var(--s2)" },
      { name: "What the drain carries", points: r.series.map((x) => [x.h, x.k100_drain]), color: t.ink },
      { name: "Drain full", points: [[0, cap], [24, cap]], color: "var(--s3)" }], unit: "m³/s", yLabel: "m³/s (hours from the start of the storm →)", yMin: 0, decimals: 0 });
  };
  const ctl = sliderBlock($(".sl", host), "flood", ["design_intensity_mm_h", "storm_hours", "rwh_capture_share", "imperv_reduction", "drain_capacity_gain", "lake_drawdown_m"], st, draw) || {};
  draw();
}

// Roads: potholes as reported (the city's own data is not published).
function potholesView(host, t) {
  host.innerHTML = `<div class="g2"><div><h3>The backlog of potholes</h3><div class="out"></div></div><div><h3>Potholes by road type, 2025 (one dataset)</h3><div class="ch"></div>
    <p class="small">The North Corporation repaired 3,057 of its 4,870 potholes (63%), while the West Corporation had the most (3,639) and the lowest repair rate. The other corporations did not report figures.</p></div></div>
    <p class="small">Potholes recur because standing water and poorly restored utility trenches break new patches within weeks. The guide <a href="#/guide/potholes_start_with_water">Stop potholes coming back</a> addresses the causes, and the guide <a href="#/guide/dashcam_road_condition">Map road damage from dashcams</a> describes how to find damage before residents complain. Individual potholes can be reported through Sahaaya or Raste Gundi Gamana.</p>
    <p class="small muted">The city does not publish pothole data by ward, so no map can be drawn yet. These figures come from news reports published on different dates and are still to be verified: ${srcLinks("theweek_potholes_2025; dh_gba_potholes_2025; dh_potholes_rise_2025; dh_potholes_dataset_2025; swarajya_ai_potholes_north")}.</p>`;
  $(".out", host).innerHTML = `<div class="o bad"><span>Identified by September 2025</span><b>14,795</b><em>8,046 of them still unrepaired at that date</em></div>
    <div class="o good"><span>Reported as filled, April–December 2025</span><b>22,539</b><em>according to the GBA</em></div>
    <div class="o bad"><span>Change after a ₹12 crore repair round</span><b>+63%</b><em>the number of potholes rose rather than fell</em></div>
    <div class="o"><span>Found by one automated survey of the North Corporation</span><b>14,000+</b><em>roughly as many as the official list for the whole city</em></div>`;
  barChart($(".ch", host), { bars: [{ label: "Ward roads", value: 9973, color: t.ink }, { label: "Arterial roads", value: 4400, color: t.ink }], unit: "potholes" });
}

function lightingCalc(host, t) {
  host.innerHTML = `<div class="grid-sim"><div><div class="slider"><label><span>Length of unlit street to be lit</span><b><span class="v">50</span> km</b></label><input type="range" min="5" max="500" step="5" value="50"></div>
    <div class="slider"><label><span>Bus stops to be upgraded</span><b><span class="v2">100</span></b></label><input type="range" min="0" max="1000" step="10" value="100"></div></div><div class="out"></div></div>
    <p class="small muted">Note: costs assume one LED pole every 30 m at ₹25,000–40,000 including cabling, and ₹2–5 lakh per bus stop for lighting, a shelter, a help point and cleaning; running costs are about ₹3,000 per pole per year. All costs are indicative. For the likely effect, a randomised experiment in New York found that bright new lighting cut night-time outdoor serious crime by at least 36% (${srcLinks("chalfin_lights_2022")}); permanent street lights may have a smaller effect.</p>`;
  const [a, b] = host.querySelectorAll("input");
  const go = () => { const km = +a.value, n = +b.value; $(".v", host).textContent = km; $(".v2", host).textContent = n; const poles = km * 1000 / 30;
    $(".out", host).innerHTML = `<div class="o"><span>New lamp posts</span><b>${fmt(poles, 0)}</b></div><div class="o"><span>Capital cost</span><b>${inr(poles * 25000 + n * 2e5, true)} – ${inr(poles * 40000 + n * 5e5, true)}</b></div><div class="o"><span>Running cost</span><b>${inr(poles * 3000, true)}</b><em>per year</em></div>`; };
  a.oninput = b.oninput = go; go();
}

async function weatherLive(host, t) {
  host.innerHTML = `<p class="muted">Loading the 7-day forecast for Bengaluru…</p>`;
  const url = "https://api.open-meteo.com/v1/forecast?latitude=12.9716&longitude=77.5946&daily=temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max&timezone=Asia%2FKolkata&forecast_days=7";
  try {
    const d = (await (await fetch(url)).json()).daily;
    host.innerHTML = `<div class="g2"><div class="ch"></div><div class="ch2"></div></div><div class="al"></div><p class="small muted">Forecast: Open-Meteo. Official warnings: <a href="https://mausam.imd.gov.in/bengaluru/" target="_blank">IMD Bengaluru</a>, <a href="https://www.ksndmc.org/" target="_blank">KSNDMC</a>.</p>`;
    lineChart($(".ch", host), { series: [{ name: "Day high °C", points: d.time.map((x, i) => [i + 1, d.temperature_2m_max[i]]), color: "var(--s2)" }, { name: "Night low °C", points: d.time.map((x, i) => [i + 1, d.temperature_2m_min[i]]), color: t.ink }], unit: "°C", yLabel: "°C (day 1 = today)", yMin: 10 });
    barChart($(".ch2", host), { bars: d.time.map((x, i) => ({ label: x.slice(5), value: d.precipitation_sum[i], color: t.ink, note: `${d.precipitation_probability_max[i]}% chance` })), unit: "mm rain", refValue: 64.5, refLabel: "heavy" });
    const al = d.time.flatMap((x, i) => [d.precipitation_sum[i] >= 64.5 ? `<div class="prio high"><b>${x}: heavy rain (${d.precipitation_sum[i]} mm)</b>. Clear drain inlets; avoid underpasses. <a href="#/guide/sponge_neighbourhood">Flood guide</a></div>` : "",
      d.temperature_2m_max[i] >= 35 ? `<div class="prio med"><b>${x}: hot (${d.temperature_2m_max[i]} °C)</b>. Water and shade for outdoor workers. <a href="#/guide/heat_action_cool_roofs">Heat guide</a></div>` : ""]).join("");
    $(".al", host).innerHTML = al || `<p class="small">No heavy rain or heat expected in the next 7 days.</p>`;
  } catch (e) { host.innerHTML = `<p class="muted">The live forecast could not be loaded right now.</p>`; }
}

function budgetCompare(host, t) {
  const L = D.city.budget.lines.filter((l) => l.year === "2026-27" && l.level === "function" && l.body.endsWith("Corporation"));
  const fns = [...new Set(L.map((l) => l.head))];
  host.innerHTML = `<p class="small">Select a spending head to compare the five corporations' budgets for 2026–27.</p><select>${fns.map((f) => `<option ${f === "Public Works" ? "selected" : ""}>${esc(f)}</option>`).join("")}</select><div class="ch" style="margin-top:8px"></div>`;
  const draw = () => { const f = $("select", host).value, rows = L.filter((l) => l.head === f), tot = (b) => L.filter((l) => l.body === b).reduce((s, l) => s + l.amount_crore, 0);
    barChart($(".ch", host), { bars: rows.map((l) => ({ label: l.body.replace(" City Corporation", ""), value: l.amount_crore, color: t.ink, note: `${(100 * l.amount_crore / tot(l.body)).toFixed(1)}% of its budget` })), valueFmt: (v) => inr(v * 1e7, true) }); };
  $("select", host).onchange = draw; draw();
}

function segmentView(host, t) {
  const p = vals("household"), F = D.model_fixtures.factors, base = M.footprint(p, F).kgco2e_month, S = vals("stress");
  const rows = M.waterBillsByGroup(S, p, D.city.hces.fractiles), pc = (x) => `${fmt(x * 100, x < 0.01 ? 2 : 1)}%`;
  const kl = p.water_lpcd * p.household_size * 365 / 12 / 1000;
  host.innerHTML = `<div class="g2"><div><h3>Cost of the same volume of water as a share of household expenditure, by consumption fractile</h3>
      <label class="small">Source of water <select class="wsrc"><option value="tanker_share">Private tanker, normal year</option><option value="drought_share">Private tanker, drought year</option><option value="piped_share">BWSSB piped supply</option></select></label>
      <div class="ch1"></div></div>
    <div><h3>Estimated carbon footprint per person, by consumption group</h3><div class="ch2"></div><p class="small muted">Footprints are scaled by each group's expenditure relative to the average and are therefore approximate.</p></div></div>
    <p class="small">In this comparison every group uses the same ${fmt(p.water_lpcd)} litres per person per day (${fmt(kl, 1)} kL per month for a household of ${fmt(p.household_size, 1)}), so the differences arise only from differences in expenditure. Piped water, including sewerage and meter charges, costs the lowest-spending 5% of residents ${pc(rows[0].piped_share)} of their expenditure and the highest-spending 5% ${pc(rows.at(-1).piped_share)}. The same volume bought from private tankers absorbs ${pc(rows[0].tanker_share)} of the lowest-spending group's expenditure (${pc(rows[0].drought_share)} in a drought year), compared with ${pc(rows.at(-1).tanker_share)} for the highest-spending group. The burden therefore falls most heavily on lower-income households without a piped connection, whereas carbon footprints rise steeply with income.</p>
    <p class="small muted">Source: monthly consumption expenditure per person by fractile from the Household Consumption Expenditure Survey 2023–24, urban Karnataka (${srcLinks("hces_2023_24_report")}). Water prices: ${srcLinks(D.params.stress.piped_rs_kl.source)} (piped, ₹${fmt(S.piped_rs_kl, 1)}/kL all in: 2025 domestic tariff with sewerage and meter charges; apartments pay ₹25–55 per kL, ${srcLinks("bwssb_apartments_2025")}), ${srcLinks(D.params.stress.tanker_rs_kl.source)} (tanker, ₹${fmt(S.tanker_rs_kl)}/kL), ${srcLinks(D.params.stress.tanker_drought_rs_kl.source)} (drought, ₹${fmt(S.tanker_drought_rs_kl)}/kL). Note: household size and daily use are held constant across groups for simplicity, although lower-income households often use less water and have more members.</p>`;
  const draw = () => { const k = $(".wsrc", host).value;
    barChart($(".ch1", host), { bars: rows.map((r, i) => ({ label: `${r.group.replace("-", "–")}%${i === 0 ? " (lowest spending)" : i === rows.length - 1 ? " (highest spending)" : ""}`, value: r[k] * 100, color: k === "piped_share" ? t.ink : "var(--s2)", note: `₹${fmt(r.mpce)} per person per month` })), unit: "% of household expenditure", decimals: 1 }); };
  $(".wsrc", host).onchange = draw; draw();
  barChart($(".ch2", host), { bars: [["Lowest-spending 30%", "low"], ["Middle 50%", "mid"], ["Highest-spending 20%", "high"]].map(([l, s]) => ({ label: l, value: base * p[`seg_${s}_mult`], color: t.ink, note: `${Math.round(p[`seg_${s}_share`] * 100)}% of residents; expenditure ${p[`seg_${s}_mult`]} times the average` })), unit: "kg CO₂e per person per month" });
  waterAccess(host.appendChild(document.createElement("div")), t);
}

// Household water sources in 2018 by consumption quintile (NSS 76th round unit data, tabulated by tools/nss76_water.py).
const WA = [["piped_home_use", "Piped supply as the main source for cooking, washing and bathing"], ["borewell_home_use", "Borewell or well as the main source"],
  ["public_source", "Dependence on a public tap or other public source"], ["bottled_drinking", "Bottled or canned water as the main drinking source"], ["not_enough", "Water not sufficient throughout the year"]];
function waterAccess(host, t) {
  const W = D.city.water_access; if (!W) return;
  host.innerHTML = `<h3>Household water sources by consumption quintile, 2018 (% of residents)</h3>
    <div class="row-f"><select class="wa-k">${WA.map(([k, l]) => `<option value="${k}">${esc(l)}</option>`).join("")}</select>
      <select class="wa-a"><option value="bengaluru_urban">Bengaluru Urban district</option><option value="urban_karnataka">Urban Karnataka</option></select></div>
    <div class="ch3"></div>
    <p class="small">Roughly four in five residents in every quintile received piped water, so a piped connection was not primarily a privilege of higher-income households. The quintiles differ instead in their alternative source. The highest-spending quintile in Bengaluru relied more on borewells, while about one in ten residents of the lowest-spending quintile depended on a public tap. Measures that reduce leakage and improve supply therefore benefit almost every household, measures that protect groundwater matter most to higher-income households on the urban periphery, and public taps and a free first block of consumption matter most to the lowest-spending households.</p>
    <p class="small muted">Source: authors' tabulation of NSS 76th round unit-level data, July–December 2018 (${srcLinks("nss76_dwsh_2018")}). Note: figures are shares of residents, with quintiles ranked separately within each area. Each Bengaluru quintile contains between 99 and 292 sampled households, so differences of less than about eight percentage points are not statistically reliable. The data predate the extension of Cauvery Stage V supply to the 110 villages in 2024.</p>`;
  const draw = () => { const k = $(".wa-k", host).value, A = W[$(".wa-a", host).value];
    barChart($(".ch3", host), { bars: [...A.fifths.map((f, i) => ({ label: `${f.group.replace("Fifth", "Quintile")}${i === 0 ? " (lowest spending)" : i === 4 ? " (highest spending)" : ""}`, value: f[k] * 100, color: t.ink,
      note: `about ₹${fmt(f.mpce)} per person per month (2018); ${f.n} households sampled` })), { label: "All residents", value: A.all[k] * 100, color: "var(--text-2)" }], unit: "% of residents", decimals: 0 }); };
  host.querySelectorAll("select").forEach((x) => (x.onchange = draw)); draw();
}

const MAPLAYER = {
  traffic: { label: "Share of residents within 500 m of a frequent bus stop", v: (w) => w.covf100, f: pct },
  roads: { label: "Share of residents within 500 m of any bus stop", v: (w) => w.cov500, f: pct },
  underserved: { label: "Share of residents belonging to Scheduled Castes or Scheduled Tribes (Census)", v: (w) => w.scst, f: pct },
  water: { label: "Estimated water demand (MLD)", v: (w) => M.wardWater(w, { growth: D.growth }).demandMld, f: (x) => fmt(x, 1) },
  waste: { label: "Estimated waste generated (tonnes per day)", v: (w) => M.wardWaste(w, { growth: D.growth, kgpc: D.params.waste.generation_kg_pc.value }).tpd, f: (x) => fmt(x, 1) },
  flooding: { label: "Flood-prone locations in the ward", v: (w) => floodCount(w), f: (x) => fmt(x, 0) },
  greening: { label: "Population density (people per km²)", v: (w) => w.density, f: (x) => fmt(x) },
  animals: { label: "Estimated number of street dogs", v: (w) => M.wardDogs(w).dogs, f: (x) => fmt(x, 0) },
};
function topicMap(host, id, card) {
  const L = MAPLAYER[id]; if (!L) return; card.hidden = false;
  wardMap(host, D.wards, { value: L.v, fmt: L.f, label: L.label, points: id === "flooding" ? D.layers.flood_points.rows.map(([lon, lat, sev, name]) => [lon, lat, sev === "severe" ? 3 : 1, 0, name]) : null,
    pointValue: (p) => p[2], pointLabel: (p) => `${esc(p[4])}: ${p[2] === 3 ? "severely" : "moderately"} flood-prone`, onClick: (w) => (location.hash = `#/ward/${w.no}`) });
  host.insertAdjacentHTML("beforeend", `<p class="small muted">Select a ward to open its page and build a plan. The map uses the 2012 boundaries of 198 wards and ward populations from the 2001 Census, and it will be replaced by the 2025 map of 369 wards.</p>`);
}

// Two-column flow picture: sources → city, for a model from elsewhere and for Bengaluru today.
function tapsDiagram(d, t) {
  const W = 760, rowH = 46, H = 40 + rowH * d.flows.length, cx = 680, cy = H / 2;
  const col = (x, rows, title, city, wide) => rows.map(([n, s, w], i) => { const y = 30 + i * rowH;
    return `<rect x="${x}" y="${y}" width="330" height="36" rx="8" class="dg-box"/><text x="${x + 10}" y="${y + 15}" class="dg-t">${esc(n)}</text><text x="${x + 10}" y="${y + 29}" class="dg-s">${esc(s.slice(0, 56))}</text>
      <path d="M${x + 330},${y + 18} C${x + 380},${y + 18} ${cx - 90},${cy} ${cx - 52},${cy}" class="dg-f" style="stroke-width:${wide ? 3 + 18 * (w || 0.2) : 4}"/>`; }).join("") +
    `<circle cx="${cx}" cy="${cy}" r="50" class="dg-c"/><text x="${cx}" y="${cy - 2}" text-anchor="middle" class="dg-t">${esc(city)}</text><text x="${cx}" y="${cy + 14}" text-anchor="middle" class="dg-s">${esc(title)}</text>`;
  const svg = (rows, title, city, wide) => `<svg viewBox="0 0 ${W} ${H}" class="diagram" style="${tstyle(d.topic)}" role="img" aria-label="${esc(city)} water sources">${col(20, rows, title, city, wide)}</svg>`;
  return `<div class="g2"><div><h3>${esc(d.title)}</h3>${svg(d.flows, d.flows.length + " sources", d.city || "Singapore", true)}<p class="small muted">Line width: rough share of supply (to verify).</p></div><div><h3>Bengaluru today</h3>${svg(d.bengaluru, "sources today", "Bengaluru", false)}</div></div>`;
}
