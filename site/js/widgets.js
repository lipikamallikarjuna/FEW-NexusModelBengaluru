// Building blocks shared by the pages: simulators, option cards, case cards, trends, money.
import * as M from "./models.js";
import { lineChart, barChart, statTiles } from "./charts.js";
import { D, $, esc, node, fmt, pct, vals, inr, rs, gl, icon, tstyle, statusChip, evLink, srcNote, srcLinks, srcAge, issueURL, more, g } from "./util.js";
import { T, CASE_TRY, MODEL_EXPLAIN } from "./config.js";
import { bands } from "./links.js";

export const MODELS = { water: M.water, waste: M.waste, traffic: M.traffic, dogs: M.dogs };
const KIND = { lever: ["decision", "Something that residents or agencies can decide"], both: ["decision, uncertain", "A decision whose present value is not known precisely"],
  unknown: ["uncertain", "A fact about the present or the future that is not known precisely"] };

export function sliderBlock(host, module, ids, state, onChange, warn = {}) {
  const inputs = {};
  ids.forEach((id) => {
    const p = D.params[module][id]; if (!p) return;
    const isFlag = p.unit === "flag" || p.low == null;
    const [kw, kt] = KIND[p.kind] || KIND.unknown;
    const wrap = node(`<div class="slider"></div>`);
    if (isFlag) {
      wrap.innerHTML = `<label class="row"><span>${esc(p.label)}</span><input type="checkbox" ${state[id] ? "checked" : ""}></label><div class="meta"><span class="kind ${p.kind}" title="${kt}">${kw}</span></div>`;
      const cb = wrap.querySelector("input"); cb.addEventListener("change", () => { state[id] = cb.checked ? 1 : 0; onChange(); });
      inputs[id] = (v) => { cb.checked = !!v; };
    } else {
      const step = (p.high - p.low) / 100;
      wrap.innerHTML = `<label><span>${esc(p.label)}</span><b><span class="v">${fmt(state[id])}</span> ${gl(p.unit)}</b></label>
        <input type="range" min="${p.low}" max="${p.high}" step="${step}" value="${state[id]}" aria-label="${esc(p.label)}">
        <div class="meta"><span class="kind ${p.kind}" title="${kt}">${kw}</span> today ${fmt(p.value)}${warn[id] ? `<div class="warnline">${esc(warn[id])}</div>` : ""}</div>`;
      const r = wrap.querySelector("input");
      r.addEventListener("input", () => { state[id] = +r.value; wrap.querySelector(".v").textContent = fmt(state[id]); onChange(); });
      inputs[id] = (v) => { r.value = v; wrap.querySelector(".v").textContent = fmt(v); };
    }
    host.appendChild(wrap);
  });
  return inputs;
}

// A topic simulator. Returns {apply(values, note)} so cases can set it.
export function simulator(host, cfg, { past, ink } = {}) {
  const base = vals(cfg.module), state = { ...base };
  host.innerHTML = `<div class="grid-sim"><div class="sim-in"><p class="small muted">Inputs marked <span class="kind lever">decision</span> can be changed by residents or agencies, while those marked <span class="kind unknown">uncertain</span> are facts that are not known precisely.</p><div class="note-case" hidden></div><div class="sl"></div><button class="reset">Reset to present values</button></div>
    <div><div class="out"></div><div class="tabs"></div><div class="ch"></div><p class="small muted">The dashed line shows the projection if present conditions continue, and the solid line shows the projection under the selected values. The shaded bands give the range between the 10th and 90th percentiles when every uncertain input varies across its tested range.</p></div></div>`;
  let current = cfg.outputs[0].k;
  const tabs = $(".tabs", host);
  cfg.outputs.forEach((o) => { const b = node(`<button>${esc(o.l)}</button>`); b.onclick = () => { current = o.k; draw(); }; tabs.appendChild(b); });
  const color = ink || "var(--s1)";
  function draw() {
    const A = MODELS[cfg.module](base), B = MODELS[cfg.module](state);
    [...tabs.children].forEach((b, i) => b.classList.toggle("on", cfg.outputs[i].k === current));
    const o = cfg.outputs.find((x) => x.k === current);
    const P = D.params[cfg.module], run = (q) => MODELS[cfg.module](q);
    const bA = bands(run, P, base, o.k), bB = bands(run, P, state, o.k);
    const series = [{ name: "Present conditions continue", points: A.map((r) => [r.year, r[o.k]]), band: A.map((r, j) => [r.year, bA.lo[j], bA.hi[j]]), dashed: true, color: "var(--text-2)" },
      { name: "Selected values", points: B.map((r) => [r.year, r[o.k]]), band: B.map((r, j) => [r.year, bB.lo[j], bB.hi[j]]), color }];
    const ps = past && past(o.k); if (ps) series.push({ name: ps.name, points: ps.points, dots: true, dotsOnly: true, color: "var(--s2)" });
    lineChart($(".ch", host), { series, unit: o.u, yLabel: `${o.l} (${o.u})`, markerX: 2026, markerLabel: "today" });
    $(".out", host).innerHTML = cfg.outputs.map((x) => { const a = A.find((r) => r.year === 2035)[x.k], b = B.find((r) => r.year === 2035)[x.k];
      const d = b - a, good = x.better === "low" ? d < -1e-9 : d > 1e-9, bad = x.better === "low" ? d > 1e-9 : d < -1e-9;
      return `<div class="o ${good ? "good" : bad ? "bad" : ""}"><span>${esc(x.l)} in 2035</span><b>${fmt(b)} <small>${gl(x.u)}</small></b><em>${Math.abs(d) < 1e-9 ? "unchanged from the baseline" : (good ? "an improvement of " : "a deterioration of ") + fmt(Math.abs(d)) + " " + esc(x.u)}</em></div>`; }).join("");
  }
  const inputs = sliderBlock($(".sl", host), cfg.module, cfg.sliders, state, draw, cfg.warn);
  $(".reset", host).onclick = () => { Object.assign(state, base); Object.entries(inputs).forEach(([k, f]) => f(base[k])); $(".note-case", host).hidden = true; draw(); };
  draw();
  return {
    apply(values, note) {
      Object.entries(values).forEach(([k, v]) => { const p = D.params[cfg.module][k]; if (!p) return; const c = Math.min(p.high, Math.max(p.low, v)); state[k] = c; inputs[k] && inputs[k](c); });
      const n = $(".note-case", host); n.hidden = false; n.innerHTML = note; draw(); host.scrollIntoView({ behavior: "smooth", block: "start" });
    },
  };
}

export function explainModel(module) {
  const e = MODEL_EXPLAIN[module]; if (!e) return "";
  return `<ol class="flow">${e.steps.map((s) => `<li>${esc(s)}</li>`).join("")}</ol><p class="small muted"><b>Limitations.</b> ${esc(e.limits)}</p>`;
}

export function sensitivityChart(host, module) {
  const s = D.sensitivity[module]; if (!s) { host.innerHTML = `<p class="muted">No simulator has been built for this topic yet.</p>`; return; }
  const top = s.ranking.slice(0, 7);
  host.innerHTML = `<p class="small">The chart ranks the inputs by how much they change the result (${g("sensitivity", "sensitivity")}). A long green bar marks a decision with a large effect, and a long purple bar marks an uncertain fact for which better data are most needed.</p><div class="c"></div>`;
  barChart($(".c", host), { bars: top.map((r) => ({ label: r.label, value: r.ST, color: r.kind === "lever" ? "var(--s3)" : r.kind === "both" ? "var(--s1)" : "var(--s4)", note: `${KIND[r.kind]?.[0] || r.kind}; present value ${fmt(r.value)}; tested from ${fmt(r.low)} to ${fmt(r.high)}` })), max: 1, valueFmt: (v) => Math.round(v * 100) + "%" });
}

// ---------------------------------------------------------------- cards
export function optionCard(p, { topic, cost, inPlan, onToggle } = {}) {
  const tp = topic || (p.topics.map((x) => Object.keys(T).find((k) => D.byIssue[k]?.config.topics.includes(x))).find(Boolean)) || "water";
  const econ = (p.economic || [])[0], down = (p.downsides || [])[0];
  const el = node(`<div class="opt" style="${tstyle(tp)}">
    <div class="opt-h">${icon(tp, 18)}<a href="#/guide/${p.id}">${esc(p.title)}</a></div>
    <p class="small">${rs(p.problem)}</p>
    <div class="facts">${cost ? `<span class="money" title="${esc(cost.qtyLabel)}. ${esc(cost.basis)}">${inr(cost.lo, true)} – ${inr(cost.hi, true)}${cost.recurring ? " a year" : ""}</span>` : p.cost ? `<span class="money">${rs(p.cost.replace(/\s*\(indicative\)/, ""))}</span>` : ""}
      ${p.time ? `<span>⏱ ${esc(p.time)}</span>` : ""}<span>👥 ${esc(p.actors.slice(0, 2).join(", "))}</span></div>
    ${econ || down ? `<p class="watch"><b>Main risk.</b> ${rs(econ || down)}</p>` : ""}
    <div class="opt-a"><a class="small" href="#/guide/${p.id}">Steps, costs and simulator →</a>${onToggle ? `<button class="add ${inPlan ? "on" : ""}">${inPlan ? "✓ In plan" : "+ Add to plan"}</button>` : ""}</div></div>`);
  if (onToggle) el.querySelector(".add").onclick = () => onToggle(p);
  return el;
}

export function caseCard(c, { onTry } = {}) {
  const tr = CASE_TRY[c.case || c.id];
  const score = c.promise;
  const el = node(`<div class="case">
    <div class="case-h"><b>${esc(c.title)}</b>${statusChip(c.status)}</div>
    <div class="small muted">${esc(c.place?.city ? `${c.place.city}, ${c.place.country}` : c.place)}</div>
    ${c.lesson || c.lessons ? `<p>${esc(c.lesson || c.lessons)}</p>` : c.summary ? `<p>${esc(c.summary)}</p>` : ""}
    ${score != null ? `<div class="fit" title="${esc("Transfer score from 0 to 100, measuring how closely the conditions of this case match Bengaluru")}"><span>Fit with Bengaluru</span><div><i style="width:${Math.min(100, score)}%"></i></div><b>${Math.round(score)}</b></div>` : ""}
    ${c.missing_here?.length ? `<p class="small muted">Conditions that Bengaluru still lacks: ${esc(c.missing_here.map((m) => m.replace(/_/g, " ").replace(/ \((partial|absent)\)/, "")).join(", "))}</p>` : ""}
    ${tr && onTry ? `<button class="try">Apply here ▸</button>` : ""}</div>`);
  if (tr && onTry) el.querySelector(".try").onclick = () => onTry(c, tr);
  return el;
}

export function projectsList(b) {
  if (!b.projects_now.length) return `<p class="muted">No current projects have been recorded yet. <a href="${issueURL("4_project_update.yml", "Project: ")}" target="_blank">Add one</a>.</p>`;
  return `<div class="plist">${b.projects_now.map((p) => `<div class="proj"><div class="case-h"><b>${esc(p.name)}</b>${statusChip(p.status)}</div>
    <div class="small muted">${esc(p.agency)}${p.cost_crore ? ` · ${inr(p.cost_crore * 1e7)}` : ""}${p.end_year ? ` · due for completion in ${p.end_year}` : ""}</div>
    <p class="small">${rs(p.progress)}</p>${p.concerns.length ? `<p class="small watch"><b>Concerns:</b> ${esc(p.concerns.join("; "))}</p>` : ""}
    <p class="src">${p.sources.map((u, i) => `<a href="${esc(u)}" target="_blank" rel="noopener">source ${i + 1}</a>`).join(" · ")} · as of ${esc(p.as_of)} · <a href="${issueURL("4_project_update.yml", "Update: " + p.name)}" target="_blank">update</a></p></div>`).join("")}</div>`;
}

export function traditionsList(ids) {
  const ts = ids.map((i) => D.tr[i]).filter(Boolean);
  if (!ts.length) return `<p class="muted">No practices have been recorded yet. <a href="${issueURL("3_traditional_practice.yml", "Practice: ")}" target="_blank">Add a practice</a>.</p>`;
  return `<div class="tlist">${ts.map((t) => `<details class="trad"><summary><b>${esc(t.name)}</b> <span class="small muted">${esc(t.region)}</span> ${statusChip(t.status)}</summary>
    <p>${esc(t.how_it_works)}</p>${t.why_declined ? `<p class="small"><b>Why it declined:</b> ${esc(t.why_declined)}</p>` : ""}${t.modern_adaptation ? `<p class="small"><b>Today:</b> ${esc(t.modern_adaptation)}</p>` : ""}
    ${t.bengaluru_relevance ? `<p class="small"><b>For Bengaluru:</b> ${esc(t.bengaluru_relevance)}</p>` : ""}${t.cautions ? `<p class="small watch"><b>Caution:</b> ${esc(t.cautions)}</p>` : ""}
    ${t.sources.length ? `<p class="src">${t.sources.map((u, k) => `<a href="${esc(u)}" target="_blank" rel="noopener">source ${k + 1}</a>`).join(" · ")}</p>` : ""}</details>`).join("")}</div>`;
}

export function factsList(b) {
  return `<ul class="facts-l">${b.issue.facts.map((f) => `<li>${rs(f.text)} <span class="src">— ${srcLinks(f.source)}</span></li>`).join("")}</ul>`;
}

export function spendBlock(host, b, ink) {
  const rows = b.now.spend_2026_27.filter((r) => r.body.endsWith("Corporation") && r.crore);
  host.innerHTML = `${rows.length ? `<h3>Budgeted expenditure by corporation, 2026–27</h3><div class="c1"></div>` : ""}<p class="small muted">${rs(b.now.budget_note || "")}${rows.some((r) => r.shared?.length) ? ` Includes ${esc([...new Set(rows.flatMap((r) => r.shared))].join(", "))}, which are shared with other topics.` : ""}</p><div class="c2"></div>`;
  if (rows.length) barChart($(".c1", host), { bars: rows.map((r) => ({ label: r.body.replace(" City Corporation", ""), value: r.crore, color: ink, note: `${r.share_pct}% of its budget` })), valueFmt: (v) => inr(v * 1e7, true), unit: "" });
  const v = b.now.budget_vs_actual_2023_24;
  if (v.length) { $(".c2", host).innerHTML = `<h3>Actual expenditure compared with the budget, 2023–24 (% difference)</h3><div></div>`;
    barChart($(".c2 div", host), { bars: v.map((x) => ({ label: x.function, value: x.variance_pct, color: x.variance_pct < 0 ? "var(--s2)" : "var(--s1)", note: `budgeted ${inr(x.budget_crore * 1e7)}, spent ${inr(x.actual_crore * 1e7)}` })), unit: "% difference from budget", valueFmt: (x) => (x > 0 ? "+" : "") + x.toFixed(0) + "%" }); }
}

// Past-trend charts for each topic. Each entry: [title, draw(host)].
export function topicTrends(id) {
  const Tr = D.trends, C = D.city, out = [];
  const line = (key, ink, extra = {}) => (h) => { const t = Tr[key]; lineChart(h, { series: [{ name: t.title, points: t.points.map((p) => [p.year, p.value]), dots: true, color: ink }], unit: t.unit, yLabel: t.unit, ...extra });
    h.insertAdjacentHTML("beforeend", srcNote(t.source) + (t.note ? `<p class="src">Note: ${esc(t.note)}</p>` : "")); };
  const ink = "var(--ink)";
  if (id === "animals") { out.push(["Street dogs counted in city surveys", (h) => { barChart(h, { bars: Tr.dogs.points.map((p) => ({ label: `${p.year} survey`, value: p.value, color: ink, note: `${p.neutered}% sterilised` })), unit: "dogs" }); h.insertAdjacentHTML("beforeend", srcNote(Tr.dogs.source)); }]);
    out.push(["Share of street dogs sterilised, by zone, 2023 (birth control programmes usually aim for about 70% in every zone)", (h) => { barChart(h, { bars: C.dog_zones.filter((z) => z.zone !== "TOTAL").sort((a, b) => a.neutered_pct - b.neutered_pct).map((z) => ({ label: z.zone, value: z.neutered_pct, color: z.neutered_pct < 70 ? "var(--s2)" : ink, note: `${fmt(z.dogs)} dogs, ${fmt(z.dogs_per_km2)} per km²` })), unit: "%", max: 100, refValue: 70, refLabel: "70% threshold" }); h.insertAdjacentHTML("beforeend", srcNote("bbmp_dog_survey_report_2023")); }]); }
  if (id === "traffic") { out.push(["BMTC bus passenger trips per day (lakh)", line("bmtc", ink)]);
    out.push(["Share of motorised peak-hour trips by public transport and by car, 2015 and projected 2031 (%)", (h) => { lineChart(h, { series: Object.entries(Tr.mode_share.series).map(([k, v], i) => ({ name: k, points: v, dots: true, color: i ? "var(--s2)" : ink })), unit: "%", yLabel: "% of trips", markerX: 2026, markerLabel: "today" }); h.insertAdjacentHTML("beforeend", srcNote(Tr.mode_share.source) + `<p class="src">Note: ${esc(Tr.mode_share.note)}</p>`); }]); }
  if (id === "water") out.push(["Supply from the Cauvery (million litres per day)", line("water_supply", ink)]);
  if (id === "budget") out.push(["Annual payments by the former BBMP", (h) => { barChart(h, { bars: Tr.bbmp_budget.points.map((p) => ({ label: p.label, value: p.value, color: ink })), valueFmt: (v) => inr(v * 1e7, true) }); h.insertAdjacentHTML("beforeend", `<p class="small muted">Note: BE denotes a budget estimate; all other years are actual accounts.</p>` + srcNote(Tr.bbmp_budget.source)); }]);
  if (id === "underserved" || id === "food") { const hc = C.hces;
    out.push(["Monthly consumption expenditure per person by fractile, urban Karnataka, 2023–24", (h) => { barChart(h, { bars: hc.fractiles.map((f, i, a) => ({ label: `${f.range.replace("-", "–")}%${i === 0 ? " (lowest spending)" : i === a.length - 1 ? " (highest spending)" : ""}`, value: f.mpce, color: ink })), valueFmt: (v) => inr(v), refValue: hc.mpce.without_imputation, refLabel: "mean" }); h.insertAdjacentHTML("beforeend", srcNote("hces_2023_24_report")); }]);
    if (id === "food") out.push(["Monthly expenditure per person on food, by item, urban Karnataka, 2023–24", (h) => { const cats = Object.entries(hc.categories_rs_per_person_month).slice(0, 13); barChart(h, { bars: cats.sort((a, b) => b[1] - a[1]).map(([k, v]) => ({ label: k, value: v, color: ink })), valueFmt: (v) => inr(v) }); h.insertAdjacentHTML("beforeend", srcNote("hces_2023_24_report")); }]); }
  if (id === "power") { const s = C.sldc; out.push([`Sources of Karnataka's electricity supply at ${s.time.slice(11, 16)} on ${s.time.slice(0, 10)} (MW)`, (h) => { barChart(h, { bars: Object.entries(s.supply_mw).sort((a, b) => b[1] - a[1]).map(([k, v]) => ({ label: k.replace(/_/g, " "), value: v, color: ink })), unit: "MW" }); h.insertAdjacentHTML("beforeend", srcNote(s.source)); }]); }
  if (id === "weather") { const r = C.rain; out.push([`Karnataka districts by rainfall category, ${r.period}`, (h) => { barChart(h, { bars: [["Large deficit", r.large_deficient], ["Deficient", r.deficient], ["Normal", r.normal], ["Excess", r.excess + r.large_excess]].map(([k, v]) => ({ label: k, value: v, color: k === "Normal" || k === "Excess" ? ink : "var(--s2)" })), unit: "districts" }); h.insertAdjacentHTML("beforeend", srcNote(r.source)); }]); }
  const shakti = ["Women's bus travel after free fares (Shakti scheme, from June 2023)", (h) => { h.innerHTML = `<div class="bigstat"><b>2.5×</b><span>Women's average daily ridership on BMTC buses rose about two and a half times after travel became free for women, and it stayed at the higher level through January 2025. Eastern and peri-urban neighbourhoods with many migrant women gained least.</span></div>` + srcNote("apu_shakti_2025"); }];
  if (id === "womens_safety" || id === "traffic") out.push(shakti);
  if (id === "womens_safety") { out.push(["Crimes against women registered by the police", line("women_crime", ink)]); out.push(["Sexual assault and harassment cases registered by the police", line("harassment", ink)]); }
  if (id === "crime") { out.push(["Property offences and cybercrime cases registered", (h) => { lineChart(h, { series: [{ name: "Property offences", points: Tr.property_crime.points.map((p) => [p.year, p.value]), dots: true, color: ink }, { name: "Cybercrime", points: Tr.cybercrime.points.map((p) => [p.year, p.value]), dots: true, color: "var(--s2)" }], unit: "cases", yLabel: "cases per year" }); h.insertAdjacentHTML("beforeend", srcNote("dh_property_crime_2024; tnm_cyber_2024")); }]);
    out.push(["All criminal cases registered", line("total_crime", ink)]); }
  if (id === "road_safety") { out.push(["Road accidents recorded per year", line("road_accidents", ink)]); out.push(["For comparison: road deaths in Tamil Nadu after the 2016 reforms", line("tn_road_deaths", ink)]); out.push(["Road-rage cases registered per year", line("road_rage", ink)]); }
  const O = D.open || {};
  const ym = (m) => +m.slice(0, 4) + (+m.slice(5, 7) - 1) / 12;
  if (id === "air") {
    out.push(["Greenhouse-gas emissions by sector, 2019 (million tonnes CO₂e)", (h) => { const P = vals("air"); barChart(h, { bars: [["Electricity", P.share_electricity_pct], ["Transport", P.share_transport_pct], ["Waste", P.share_waste_pct], ["Other fuel in buildings and industry", P.share_other_energy_pct]].map(([l, v]) => ({ label: l, value: P.ghg_2019_mt * v / 100, color: ink, note: v + "%" })), unit: "million t CO₂e", decimals: 1 });
      h.insertAdjacentHTML("beforeend", `<p class="small muted">Source: city emissions inventory in the Bengaluru Climate Action Plan, 2023. ${srcShort("bcap_summary_2023")}</p>`); }]);
    out.push(["Sources of PM2.5 (% of concentration)", (h) => { const P = vals("air"); barChart(h, { bars: [["Vehicle exhaust", P.src_vehicle_pct], ["Road and building dust", P.src_dust_pct], ["Burning waste in the open", P.src_burning_pct], ["Everything else", 100 - P.src_vehicle_pct - P.src_dust_pct - P.src_burning_pct]].map(([l, v]) => ({ label: l, value: v, color: l === "Everything else" ? "var(--s2)" : ink })), unit: "% of PM2.5", decimals: 0 });
      h.insertAdjacentHTML("beforeend", `<p class="small muted">Source: modelled source shares for Greater Bengaluru. ${srcShort("guttikunda_2019_blr_air")}</p>`); }]);
    if (O.openaq?.stations?.length) out.push(["Average PM2.5 at the city's monitoring stations over the past 12 months (µg/m³)", (h) => { const A = O.openaq, st = A.stations.filter((x) => x.monitor && x.pm25 != null && x.days >= 120);
      barChart(h, { bars: st.map((x) => ({ label: x.name.replace(/,?\s*(Bengaluru|Bangalore).*$/, "").replace(/_/g, " "), value: x.pm25, color: x.pm25 > 40 ? "var(--s2)" : ink, note: `${x.days} days measured; ${fmt(x.over_india)} days above India's daily limit` })), unit: "µg/m³", decimals: 0, refValue: 40, refLabel: "India yearly limit 40" });
      h.insertAdjacentHTML("beforeend", `<p class="small muted">${esc(A.source)}. ${esc(A.note)} Refreshed ${esc(A.fetched)}.</p>`); }]);
    if (O.openaq?.monthly?.length > 3) out.push(["Monthly average PM2.5 across monitoring stations (µg/m³)", (h) => { const ms = O.openaq.monthly, x0 = ym(ms[0].month), x1 = ym(ms.at(-1).month);
      lineChart(h, { series: [{ name: "PM2.5, average of monitors", points: ms.map((m) => [ym(m.month), m.pm2_5]), color: ink }, { name: "India yearly limit (40)", points: [[x0, 40], [x1, 40]], color: "var(--s2)" }], unit: "µg/m³", yMin: 0, decimals: 0 }); }]);
  }
  if (O.air && ["air", "traffic", "greening", "weather", "underserved"].includes(id)) out.push(["Monthly average PM2.5 concentration, modelled (µg/m³)", (h) => { const a = O.air, ms = a.monthly, x0 = ym(ms[0].month), x1 = ym(ms[ms.length - 1].month);
    lineChart(h, { series: [{ name: "PM2.5 (model estimate)", points: ms.map((m) => [ym(m.month), m.pm2_5]), color: ink }, { name: "WHO daily guideline (15)", points: [[x0, 15], [x1, 15]], color: "var(--s2)" }], unit: "µg/m³", yLabel: "µg/m³", decimals: 0 });
    const L = a.last_year; h.insertAdjacentHTML("beforeend", `<p class="small">Over the past ${fmt(L.days)} days the average concentration was <b>${fmt(L.pm25_mean, 0)} µg/m³</b>, ${fmt(L.pm25_mean / a.guides.who_annual_pm25, 0)} times the WHO annual guideline of 5 µg/m³. The WHO daily guideline was exceeded on <b>${fmt(L.days_over_who_24h)}</b> days and India's daily limit of 60 µg/m³ on <b>${fmt(L.days_over_india_24h)}</b>.</p><p class="small muted">Source: ${esc(a.source)} Refreshed ${esc(a.fetched)}. Note: ground monitors operated by the CPCB can record higher values near busy roads.</p>`); }]);
  if (O.power && id === "weather") { const rows = O.power.annual;
    out.push(["Annual mean temperature (°C)", (h) => { lineChart(h, { series: [{ name: "Yearly average (°C)", points: rows.filter((r) => r.temp_c != null).map((r) => [r.year, r.temp_c]), dots: true, color: ink }], unit: "°C", yLabel: "°C", yMin: Math.floor(Math.min(...rows.map((r) => r.temp_c ?? 99))) - 1, decimals: 1 }); h.insertAdjacentHTML("beforeend", `<p class="small muted">${esc(O.power.source)}. Refreshed ${esc(O.power.fetched)}.</p>`); }]);
    out.push(["Annual rainfall (mm)", (h) => { lineChart(h, { series: [{ name: "Rain (mm)", points: rows.filter((r) => r.rain_mm != null).map((r) => [r.year, r.rain_mm]), dots: true, color: ink }], unit: "mm", yLabel: "mm a year" }); h.insertAdjacentHTML("beforeend", `<p class="small muted">${esc(O.power.source)}.</p>`); }]); }
  if (O.power?.solar?.sun_kwh_m2_day_10y && (id === "power" || id === "buildings")) out.push(["Solar resource", (h) => { const k = O.power.solar.sun_kwh_m2_day_10y;
    h.innerHTML = `<div class="bigstat"><b>${fmt(k, 1)} kWh</b><span>of solar energy falls on each square metre per day on average over ten years. A 1 kW rooftop system therefore generates about <b>${fmt(k * 0.75, 1)} kWh per day</b>, or about <b>${fmt(Math.round(k * 0.75 * 365 / 10) * 10, 0)} kWh per year</b>.</span></div><p class="small muted">${esc(O.power.source)}. Refreshed ${esc(O.power.fetched)}.</p>`; }]);
  if (id === "greening" || id === "buildings") out.push(["Change in land cover, 1973–2025 (% change in area)", (h) => { const t = Tr.land_cover; barChart(h, { bars: t.points.map((p) => ({ label: p.label, value: p.value, color: p.value < 0 ? "var(--s2)" : ink })), unit: "% change", valueFmt: (x) => (x > 0 ? "+" : "") + fmt(x, 0) + "%" }); h.insertAdjacentHTML("beforeend", `<p class="small">Over five decades the built-up area grew more than elevenfold while about nine-tenths of the vegetation and four-fifths of the water bodies disappeared.</p>` + srcNote(t.source)); }]);
  if (id === "waste") out.push(["Waste generated per day in Bengaluru", (h) => { const t = Tr.waste_generation; barChart(h, { bars: t.points.map((p) => ({ label: p.label, value: (p.lo + p.hi) / 2, color: ink, note: p.lo === p.hi ? "" : `range reported: ${fmt(p.lo)}–${fmt(p.hi)}` })), unit: "tonnes per day", valueFmt: (x) => fmt(x, 0) }); h.insertAdjacentHTML("beforeend", srcNote(t.source) + `<p class="src">Note: ${esc(t.note)}</p>`); }]);
  if (id === "greening") out.push(["Tree cover", (h) => { h.innerHTML = `<div class="bigstat"><b>14.7%</b><span>of the city's area is under tree cover, much of it concentrated in a few parks and reserves. About <b>19,000</b> trees were felled between 2023 and 2026.</span></div>` + srcNote("dh_biodiversity_tree_cover; dh_trees_axed_2026"); }]);
  return out;
}

const srcShort = (s) => s.split(";").map((x) => D.content.evidence[x.trim()]).filter(Boolean).map((e) => (e.url ? `<a href="${esc(e.url)}" target="_blank" rel="noopener" title="${esc(e.title)}">source ↗</a>` : `<span title="${esc(e.title)}">source</span>`) + srcAge(e)).join(" ");
const tiles = (ks) => ks.map((k) => ({ value: k.v, label: k.l, note: k.s ? `<span class="src">${srcShort(k.s)}</span>` : "" }));
export function keyTiles(host, t) {
  statTiles(host, tiles(t.key || []));
  const extra = [...(t.harm || [])], O = D.open || {};
  if (O.air?.last_year?.pm25_mean && ["air", "traffic", "roads", "waste", "greening"].includes(t.id)) extra.push({ v: `${fmt(O.air.last_year.pm25_mean, 0)} µg/m³`, l: `The average PM2.5 concentration over the past year was ${fmt(O.air.last_year.pm25_mean / 5, 0)} times the WHO annual guideline.`, s: "" , note: "model estimate, Open-Meteo" });
  if (!extra.length) return;
  const h = document.createElement("div"); h.className = "harm";
  h.innerHTML = `<h3>${icon("greening", 16)} Effects on health and the environment</h3><div></div>`; host.after(h);
  statTiles(h.lastElementChild, extra.map((k) => ({ value: k.v, label: k.l, note: k.s ? `<span class="src">${srcShort(k.s)}</span>` : esc(k.note || "") })));
}
export { more };

// "Checked against the past": the model run from an earlier year, compared with what was recorded.
const VERD = { matches: ["✓ agrees", "good"], close: ["≈ close", "warn"], off: ["✗ does not agree", "bad"] };
export function calibrationBlock(host, topic) {
  const cs = (D.calibration || []).filter((c) => !topic || c.topic === topic); if (!cs.length) { host.closest(".card")?.remove(); return; }
  host.innerHTML = cs.map((c) => `<div class="calib"><div class="calib-h"><b>${esc(c.what)}</b><span class="verd ${VERD[c.verdict][1]}">${VERD[c.verdict][0]}</span></div>
    <div class="calib-n"><div><span>Model</span><b>${typeof c.model === "number" ? fmt(c.model) : esc(c.model)} <small>${esc(c.unit)}</small></b></div><div><span>Recorded</span><b>${typeof c.observed === "number" ? fmt(c.observed) : esc(c.observed)} <small>${esc(c.unit)}</small></b></div></div>
    ${c.series ? `<div class="calib-c"></div>` : ""}${c.extra ? `<p class="small">${esc(c.extra)}</p>` : ""}<p class="small muted">${esc(c.note)}</p>${srcNote(c.source)}</div>`).join("");
  host.querySelectorAll(".calib-c").forEach((h, i) => { const c = cs.filter((x) => x.series)[i];
    lineChart(h, { series: [{ name: "Model", points: c.series.model, color: "var(--ink, var(--s1))" }, { name: "Recorded", points: c.series.observed, dots: true, dotsOnly: true, color: "var(--s2)" }], unit: c.unit, yLabel: c.unit, height: 180 }); });
}

// Satellite land cover, hot-season ground temperature and WorldPop population for one ward.
export function satWardBlock(host, w) {
  const O = D.open || {}, L = O.land?.wards?.[w.no], H = O.heat?.wards?.[w.no], P = O.pop?.wards?.[w.no];
  if (!L && !H && P == null) { host.innerHTML = `<p class="small muted">Satellite tree cover, ground heat and population arrive with the next weekly data refresh.</p>`; return; }
  const census = w.pop * D.growth, rows = [];
  const cityNow = D.wards.reduce((t, u) => t + u.pop, 0) * D.growth, Ps = P != null ? P / O.pop.city * cityNow : null;   // WorldPop pattern scaled to the city total
  if (L) rows.push(["greening", "Tree cover", pct(L.tree), `city ${pct(O.land.city.tree)}`], ["buildings", "Built up", pct(L.built), `city ${pct(O.land.city.built)}`]);
  if (H) rows.push(["weather", "Ground temperature, hot season", `${fmt(H.lst_c, 1)} °C`, `${H.vs_city >= 0 ? "+" : ""}${fmt(H.vs_city, 1)} °C vs city`]);
  if (P != null) rows.push(["underserved", "People living here (WorldPop pattern)", fmt(Math.round(Ps / 100) * 100), `${fmt(Ps / w.area)} per km²; from the 2011 census grown evenly: ${fmt(Math.round(census / 100) * 100)}`]);
  host.innerHTML = `<table class="osm"><tbody>${rows.map(([t, l, v, c]) => `<tr style="${tstyle(t)}"><td>${icon(t, 14)} ${esc(l)}</td><td><b>${v}</b></td><td>${c}</td></tr>`).join("")}</tbody></table>
    <p class="small muted">${[L && `Land cover: ${esc(O.land.source)} (${O.land.year}).`, H && `Heat: ${esc(O.heat.source)}, ${esc(O.heat.season)}; ${esc(O.heat.note)}`, P != null && `Population: ${esc(O.pop.source)}. WorldPop's own total for these wards (${fmt(O.pop.city / 1e6, 1)} million) is far below other estimates, so only its pattern is used: each ward's share of WorldPop people times the city's estimated ${fmt(cityNow / 1e6, 1)} million. A big gap from the census line means the ward has grown (or shrunk) much faster than the city.`].filter(Boolean).join(" ")}</p>`;
}

// How much of the real total OpenStreetMap holds, where we know the real total.
export function osmCoverage() {
  const c = D.open?.osm?.city; if (!c) return {};
  return { streetlights: c.streetlights / 530000,          // the city manages over 5.3 lakh streetlights (nk_streetlights_2025)
    bus_stops: Math.min(1, c.bus_stops / (D.stops?.length || 1)) };   // stops in the BMTC timetable
}

// What volunteers have mapped in OpenStreetMap for one ward, next to the city's typical ward.
export function osmWardBlock(host, w) {
  const O = D.open?.osm; if (!O) { host.innerHTML = `<p class="small muted">OpenStreetMap counts arrive with the next weekly data refresh.</p>`; return; }
  const x = O.wards[w.no] || {}, pop = w.pop * D.growth, med = (f) => { const v = D.wards.map((u) => f(O.wards[u.no] || {}, u)).filter((v) => v != null && isFinite(v)).sort((a, b) => a - b); return v[Math.floor(v.length / 2)]; };
  const C = osmCoverage(), cov = (k) => (C[k] != null ? ` <span class="cov" title="Share of the real total that is mapped in OpenStreetMap">${C[k] < 0.1 ? "only " : "about "}${pct(C[k])} mapped</span>` : "");
  const rows = [
    ["roads", "Footpath per km of road", (o) => (o.road_km ? o.footpath_km / o.road_km : null), (v) => `${fmt(v, 2)} km`],
    ["womens_safety", "Streetlights per km of road", (o) => (o.road_km ? o.streetlights / o.road_km : null), (v) => fmt(v, 1)],
    ["traffic", "Bus stops with a shelter", (o) => (o.bus_stops ? o.bus_shelters / o.bus_stops : null), (v) => pct(v)],
    ["underserved", "Public toilets per 10,000 people", (o, u) => 1e4 * (o.toilets || 0) / (u.pop * D.growth), (v) => fmt(v, 1)],
    ["greening", "Park area, share of ward", (o, u) => (o.park_ha || 0) / (u.area * 100), (v) => pct(v)],
  ];
  host.innerHTML = `<table class="osm"><thead><tr><th></th><th>This ward</th><th>Typical ward</th></tr></thead><tbody>${rows.map(([t, label, f, show]) => { const v = f(x, w), m = med(f);
    const key = { "Streetlights per km of road": "streetlights", "Bus stops with a shelter": "bus_stops" }[label];
    return `<tr style="${tstyle(t)}"${key && C[key] < 0.1 ? ' class="weak"' : ""}><td>${icon(t, 14)} ${esc(label)}${key ? cov(key) : ""}</td><td><b>${v == null ? "–" : show(v)}</b></td><td>${m == null ? "–" : show(m)}</td></tr>`; }).join("")}</tbody></table>
    <p class="small">Counted: ${fmt(x.road_km, 1)} km of road, ${fmt(x.footpath_km, 1)} km of footpath, ${fmt(x.streetlights)} streetlights, ${fmt(x.bus_stops)} bus stops, ${fmt(x.toilets)} public toilets, ${fmt(x.parks)} parks (${fmt(x.park_ha, 1)} ha).</p>
    <p class="small muted">${esc(O.note)} You can add what is missing at <a href="https://www.openstreetmap.org/#map=16/${w.lat}/${w.lon}" target="_blank" rel="noopener">openstreetmap.org ↗</a>. Data as of ${esc((O.osm_data_as_of || O.fetched || "").slice(0, 10))}; © OpenStreetMap contributors.</p>`;
}
