import * as M from "./models.js";
import { lineChart, barChart, statTiles, fmt, SERIES } from "./charts.js";
import { wardMap } from "./map.js";

const REPO = "https://github.com/lipikamallikarjuna/FEW-NexusModelBengaluru";
const D = {};
const $ = (s, r = document) => r.querySelector(s);
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const node = (html) => { const t = document.createElement("template"); t.innerHTML = html.trim(); return t.content.firstElementChild; };
const issueURL = (tpl, title) => `${REPO}/issues/new?template=${tpl}&title=${encodeURIComponent(title)}`;
const pct = (v, d = 0) => v == null ? "–" : (100 * v).toFixed(d) + "%";
const statusChip = (s) => `<span class="status ${esc(s)}">${esc(String(s).replace(/_/g, " "))}</span>`;

// ---------------------------------------------------------------- topics
const TOPICS = [
  { id: "water", name: "Water", blurb: "Supply, leakage, wastewater reuse, rainwater harvesting, quality" },
  { id: "flooding", name: "Flooding", blurb: "Storm drains, valleys, lakes, sponge measures" },
  { id: "food", name: "Food & farms", blurb: "Diets, food security, canteens, urban farming" },
  { id: "power", name: "Energy", blurb: "Grid, demand, rooftop solar, efficiency" },
  { id: "traffic", name: "Traffic", blurb: "Buses, metro, signals, pricing, access" },
  { id: "roads", name: "Roads", blurb: "Footpaths, potholes, white-topping, tunnels" },
  { id: "waste", name: "Waste", blurb: "Segregation, processing, landfills, biogas" },
  { id: "animals", name: "Animals", blurb: "Street dogs, cattle, rabies, welfare" },
  { id: "underserved", name: "Underserved communities", blurb: "Livelihoods, access to services, welfare" },
  { id: "greening", name: "Trees & heat", blurb: "Tree cover, heat, cool roofs" },
  { id: "buildings", name: "Buildings", blurb: "Design standards, passive cooling, solar, RWH" },
  { id: "weather", name: "Weather", blurb: "Forecast, alerts, rainfall, climate" },
  { id: "budget", name: "Budget", blurb: "Five corporations, spending vs budget" },
];
const SIMS = {
  water: { module: "water", sliders: ["demand_cut_pct", "reuse_pct", "nrw_pct", "rwh_mld", "stage5_uptake_pct", "demand_growth_pct", "stage6_on"],
    outputs: [{ k: "supply_gap_mld", l: "Groundwater overdraft", u: "MLD", better: "low" }, { k: "groundwater_mld", l: "Groundwater pumped", u: "MLD", better: "low" },
      { k: "demand_mld", l: "Demand", u: "MLD", better: "low" }, { k: "energy_gwh", l: "Energy to supply water", u: "GWh/yr", better: "low" }] },
  waste: { module: "waste", sliders: ["segregation_pct", "wet_processed_pct", "dry_recovery_pct", "biomining_mt_per_yr", "generation_kg_pc"],
    outputs: [{ k: "landfilled_tpd", l: "Landfilled per day", u: "t/day", better: "low" }, { k: "legacy_waste_mt", l: "Old dumps left", u: "million t", better: "low" },
      { k: "landfill_ch4_kt", l: "Landfill methane", u: "kt/yr", better: "low" }, { k: "processed_pct", l: "Waste processed", u: "%", better: "high" }] },
  traffic: { module: "traffic", sliders: ["pt_share_pct", "pricing_reduction_pct", "vehicle_growth_pct", "capacity_growth_pct"],
    outputs: [{ k: "peak_speed_kmh", l: "Peak-hour speed", u: "km/h", better: "high" }, { k: "suppressed_peak_trips_pct", l: "Peak trips that cannot fit", u: "%", better: "low" }],
    warn: { capacity_growth_pct: "Road widening: the model does not represent induced demand, so it overstates the benefit." } },
  animals: { module: "dogs", sliders: ["sterilisations_per_yr", "vaccination_pct", "waste_food_cut_pct", "inflow_per_yr"],
    outputs: [{ k: "dog_population", l: "Street dogs", u: "dogs", better: "low" }, { k: "sterilised_pct", l: "Sterilised", u: "%", better: "high" }, { k: "bites_per_yr", l: "Bites (model)", u: "per year", better: "low" }] },
};

// ---------------------------------------------------------------- data
async function load() {
  const files = ["wards", "constituencies", "stops", "content", "params", "sensitivity", "trends", "city", "model_fixtures"];
  const res = await Promise.all(files.map((f) => fetch(`data/${f}.json`).then((r) => r.json())));
  files.forEach((f, i) => (D[f] = res[i]));
  D.byIssue = Object.fromEntries(D.content.issues.map((b) => [b.id, b]));
  D.pb = Object.fromEntries(D.content.playbooks.map((p) => [p.id, p]));
  D.tr = Object.fromEntries(D.content.traditions.map((t) => [t.id, t]));
  D.cs = Object.fromEntries(D.content.cases.map((c) => [c.id, c]));
  D.pop2011 = D.wards.reduce((s, w) => s + w.pop, 0);
  D.growth = D.params.waste.population_m.value * 1e6 / D.pop2011;   // city-wide growth since 2011, applied evenly (periphery grew faster)
  D.city = { ...D.city, cov500: D.params.access.pop_within_500m_any_stop.value, covf100: D.params.access.pop_within_500m_frequent_stop.value,
    scst: D.wards.reduce((s, w) => s + w.sc + w.st, 0) / D.pop2011, density: D.pop2011 / D.wards.reduce((s, w) => s + w.area, 0) };
}
const vals = (m) => Object.fromEntries(Object.entries(D.params[m]).map(([k, v]) => [k, v.value]));

// ---------------------------------------------------------------- shared pieces
function sliderBlock(host, module, ids, state, onChange, warn = {}) {
  ids.forEach((id) => {
    const p = D.params[module][id]; if (!p) return;
    const isFlag = p.unit === "flag" || p.low == null;
    const wrap = node(`<div class="slider"></div>`);
    if (isFlag) {
      wrap.innerHTML = `<label><span>${esc(p.label)}</span><input type="checkbox" ${state[id] ? "checked" : ""}></label><div class="meta"><span class="kind ${p.kind}">${p.kind === "lever" ? "choice" : p.kind === "both" ? "choice + fact" : "fact"}</span> ${esc(p.status)}</div>`;
      wrap.querySelector("input").addEventListener("change", (e) => { state[id] = e.target.checked ? 1 : 0; onChange(); });
    } else {
      const step = (p.high - p.low) / 100;
      wrap.innerHTML = `<label><span>${esc(p.label)}</span><b><span class="v">${fmt(state[id])}</span> ${esc(p.unit)}</b></label>
        <input type="range" min="${p.low}" max="${p.high}" step="${step}" value="${state[id]}" aria-label="${esc(p.label)}">
        <div class="meta"><span class="kind ${p.kind}">${p.kind === "lever" ? "choice" : p.kind === "both" ? "choice + fact" : "fact"}</span> today ${fmt(p.value)} · ${esc(p.status)}${warn[id] ? `<br><span style="color:var(--critical)">${esc(warn[id])}</span>` : ""}</div>`;
      wrap.querySelector("input").addEventListener("input", (e) => { state[id] = +e.target.value; wrap.querySelector(".v").textContent = fmt(state[id]); onChange(); });
    }
    host.appendChild(wrap);
  });
}
const MODELS = { water: M.water, waste: M.waste, traffic: M.traffic, dogs: M.dogs };

function simulator(host, cfg, pastFor) {
  const base = vals(cfg.module), state = { ...base };
  host.innerHTML = `<div class="grid-sim"><div><h3>Choose</h3><p class="small muted">Green tags are choices someone can make; purple are facts about today we are unsure of. Ranges are what the simulator tested.</p><div class="sl"></div><button class="reset">Reset to today</button></div>
    <div><div class="out"></div><div class="tabs"></div><div class="ch"></div><p class="small muted">Dashed: if nothing changes. Solid: your choices. Model: <code>${cfg.module}</code> (checked against the Python model).</p></div></div>`;
  let current = cfg.outputs[0].k;
  const tabs = $(".tabs", host);
  cfg.outputs.forEach((o) => { const b = node(`<button>${esc(o.l)}</button>`); b.onclick = () => { current = o.k; draw(); }; tabs.appendChild(b); });
  const draw = () => {
    const A = MODELS[cfg.module](base), B = MODELS[cfg.module](state);
    [...tabs.children].forEach((b, i) => b.classList.toggle("on", cfg.outputs[i].k === current));
    const o = cfg.outputs.find((x) => x.k === current);
    const series = [{ name: "If nothing changes", points: A.map((r) => [r.year, r[o.k]]), dashed: true, color: "var(--text-2)" }, { name: "Your choices", points: B.map((r) => [r.year, r[o.k]]), color: "var(--s1)" }];
    const past = pastFor && pastFor(o.k); if (past) series.push({ name: past.name, points: past.points, dots: true, dotsOnly: true, color: "var(--s2)" });
    lineChart($(".ch", host), { series, unit: o.u, yLabel: `${o.l} (${o.u})`, markerX: 2026, markerLabel: "today" });
    $(".out", host).innerHTML = cfg.outputs.map((x) => { const a = A.find((r) => r.year === 2035)[x.k], b = B.find((r) => r.year === 2035)[x.k];
      const d = b - a, good = x.better === "low" ? d < -1e-9 : d > 1e-9, bad = x.better === "low" ? d > 1e-9 : d < -1e-9;
      return `<div><span class="small muted">${esc(x.l)}, 2035</span><b>${fmt(b)} <span class="small">${esc(x.u)}</span></b><span class="small delta ${good ? "good" : bad ? "bad" : ""}">${Math.abs(d) < 1e-9 ? "same as no change" : (d > 0 ? "+" : "") + fmt(d) + " vs no change"}</span></div>`; }).join("");
  };
  sliderBlock($(".sl", host), cfg.module, cfg.sliders, state, draw, cfg.warn);
  $(".reset", host).onclick = () => { Object.assign(state, base); host.innerHTML = ""; simulator(host, cfg, pastFor); };
  draw();
}

function sensitivityChart(host, module) {
  const s = D.sensitivity[module]; if (!s) { host.innerHTML = `<p class="muted">No model yet for this topic.</p>`; return; }
  const top = s.ranking.slice(0, 8);
  host.innerHTML = `<p class="small muted">${esc(s.metric)}: how much of the spread in results each input explains (Sobol total index). Green = a choice; purple = a fact to pin down with data.</p><div class="c"></div>`;
  barChart($(".c", host), { bars: top.map((r) => ({ label: r.label, value: r.ST, color: r.kind === "lever" ? "var(--s3)" : r.kind === "both" ? "var(--s1)" : "var(--s4)", note: `${r.kind}; today ${fmt(r.value)} (${r.status}); tested ${fmt(r.low)}–${fmt(r.high)}` })), max: 1, valueFmt: (v) => Math.round(v * 100) + "%" });
}

const evLink = (id) => { const e = D.content.evidence[id]; return e ? (e.url ? `<a href="${esc(e.url)}" target="_blank" rel="noopener">${esc(e.title)}</a>` : esc(e.title)) : esc(id); };
function factsList(b) { return `<ul>${b.issue.facts.map((f) => `<li>${esc(f.text)} <span class="small muted">— ${f.source.split(";").map((s) => evLink(s.trim())).join("; ")}</span></li>`).join("")}</ul>`; }
function projectsList(b) {
  if (!b.projects_now.length) return `<p class="muted">No current projects recorded yet. <a href="${issueURL("4_project_update.yml", "Project: ")}" target="_blank">Add one</a>.</p>`;
  return `<div class="list">${b.projects_now.map((p) => `<div class="item"><h4>${esc(p.name)} ${statusChip(p.status)}</h4><p class="small muted">${esc(p.agency)}${p.cost_crore ? ` · Rs ${fmt(p.cost_crore)} crore` : ""}${p.end_year ? ` · due ${p.end_year}` : ""} · as of ${esc(p.as_of)}</p><p>${esc(p.progress)}</p>${p.concerns.length ? `<p class="small"><b>Concerns:</b> ${esc(p.concerns.join("; "))}</p>` : ""}<p class="small">${p.sources.map((u, i) => `<a href="${esc(u)}" target="_blank" rel="noopener">source ${i + 1}</a>`).join(" · ")} · <a href="${issueURL("4_project_update.yml", "Update: " + p.name)}" target="_blank">update this</a></p></div>`).join("")}</div>`;
}
function casesList(rows, empty) {
  if (!rows.length) return `<p class="muted">${empty}</p>`;
  return `<div class="list">${rows.map((c) => `<div class="item"><h4>${esc(c.title)} <span class="small muted">${esc(c.place)}</span> ${statusChip(c.status)}</h4><p class="small">Transfer score ${c.promise ?? "–"}${c.missing_here?.length ? ` · missing in Bengaluru: ${esc(c.missing_here.join(", "))}` : ""}</p>${c.lesson ? `<p>${esc(c.lesson)}</p>` : ""}</div>`).join("")}</div>`;
}
const SCALES = { household: "Home", building: "Building", apartment: "Apartment", campus: "Campus", ward: "Ward", city: "City", region: "Region", state: "State" };
function guidesByLevel(ids) {
  const groups = { Home: [], "Building & apartment": [], Ward: [], "City & state": [] };
  ids.forEach((id) => { const p = D.pb[id]; if (!p) return; const s = new Set(p.scale);
    if (s.has("household")) groups.Home.push(p); if (s.has("building") || s.has("apartment") || s.has("campus")) groups["Building & apartment"].push(p);
    if (s.has("ward")) groups.Ward.push(p); if (s.has("city") || s.has("state") || s.has("region")) groups["City & state"].push(p); });
  return Object.entries(groups).filter(([, v]) => v.length).map(([k, v]) => `<h3 style="margin-top:12px">${k}</h3><div class="list">${v.map((p) => `<div class="item"><h4><a href="#/guide/${p.id}">${esc(p.title)}</a></h4><p class="small muted">${esc(p.problem)}</p><p class="small">${p.steps.length} steps · ${esc(p.actors.slice(0, 3).join(", "))}${p.cost ? " · " + esc(p.cost) : ""}</p></div>`).join("")}</div>`).join("");
}
function traditionsList(ids) {
  if (!ids.length) return `<p class="muted">None recorded yet. <a href="${issueURL("3_traditional_practice.yml", "Practice: ")}" target="_blank">Add a practice</a>.</p>`;
  return `<div class="list">${ids.map((i) => D.tr[i]).filter(Boolean).map((t) => `<details class="item"><summary>${esc(t.name)} <span class="small muted">${esc(t.region)}</span> ${statusChip(t.status)} ${t.verification === "verified" ? "" : statusChip("to_verify")}</summary><p>${esc(t.how_it_works)}</p>${t.why_declined ? `<p class="small"><b>Why it declined:</b> ${esc(t.why_declined)}</p>` : ""}${t.modern_adaptation ? `<p class="small"><b>Today:</b> ${esc(t.modern_adaptation)}</p>` : ""}${t.bengaluru_relevance ? `<p class="small"><b>For Bengaluru:</b> ${esc(t.bengaluru_relevance)}</p>` : ""}${t.cautions ? `<p class="small" style="color:var(--critical)"><b>Caution:</b> ${esc(t.cautions)}</p>` : ""}${t.sources.length ? `<p class="small">${t.sources.map((u, k) => `<a href="${esc(u)}" target="_blank" rel="noopener">source ${k + 1}</a>`).join(" · ")}</p>` : ""}</details>`).join("")}</div>`;
}
function spendBlock(host, b) {
  const rows = b.now.spend_2026_27.filter((r) => r.body.endsWith("Corporation") && r.crore);
  host.innerHTML = `<p class="small muted">${esc(b.now.budget_note || "")}</p>${rows.length ? `<h3>2026-27 budget estimates (Rs crore)</h3>` : ""}<div class="c1"></div>${rows.some((r) => r.shared) ? `<p class="small muted">Includes functions shared with other issues: ${esc([...new Set(rows.flatMap((r) => r.shared))].join(", "))}.</p>` : ""}<div class="c2"></div>`;
  if (rows.length) barChart($(".c1", host), { bars: rows.map((r) => ({ label: r.body.replace(" City Corporation", ""), value: r.crore, note: `${r.share_pct}% of its 2026-27 budget` })), unit: "Rs crore" });
  const v = b.now.budget_vs_actual_2023_24;
  if (v.length) { $(".c2", host).innerHTML = `<h3 style="margin-top:12px">Budgeted vs actually spent, BBMP 2023-24</h3><div></div>`;
    barChart($(".c2 div", host), { bars: v.map((x) => ({ label: x.function, value: x.variance_pct, color: x.variance_pct < 0 ? "var(--s2)" : "var(--s1)", note: `budget Rs ${fmt(x.budget_crore)} cr, spent Rs ${fmt(x.actual_crore)} cr` })), unit: "% difference", valueFmt: (x) => (x > 0 ? "+" : "") + x.toFixed(0) + "%" }); }
}

// ---------------------------------------------------------------- pages
function setNav(key) { document.querySelectorAll("nav a").forEach((a) => a.classList.toggle("on", a.dataset.nav === key)); }
function topicNav() { $("#topicnav").innerHTML = TOPICS.map((t) => `<a href="#/topic/${t.id}" data-nav="topic-${t.id}">${t.name}</a>`).join(""); }
const banner = `<div class="banner">Numbers carry their source; anything marked <b>to verify</b> is still being checked. <a href="${REPO}/issues/new/choose" target="_blank">Suggest a change</a>.</div>`;

function pageHome(app) {
  setNav("");
  const dogs = D.city.dog_zones.find((z) => z.zone === "TOTAL");
  app.innerHTML = `${banner}<h1>Bengaluru: problems, what is being done, and what could work</h1>
    <p class="muted">An open simulator of the city: data, current projects, cases from around the world, step-by-step solutions and simulators you can play with, from the whole city down to a ward, a bus stop and a home.</p>
    <div class="tl"></div><h2>Start with a level</h2><div class="choice">
      <a href="#/city"><b>City</b><span>All issues and city-wide simulators</span></a>
      <a href="#/constituencies"><b>Constituencies (MLA areas)</b><span>28 assembly constituencies</span></a>
      <a href="#/wards"><b>Wards</b><span>198 wards on a map; pick one</span></a>
      <a href="#/streets"><b>Streets &amp; bus stops</b><span>4,655 stops and their service</span></a>
      <a href="#/household"><b>Your home</b><span>Footprint and what you can do</span></a>
      <a href="#/combine"><b>Combine</b><span>Choices across water, waste, traffic, animals</span></a></div>
    <h2 style="margin-top:20px">Or start with a topic</h2><div class="choice">${TOPICS.map((t) => `<a href="#/topic/${t.id}"><b>${t.name}</b><span>${t.blurb}</span></a>`).join("")}</div>`;
  statTiles($(".tl", app), [
    { value: "Rs 20,217 cr", label: "Five corporations' 2026-27 budgets", note: "plus Rs 1,768 cr for the GBA itself" },
    { value: pct(D.city.covf100), label: "Residents within 500 m of a frequent bus stop", note: `${pct(D.city.cov500)} near any stop` },
    { value: fmt(dogs.dogs), label: "Street dogs counted (2023)", note: `${dogs.neutered_pct}% neutered` },
    { value: "26.5%", label: "Water lost or unbilled (BWSSB)", note: "down from earlier higher levels" },
    { value: "−21%", label: "BBMP spending vs budget, 2023-24", note: "social welfare −81%" },
    { value: `${D.content.cases.length}`, label: "Cases from around the world", note: `${D.content.playbooks.length} step-by-step guides` }]);
}

function pageTopic(app, id) {
  setNav("topic-" + id);
  const t = TOPICS.find((x) => x.id === id), b = D.byIssue[id]; if (!b) return pageHome(app);
  app.innerHTML = `${banner}<div class="crumbs"><a href="#/">Home</a> › Topics › ${t.name}</div><h1>${esc(b.title)}</h1><p class="muted">${t.blurb}</p>
    <div class="card"><h2>The issue in Bengaluru</h2>${factsList(b)}</div>
    <div class="card trends"><h2>Past trends</h2><div class="tc"></div></div>
    <div class="card sim"><h2>Simulate the future</h2><div class="sc"></div></div>
    <div class="card mapc" hidden><h2>By ward</h2><div class="mc"></div></div>
    <div class="grid2"><div class="card"><h2>What Bengaluru is doing now</h2>${projectsList(b)}</div><div class="card"><h2>Money</h2><div class="sp"></div></div></div>
    <div class="card"><h2>Solutions, step by step, by who can act</h2>${guidesByLevel(b.playbooks) || `<p class="muted">No guides yet.</p>`}<p class="small" style="margin-top:10px"><a href="${issueURL("2_improve_playbook.yml", "Guide for " + t.name + ": ")}" target="_blank">Suggest or improve a guide</a></p></div>
    <div class="grid2"><div class="card"><h2>What worked elsewhere</h2>${casesList(b.elsewhere.transferable.slice(0, 6), "No cases yet.")}</div>
      <div class="card"><h2>What failed (avoid)</h2>${casesList(b.elsewhere.failures, "No failed cases with this as the main topic yet — worth adding.")}<p class="small"><a href="${issueURL("1_solution_or_case.yml", "Case (" + t.name + "): ")}" target="_blank">Add a case</a></p></div></div>
    <div class="card"><h2>Traditional practices to learn from</h2>${traditionsList(b.traditions)}</div>
    <div class="card"><h2>How sure we are</h2><div class="sens"></div>${b.trust.parameters ? `<p class="small muted">${b.trust.sourced_or_derived} of ${b.trust.parameters} model inputs are sourced or derived from data.</p>` : ""}</div>`;
  spendBlock($(".sp", app), b);
  const modMap = { water: "water", waste: "waste", traffic: "traffic", animals: "dogs", flooding: "flood", food: "household_food", power: "power" };
  sensitivityChart($(".sens", app), modMap[id]);
  topicTrends($(".tc", app), id, $(".trends", app));
  topicSim($(".sc", app), id, $(".sim", app));
  topicMap($(".mc", app), id, $(".mapc", app));
}

function topicTrends(host, id, card) {
  const T = D.trends, C = D.city;
  const add = (title, fn) => { const d = node(`<div style="margin-bottom:14px"><h3>${esc(title)}</h3><div></div></div>`); host.appendChild(d); fn(d.lastElementChild); };
  const src = (s) => `<p class="small muted">Source: ${evLink(s)}</p>`;
  if (id === "animals") { add("Street dogs counted and share neutered", (h) => { barChart(h, { bars: T.dogs.points.map((p) => ({ label: `${p.year} survey`, value: p.value, note: `${p.neutered}% neutered` })), unit: "dogs" }); h.insertAdjacentHTML("beforeend", src(T.dogs.source)); });
    add("Neutered share by zone, 2023", (h) => { barChart(h, { bars: C.dog_zones.filter((z) => z.zone !== "TOTAL").sort((a, b) => a.neutered_pct - b.neutered_pct).map((z) => ({ label: z.zone, value: z.neutered_pct, color: z.neutered_pct < 70 ? "var(--s2)" : "var(--s1)", note: `${fmt(z.dogs)} dogs, ${fmt(z.dogs_per_km2)} per km²` })), unit: "%", max: 100, refValue: 70, refLabel: "70% target" }); h.insertAdjacentHTML("beforeend", src("bbmp_dog_survey_report_2023")); }); }
  else if (id === "traffic") { add("BMTC passengers per day (lakh)", (h) => { lineChart(h, { series: [{ name: "Passengers", points: T.bmtc.points.map((p) => [p.year, p.value]), dots: true }], unit: "lakh/day", yLabel: "lakh per day" }); h.insertAdjacentHTML("beforeend", `<p class="small muted">${esc(T.bmtc.note)}</p>` + src(T.bmtc.source)); });
    add("Mode share of motorised peak trips", (h) => { lineChart(h, { series: Object.entries(T.mode_share.series).map(([k, v]) => ({ name: k, points: v, dots: true })), unit: "%", yLabel: "% of trips", markerX: 2026, markerLabel: "today" }); h.insertAdjacentHTML("beforeend", `<p class="small muted">${esc(T.mode_share.note)}</p>` + src(T.mode_share.source)); }); }
  else if (id === "water") { add("Cauvery supply (MLD)", (h) => { lineChart(h, { series: [{ name: "Supply", points: T.water_supply.points.map((p) => [p.year, p.value]), dots: true }], unit: "MLD", yLabel: "MLD" }); h.insertAdjacentHTML("beforeend", `<p class="small muted">${esc(T.water_supply.note)}</p>` + src(T.water_supply.source)); }); }
  else if (id === "budget") { add("BBMP payments by year and budget type", (h) => { barChart(h, { bars: T.bbmp_budget.points.map((p) => ({ label: p.label, value: p.value })), unit: "Rs crore" }); h.insertAdjacentHTML("beforeend", `<p class="small muted">BE = budget estimate; years without a label are actual accounts.</p>` + src(T.bbmp_budget.source)); }); }
  else if (id === "underserved" || id === "food") { const hc = C.hces;
    add("Monthly spending per person, urban Karnataka, by spending group (2023-24)", (h) => { barChart(h, { bars: hc.fractiles.map((f) => ({ label: `${f.range}% of people`, value: f.mpce })), unit: "Rs per person per month", refValue: hc.mpce.without_imputation, refLabel: "average" }); h.insertAdjacentHTML("beforeend", src("hces_2023_24_report")); });
    if (id === "food") add("Food spending per person per month, urban Karnataka", (h) => { const cats = Object.entries(hc.categories_rs_per_person_month).slice(0, 13); barChart(h, { bars: cats.sort((a, b) => b[1] - a[1]).map(([k, v]) => ({ label: k, value: v })), unit: "Rs" }); h.insertAdjacentHTML("beforeend", src("hces_2023_24_report")); }); }
  else if (id === "power") { const s = C.sldc; add(`Karnataka supply at ${s.time.slice(11, 16)} on ${s.time.slice(0, 10)} (MW)`, (h) => { barChart(h, { bars: Object.entries(s.supply_mw).sort((a, b) => b[1] - a[1]).map(([k, v]) => ({ label: k.replace(/_/g, " "), value: v })), unit: "MW" }); h.insertAdjacentHTML("beforeend", `<p class="small muted">One snapshot; daily load curves are on the data list.</p>` + src(s.source)); }); }
  else if (id === "weather") { const r = C.rain; add(`Karnataka districts by rainfall, ${r.period}`, (h) => { barChart(h, { bars: [["Large deficient", r.large_deficient], ["Deficient", r.deficient], ["Normal", r.normal], ["Excess", r.excess + r.large_excess]].map(([k, v]) => ({ label: k, value: v, color: k.includes("eficient") ? "var(--s2)" : "var(--s1)" })), unit: "districts" }); h.insertAdjacentHTML("beforeend", src(r.source)); }); }
  else if (id === "greening") { add("Tree cover", (h) => { h.innerHTML = `<p>Tree cover is about <b>14.7%</b> of the city, concentrated in a few parks and reserves; about <b>19,000 trees</b> were felled for projects in 2023-26.</p>` + src("dh_biodiversity_tree_cover") + src("dh_trees_axed_2026"); }); }
  if (!host.children.length) card.hidden = true;
}

function topicSim(host, id, card) {
  if (SIMS[id]) { const past = id === "animals" ? (k) => k === "dog_population" ? { name: "Counted (survey)", points: D.trends.dogs.points.map((p) => [p.year, p.value]) } : k === "sterilised_pct" ? { name: "Counted (survey)", points: D.trends.dogs.points.map((p) => [p.year, p.neutered]) } : null : null;
    return simulator(host, SIMS[id], past); }
  if (id === "flooding") return floodSim(host);
  if (id === "food") return foodSim(host);
  if (id === "power" || id === "buildings") return buildingSim(host, id);
  if (id === "weather") return weatherLive(host);
  if (id === "budget") return budgetCompare(host);
  if (id === "underserved") return segmentView(host);
  card.querySelector("h2").textContent = "Simulate the future"; host.innerHTML = `<p class="muted">No simulator for this topic yet. The guides below give the steps; ward-level data for this topic is on the data list.</p>`;
}

function floodSim(host) {
  const base = vals("flood"), st = { ...base }, V = D.model_fixtures.flood_valleys;
  host.innerHTML = `<div class="grid-sim"><div><h3>Choose</h3><div class="sl"></div></div><div><div class="ch"></div><p class="small muted">Peak storm flow divided by drain capacity for each valley in a design storm (rational method; a screening model, not SWMM). Above 100% the drains overflow. Valley sizes and capacities are placeholders until storm-drain data are loaded.</p></div></div>`;
  const draw = () => { const r = M.flood(st, V), r0 = M.flood(base, V);
    barChart($(".ch", host), { bars: Object.entries(r).map(([v, o]) => ({ label: v.replace(/_/g, " "), value: o.overflow_ratio * 100, color: o.floods ? "var(--s2)" : "var(--s1)", note: `peak ${fmt(o.peak_m3s)} m³/s vs capacity ${fmt(o.capacity_m3s)} m³/s; no change: ${fmt(r0[v].overflow_ratio * 100)}%` })), unit: "% of drain capacity", refValue: 100, refLabel: "capacity", valueFmt: (x) => x.toFixed(0) + "%" }); };
  sliderBlock($(".sl", host), "flood", ["design_intensity_mm_h", "rwh_capture_share", "imperv_reduction", "drain_capacity_gain"], st, draw); draw();
}

function foodSim(host) {
  const base = vals("household"), st = { ...base }, F = D.model_fixtures.factors;
  host.innerHTML = `<div class="grid-sim"><div><h3>One person's monthly diet</h3><div class="sl"></div></div><div><div class="out"></div><div class="ch"></div><p class="small muted">Climate footprint of food only (farm-gate factors for India × post-farm uplift). It does not measure nutrition, affordability or access. Defaults: urban Karnataka cereals from HCES 2023-24; other items are assumptions.</p></div></div>`;
  const items = { rice_kg: "f_rice", wheat_kg: "f_wheat", other_cereals_kg: "f_other_cereals", pulses_kg: "f_pulses", vegetables_kg: "f_vegetables", fruit_kg: "f_fruit", milk_kg: "f_milk", chicken_kg: "f_chicken", mutton_kg: "f_mutton", eggs_kg: "f_eggs", oil_kg: "f_oil" };
  const draw = () => { const a = M.footprint(base, F).by_domain.food, b = M.footprint(st, F).by_domain.food;
    $(".out", host).innerHTML = `<div><span class="small muted">Food footprint</span><b>${fmt(b)} <span class="small">kg CO₂e/month</span></b><span class="small delta ${b < a ? "good" : b > a ? "bad" : ""}">${fmt(b - a)} vs today's default</span></div>`;
    const k = F.f_postfarm_uplift * (1 - F.f_transport_share * st.local_share) * 0.9 / (1 - st.food_waste_pct / 100);
    barChart($(".ch", host), { bars: Object.entries(items).map(([p, f]) => ({ label: D.params.household[p].label.replace(" per person per month", ""), value: st[p] * F[f] * k })).sort((x, y) => y.value - x.value), unit: "kg CO₂e/month" }); };
  sliderBlock($(".sl", host), "household", ["rice_kg", "other_cereals_kg", "milk_kg", "chicken_kg", "mutton_kg", "pulses_kg", "food_waste_pct", "local_share"], st, draw); draw();
}

function buildingSim(host, id) {
  host.innerHTML = `<div class="grid2"><div><h3>Rooftop solar</h3><div class="slider"><label><span>System size</span><b><span class="kw">3</span> kW</b></label><input type="range" min="0.5" max="10" step="0.5" value="3"></div><div class="o1 out"></div><p class="small muted">Yield 4.2 kWh per kW per day (assumption, to verify for Bengaluru); grid factor 0.678 kg CO₂/kWh (CEA v22); PM Surya Ghar subsidy as published. About 8–10 m² of shade-free roof per kW.</p></div>
    <div><h3>Rainwater from your roof</h3><div class="slider"><label><span>Roof area</span><b><span class="ra">100</span> m²</b></label><input type="range" min="20" max="2000" step="10" value="100"></div><div class="o2 out"></div><p class="small muted">Litres a year = roof m² × ${M.RAIN_MM} mm × 0.8 runoff (RCC roof). City average rainfall used in the guide (to verify against IMD normals).</p></div></div>`;
  const [s1, s2] = host.querySelectorAll("input[type=range]");
  const d1 = () => { const kw = +s1.value, r = M.rooftopSolar(kw); $(".kw", host).textContent = kw; $(".o1", host).innerHTML = `<div><span class="small muted">Electricity</span><b>${fmt(r.kwhMonth)} kWh/month</b></div><div><span class="small muted">CO₂ avoided</span><b>${fmt(r.co2Month)} kg/month</b></div><div><span class="small muted">Subsidy</span><b>Rs ${fmt(r.subsidy)}</b></div>`; };
  const d2 = () => { const a = +s2.value, l = a * M.RAIN_MM * 0.8; $(".ra", host).textContent = a; $(".o2", host).innerHTML = `<div><span class="small muted">Rain collected</span><b>${fmt(l / 1000)} m³/year</b></div><div><span class="small muted">Tanker loads (6,000 L)</span><b>${fmt(l / 6000)}</b></div><div><span class="small muted">Days of water for 4 people at 135 L</span><b>${fmt(l / 540)}</b></div>`; };
  s1.oninput = d1; s2.oninput = d2; d1(); d2();
}

async function weatherLive(host) {
  host.innerHTML = `<p class="muted">Fetching the 7-day forecast for Bengaluru from Open-Meteo…</p>`;
  const url = "https://api.open-meteo.com/v1/forecast?latitude=12.9716&longitude=77.5946&daily=temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max,uv_index_max&timezone=Asia%2FKolkata&forecast_days=7";
  try {
    const raw = await (await fetch(url)).json(), d = raw.daily;
    host.innerHTML = `<div class="ch"></div><div class="ch2"></div><div class="al"></div><p class="small muted">Forecast: Open-Meteo (CC BY 4.0). Official warnings: <a href="https://mausam.imd.gov.in/bengaluru/" target="_blank">IMD Bengaluru</a>, <a href="https://www.ksndmc.org/" target="_blank">KSNDMC</a>. Alert thresholds: heavy rain 64.5 mm/day (IMD), hot day 35 °C.</p>`;
    lineChart($(".ch", host), { series: [{ name: "Max °C", points: d.time.map((t, i) => [i + 1, d.temperature_2m_max[i]]) }, { name: "Min °C", points: d.time.map((t, i) => [i + 1, d.temperature_2m_min[i]]) }], unit: "°C", yLabel: "°C (day 1 = today)", yMin: 10 });
    barChart($(".ch2", host), { bars: d.time.map((t, i) => ({ label: t, value: d.precipitation_sum[i], note: `${d.precipitation_probability_max[i]}% chance` })), unit: "mm rain", refValue: 64.5, refLabel: "heavy rain" });
    const alerts = d.time.flatMap((t, i) => [d.precipitation_sum[i] >= 64.5 ? `<div class="prio high"><b>${t}: heavy rain (${d.precipitation_sum[i]} mm)</b> — clear drain inlets; avoid underpasses. <a href="#/guide/sponge_neighbourhood">Flood guide</a></div>` : "",
      d.temperature_2m_max[i] >= 35 ? `<div class="prio med"><b>${t}: heat (${d.temperature_2m_max[i]} °C)</b> — water and shade for outdoor workers. <a href="#/guide/heat_action_cool_roofs">Heat guide</a></div>` : ""]).join("");
    $(".al", host).innerHTML = alerts || `<p class="small">No heavy-rain or heat alerts in the next 7 days.</p>`;
  } catch (e) { host.innerHTML = `<p class="muted">The live forecast could not be loaded here (no internet connection to Open-Meteo). On the public site it loads automatically.</p>`; }
}

function budgetCompare(host) {
  const L = D.city.budget.lines.filter((l) => l.year === "2026-27" && l.level === "function" && l.body.endsWith("Corporation"));
  const fns = [...new Set(L.map((l) => l.head))];
  host.innerHTML = `<p class="small muted">Pick a function to compare the five corporations' 2026-27 budget estimates.</p><select>${fns.map((f) => `<option ${f === "Public Works" ? "selected" : ""}>${esc(f)}</option>`).join("")}</select><div class="ch" style="margin-top:8px"></div>`;
  const draw = () => { const f = $("select", host).value; const rows = L.filter((l) => l.head === f);
    const tot = (b) => L.filter((l) => l.body === b).reduce((s, l) => s + l.amount_crore, 0);
    barChart($(".ch", host), { bars: rows.map((l) => ({ label: l.body.replace(" City Corporation", ""), value: l.amount_crore, note: `${(100 * l.amount_crore / tot(l.body)).toFixed(1)}% of its budget${l.status === "derived" ? " (from a workbook extraction)" : ""}` })), unit: "Rs crore" }); };
  $("select", host).onchange = draw; draw();
}

function segmentView(host) {
  const p = vals("household"), F = D.model_fixtures.factors, base = M.footprint(p, F).kgco2e_month;
  host.innerHTML = `<p>Spending (and therefore footprint) differs by income group. Using HCES 2023-24 spending groups for urban Karnataka:</p><div class="ch"></div><p class="small muted">Footprint scaled by each group's spending relative to the average (an approximation). Most reduction potential sits with higher-spending households; most need for services sits with lower-spending ones.</p>`;
  barChart($(".ch", host), { bars: [["Lowest-spending 30%", "low"], ["Middle 50%", "mid"], ["Highest-spending 20%", "high"]].map(([l, s]) => ({ label: l, value: base * p[`seg_${s}_mult`], note: `${Math.round(p[`seg_${s}_share`] * 100)}% of people; spends ${p[`seg_${s}_mult`]}× the average` })), unit: "kg CO₂e per person per month" });
}

const MAPLAYER = {
  traffic: { label: "Residents within 500 m of a frequent stop (100+ trips a day)", v: (w) => w.covf100, f: pct, note: "2026 stops; 2011 population" },
  roads: { label: "Residents within 500 m of any bus stop", v: (w) => w.cov500, f: pct, note: "2026 stops; 2011 population" },
  underserved: { label: "SC/ST share of residents", v: (w) => w.scst, f: pct, note: "Census 2011" },
  water: { label: "Estimated water demand (MLD)", v: (w) => M.wardWater(w, { growth: D.growth }).demandMld, f: (x) => fmt(x, 1), note: "population × 150 L/day; estimate" },
  waste: { label: "Estimated waste (tonnes a day)", v: (w) => M.wardWaste(w, { growth: D.growth, kgpc: D.params.waste.generation_kg_pc.value }).tpd, f: (x) => fmt(x, 1), note: "population × 0.41 kg/day; estimate" },
  flooding: { label: "Population density (rough proxy for paved area)", v: (w) => w.density, f: (x) => fmt(x) + "/km²", note: "Census 2011; ward flood data needed" },
  greening: { label: "Population density", v: (w) => w.density, f: (x) => fmt(x) + "/km²", note: "ward tree data needed" },
};
function topicMap(host, id, card) {
  const L = MAPLAYER[id]; if (!L) return; card.hidden = false;
  wardMap(host, D.wards, { value: L.v, fmt: L.f, label: L.label, note: L.note, onClick: (w) => (location.hash = `#/ward/${w.no}`) });
  host.insertAdjacentHTML("beforeend", `<p class="small muted">Click a ward to see its page. Wards are the 2012 delimitation (198) with Census 2011 population; the 2025 GBA map (369 wards, five corporations) will replace it once loaded.</p>`);
}

// ---------------------------------------------------------------- levels
function pageCity(app) {
  setNav("city");
  app.innerHTML = `${banner}<div class="crumbs"><a href="#/">Home</a> › City</div><h1>The whole city</h1><p class="muted">Each topic at city level. Open a topic for its simulator, projects, guides and cases.</p><div class="tl"></div><div class="grid3 g"></div>`;
  statTiles($(".tl", app), [{ value: fmt(D.params.waste.population_m.value) + " M", label: "People (estimate)", note: `Census 2011 wards: ${fmt(D.pop2011 / 1e6, 2)} M` },
    { value: "198 → 369", label: "Wards (2012 map → 2025 GBA map)" }, { value: "5", label: "City corporations (since Sept 2025)" }, { value: "28", label: "Assembly constituencies in the ward map" }]);
  const g = $(".g", app);
  TOPICS.forEach((t) => { const b = D.byIssue[t.id]; const c = node(`<div class="card"><h3><a href="#/topic/${t.id}">${t.name}</a></h3><p class="small">${esc(b.issue.facts[0]?.text || "")}</p><div class="mini"></div><p class="small muted">${b.projects_now.length} projects · ${b.playbooks.length} guides · ${b.elsewhere.transferable.length} cases</p></div>`); g.appendChild(c);
    const s = SIMS[t.id]; if (s) { const r = MODELS[s.module](vals(s.module)), o = s.outputs[0]; lineChart(c.querySelector(".mini"), { series: [{ name: o.l, points: r.map((x) => [x.year, x[o.k]]) }], unit: o.u, yLabel: `${o.l} if nothing changes (${o.u})`, height: 150 }); } });
}

function pageConstituencies(app) {
  setNav("constituencies");
  const A = D.constituencies;
  app.innerHTML = `${banner}<div class="crumbs"><a href="#/">Home</a> › Constituencies</div><h1>Assembly constituencies</h1><p class="muted">Each ward belongs to an assembly constituency (an MLA's area). Who represents each one, and their public record, comes in the representatives phase.</p>
    <div class="card"><div class="mc"></div></div><div class="card"><table><thead><tr><th>Constituency</th><th class="num">Wards</th><th class="num">People (2011)</th><th class="num">Per km²</th><th class="num">SC/ST</th><th class="num">Near frequent bus</th></tr></thead><tbody>${A.map((a) => `<tr><td><a href="#/constituency/${encodeURIComponent(a.name)}">${esc(a.name)}</a></td><td class="num">${a.wards.length}</td><td class="num">${fmt(a.pop)}</td><td class="num">${fmt(a.density)}</td><td class="num">${pct(a.scst)}</td><td class="num">${pct(a.covf100)}</td></tr>`).join("")}</tbody></table></div>`;
  const byAc = Object.fromEntries(A.map((a) => [a.name, a]));
  wardMap($(".mc", app), D.wards, { value: (w) => byAc[w.ac].covf100, fmt: pct, label: "Constituency share near a frequent bus stop", onClick: (w) => (location.hash = `#/constituency/${encodeURIComponent(w.ac)}`) });
}

function pageConstituency(app, name) {
  setNav("constituencies");
  const a = D.constituencies.find((x) => x.name === name); if (!a) return pageConstituencies(app);
  const ws = D.wards.filter((w) => w.ac === name);
  app.innerHTML = `${banner}<div class="crumbs"><a href="#/">Home</a> › <a href="#/constituencies">Constituencies</a> › ${esc(name)}</div><h1>${esc(name)}</h1><div class="tl"></div>
    <div class="grid2"><div class="card"><div class="mc"></div></div><div class="card"><h2>Wards</h2><table><thead><tr><th>Ward</th><th class="num">People</th><th class="num">Near frequent bus</th></tr></thead><tbody>${ws.map((w) => `<tr><td><a href="#/ward/${w.no}">${esc(w.name)}</a></td><td class="num">${fmt(w.pop)}</td><td class="num">${pct(w.covf100)}</td></tr>`).join("")}</tbody></table></div></div>
    <div class="card"><h2>Who is responsible</h2><p class="muted">The MLA, corporators (once corporation councils are elected), and agencies (GBA corporation, BWSSB, BESCOM, BMTC, traffic police) will be linked here with their public records. <a href="${REPO}/blob/main/docs/ROADMAP.md" target="_blank">See the plan</a>.</p></div>`;
  statTiles($(".tl", app), [{ value: fmt(a.pop), label: "People (Census 2011)" }, { value: fmt(a.area, 1) + " km²", label: "Area" }, { value: pct(a.scst), label: "SC/ST share" }, { value: pct(a.covf100), label: "Near a frequent bus stop", note: `city ${pct(D.city.covf100)}` }]);
  wardMap($(".mc", app), D.wards, { value: (w) => (w.ac === name ? w.covf100 : null), fmt: pct, label: "Near a frequent bus stop", highlight: (w) => w.ac === name, onClick: (w) => (location.hash = `#/ward/${w.no}`) });
}

const LAYERS = {
  covf100: { label: "Within 500 m of a frequent stop", f: pct }, cov500: { label: "Within 500 m of any stop", f: pct }, distf: { label: "Median distance to a frequent stop (m)", f: (x) => fmt(x) + " m" },
  density: { label: "People per km² (2011)", f: (x) => fmt(x) }, scst: { label: "SC/ST share", f: pct }, pop: { label: "People (2011)", f: (x) => fmt(x) },
};
function pageWards(app) {
  setNav("wards");
  app.innerHTML = `${banner}<div class="crumbs"><a href="#/">Home</a> › Wards</div><h1>Wards</h1><p class="muted">Pick what to colour the map by, then click a ward.</p>
    <div class="card"><label>Colour by <select>${Object.entries(LAYERS).map(([k, v]) => `<option value="${k}">${v.label}</option>`).join("")}</select></label> <input type="search" placeholder="Find a ward…" list="wl"><datalist id="wl">${D.wards.map((w) => `<option value="${esc(w.name)}">`).join("")}</datalist><div class="mc" style="margin-top:10px"></div></div>`;
  const draw = () => { const k = $("select", app).value, L = LAYERS[k]; wardMap($(".mc", app), D.wards, { value: (w) => w[k], fmt: L.f, label: L.label, reverse: k === "distf", onClick: (w) => (location.hash = `#/ward/${w.no}`) }); };
  $("select", app).onchange = draw; $("input[type=search]", app).onchange = (e) => { const w = D.wards.find((x) => x.name.toLowerCase() === e.target.value.toLowerCase()); if (w) location.hash = `#/ward/${w.no}`; };
  draw();
}

function priorities(w) {
  const P = [], C = D.city;
  if (w.covf100 != null && w.covf100 < 0.5) P.push({ lvl: "high", t: `Only ${pct(w.covf100)} of residents live within 500 m of a frequent bus stop (city: ${pct(C.covf100)}).`, g: ["bus_priority"], why: "Bus access" });
  else if (w.covf100 != null && w.covf100 < C.covf100) P.push({ lvl: "med", t: `Below-average access to frequent buses (${pct(w.covf100)} vs ${pct(C.covf100)}).`, g: ["bus_priority"], why: "Bus access" });
  if (w.scst > C.scst * 1.5) P.push({ lvl: w.covf100 < C.covf100 ? "high" : "med", t: `SC/ST residents are ${pct(w.scst)} of the ward (city ${pct(C.scst)})${w.covf100 < C.covf100 ? ", and bus access is below average" : ""}: check that services reach them.`, g: ["urban_poor_graduation", "community_kitchens"], why: "Equity" });
  if (w.density > 30000) P.push({ lvl: "med", t: `Very dense (${fmt(w.density)} people/km²): little roof per person for rainwater, heavy waste loads, heat.`, g: ["source_segregation_ward", "heat_action_cool_roofs", "rwh_apartment_campus"], why: "Density" });
  if (w.density < 5000) P.push({ lvl: "med", t: `Low density and growing edge (${fmt(w.density)} people/km² in 2011): protect lakes, valleys and farmland before they are built over; plan buses before roads.`, g: ["sponge_neighbourhood", "lake_restoration_wetland", "bus_priority"], why: "Growth edge" });
  P.push({ lvl: "", t: "Everywhere: shallow wells in Bengaluru Urban often exceed the nitrate limit — test borewell and tanker water.", g: ["water_quality_testing"], why: "Water quality" });
  P.push({ lvl: "", t: "Everywhere: segregate waste at home and keep street food waste down (it feeds street dogs and cattle).", g: ["source_segregation_ward", "dog_population_rabies"], why: "Waste and animals" });
  return P;
}
function pageWard(app, no) {
  setNav("wards");
  const w = D.wards.find((x) => x.no === +no); if (!w) return pageWards(app);
  const ww = M.wardWater(w, { growth: D.growth }), wa = M.wardWaste(w, { growth: D.growth, kgpc: D.params.waste.generation_kg_pc.value, seg: D.params.waste.segregation_pct.value, processed: D.params.waste.wet_processed_pct.value }), dg = M.wardDogs(w);
  app.innerHTML = `${banner}<div class="crumbs"><a href="#/">Home</a> › <a href="#/wards">Wards</a> › <a href="#/constituency/${encodeURIComponent(w.ac)}">${esc(w.ac)}</a> › ${esc(w.name)}</div>
    <h1>${esc(w.name)} <span class="muted small">ward ${w.no} · ${esc(w.ac)} constituency</span></h1><div class="tl"></div>
    <div class="grid2"><div class="card"><div class="mc"></div></div><div class="card"><h2>What this ward could prioritise</h2><p class="small muted">Rules applied to the ward's data (shown, so they can be argued with).</p><div class="pr"></div></div></div>
    <div class="card"><h2>Compared with the city</h2><div class="cmp"></div></div>
    <div class="card"><h2>Try options for this ward</h2><p class="small muted">Roof share assumption: 60% of the ward area at 25,000 people/km² or more, scaling down to 5% in sparse wards. Estimates from the ward's 2011 population scaled to today (×${fmt(D.growth, 2)}, city-wide) and city averages; replace with ward data as it comes.</p>
      <div class="grid3"><div><h3>Water</h3><div class="w1"></div></div><div><h3>Waste</h3><div class="w2"></div></div><div><h3>Street dogs</h3><div class="w3"></div></div></div></div>
    <div class="card"><h2>Guides for a ward</h2>${guidesByLevel(D.content.playbooks.filter((p) => p.scale.includes("ward")).map((p) => p.id))}</div>
    <p><a class="btn primary" href="${issueURL("1_solution_or_case.yml", `Ward ${w.no} ${w.name}: `)}" target="_blank">Suggest something for this ward</a></p>`;
  statTiles($(".tl", app), [{ value: fmt(w.pop), label: "People (Census 2011)", note: `about ${fmt(w.pop * D.growth)} today (estimate)` }, { value: fmt(w.area, 2) + " km²", label: "Area" },
    { value: fmt(w.density), label: "People per km² (2011)" }, { value: pct(w.cov500), label: "Within 500 m of any bus stop" }, { value: pct(w.covf100), label: "Within 500 m of a frequent stop" }, { value: pct(w.scst), label: "SC/ST share" }]);
  wardMap($(".mc", app), D.wards, { value: (x) => x.covf100, fmt: pct, label: "Near a frequent bus stop", selected: w.no, onClick: (x) => (location.hash = `#/ward/${x.no}`) });
  $(".pr", app).innerHTML = priorities(w).map((p) => `<div class="prio ${p.lvl}"><b>${esc(p.why)}.</b> ${esc(p.t)} ${p.g.filter((g) => D.pb[g]).map((g) => `<a href="#/guide/${g}">${esc(D.pb[g].title)}</a>`).join(" · ")}</div>`).join("");
  const C = D.city;
  barChart($(".cmp", app), { bars: [["Near any bus stop", w.cov500, C.cov500], ["Near a frequent stop", w.covf100, C.covf100], ["SC/ST share", w.scst, C.scst]].flatMap(([l, a, b]) => [{ label: `${l}: this ward`, value: 100 * (a ?? 0), color: "var(--s1)" }, { label: `${l}: city`, value: 100 * b, color: "var(--text-2)" }]), unit: "%", max: 100, valueFmt: (x) => x.toFixed(0) + "%" });
  // ward calculators
  const calc = (host, sliders, fn) => { host.innerHTML = sliders.map((s) => `<div class="slider"><label><span>${s.l}</span><b><span>${s.v}</span> ${s.u}</b></label><input type="range" min="${s.min}" max="${s.max}" step="${s.step}" value="${s.v}"></div>`).join("") + `<div class="out"></div>`;
    const ins = [...host.querySelectorAll("input")]; const go = () => { ins.forEach((i, k) => (i.previousElementSibling.querySelector("b span").textContent = i.value)); host.querySelector(".out").innerHTML = fn(ins.map((i) => +i.value)); }; ins.forEach((i) => (i.oninput = go)); go(); };
  const roof0 = Math.round(Math.min(60, Math.max(5, 60 * w.density / 25000)));
  calc($(".w1", app), [{ l: "Roof share of ward area (default from density)", v: roof0, min: 2, max: 70, step: 1, u: "%" }, { l: "Share of roof rain captured", v: 50, min: 0, max: 100, step: 5, u: "%" }, { l: "Use per person", v: 135, min: 80, max: 200, step: 5, u: "L/day" }],
    ([roof, cap, lpcd]) => { const r = M.wardWater(w, { growth: D.growth, roofShare: roof / 100, capture: cap / 100, lpcd }); return `<div><span class="small muted">Demand</span><b>${fmt(r.demandMld, 1)} MLD</b></div><div><span class="small muted">Roof rain harvested</span><b>${fmt(r.harvestMld, 2)} MLD</b><span class="small">${pct(r.harvestShare, 1)} of demand averaged over the year; rain falls mostly June–November, so storage or recharge is needed</span></div>`; });
  calc($(".w2", app), [{ l: "Households segregating", v: D.params.waste.segregation_pct.value, min: 0, max: 100, step: 5, u: "%" }, { l: "Segregated waste processed", v: D.params.waste.wet_processed_pct.value, min: 0, max: 100, step: 5, u: "%" }],
    ([seg, pro]) => { const r = M.wardWaste(w, { growth: D.growth, kgpc: D.params.waste.generation_kg_pc.value, seg, processed: pro }); return `<div><span class="small muted">Waste</span><b>${fmt(r.tpd, 1)} t/day</b></div><div><span class="small muted">To landfill</span><b>${fmt(r.landfilledT, 1)} t/day</b><span class="small">about ${fmt(r.trucksPerDay, 0)} 5-tonne trucks</span></div>`; });
  calc($(".w3", app), [{ l: "Dogs per km² (city 2023: 392)", v: 392, min: 100, max: 800, step: 10, u: "" }, { l: "Share neutered", v: 72, min: 30, max: 95, step: 1, u: "%" }],
    ([d, n]) => { const r = M.wardDogs(w, { perKm2: d, neutered: n }); return `<div><span class="small muted">Street dogs (estimate)</span><b>${fmt(r.dogs)}</b></div><div><span class="small muted">Not yet neutered</span><b>${fmt(r.unneutered)}</b><span class="small">at about 25 surgeries a day, ${fmt(r.unneutered / 25)} days</span></div>`; });
}

function pageStreets(app) {
  setNav("streets");
  const S = D.stops;
  app.innerHTML = `${banner}<div class="crumbs"><a href="#/">Home</a> › Streets &amp; bus stops</div><h1>Streets and bus stops</h1><p class="muted">Every BMTC stop in the 2026 timetable (Vonter/bmtc-gtfs), sized by trips a day. Road-by-road data (OpenStreetMap: lanes, footpaths, signals) is the next layer.</p>
    <div class="card"><div class="slider" style="max-width:360px"><label><span>Show stops with at least</span><b><span class="mt">100</span> trips a day</b></label><input type="range" min="0" max="1000" step="10" value="100"></div><div class="mc"></div></div>
    <div class="grid2"><div class="card"><h2>Busiest stops</h2><div class="top"></div></div><div class="card"><h2>How service is spread</h2><div class="dist"></div><p class="small muted">Half of all stops have fewer than ${fmt(S.map((s) => s[2]).sort((a, b) => a - b)[Math.floor(S.length / 2)])} trips a day.</p></div></div>`;
  const draw = () => { const m = +$("input", app).value; $(".mt", app).textContent = m; wardMap($(".mc", app), D.wards, { points: S.filter((s) => s[2] >= m), pointValue: (s) => s[2], onClick: (w) => (location.hash = `#/ward/${w.no}`) }); };
  $("input", app).oninput = draw; draw();
  const top = [...S].sort((a, b) => b[2] - a[2]).slice(0, 15);
  barChart($(".top", app), { bars: top.map((s) => ({ label: s[4], value: s[2], note: `${s[3]} routes` })), unit: "trips a day" });
  const bins = [[0, 10], [10, 50], [50, 100], [100, 300], [300, 1000], [1000, 1e9]];
  barChart($(".dist", app), { bars: bins.map(([a, b]) => ({ label: b > 1e8 ? `${a}+ trips` : `${a}–${b} trips`, value: S.filter((s) => s[2] >= a && s[2] < b).length })), unit: "stops" });
}

function pageHousehold(app) {
  setNav("household");
  const base = vals("household"), st = { ...base }, F = D.model_fixtures.factors, chosen = new Set();
  const prs = D.content.practices;
  app.innerHTML = `${banner}<div class="crumbs"><a href="#/">Home</a> › Your home</div><h1>Your home</h1><p class="muted">Set your household's numbers, then tick what you could do. Each action shows how realistic it is for lower-, middle- and higher-income households, so nobody is told to do what they cannot.</p>
    <div class="grid-sim"><div class="card"><h3>Your household</h3><div class="sl"></div></div><div><div class="card"><div class="out"></div><div class="ch"></div></div><div class="card"><h3>What you could do</h3><div class="pr list"></div></div></div></div>`;
  const draw = () => { const p = M.applyPractices(st, prs.filter((x) => chosen.has(x.id))), a = M.footprint(st, F), b = M.footprint(p, F);
    $(".out", app).innerHTML = `<div><span class="small muted">Your footprint</span><b>${fmt(b.kgco2e_month)} <span class="small">kg CO₂e/person/month</span></b>${chosen.size ? `<span class="small delta good">${fmt(b.kgco2e_month - a.kgco2e_month)} from your choices</span>` : ""}</div><div><span class="small muted">Water</span><b>${fmt(b.water_lpcd)} <span class="small">L/day</span></b></div><div><span class="small muted">Waste to landfill</span><b>${fmt(b.waste_to_landfill_kg_day, 2)} <span class="small">kg/day</span></b></div>`;
    barChart($(".ch", app), { bars: Object.entries(b.by_domain).map(([k, v]) => ({ label: k, value: v, note: `before your choices: ${fmt(a.by_domain[k])}` })).sort((x, y) => y.value - x.value), unit: "kg CO₂e/person/month" }); };
  sliderBlock($(".sl", app), "household", ["household_size", "electricity_kwh", "water_lpcd", "car_km", "two_wheeler_km", "bus_km", "metro_km", "rice_kg", "milk_kg", "chicken_kg", "mutton_kg", "food_waste_pct", "wet_kg_day", "dry_waste_kg_day", "segregates", "two_wheeler_ev"], st, () => { renderPr(); draw(); });
  const renderPr = () => { const a = M.footprint(st, F).kgco2e_month;
    $(".pr", app).innerHTML = prs.map((x) => { const s = a - M.footprint(M.applyPractices(st, [x]), F).kgco2e_month; const f = ["low", "mid", "high"].map((g) => Math.round(100 * M.feasibility(x, g)));
      return `<label class="item" style="display:block"><input type="checkbox" data-id="${x.id}" ${chosen.has(x.id) ? "checked" : ""}> <b>${esc(x.name)}</b>${x.traditional ? ' <span class="status">traditional</span>' : ""}<p class="small">${s > 0.05 ? `saves ${fmt(s)} kg CO₂e/month · ` : ""}cost: ${esc(String(x.cost).replace(/_/g, " "))} · realistic for ${f[0]}% / ${f[1]}% / ${f[2]}% of lower / middle / higher-income households</p>${x.caveat ? `<p class="small muted">${esc(x.caveat)}</p>` : ""}</label>`; }).join("");
    $(".pr", app).querySelectorAll("input").forEach((i) => (i.onchange = () => { i.checked ? chosen.add(i.dataset.id) : chosen.delete(i.dataset.id); draw(); })); };
  renderPr(); draw();
}

function pageCombine(app) {
  setNav("combine");
  const W = vals("water"), Wa = vals("waste"), T = vals("traffic"), Dg = vals("dogs");
  const st = { demand_cut_pct: W.demand_cut_pct, reuse_pct: W.reuse_pct, nrw_pct: W.nrw_pct, segregation_pct: Wa.segregation_pct, wet_processed_pct: Wa.wet_processed_pct, pt_share_pct: T.pt_share_pct, pricing_reduction_pct: T.pricing_reduction_pct, sterilisations_per_yr: Dg.sterilisations_per_yr, food_link: 0.5 };
  app.innerHTML = `${banner}<div class="crumbs"><a href="#/">Home</a> › Combine</div><h1>Combine choices across the city</h1><p class="muted">Some choices help several problems at once. Here, processing more waste also cuts the street food that feeds dogs. Move the sliders and watch every result in 2035.</p>
    <div class="grid-sim"><div class="card"><div class="sl"></div><div class="slider"><label><span>Share of dogs' food that comes from waste (assumption)</span><b><span class="fl">50</span>%</b></label><input class="link" type="range" min="0" max="100" step="5" value="50"><div class="meta">Links the waste and dog models: street food waste falls in proportion to landfilled waste, times this share.</div></div></div>
      <div><div class="out"></div><div class="grid2"><div class="c1"></div><div class="c2"></div><div class="c3"></div><div class="c4"></div></div></div></div>`;
  const pick = (m, ids) => { const h = node(`<div></div>`); $(".sl", app).appendChild(h); sliderBlock(h, m, ids, st, draw); };
  function draw() {
    const w0 = M.water(W), w1 = M.water({ ...W, demand_cut_pct: st.demand_cut_pct, reuse_pct: st.reuse_pct, nrw_pct: st.nrw_pct });
    const a0 = M.waste(Wa), a1 = M.waste({ ...Wa, segregation_pct: st.segregation_pct, wet_processed_pct: st.wet_processed_pct });
    const t0 = M.traffic(T), t1 = M.traffic({ ...T, pt_share_pct: st.pt_share_pct, pricing_reduction_pct: st.pricing_reduction_pct });
    const cut = Math.max(0, 100 * (1 - a1[9].landfilled_tpd / a0[9].landfilled_tpd) * st.food_link);
    const d0 = M.dogs(Dg), d1 = M.dogs({ ...Dg, sterilisations_per_yr: st.sterilisations_per_yr, waste_food_cut_pct: cut });
    const y = (r) => r.find((x) => x.year === 2035);
    const outs = [["Groundwater overdraft", y(w0).supply_gap_mld, y(w1).supply_gap_mld, "MLD", "low"], ["Landfilled", y(a0).landfilled_tpd, y(a1).landfilled_tpd, "t/day", "low"],
      ["Peak speed", y(t0).peak_speed_kmh, y(t1).peak_speed_kmh, "km/h", "high"], ["Street dogs", y(d0).dog_population, y(d1).dog_population, "dogs", "low"]];
    $(".out", app).innerHTML = outs.map(([l, a, b, u, bt]) => `<div><span class="small muted">${l}, 2035</span><b>${fmt(b)} <span class="small">${u}</span></b><span class="small delta ${(bt === "low" ? b < a : b > a) ? "good" : (bt === "low" ? b > a : b < a) ? "bad" : ""}">${fmt(b - a)} vs no change</span></div>`).join("");
    const pair = (host, A, B, k, l, u) => lineChart(host, { series: [{ name: "No change", points: A.map((r) => [r.year, r[k]]), dashed: true, color: "var(--text-2)" }, { name: "Combined choices", points: B.map((r) => [r.year, r[k]]), color: "var(--s1)" }], unit: u, yLabel: `${l} (${u})`, height: 200 });
    pair($(".c1", app), w0, w1, "supply_gap_mld", "Groundwater overdraft", "MLD"); pair($(".c2", app), a0, a1, "landfilled_tpd", "Landfilled", "t/day");
    pair($(".c3", app), t0, t1, "peak_speed_kmh", "Peak speed", "km/h"); pair($(".c4", app), d0, d1, "dog_population", "Street dogs", "dogs");
  }
  pick("water", ["demand_cut_pct", "reuse_pct", "nrw_pct"]); pick("waste", ["segregation_pct", "wet_processed_pct"]); pick("traffic", ["pt_share_pct", "pricing_reduction_pct"]); pick("dogs", ["sterilisations_per_yr"]);
  $(".link", app).oninput = (e) => { st.food_link = +e.target.value / 100; $(".fl", app).textContent = e.target.value; draw(); };
  draw();
}

function pageGuide(app, id) {
  const p = D.pb[id]; if (!p) return pageHome(app); setNav("");
  app.innerHTML = `${banner}<div class="crumbs"><a href="#/">Home</a> › Guides › ${esc(p.title)}</div><h1>${esc(p.title)}</h1><p class="muted">${esc(p.problem)}</p>
    <div class="tl"></div>
    <div class="grid2"><div class="card"><h2>What you need</h2><ul>${p.components.map((c) => `<li><b>${esc(c.item)}</b>: ${esc(c.what)}${c.spec ? ` <span class="muted small">(${esc(c.spec)})</span>` : ""}</li>`).join("")}</ul></div>
      <div class="card"><h2>Steps</h2><ol class="steps">${p.steps.map((s) => `<li><b>${esc(s.step)}.</b> ${esc(s.detail)}${s.who ? ` <span class="muted small">(${esc(s.who)})</span>` : ""}</li>`).join("")}</ol></div></div>
    <div class="grid2"><div class="card"><h2>Downsides and risks</h2><ul>${p.downsides.map((d) => `<li>${esc(d)}</li>`).join("")}</ul>${p.benefits.length ? `<h3>Benefits</h3><ul>${p.benefits.map((d) => `<li>${esc(d)}</li>`).join("")}</ul>` : ""}</div>
      <div class="card"><h2>Rules that apply</h2>${p.rules.length ? `<ul>${p.rules.map((r) => `<li>${esc(r)}</li>`).join("")}</ul>` : `<p class="muted">None listed yet.</p>`}${p.bengaluru_notes ? `<p><b>Bengaluru:</b> ${esc(p.bengaluru_notes)}</p>` : ""}</div></div>
    <div class="card"><h2>Where it has been done</h2>${casesList(p.examples.map((c) => D.cs[c]).filter(Boolean).map((c) => ({ ...c, lesson: c.lessons })), "No examples linked yet.")}</div>
    ${p.traditions.length ? `<div class="card"><h2>Traditional practices behind it</h2>${traditionsList(p.traditions)}</div>` : ""}
    <p class="small muted">Draft guide (${esc(p.verification.replace("_", " "))}); costs are indicative. ${p.evidence_ids.length ? "Sources: " + p.evidence_ids.map(evLink).join("; ") : ""}</p>
    <p><a class="btn primary" href="${issueURL("2_improve_playbook.yml", "Improve guide: " + p.id)}" target="_blank">Improve this guide</a></p>`;
  statTiles($(".tl", app), [{ value: p.scale.map((s) => SCALES[s]).join(", "), label: "Scale" }, { value: esc(p.actors.slice(0, 2).join(", ")), label: "Who acts" }, { value: esc(p.cost || "–"), label: "Cost (indicative)" }, { value: esc(p.time || "–"), label: "Time" }]);
}

function pageAbout(app) {
  setNav("");
  app.innerHTML = `${banner}<h1>About this simulator</h1><div class="card"><h2>What it is</h2><p>An open, evidence-linked model of Bengaluru's food, energy and water nexus and related problems (waste, traffic, roads, animals, poverty, heat, buildings, weather, budgets). It combines a library of sources, cases, methods, projects, guides and traditional practices with simulators whose equations match the project's Python models.</p>
    <p>It started as a Cornell FEW Nexus course project and is hosted for Namma Kuteera. Anything marked <b>to verify</b> is still being checked against a primary source. Suggestions come in through GitHub and are added in regular updates.</p></div>
    <div class="grid2"><div class="card"><h2>In numbers</h2><ul><li>${D.content.cases.length} cases (worked, failed, mixed, new)</li><li>${D.content.playbooks.length} step-by-step guides</li><li>${D.content.projects.length} current Bengaluru projects</li><li>${D.content.traditions.length} traditional practices</li><li>${Object.keys(D.content.evidence).length} sources</li></ul></div>
    <div class="card"><h2>Limits</h2><ul><li>Ward map: 2012 delimitation (198 wards) with Census 2011 population; the 2025 GBA map is next.</li><li>Many model inputs are placeholders; each topic shows which ones matter most.</li><li>Distances to bus stops are straight-line.</li><li>Flood model is a screening method, not a drainage network model.</li></ul></div></div>
    <div class="card"><h2>Contribute</h2><p>Anyone can suggest a case, improve a guide, add a traditional practice, update a project, share data or report an error: <a href="${REPO}/issues/new/choose" target="_blank">open a suggestion on GitHub</a>. Code: <a href="${REPO}" target="_blank">${REPO.replace("https://", "")}</a> (MIT licence).</p></div>`;
}

// ---------------------------------------------------------------- router
function route() {
  const app = $("#app"), parts = location.hash.replace(/^#\/?/, "").split("/").map(decodeURIComponent);
  window.scrollTo(0, 0);
  const [a, b] = parts;
  ({ "": pageHome, city: pageCity, constituencies: pageConstituencies, wards: pageWards, streets: pageStreets, household: pageHousehold, combine: pageCombine, about: pageAbout,
    topic: (x) => pageTopic(x, b === "poverty" ? "underserved" : b), ward: (x) => pageWard(x, b), constituency: (x) => pageConstituency(x, b), guide: (x) => pageGuide(x, b) }[a] || pageHome)(app);
}
$("#theme").onclick = () => { const r = document.documentElement; const dark = r.dataset.theme ? r.dataset.theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches; r.dataset.theme = dark ? "light" : "dark"; route(); };
$("#suggest").href = `${REPO}/issues/new/choose`;
topicNav();
load().then(() => { window.addEventListener("hashchange", route); route(); }).catch((e) => { $("#app").innerHTML = `<p>Could not load the simulator's data (${esc(e.message)}).</p>`; });
