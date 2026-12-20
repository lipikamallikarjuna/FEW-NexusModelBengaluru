import * as M from "../models.js";
import { barChart, statTiles } from "../charts.js";
import { wardMap } from "../map.js";
import { D, $, $$, esc, node, fmt, pct, inr, rs, icon, tstyle, chip, issueURL, setNav, crumbs, more } from "../util.js";
import { T, TOPICS, COMBOS, WARD_LAYERS } from "../config.js";
import { optionCard, osmWardBlock, satWardBlock } from "../widgets.js";
import { co2 } from "../try.js";
import { costFor, wardQty, wardBudget, loadPlan, savePlan, ROAD_KM_PER_KM2 } from "../plan.js";
import { floodCount } from "../util.js";
import { modelsStrip } from "../explain.js";

const fmts = { pct, int: (x) => fmt(x) };

// The ward's food-energy-water ledger (models.js wardLedger): a day in the ward, and how the three are tied together.
function ledgerBlock(host, w, q) {
  const r = D.pathway?.bau?.[0]; if (!r) { host.innerHTML = `<p class="muted">The 2050 data did not load.</p>`; return; }
  const hh = Object.fromEntries(Object.entries(D.params.household).map(([k, v]) => [k, v.value]));
  const L = M.wardLedger(r, hh, { popNow: q.pop, homes: q.homes, roofM2: q.roofM2 }), kl = (mld) => fmt(mld * 1000);
  const v = (m) => Object.fromEntries(Object.entries(D.params[m]).map(([k, x]) => [k, x.value]));
  const egg = M.wardEggs(v("school_eggs"), v("food"), D.model_fixtures.factors, Object.fromEntries(D.wards.map((x) => [x.no, x.pop])))[w.no];
  const col = (title, rows) => `<div><h3>${title}</h3><table class="ptable">${rows.map(([a, b]) => `<tr><td>${a}</td><td><b>${b}</b></td></tr>`).join("")}</table></div>`;
  host.innerHTML = `<p class="small">One day in ${esc(w.name)}, about ${fmt(q.pop)} people (${fmt(L.share * 100, 2)}% of the city).</p>
    <div class="g3">${col("Water", [["Water used", `${kl(L.water_mld)} m³`], ["Over-pumped from the ground (city share)", `${kl(L.overdraft_mld)} m³`], ["Rain on its roofs, if caught", `${kl(L.roof_rain_mld)} m³`]])}
      ${col("Energy", [["Power to pump and treat its water", `${fmt(L.pump_kwh_day)} kWh`], ["Power used at home", `${fmt(L.home_kwh_day)} kWh`], ["Cooking gas (LPG)", `${fmt(L.lpg_kg_day)} kg`]])}
      ${col("Food and waste", [["Food bought", `${fmt(L.food_tpd, 1)} t`], ["Farm water to grow it", `${kl(L.food_water_mld)} m³`], ["Food wasted at home", `${fmt(L.food_wasted_tpd, 1)} t`], ["Waste collected", `${fmt(L.waste_tpd, 1)} t`], ["Wet waste composted or digested", `${fmt(L.wet_tpd, 1)} t`], [`School eggs, 6 days a week (<a href="#/topic/food">how</a>)`, `${fmt(egg.eggs_yr)} a year, ${inr(egg.cost_cr * 1e7)}`]])}</div>
    <p class="small"><b>How they are tied together:</b> the farm water behind this ward's food is about ${fmt(L.food_water_mld / L.water_mld, 1)} times the water it uses from taps and borewells. Pumping and treating its water takes about ${fmt(100 * L.pump_kwh_day / L.home_kwh_day)}% as much power as all its homes use. Every tonne of food not wasted saves farm water and power, and is waste that never has to be collected.</p>
    <p class="small muted">Estimate: the city's 2026 figures from the 2050 model, shared out by the ward's share of people; home power and gas use per-household averages (${fmt(hh.electricity_kwh)} kWh and ${fmt(hh.lpg_kg)} kg a month, placeholders). Only rain on roofs uses the ward's own area. Real ward data (BWSSB bills, BESCOM feeders, waste weighbridges) would replace the shares when published.</p>`;
}

export function pageWards(app) {
  setNav("wards");
  app.innerHTML = `${crumbs("Wards")}<h1>Wards</h1><p class="lead">Pick a ward to see what it needs most and build a costed plan for it.</p>
    <div class="card"><div class="row-f"><label>Colour the map by <select>${Object.entries(WARD_LAYERS).map(([k, v]) => `<option value="${k}">${v.label}</option>`).join("")}</select></label>
      <input type="search" placeholder="Find a ward by name…" list="wl"><datalist id="wl">${D.wards.map((w) => `<option value="${esc(w.name)}">`).join("")}</datalist></div><div class="mc" style="margin-top:10px"></div></div>`;
  const draw = () => { const k = $("select", app).value, L = WARD_LAYERS[k]; wardMap($(".mc", app), D.wards, { value: (w) => w[k], fmt: fmts[L.f], label: L.label, note: L.note || "", onClick: (w) => (location.hash = `#/ward/${w.no}`) }); };
  $("select", app).onchange = draw;
  $("input[type=search]", app).onchange = (e) => { const w = D.wards.find((x) => x.name.toLowerCase() === e.target.value.toLowerCase()); if (w) location.hash = `#/ward/${w.no}`; };
  draw();
}

// What a ward needs most, from its data (rules are shown so they can be argued with).
function signals(w) {
  const C = D.city, S = [], fc = floodCount(w), q = wardQty(w), dg = M.wardDogs(w);
  const bs = D.layers.black_spots.rows.filter((b) => w.rings.some((r) => inPoly(b.lon, b.lat, r)));
  if (w.covf100 != null && w.covf100 < 0.5) S.push({ t: "traffic", lvl: "high", x: `Only ${pct(w.covf100)} of people live near a frequent bus stop (city: ${pct(C.covf100)}).` });
  else if (w.covf100 != null && w.covf100 < C.covf100) S.push({ t: "traffic", lvl: "med", x: `Fewer people near a frequent bus than the city average (${pct(w.covf100)} vs ${pct(C.covf100)}).` });
  if (fc >= 3) S.push({ t: "flooding", lvl: "high", x: `${fc} spots on the city's flood-prone list are in this ward.` });
  else if (fc > 0) S.push({ t: "flooding", lvl: "med", x: `${fc} flood-prone spot${fc > 1 ? "s" : ""} in this ward.` });
  if (w.scst > C.scst * 1.5) S.push({ t: "underserved", lvl: w.covf100 < C.covf100 ? "high" : "med", x: `SC/ST residents are ${pct(w.scst)} of the ward (city ${pct(C.scst)}). Check that services reach them.` });
  if (bs.length) S.push({ t: "road_safety", lvl: "high", x: `Accident black spot here: ${bs.map((b) => b.name).join("; ")}.` });
  if (w.density > 30000) { S.push({ t: "greening", lvl: "med", x: `Very densely populated (${fmt(w.density)} people per km²), with hot streets and little shade.` }); S.push({ t: "waste", lvl: "med", x: `About ${fmt(q.wasteTpd, 1)} tonnes of waste a day from a small area.` }); }
  if (w.density < 5000) S.push({ t: "flooding", lvl: "med", x: `Growing edge of the city (${fmt(w.density)} people per km² in 2011): protect lakes, valleys and farmland before they are built over.` });
  S.push({ t: "animals", lvl: "", x: `About ${fmt(dg.dogs)} street dogs (estimate), ${fmt(dg.unneutered)} not yet neutered.` });
  S.push({ t: "water", lvl: "", x: "Shallow wells in Bengaluru often have too much nitrate: test borewell and tanker water." });
  S.push({ t: "womens_safety", lvl: "", x: "No ward-level data yet. A night-time safety walk shows dark and unsafe spots." });
  const order = { high: 0, med: 1, "": 2 };
  return S.sort((a, b) => order[a.lvl] - order[b.lvl]);
}
const inPoly = (x, y, r) => { let c = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) { const [xi, yi] = r[i], [xj, yj] = r[j]; if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) c = !c; } return c; };
const LVL = { high: "Needs attention", med: "Worth acting on", "": "Everywhere" };

const WARD_SCALES = new Set(["ward", "household", "building", "apartment", "campus"]);
const optionsFor = (topicId) => (D.byIssue[topicId]?.playbooks || []).map((p) => D.pb[p]).filter((p) => p && p.plan);

export function pageWard(app, no) {
  setNav("wards");
  const w = D.wards.find((x) => x.no === +no); if (!w) return pageWards(app);
  const plan = loadPlan(w.no), q = wardQty(w);
  try { sessionStorage.setItem("bnm-ward", w.no); } catch { /* ignore */ }
  app.innerHTML = `${crumbs(`<a href="#/wards">Wards</a>`, `<a href="#/constituency/${encodeURIComponent(w.ac)}">${esc(w.ac)}</a>`, esc(w.name))}
    <div class="ward-h"><div><h1>${esc(w.name)}</h1><p class="lead">Ward ${w.no} · ${esc(w.ac)} constituency · about ${fmt(q.pop)} people today</p></div></div><div class="tl"></div>
    <div class="ward-g"><div class="ward-main">
      <div class="card"><h2>Priorities for this ward</h2><div class="sig"></div><p class="small muted">From the ward's data: bus access, flood-prone spots, crowding, SC/ST share and black spots. Rules are simple on purpose so they can be questioned.</p></div>
      <div class="card"><h2>Food, energy and water in this ward (estimate)</h2><div class="ledger"></div>${modelsStrip(["ward_ledger"], "How this works")}</div>
      <div class="card"><h2>Related issues</h2><p class="small">Some problems are best solved together. Pick a pair to see options that help both.</p><div class="combos"></div>
        <div class="row-f"><select class="ca">${TOPICS.map((t) => `<option value="${t.id}">${esc(t.name)}</option>`).join("")}</select> + <select class="cb">${TOPICS.map((t, i) => `<option value="${t.id}" ${i === 1 ? "selected" : ""}>${esc(t.name)}</option>`).join("")}</select><button class="cgo">Combine</button></div>
        <div class="cout"></div></div>
      <div class="card"><h2>Interventions for this ward, by topic</h2><p class="small muted">Costs are scaled to this ward (hover a price to see how). Add options to the plan on the right.</p><div class="tchips"></div><div class="topts"></div></div>
      <div class="card"><h2>Streets, lighting, toilets and parks (OpenStreetMap)</h2><div class="osmw"></div></div>
      <div class="card"><h2>Tree cover, surface heat and population from satellite data</h2><div class="satw"></div></div>
      <div class="card">${more("Try numbers for this ward: water, waste and dogs", `<div class="g3"><div><h3>Water</h3><div class="w1"></div></div><div><h3>Waste</h3><div class="w2"></div></div><div><h3>Street dogs</h3><div class="w3"></div></div></div><p class="small muted">Today's people = 2011 Census × ${fmt(D.growth, 2)} (city-wide growth). Roads assumed at ${ROAD_KM_PER_KM2} km per km².</p>`)}
        ${more("Compared with the city", `<div class="cmp"></div>`)}${more("Map", `<div class="mc"></div>`)}</div>
    </div><aside class="plan card"><h2>Plan for this ward</h2><div class="pl"></div></aside></div>`;
  statTiles($(".tl", app), [{ value: fmt(w.pop), label: "people in 2011", note: `about ${fmt(q.pop)} today (estimate)` }, { value: fmt(w.area, 2) + " km²", label: "area" },
    { value: fmt(w.density), label: "people per km² (2011)" }, { value: pct(w.covf100), label: "live near a frequent bus stop", note: `city ${pct(D.city.covf100)}` },
    { value: fmt(floodCount(w)), label: "flood-prone spots" }, { value: inr(wardBudget(w), true), label: "ward's share of the city budget", note: "by population, 2026-27" }]);
  ledgerBlock($(".ledger", app), w, q);
  osmWardBlock($(".osmw", app), w);
  satWardBlock($(".satw", app), w);
  // signals
  $(".sig", app).innerHTML = signals(w).map((s) => `<div class="sigi ${s.lvl}" style="${tstyle(s.t)}">${icon(s.t, 22)}<div><span class="lvl">${LVL[s.lvl]}</span> <b>${esc(T[s.t].name)}</b><p>${esc(s.x)}</p></div><button class="link" data-t="${s.t}">Options ▸</button></div>`).join("");
  $$(".sig .link", app).forEach((b) => (b.onclick = () => { showTopic(b.dataset.t); $(".topts", app).scrollIntoView({ behavior: "smooth", block: "start" }); }));
  // plan
  const toggle = (p) => { plan.has(p.id) ? plan.delete(p.id) : plan.add(p.id); savePlan(w.no, plan); renderPlan(); $$(`.opt[data-id="${p.id}"] .add`, app).forEach((b) => { b.classList.toggle("on", plan.has(p.id)); b.textContent = plan.has(p.id) ? "✓ In plan" : "+ Add to plan"; }); };
  const card = (p, tp) => { const el = optionCard(p, { topic: tp, cost: costFor(p, w), inPlan: plan.has(p.id), onToggle: toggle }); el.dataset.id = p.id; return el; };
  // topic options
  const ch = $(".tchips", app);
  TOPICS.filter((t) => optionsFor(t.id).length).forEach((t) => { const b = node(`<button class="tchip" style="${tstyle(t.id)}">${icon(t.id, 14)}${esc(t.name)}</button>`); b.onclick = () => showTopic(t.id); b.dataset.t = t.id; ch.appendChild(b); });
  function showTopic(id) {
    $$(".tchips .tchip", app).forEach((b) => b.classList.toggle("on", b.dataset.t === id));
    const h = $(".topts", app); h.innerHTML = ""; const ps = optionsFor(id);
    const ward = ps.filter((p) => p.plan.scope !== "city"), city = ps.filter((p) => p.plan.scope === "city");
    const grid = node(`<div class="opts"></div>`); ward.forEach((p) => grid.appendChild(card(p, id))); h.appendChild(grid);
    if (city.length) { h.insertAdjacentHTML("beforeend", `<h3 style="margin-top:14px">City-wide interventions (this ward's share)</h3>`); const g2 = node(`<div class="opts"></div>`); city.forEach((p) => g2.appendChild(card(p, id))); h.appendChild(g2); }
    h.insertAdjacentHTML("beforeend", `<p class="small"><a href="#/topic/${id}">All about ${esc(T[id].name)} →</a> · <a href="${issueURL("1_solution_or_case.yml", `Ward ${w.no} ${w.name}, ${T[id].name}: `)}" target="_blank">Suggest something for this ward</a></p>`);
  }
  showTopic(signals(w)[0].t);
  // combos
  const runCombo = (a, b) => {
    const A = optionsFor(a), B = optionsFor(b);
    const helps = (p, t) => optionsFor(t).includes(p) || p.topics.some((x) => D.byIssue[t].config.topics.includes(x));
    const shared = D.content.playbooks.filter((p) => p.plan && helps(p, a) && helps(p, b)), sIds = new Set(shared.map((p) => p.id));
    const combo = COMBOS.find((c) => c.ids.includes(a) && c.ids.includes(b));
    const h = $(".cout", app); h.innerHTML = `<div class="combo-h">${chip(a)} + ${chip(b)}</div>${combo ? `<p>${esc(combo.why)}</p>` : ""}`;
    if (shared.length) { h.insertAdjacentHTML("beforeend", `<h3>Interventions that address both</h3>`); const g = node(`<div class="opts"></div>`); shared.forEach((p) => { const el = card(p, a); el.classList.add("both"); g.appendChild(el); }); h.appendChild(g); }
    const rest = [...A, ...B].filter((p, i, arr) => !sIds.has(p.id) && arr.indexOf(p) === i);
    h.insertAdjacentHTML("beforeend", `<h3>${shared.length ? "Also for these issues" : "Options for these issues"}</h3>`); const g = node(`<div class="opts"></div>`); rest.forEach((p) => g.appendChild(card(p, A.includes(p) ? a : b))); h.appendChild(g);
    const addAll = node(`<button class="btn primary">+ Add all "helps both" options to the plan</button>`); if (shared.length) { addAll.onclick = () => { shared.forEach((p) => { if (!plan.has(p.id)) toggle(p); }); }; h.appendChild(addAll); }
  };
  $(".combos", app).innerHTML = COMBOS.map((c, i) => `<button class="combo" data-i="${i}">${chip(c.ids[0])}<span>+</span>${chip(c.ids[1])}</button>`).join("");
  $$(".combo", app).forEach((b) => (b.onclick = () => { $$(".combo", app).forEach((x) => x.classList.toggle("on", x === b)); const c = COMBOS[+b.dataset.i]; runCombo(...c.ids); }));
  $(".cgo", app).onclick = () => runCombo($(".ca", app).value, $(".cb", app).value);
  // plan panel
  function renderPlan() {
    const items = [...plan].map((id) => D.pb[id]).filter(Boolean).map((p) => ({ p, c: costFor(p, w), tp: TOPICS.find((t) => optionsFor(t.id).includes(p))?.id || "budget" }));
    const once = items.filter((x) => !x.c.recurring), yearly = items.filter((x) => x.c.recurring);
    const sum = (xs, k) => xs.reduce((s, x) => s + x.c[k], 0);
    const B = wardBudget(w), oLo = sum(once, "lo"), oHi = sum(once, "hi"), yLo = sum(yearly, "lo"), yHi = sum(yearly, "hi");
    const shareRaw = 100 * ((oHi + yHi) / B), share = Math.min(100, shareRaw);
    $(".pl", app).innerHTML = items.length ? `<ul class="pli">${items.map(({ p, c, tp }) => `<li style="${tstyle(tp)}">${icon(tp, 16)}<div><a href="#/guide/${p.id}">${esc(p.title)}</a><span>${inr(c.lo, true)} – ${inr(c.hi, true)}${c.recurring ? " a year" : ""}</span>${p.delivery ? `<a class="small dv-how" href="#/guide/${p.id}">how it gets done: about ${p.delivery.stages.filter((s) => !/defect|maintain|operate|run|care|use and|monitor/i.test(s.stage)).reduce((a, s) => a + s.months[1], 0)} months at most, contract, who pays →</a>` : ""}</div><button class="x" data-id="${p.id}" aria-label="Remove">×</button></li>`).join("")}</ul>
      <div class="tot"><div><span>One-time</span><b>${inr(oLo, true)} – ${inr(oHi, true)}</b></div>${yearly.length ? `<div><span>Every year</span><b>${inr(yLo, true)} – ${inr(yHi, true)}</b></div>` : ""}
      <div><span>Per resident (first year)</span><b>${inr((oLo + yLo) / q.pop)} – ${inr((oHi + yHi) / q.pop)}</b></div>
      ${items.some((x) => x.c.kg) ? (() => { const kg = items.reduce((s, x) => s + x.c.kg, 0); return `<div><span>Greenhouse gas ${kg >= 0 ? "saved" : "added"} a year</span><b>${co2(Math.abs(kg))} CO₂e</b></div>`; })() : ""}</div>
      <div class="bud"><span>First-year cost (high estimate) as a share of the ward's share of one year's city budget (${inr(B, true)})</span><div class="bbar"><i style="width:${share}%"></i></div><b>${shareRaw.toFixed(shareRaw < 10 ? 1 : 0)}%</b>${shareRaw > 100 ? `<span> (more than one year of the ward share: spread over several years or seek state and central schemes)</span>` : ""}</div>
      <div class="by">${[...new Set(items.map((x) => x.tp))].map((tp) => chip(tp)).join(" ")}</div>
      <p class="small muted">Indicative costs scaled from published projects and norms; check local quotes. City-level items show this ward's share by population.</p>
      <div class="pla"><button class="copy">Copy link to this plan</button><a class="btn primary" target="_blank" href="${issueURL("1_solution_or_case.yml", `Ward plan: ${w.no} ${w.name}`, `Plan for ward ${w.no} (${w.name}):\n${items.map(({ p, c }) => `- ${p.title}: ${inr(c.lo)} to ${inr(c.hi)}${c.recurring ? " a year" : ""}`).join("\n")}\n\nLink: ${location.href}`)}">Suggest this plan</a><button class="clear">Clear</button></div>`
      : `<p class="muted">Nothing yet. Add options from the lists: the total cost and how it compares with the ward's budget appear here.</p><p class="small muted">The plan is saved in this browser and in the page address, so you can share it.</p>`;
    $$(".pl .x", app).forEach((b) => (b.onclick = () => toggle(D.pb[b.dataset.id])));
    const cp = $(".pl .copy", app); if (cp) cp.onclick = () => { navigator.clipboard?.writeText(location.href); cp.textContent = "Link copied"; };
    const cl = $(".pl .clear", app); if (cl) cl.onclick = () => { [...plan].forEach((id) => toggle(D.pb[id])); };
  }
  renderPlan();
  // extras
  const C = D.city;
  barChart($(".cmp", app), { bars: [["Near any bus stop", w.cov500, C.cov500], ["Near a frequent stop", w.covf100, C.covf100], ["SC/ST share", w.scst, C.scst]].flatMap(([l, a, b]) => [{ label: `${l}: this ward`, value: 100 * (a ?? 0), color: "var(--s1)" }, { label: `${l}: city`, value: 100 * b, color: "var(--text-2)" }]), unit: "%", max: 100, valueFmt: (x) => x.toFixed(0) + "%" });
  wardMap($(".mc", app), D.wards, { value: (x) => x.covf100, fmt: pct, label: "Live near a frequent bus stop", selected: w.no, onClick: (x) => (location.hash = `#/ward/${x.no}`) });
  const calc = (host, sliders, fn) => { host.innerHTML = sliders.map((s) => `<div class="slider"><label><span>${s.l}</span><b><span>${s.v}</span> ${s.u}</b></label><input type="range" min="${s.min}" max="${s.max}" step="${s.step}" value="${s.v}"></div>`).join("") + `<div class="out"></div>`;
    const ins = [...host.querySelectorAll("input")]; const go = () => { ins.forEach((i) => (i.previousElementSibling.querySelector("b span").textContent = i.value)); host.querySelector(".out").innerHTML = fn(ins.map((i) => +i.value)); }; ins.forEach((i) => (i.oninput = go)); go(); };
  const roof0 = Math.round(Math.min(60, Math.max(5, 60 * w.density / 25000)));
  calc($(".w1", app), [{ l: "Roof share of ward area", v: roof0, min: 2, max: 70, step: 1, u: "%" }, { l: "Share of roof rain caught", v: 50, min: 0, max: 100, step: 5, u: "%" }, { l: "Water per person", v: 135, min: 80, max: 200, step: 5, u: "L/day" }],
    ([roof, cap, lpcd]) => { const r = M.wardWater(w, { growth: D.growth, roofShare: roof / 100, capture: cap / 100, lpcd }); return `<div class="o"><span>Water needed</span><b>${fmt(r.demandMld, 1)} <small>MLD</small></b></div><div class="o"><span>Roof rain caught</span><b>${fmt(r.harvestMld, 2)} <small>MLD</small></b><em>${pct(r.harvestShare, 1)} of need over a year</em></div>`; });
  calc($(".w2", app), [{ l: "Homes sorting waste", v: D.params.waste.segregation_pct.value, min: 0, max: 100, step: 5, u: "%" }, { l: "Sorted waste processed", v: D.params.waste.wet_processed_pct.value, min: 0, max: 100, step: 5, u: "%" }],
    ([seg, pro]) => { const r = M.wardWaste(w, { growth: D.growth, kgpc: D.params.waste.generation_kg_pc.value, seg, processed: pro }); return `<div class="o"><span>Waste</span><b>${fmt(r.tpd, 1)} <small>t/day</small></b></div><div class="o"><span>To landfill</span><b>${fmt(r.landfilledT, 1)} <small>t/day</small></b><em>about ${fmt(r.trucksPerDay, 0)} truck-loads</em></div>`; });
  calc($(".w3", app), [{ l: "Dogs per km² (city 2023: 392)", v: 392, min: 100, max: 800, step: 10, u: "" }, { l: "Share neutered", v: 72, min: 30, max: 95, step: 1, u: "%" }],
    ([d, n]) => { const r = M.wardDogs(w, { perKm2: d, neutered: n }); return `<div class="o"><span>Street dogs</span><b>${fmt(r.dogs)}</b></div><div class="o"><span>Not yet neutered</span><b>${fmt(r.unneutered)}</b><em>${fmt(r.unneutered / 25)} days at 25 surgeries a day</em></div>`; });
}
