import * as M from "../models.js";
import { lineChart, statTiles, SERIES } from "../charts.js";
import { D, $, $$, esc, node, fmt, vals, inr, rs, icon, tstyle, chip, srcLinks, evLink, issueURL, setNav, crumbs, more } from "../util.js";
import { T, TOPICS, GLOSSARY, REPO, SITE_TITLE, TECH, LAWS, MODEL_LIST, METHOD_LIST } from "../config.js";
import { sliderBlock, caseCard, traditionsList, calibrationBlock } from "../widgets.js";
import { linked } from "../links.js";
import { xbtn, PATHWAY_MODELS } from "../explain.js";
const MODEL_OF = { water: ["water_balance"], waste: ["waste_fod"], air: ["carbon_pathway", "pm_rollback"], traffic: ["bpr"], animals: ["dogs", "rabies"], flooding: ["rational"], food: ["footprint"],
  road_safety: ["nilsson"], power: ["dispatch"], buildings: ["rules_solar"], budget: ["unit_cost"], underserved: ["case_fit"], weather: ["alerts"] };
import { tryPanel } from "../try.js";
import { deliveryCard, wireDelivery } from "../delivery.js";
import { overlapSection, wardCompare, combosSection } from "./combine.js";

const SCALES = { household: "Home", building: "Building", apartment: "Apartment", campus: "Campus", ward: "Ward", city: "City", region: "Region", regional: "Region", state: "State" };
const topicOfPb = (p) => TOPICS.find((t) => D.byIssue[t.id]?.playbooks.includes(p.id))?.id || TOPICS.find((t) => p.topics.some((x) => D.byIssue[t.id]?.config.topics.includes(x)))?.id || "budget";

export function pageGuide(app, id) {
  const p = D.pb[id]; if (!p) { location.hash = "#/"; return; } setNav("");
  const tp = topicOfPb(p);
  app.innerHTML = `${crumbs(`<a href="#/topic/${tp}">${esc(T[tp].name)}</a>`, "Guide")}
    <section class="hero" style="${tstyle(tp)}"><div class="hero-t">${icon(tp, 36)}<div><h1>${esc(p.title)}</h1><p>${rs(p.problem)}</p></div></div><div class="tl"></div></section>
    <div class="card tryc"><h2>Simulator: a household, a street, a ward or the whole city</h2><div class="tryh"></div></div>
    <div class="card"><h2>Implementation steps</h2><ol class="steps2">${p.steps.map((s, i) => `<li><span class="n">${i + 1}</span><div><b>${esc(s.step)}</b><p>${rs(s.detail)}</p>${s.who ? `<span class="who">👥 ${esc(s.who)}</span>` : ""}</div></li>`).join("")}</ol></div>
    <div class="g2"><div class="card"><h2>Requirements</h2><ul class="need">${p.components.map((c) => `<li><b>${esc(c.item)}</b> ${rs(c.what)}${c.spec ? ` <span class="muted small">(${rs(c.spec)})</span>` : ""}</li>`).join("")}</ul></div>
      <div class="card"><h2>Benefits and risks</h2>${p.benefits.length ? `<h3 class="good-t">Benefits</h3><ul>${p.benefits.map((d) => `<li>${rs(d)}</li>`).join("")}</ul>` : ""}<h3 class="bad-t">Risks and drawbacks</h3><ul>${p.downsides.map((d) => `<li>${rs(d)}</li>`).join("")}</ul>
        ${(p.economic || []).length ? `<h3 class="bad-t">Financial risks</h3><ul>${p.economic.map((d) => `<li>${rs(d)}</li>`).join("")}</ul>` : ""}</div></div>
    ${p.plan ? `<div class="card"><h2>Costs</h2><p class="bigcost">${inr(p.plan.low)} – ${inr(p.plan.high)} <span>${esc(p.plan.unit)}${p.plan.recurring === "per year" ? ", every year" : ""}</span></p><p class="small">${rs(p.plan.basis)}. Open a <a href="#/wards">ward page</a> to see it scaled to that ward.</p></div>` : ""}
    ${deliveryCard(p)}
    <div class="g2"><div class="card"><h2>Applicable rules and regulations</h2>${p.rules.length ? `<ul>${p.rules.map((r) => `<li>${rs(r)}</li>`).join("")}</ul>` : `<p class="muted">None listed yet.</p>`}${p.bengaluru_notes ? `<p><b>In Bengaluru:</b> ${rs(p.bengaluru_notes)}</p>` : ""}</div>
      <div class="card"><h2>Where it has been implemented</h2><div class="cases"></div></div></div>
    ${p.traditions.length ? `<div class="card">${more("Traditional practices behind it", traditionsList(p.traditions), true)}</div>` : ""}
    <p class="small muted">Draft guide (${esc(p.verification.replace("_", " "))}); costs are indicative. ${p.evidence_ids.length ? "Sources: " + srcLinks(p.evidence_ids.join(";")) : ""}</p>
    <p><a class="btn primary" href="${issueURL("2_improve_playbook.yml", "Improve guide: " + p.id)}" target="_blank">Improve this guide</a></p>`;
  statTiles($(".tl", app), [{ value: p.scale.map((s) => SCALES[s] || s).join(", "), label: "who it's for" }, { value: esc(p.actors.slice(0, 2).join(", ")), label: "who acts" }, { value: rs(p.cost || "–"), label: "cost (indicative)" }, { value: esc(p.time || "–"), label: "time" }]);
  wireDelivery(app);
  tryPanel($(".tryh", app), p);
  const ch = $(".cases", app); const ex = p.examples.map((c) => D.cs[c]).filter(Boolean);
  ex.forEach((c) => ch.appendChild(caseCard(c))); if (!ex.length) ch.innerHTML = `<p class="muted">No examples linked yet.</p>`;
}

// Past series on one chart. Different units are compared as an index (first year = 100).
export function pageTrends(app) {
  setNav("trends");
  const Tr = D.trends, keys = Object.keys(Tr).filter((k) => Tr[k].points?.length > 1 && Tr[k].points[0].year != null);
  const tops = { dogs: "animals", bmtc: "traffic", water_supply: "water", women_crime: "womens_safety", harassment: "womens_safety", total_crime: "crime", property_crime: "crime", cybercrime: "crime",
    road_accidents: "road_safety", road_rage: "road_safety", tn_road_deaths: "road_safety", waste_generation: "waste" };
  const PRESETS = [
    [["women_crime", "total_crime"], "Have registered crimes against women grown faster than crime overall?", "Both series count cases registered by the police, so both rise when reporting becomes easier; the comparison of their growth is more informative than either level."],
    [["women_crime", "harassment"], "Have sexual assault and harassment cases grown in step with all crimes against women?", "Both are registered cases and are affected by reporting."],
    [["property_crime", "cybercrime"], "Is crime shifting from physical theft towards fraud committed online?", "Only two years are available for each series, so the comparison is indicative."],
    [["road_accidents", "tn_road_deaths"], "How does Bengaluru's recent trend compare with that of Tamil Nadu, which set and met a reduction target after 2016?", "The two series measure different things (accidents in one city and deaths across a state) over different years, and are compared only as indices of change."],
    [["road_rage", "road_accidents"], "Have road-rage cases risen alongside road accidents?", "Road-rage counts are small, so a few cases change the index a great deal."],
    [["bmtc", "water_supply"], "How have bus ridership and the city's water supply changed over the same decade?", "The series are unrelated in cause and are shown together only to contrast a service that shrank with one that expanded."],
  ];
  app.innerHTML = `${crumbs("Trends")}<h1>Compare trends</h1>
    <p class="lead">Each suggested comparison below poses a question that two series can help answer. Series measured in different units are shown as an index, so that their rates of change rather than their sizes are compared, and both series are indexed to the same year where possible.</p>
    <div class="card"><h2>Suggested comparisons</h2><div class="presets">${PRESETS.map(([ks, q], i) => `<button type="button" class="preset" data-i="${i}">${ks.map((k) => chip(tops[k] || "budget")).join("")}<span>${esc(q)}</span></button>`).join("")}</div></div>
    <div class="grid-sim"><div class="card"><h3>Or choose series</h3><div class="pick">${keys.map((k) => `<label class="act">${chip(tops[k] || "budget")}<input type="checkbox" value="${k}" ${PRESETS[0][0].includes(k) ? "checked" : ""}><span>${esc(Tr[k].title)}</span></label>`).join("")}</div>
      <label class="row" style="margin-top:8px"><input type="checkbox" class="ix"> Always show as an index</label></div>
      <div class="card"><p class="tq"></p><div class="ch"></div><div class="tab"></div><p class="small muted tcav"></p><div class="src-l small"></div></div></div>`;
  let cav = PRESETS[0][2], question = PRESETS[0][1];
  const draw = () => { const sel = $$(".pick input:checked", app).map((i) => i.value); if (!sel.length) { $(".ch", app).innerHTML = `<p class="muted">Select at least one series.</p>`; return; }
    const units = new Set(sel.map((k) => Tr[k].unit)), ix = $(".ix", app).checked || units.size > 1;
    const start = Math.max(...sel.map((k) => Tr[k].points[0].year)), common = sel.every((k) => Tr[k].points.some((p) => p.year === start));
    const base = (k) => (common ? Tr[k].points.find((p) => p.year === start) : Tr[k].points[0]).value;
    const used = new Set(), colOf = (k, i) => { const c = T[tops[k]]?.ink; if (c && !used.has(c)) { used.add(c); return c; } return SERIES[(i + 1) % SERIES.length]; };
    lineChart($(".ch", app), { series: sel.map((k, i) => ({ name: Tr[k].title, color: colOf(k, i), dots: true, points: Tr[k].points.map((p) => [p.year, ix ? 100 * p.value / base(k) : p.value]) })),
      unit: ix ? "(index)" : [...units][0], yLabel: ix ? (common ? `Index: ${start} = 100` : "Index: first year of each series = 100") : [...units][0], height: 320 });
    $(".tq", app).innerHTML = question ? `<b>${esc(question)}</b>` : "";
    $(".tab", app).innerHTML = `<table class="ptable"><thead><tr><th>Series</th><th class="num">From</th><th class="num">To</th><th class="num">Change</th><th class="num">Per year</th></tr></thead><tbody>${sel.map((k) => { const P = Tr[k].points, a = P[0], z = P.at(-1), yrs = z.year - a.year;
      const ch = 100 * (z.value / a.value - 1), py = yrs > 0 ? 100 * ((z.value / a.value) ** (1 / yrs) - 1) : null;
      return `<tr><td>${esc(Tr[k].title)}</td><td class="num">${fmt(a.value)} (${a.year})</td><td class="num">${fmt(z.value)} (${z.year})</td><td class="num">${ch > 0 ? "+" : ""}${fmt(ch, 0)}%</td><td class="num">${py == null ? "–" : (py > 0 ? "+" : "") + fmt(py, 1) + "%"}</td></tr>`; }).join("")}</tbody></table>`;
    $(".tcav", app).textContent = (cav ? "Note: " + cav + " " : "") + (ix && !common ? "The series start in different years, so each is indexed to its own first year." : "") + " The per-year figure is the compound annual rate of change between the first and last values.";
    $(".src-l", app).innerHTML = "Sources: " + sel.map((k) => srcLinks(Tr[k].source)).join("; "); };
  $$(".pick input, .ix", app).forEach((i) => (i.onchange = () => { cav = ""; question = ""; draw(); }));
  $$(".preset", app).forEach((b) => (b.onclick = () => { const [ks, q, c] = PRESETS[+b.dataset.i]; $$(".pick input", app).forEach((i) => (i.checked = ks.includes(i.value))); question = q; cav = c; draw(); $(".ch", app).scrollIntoView({ behavior: "smooth", block: "center" }); }));
  draw();
}

// Search everything on the site; also explains terms.
export function pageSearch(app, q0 = "") {
  setNav("");
  app.innerHTML = `${crumbs("Search and explain")}<h1>Search and explain</h1><p class="lead">Ask about a topic, a method, a place or a word. Results come from this site's library.</p>
    <div class="card"><input class="bigsearch" type="search" placeholder="e.g. recharge wells, Singapore, dog bites, MLD, black spot" value="${esc(q0)}"><div class="res"></div></div>`;
  const inp = $(".bigsearch", app);
  const go = () => { const q = inp.value.trim().toLowerCase(), h = $(".res", app); if (q.length < 2) { h.innerHTML = `<p class="muted">Type at least two letters.</p>`; return; }
    const words = q.split(/\s+/), hit = (s) => words.every((w) => String(s).toLowerCase().includes(w));
    const R = [];
    Object.entries(GLOSSARY).forEach(([k, v]) => { if (hit(k + " " + v)) R.push(["Meaning", `<b>${esc(k)}</b>: ${esc(v)}`, 0]); });
    TOPICS.forEach((t) => { if (hit(t.name + " " + t.blurb)) R.push(["Topic", `<a href="#/topic/${t.id}">${esc(t.name)}</a> · ${esc(t.blurb)}`, 1]); });
    D.content.playbooks.forEach((p) => { if (hit(p.title + " " + p.problem + " " + p.steps.map((s) => s.step + " " + s.detail).join(" "))) R.push(["Guide", `<a href="#/guide/${p.id}">${esc(p.title)}</a> · ${rs(p.problem)}`, 2]); });
    D.content.cases.forEach((c) => { if (hit(c.title + " " + c.place.city + " " + c.place.country + " " + c.summary + " " + c.lessons)) R.push(["Case", `<b>${esc(c.title)}</b> (${esc(c.place.city)}, ${esc(c.place.country)}) · ${esc(c.summary)}`, 3]); });
    D.content.projects.forEach((p) => { if (hit(p.name + " " + p.description + " " + p.progress)) R.push(["Bengaluru project", `<b>${esc(p.name)}</b> · ${rs(p.progress)}`, 3]); });
    D.content.traditions.forEach((t) => { if (hit(t.name + " " + t.region + " " + t.how_it_works)) R.push(["Traditional practice", `<b>${esc(t.name)}</b> (${esc(t.region)}) · ${esc(t.how_it_works.slice(0, 160))}…`, 4]); });
    Object.entries(TECH).forEach(([tp, xs]) => xs.forEach(([n, k, d]) => { if (hit(n + " " + d)) R.push(["Tech or app", `${chip(tp)} <b>${esc(n)}</b> · ${esc(d)}`, 4]); }));
    Object.entries(LAWS).forEach(([tp, xs]) => xs.forEach(([n, d]) => { if (hit(n + " " + d)) R.push(["Law", `${chip(tp)} <b>${esc(n)}</b> · ${esc(d)}`, 4]); }));
    R.sort((a, b) => a[2] - b[2]);
    h.innerHTML = R.length ? `<p class="small muted">${R.length} results</p><ul class="results">${R.slice(0, 60).map(([k, html]) => `<li><span class="rk">${k}</span>${html}</li>`).join("")}</ul>`
      : `<p>Nothing found. <a href="${issueURL("1_solution_or_case.yml", "Question: " + inp.value)}" target="_blank">Ask the question on GitHub</a> and it will be answered in a future update.</p>`;
    history.replaceState(null, "", "#/search/" + encodeURIComponent(inp.value)); };
  inp.oninput = go; inp.focus(); if (q0) go();
}

export function pageCombine(app) {
  setNav("combine");
  const W = vals("water"), Wa = vals("waste"), Tt = vals("traffic"), Dg = vals("dogs");
  const st = { demand_cut_pct: W.demand_cut_pct, reuse_pct: W.reuse_pct, nrw_pct: W.nrw_pct, segregation_pct: Wa.segregation_pct, wet_processed_pct: Wa.wet_processed_pct, pt_share_pct: Tt.pt_share_pct, pricing_reduction_pct: Tt.pricing_reduction_pct, sterilisations_per_yr: Dg.sterilisations_per_yr, food_link: 0.5 };
  app.innerHTML = `${crumbs("Combine")}<h1>Combining problems and choices</h1>
    <p class="lead">This page brings the topics together. It shows where in the city several problems coincide, lets readers test whether two problems tend to occur in the same wards, sets out which problems are better solved together, and models how choices in one sector change outcomes in others.</p>
    <div class="card ovc"></div><div class="card wcc"></div><div class="card cbc"></div>
    <div class="card"><h2>Linked city model: population, water, waste, traffic and power</h2><p class="small">A single population projection drives water demand, waste and traffic together. Electric two-wheelers and buses add to the evening peak in electricity demand, and pumping water draws power throughout the day.</p>
      <div class="grid-sim"><div class="lsl"></div><div><div class="out lout"></div><div class="g2"><div class="l1"></div><div class="l2"></div><div class="l3"></div><div class="l4"></div></div></div></div></div>
    <h2 style="margin-top:20px">Choices across sectors, 2035</h2><p class="small">The sliders change water, waste, traffic and dog-sterilisation choices together. They are linked through waste: processing more wet waste reduces the food left on streets for dogs, and the share of their food that comes from waste is an assumption that can be varied.</p>
    <div class="grid-sim"><div class="card"><div class="sl"></div><div class="slider"><label><span>Share of dogs' food that comes from waste (assumption)</span><b><span class="fl">50</span>%</b></label><input class="link" type="range" min="0" max="100" step="5" value="50"></div></div>
      <div><div class="out cout2"></div><div class="g2"><div class="c1"></div><div class="c2"></div><div class="c3"></div><div class="c4"></div></div></div></div>`;
  const pick = (m, ids, tp) => { const h = node(`<div><h3>${chip(tp)}</h3></div>`); $(".sl", app).appendChild(h); sliderBlock(h, m, ids, st, draw); };
  function draw() {
    const w0 = M.water(W), w1 = M.water({ ...W, demand_cut_pct: st.demand_cut_pct, reuse_pct: st.reuse_pct, nrw_pct: st.nrw_pct });
    const a0 = M.waste(Wa), a1 = M.waste({ ...Wa, segregation_pct: st.segregation_pct, wet_processed_pct: st.wet_processed_pct });
    const t0 = M.traffic(Tt), t1 = M.traffic({ ...Tt, pt_share_pct: st.pt_share_pct, pricing_reduction_pct: st.pricing_reduction_pct });
    const cut = Math.max(0, 100 * (1 - a1[9].landfilled_tpd / a0[9].landfilled_tpd) * st.food_link);
    const d0 = M.dogs(Dg), d1 = M.dogs({ ...Dg, sterilisations_per_yr: st.sterilisations_per_yr, waste_food_cut_pct: cut });
    const y = (r) => r.find((x) => x.year === 2035);
    const outs = [["Groundwater overuse", y(w0).supply_gap_mld, y(w1).supply_gap_mld, "MLD", "low"], ["Landfilled", y(a0).landfilled_tpd, y(a1).landfilled_tpd, "t/day", "low"],
      ["Rush-hour speed", y(t0).peak_speed_kmh, y(t1).peak_speed_kmh, "km/h", "high"], ["Street dogs", y(d0).dog_population, y(d1).dog_population, "dogs", "low"]];
    $(".cout2", app).innerHTML = outs.map(([l, a, b, u, bt]) => { const good = bt === "low" ? b < a - 1e-9 : b > a + 1e-9, bad = bt === "low" ? b > a + 1e-9 : b < a - 1e-9;
      return `<div class="o ${good ? "good" : bad ? "bad" : ""}"><span>${l}, 2035</span><b>${fmt(b)} <small>${u}</small></b><em>${good ? "better by " : bad ? "worse by " : ""}${fmt(Math.abs(b - a))}</em></div>`; }).join("");
    const pair = (host, A, B, k, l, u, ink) => lineChart(host, { series: [{ name: "No change", points: A.map((r) => [r.year, r[k]]), dashed: true, color: "var(--text-2)" }, { name: "Combined choices", points: B.map((r) => [r.year, r[k]]), color: ink }], unit: u, yLabel: `${l} (${u})`, height: 200 });
    pair($(".c1", app), w0, w1, "supply_gap_mld", "Groundwater overuse", "MLD", T.water.ink); pair($(".c2", app), a0, a1, "landfilled_tpd", "Landfilled", "t/day", T.waste.ink);
    pair($(".c3", app), t0, t1, "peak_speed_kmh", "Rush-hour speed", "km/h", T.traffic.ink); pair($(".c4", app), d0, d1, "dog_population", "Street dogs", "dogs", T.animals.ink);
  }
  pick("water", ["demand_cut_pct", "reuse_pct", "nrw_pct"], "water"); pick("waste", ["segregation_pct", "wet_processed_pct"], "waste"); pick("traffic", ["pt_share_pct", "pricing_reduction_pct"], "traffic"); pick("dogs", ["sterilisations_per_yr"], "animals");
  linkedCity(app);
  overlapSection($(".ovc", app)); wardCompare($(".wcc", app)); combosSection($(".cbc", app));
  $(".link", app).oninput = (e) => { st.food_link = +e.target.value / 100; $(".fl", app).textContent = e.target.value; draw(); };
  draw();
}

export function pageAbout(app) {
  setNav("");
  app.innerHTML = `${crumbs("About")}<h1>About the ${SITE_TITLE}</h1>
    <div class="card"><h2>What it is</h2><p>An open simulator of Bengaluru's water, food and energy (the "nexus") and the problems linked to them: flooding, waste, traffic, road safety, crime and women's safety, animals, heat, buildings, weather, budgets and underserved communities. For each, it brings together data, current projects, cases from around the world, step-by-step guides, traditional practices and simulators, from the whole city down to a ward, a street and a home.</p>
      <p>It started as a Cornell FEW Nexus course project. Numbers carry their source; anything marked <b>to verify</b> is still being checked. Suggestions come in through GitHub and are added in regular updates.</p></div>
    <div class="g2"><div class="card"><h2>In numbers</h2><div class="tl"></div></div>
      <div class="card"><h2>Limits</h2><ul><li>Ward map: 2012 boundaries (198 wards). Ward populations are from the 2001 Census (58.4 lakh in all; the 2011 Census counted 84.4 lakh), so they show how people are spread between wards, not how many live there today. The 2025 map is next.</li><li>Many simulator inputs are assumptions; each topic shows which ones matter most.</li><li>Distances to bus stops are straight-line.</li><li>The flood simulator is a quick screening method, not a drain-network model.</li><li>Costs are indicative and need local quotes.</li><li>Map locations marked approximate are village or junction centres.</li></ul></div></div>
    <div class="card" id="future"><h2>Where this could go</h2>
      <p>This started as a class project built from public data alone. It could become a platform the city's people and government use together, in three steps:</p>
      <div class="g3 fut">
        <div class="fut-s"><span class="fut-n">1 · now</span><b>Open</b><span>Public data only. Every number links to its source, and anyone can test a change or suggest a correction.</span></div>
        <div class="fut-s"><span class="fut-n">2 · next</span><b>Connected</b><span>The city shares the data still missing here (tanker trips, water and borewell meters, the drain survey, project spending), and ward committees use it to choose and track their own priorities.</span></div>
        <div class="fut-s"><span class="fut-n">3 · later</span><b>Shared</b><span>Run together with the Greater Bengaluru Authority and the utilities: residents confirm what was built, and each budget line is linked to its result.</span></div></div>
      <div class="g2" style="margin-top:14px"><div><h3>Next areas to add</h3><ul>
        <li><b>Single projects</b>, such as one lake or one bus corridor, followed from promise to result (see <a href="#/timeline">Promises</a>).</li>
        <li><b>Farmers who feed the city</b>: their water, power and income, and the right crop in the right place.</li>
        <li><b>Local businesses</b>: street vendors, small eateries and repair shops, as part of reuse and recycling.</li>
        <li><b>Safety street by street</b>: lighting, footpaths and help points, for women and men.</li>
        <li><b>Animals</b>: keeping up the humane street-dog programme that is already working.</li>
        <li><b>A warmer climate</b>: heavier storms and longer droughts, planned for before they arrive.</li></ul></div>
        <div><h3>What more data would unlock</h3><p><b class="fut-ph"></b> of the simulator's inputs are still placeholders waiting for real data (<a href="#/models">see which</a>). Each one replaced makes the results firmer. The biggest gains would come from tanker trips, meter readings, the storm-drain survey and project spending.</p>
        <h3>Help build it</h3><p>Share data, fix a number, add a case or write code: <a href="${REPO}/issues/new/choose" target="_blank" rel="noopener">open a suggestion</a>.</p></div></div></div>
    <div class="card"><h2>Used it? Please let me know</h2><p>Using this in a class, project, report, article or decision? <a href="https://github.com/lipikamallikarjuna/FEW-NexusModelBengaluru/issues/new?template=7_i_used_this.yml" target="_blank" rel="noopener">Tell me how</a>: it takes a minute, helps show the project is useful, and guides what to improve. If you publish something that uses it, please cite it as below.</p></div>
    <div class="card"><h2>How to cite</h2><p>Mallikarjuna, L. (2026). <i>Bengaluru Nexus Model: an open, multi-scale simulator of Bengaluru's food, energy and water nexus</i> [Software]. Zenodo. <a href="https://doi.org/10.5281/zenodo.24698519" target="_blank" rel="noopener">https://doi.org/10.5281/zenodo.24698519</a> (all versions; each release also has its own DOI on Zenodo).</p>
      <p class="small muted">Author: Lipika Mallikarjuna, Cornell University · ORCID <a href="https://orcid.org/0009-0002-4468-6895" target="_blank" rel="noopener">0009-0002-4468-6895</a>. Each new release is archived on Zenodo with its own DOI.</p></div>
    <div class="card"><h2>Contribute</h2><p>Anyone can suggest a case, improve a guide, add a traditional practice, update a project, share data or report an error: <a href="${REPO}/issues/new/choose" target="_blank">open a suggestion on GitHub</a>. Code: <a href="${REPO}" target="_blank">${REPO.replace("https://", "")}</a> (© 2026 Lipika Mallikarjuna; code AGPL-3.0, written content CC BY-SA 4.0). See the <a href="${REPO}/blob/main/DISCLAIMER.md" target="_blank">disclaimer</a>.</p></div>`;
  { const all = Object.values(D.params || {}).flatMap((m) => Object.values(m)); $(".fut-ph", app).textContent = `${all.filter((x) => x.status === "placeholder").length} of ${all.length}`; }
  statTiles($(".tl", app), [{ value: D.content.cases.length, label: "cases from around the world" }, { value: D.content.playbooks.length, label: "step-by-step guides" }, { value: D.content.projects.length, label: "current Bengaluru projects" }, { value: D.content.traditions.length, label: "traditional practices" }, { value: Object.keys(D.content.evidence).length, label: "sources" }]);
}

export function pageModels(app) {
  setNav("");
  const ev = D.content.evidence, P = D.params;
  const all = Object.values(P).flatMap((m) => Object.values(m)), cnt = (s) => all.filter((x) => x.status === s).length;
  app.innerHTML = `${crumbs("Models and data")}<h1>Models and data</h1><p class="lead">Each topic uses the standard mathematical model that suits it. Every equation is open and short enough to check by hand; the website and the Python code use the same equations and are tested against each other.</p>
    <div class="card"><h2>Models by topic</h2><p class="small muted">Click "How it works" for a plain-words explanation of any model: the question it answers, the steps, the sum, what it leaves out and where the method comes from.</p><div class="mlist">${MODEL_LIST.map(([t, m, d]) => `<div class="mrow" style="${tstyle(t)}">${icon(t, 20)}<div><b>${esc(m)}</b><span class="small">${esc(d)}</span><span>${(MODEL_OF[t] || []).map((id) => xbtn(id, MODEL_OF[t].length > 1 ? "How it works: " + id.replace("carbon_pathway", "carbon").replace("pm_rollback", "fine dust") : "How it works")).join(" ")}</span></div>${chip(t)}</div>`).join("")}</div></div>
    <div class="card"><h2>Models behind the 2050 view</h2><p class="small muted">The <a href="#/2050">2026 → 2050 page</a> runs the topic models together and adds these.</p><div class="xlist">${PATHWAY_MODELS.map((id) => xbtn(id)).join("")}</div></div>
    <div class="card"><h2>Methods used across topics</h2><div class="xlist">${["monte_carlo", "sensitivity", "hindcast", "linked_city", "case_fit"].map((id) => xbtn(id)).join("")}</div><ul>${METHOD_LIST.map(([m, d]) => `<li><b>${esc(m)}</b>: ${esc(d)}</li>`).join("")}</ul></div>
    <div class="card"><h2>Checked against the past</h2><p class="small muted">Each model run from an earlier year and compared with records. Water use by ward, pipe losses over time and bus ridership still need data before they can be checked.</p><div class="calh g2"></div></div>
    <div class="card"><h2>How fresh the sources are</h2>${(() => { const E = Object.values(ev), now = new Date().getFullYear(), yrs = E.map((e) => parseInt(e.year, 10)).filter(Boolean);
      const recent = yrs.filter((y) => now - y <= 2).length, mid = yrs.filter((y) => now - y > 2 && now - y <= 5).length, old = yrs.filter((y) => now - y > 5).length, L = D.linkcheck?.summary;
      const oldList = Object.entries(ev).filter(([, e]) => now - parseInt(e.year, 10) > 5).sort((a, b) => parseInt(a[1].year, 10) - parseInt(b[1].year, 10));
      return `<p>${E.length} sources: <b>${recent}</b> from the last two years, <b>${mid}</b> three to five years old, <b>${old}</b> older (flagged "may be out of date" wherever they are used).</p>
        ${L ? `<p>Links checked automatically every week, last on <b>${esc(D.linkcheck.checked)}</b>: ${L.ok} open fine, ${L.broken} broken, ${L.unknown} could not be checked (the site blocks automatic checks, which is common for news sites).</p>` : `<p class="small muted">Weekly link checks start with the next run.</p>`}
        ${more(`Older sources (${oldList.length})`, `<ul class="small">${oldList.map(([id]) => `<li>${evLink(id)}</li>`).join("")}</ul>`)}`; })()}
      <p class="small muted">Weekly data (air, maps, satellites, monitors) shows its own refresh date. ${D.open?.air?.fetched ? "Last data refresh: " + esc(D.open.air.fetched) + "." : ""}</p></div>
    <div class="card"><h2>How solid the inputs are</h2><div class="tl"></div><p class="small muted">Each topic's "How sure we are" section shows which inputs matter most, so we know what data to collect first.</p></div>
    <div class="card"><h2>Data</h2><table><thead><tr><th>Data</th><th>Source</th><th>Year</th></tr></thead><tbody>${[
      ["Ward boundaries, population, SC/ST, area (198 wards)", "DataMeet; Census of India", "2012 map, 2011 Census"], ["Bus stops (4,655) and buses a day", "BMTC timetable via Vonter/bmtc-gtfs", "2026"],
      ["Corporation budgets", "GBA budget books via OpenCity", "2026-27"], ["Street dogs by zone", "BBMP / WVS / ICAR-NIVEDI survey", "2023"],
      ["Household spending by group", "NSS Household Consumption Expenditure Survey", "2023-24"], ["Power supply snapshot", "Karnataka SLDC", "Nov 2026"], ["Rainfall by district", "IMD", "2026"],
      ["Flood-prone spots (211)", "BBMP storm-water drain department", "2020"], ["Landfills and waste plants", "News reports; approximate locations", "2024-26"],
      ["Accident black spots", "Traffic police via Deccan Herald", "2023-25"], ["Crime and road accidents", "City police and NCRB via news reports", "2021-25"],
      ["Grid emission factor", "Central Electricity Authority", "2025"], ["Weather forecast", "Open-Meteo", "live"],
      ["Cases, guides, practices, methods", "Literature, course lectures and reports", "–"]].map((r) => `<tr><td>${r[0]}</td><td>${r[1]}</td><td>${r[2]}</td></tr>`).join("")}</tbody></table>
      <p class="small muted">${Object.keys(ev).length} sources in the library. Full list with code locations: <a href="${REPO}/blob/main/docs/MODELS_AND_DATA.md" target="_blank">docs/MODELS_AND_DATA.md</a>.</p></div>`;
  calibrationBlock($(".calh", app));
  statTiles($(".tl", app), [{ value: all.length, label: "simulator inputs" }, { value: cnt("sourced") + cnt("derived"), label: "from data (sourced or derived)" }, { value: cnt("assumption"), label: "reasoned assumptions" }, { value: cnt("placeholder"), label: "placeholders to replace" }]);
}

function linkedCity(app) {
  const L0 = vals("links"), Ls = { ...L0 }, W = vals("water"), Wa = vals("waste"), Tt = vals("traffic");
  const draw = () => {
    const A = linked(L0, W, Wa, Tt), B = linked(Ls, W, Wa, Tt), y = (r) => r.find((x) => x.year === 2035);
    const a = y(A), b = y(B);
    $(".lout", app).innerHTML = [["People in 2035", b.population_m, "million", null], ["Water needed", b.water_demand_mld, "MLD", a.water_demand_mld], ["Waste a day", b.waste_tpd, "t/day", a.waste_tpd],
      ["Evening power added by EVs", b.ev_evening_mw, "MW", a.ev_evening_mw], ["Power for pumping water", b.pumping_mw, "MW", a.pumping_mw], ["CO₂ saved by EVs", b.co2_saved_kt, "kt a year", a.co2_saved_kt]]
      .map(([l, v, u, v0]) => `<div class="o"><span>${l}</span><b>${fmt(v)} <small>${u}</small></b>${v0 != null && Math.abs(v - v0) > 1e-6 ? `<em>${v > v0 ? "+" : ""}${fmt(v - v0)} vs default</em>` : ""}</div>`).join("");
    const pair = (host, k, l, u, ink) => lineChart(host, { series: [{ name: "Default", points: A.map((r) => [r.year, r[k]]), dashed: true, color: "var(--text-2)" }, { name: "Your settings", points: B.map((r) => [r.year, r[k]]), color: ink }], unit: u, yLabel: `${l} (${u})`, height: 190 });
    pair($(".l1", app), "water_demand_mld", "Water needed", "MLD", T.water.ink); pair($(".l2", app), "waste_tpd", "Waste made", "t/day", T.waste.ink);
    lineChart($(".l3", app), { series: [{ name: "EV charging (evening)", points: B.map((r) => [r.year, r.ev_evening_mw]), color: T.power.ink }, { name: "Water pumping", points: B.map((r) => [r.year, r.pumping_mw]), color: T.water.ink }], unit: "MW", yLabel: "Power demand added (MW)", height: 190 });
    pair($(".l4", app), "peak_speed_kmh", "Rush-hour speed", "km/h", T.traffic.ink);
  };
  sliderBlock($(".lsl", app), "links", ["pop_growth_pct", "ev_2w_share_2035", "ebus_share_2035", "evening_charging_share", "vehicles_percap_growth_pct", "water_percap_growth_pct"], Ls, draw);
  $(".lsl", app).insertAdjacentHTML("beforeend", `<p class="small muted">Diesel buses replaced by electric ones on today's coal-heavy grid save little CO₂ (about 134 kg of diesel CO₂ against 176 kg from 260 kWh of grid power a day); two-wheelers save more. The grid gets cleaner as solar grows.</p>`);
  draw();
}
