import { lineChart, barChart, statTiles } from "../charts.js";
import { wardMap } from "../map.js";
import { cityMap } from "../citymap.js";
import { D, $, esc, node, fmt, pct, vals, inr, icon, tstyle, setNav, crumbs, issueURL, srcLinks } from "../util.js";
import { TOPICS, SIMS, REPO, SITE_TITLE } from "../config.js";
import { MODELS } from "../widgets.js";

export function pageHome(app) {
  setNav("");
  app.innerHTML = `<section class="home-h"><div><h1>${SITE_TITLE}</h1><p class="lead">See Bengaluru's problems in numbers and pictures, test what could fix them, and build a plan for your ward. Open to everyone; anyone can suggest changes.</p>
      <div class="levels">${[["city", "City", "All topics"], ["constituencies", "Constituency", "28 MLA areas"], ["wards", "Ward", "198 wards and plans"], ["streets", "Street", "4,655 bus stops"], ["household", "Home", "Your household"], ["you", "You", "What you can do"]]
        .map(([h, n, s], i) => `<a href="#/${h}"><span class="lv">${i + 1}</span><b>${n}</b><small>${s}</small></a>`).join("")}</div></div></section>
    <div class="card pop-s"><div class="pop-t"><b>About 14 to 15 million people</b><span>live in Bengaluru today. The UN counts it among the world's 33 cities of over 10 million, and among the ten most densely populated, at over 20,000 people per km².</span></div>
      <div class="pop-n">${[["58.4 lakh", "2001 Census"], ["84.4 lakh", "2011 Census"], ["1.4–1.5 crore", "2026 estimates"], ["about 2.25 crore", "2050 in this model (growth of 2% a year)"]].map(([v, l]) => `<div><b>${v}</b><small>${l}</small></div>`).join("")}</div>
      <p class="small muted">Census figures are for the old city corporation area; the estimates are for the wider metro area and come from UN projections (10 million in 2015, 16 million in 2030). India's 2021 census has not been published, so nobody has an official count for today. If the city keeps growing at about 3% a year, as the UN expects, the city will be more populous in 2050 than this model assumes. Sources: ${srcLinks("census_bbmp_2001_2011;un_wup2018_blr;macrotrends_blr_2026;un_wup2025_dh")}.</p></div>
    <div class="card"><h2>The city at a glance</h2><p class="small muted">Switch layers on and off. Click a ward to open its page.</p><div class="cmh"></div></div>
    <h2>Topics</h2><div class="topics-g">${TOPICS.map((t) => `<a class="tcard" href="#/topic/${t.id}" style="${tstyle(t.id)}">${icon(t.id, 26)}<b>${esc(t.name)}</b><span>${esc(t.blurb)}</span>${t.key?.[0] ? `<em><strong>${esc(t.key[0].v)}</strong> ${esc(t.key[0].l)}</em>` : ""}</a>`).join("")}</div>
    <div class="g2" style="margin-top:16px;margin-bottom:0"><a class="card cta" href="#/trends"><b>Compare trends</b><span>Put any two or more past series on one chart</span></a><a class="card cta" href="#/combine"><b>Combine choices</b><span>See how water, waste, traffic and dogs affect each other</span></a></div>
    <div class="g2" style="margin-top:16px;margin-bottom:0"><a class="card cta" href="#/timeline"><b>Promised, and delivered?</b><span>The city's big projects on one timeline: planned against actual, with budgets then and now</span></a><a class="card cta" href="#/models"><b>Models and data</b><span>The mathematical model behind each topic and every data source</span></a></div>
    <p class="small muted" style="margin-top:10px">Built as a class project from public data alone. <a href="#/about">Where this could go next</a>.</p>`;
  cityMap($(".cmh", app), { height: "clamp(380px, min(75vh, 130vw), 780px)" });
}

export function pageCity(app) {
  setNav("city");
  app.innerHTML = `${crumbs("City")}<h1>The whole city</h1><p class="lead">Each topic at a glance. Open one for its trends, simulator, options and cases. For population, health, schooling, income and housing, see <a href="#/life">Living in Bengaluru</a>.</p><div class="tl"></div><div class="topics-g big"></div>`;
  statTiles($(".tl", app), [{ value: fmt(D.params.waste.population_m.value) + " million", label: "people (estimate)", note: `${fmt(D.pop2011 / 1e6, 2)} million in the 2011 Census wards` },
    { value: "198 → 369", label: "wards (2012 map → 2025 map)" }, { value: "5", label: "city corporations since 2025" }, { value: "₹20,217 cr", label: "their budgets for 2026-27" },
    { value: "18.7 million t", label: "greenhouse gas a year (CO₂e, 2019)", note: "1.84 t per person: 68% buildings and industry energy, 21% transport, 11% waste" },
    ...(D.open?.air?.last_year?.pm25_mean ? [{ value: `${fmt(D.open.air.last_year.pm25_mean, 0)} µg/m³`, label: "fine dust (PM2.5) in the air, last year's average", note: `WHO guideline is 5; model estimate` }] : [])]);
  const g = $(".topics-g", app);
  TOPICS.forEach((t) => { const c = node(`<a class="tcard" href="#/topic/${t.id}" style="${tstyle(t.id)}">${icon(t.id, 26)}<b>${esc(t.name)}</b><span>${esc(t.blurb)}</span><div class="mini"></div>${(t.key || []).slice(0, 2).map((k) => `<em><strong>${esc(k.v)}</strong> ${esc(k.l)}</em>`).join("")}${(t.harm || []).slice(0, 1).map((k) => `<em class="hm"><strong>${esc(k.v)}</strong> ${esc(k.l)}</em>`).join("")}</a>`); g.appendChild(c);
    const s = SIMS[t.id]; if (s) { const r = MODELS[s.module](vals(s.module)), o = s.outputs[0]; lineChart(c.querySelector(".mini"), { series: [{ name: o.l, points: r.map((x) => [x.year, x[o.k]]), color: t.ink }], unit: o.u, yLabel: `${o.l} if nothing changes`, height: 140 }); } });
}

export function pageConstituencies(app) {
  setNav("constituencies");
  const A = D.constituencies, byAc = Object.fromEntries(A.map((a) => [a.name, a]));
  app.innerHTML = `${crumbs("Constituencies")}<h1>Assembly constituencies</h1><p class="lead">Each ward belongs to an assembly constituency, the area that elects one MLA. Who represents each, and their record, comes later.</p>
    <div class="card"><div class="mc"></div></div><div class="card"><table><thead><tr><th>Constituency</th><th class="num">Wards</th><th class="num">People (2011)</th><th class="num">Per km²</th><th class="num">SC/ST</th><th class="num">Near a frequent bus</th></tr></thead><tbody>${A.map((a) => `<tr><td><a href="#/constituency/${encodeURIComponent(a.name)}">${esc(a.name)}</a></td><td class="num">${a.wards.length}</td><td class="num">${fmt(a.pop)}</td><td class="num">${fmt(a.density)}</td><td class="num">${pct(a.scst)}</td><td class="num">${pct(a.covf100)}</td></tr>`).join("")}</tbody></table></div>`;
  wardMap($(".mc", app), D.wards, { value: (w) => byAc[w.ac].covf100, fmt: pct, label: "Share living near a frequent bus stop (by constituency)", onClick: (w) => (location.hash = `#/constituency/${encodeURIComponent(w.ac)}`) });
}

export function pageConstituency(app, name) {
  setNav("constituencies");
  const a = D.constituencies.find((x) => x.name === name); if (!a) return pageConstituencies(app);
  const ws = D.wards.filter((w) => w.ac === name);
  app.innerHTML = `${crumbs(`<a href="#/constituencies">Constituencies</a>`, esc(name))}<h1>${esc(name)}</h1><div class="tl"></div>
    <div class="g2"><div class="card"><div class="mc"></div></div><div class="card"><h2>Wards</h2><table><thead><tr><th>Ward</th><th class="num">People</th><th class="num">Near a frequent bus</th></tr></thead><tbody>${ws.map((w) => `<tr><td><a href="#/ward/${w.no}">${esc(w.name)}</a></td><td class="num">${fmt(w.pop)}</td><td class="num">${pct(w.covf100)}</td></tr>`).join("")}</tbody></table></div></div>
    <div class="card"><h2>Who is responsible</h2><p class="muted">The MLA, corporators (once councils are elected) and agencies (GBA corporation, BWSSB, BESCOM, BMTC, police) will be linked here with their public records. <a href="${REPO}/blob/main/docs/ROADMAP.md" target="_blank">See the plan</a>.</p></div>`;
  statTiles($(".tl", app), [{ value: fmt(a.pop), label: "people (2011)" }, { value: fmt(a.area, 1) + " km²", label: "area" }, { value: pct(a.scst), label: "SC/ST share" }, { value: pct(a.covf100), label: "near a frequent bus stop", note: `city ${pct(D.city.covf100)}` }]);
  wardMap($(".mc", app), D.wards, { value: (w) => (w.ac === name ? w.covf100 : null), fmt: pct, label: "Near a frequent bus stop", highlight: (w) => w.ac === name, onClick: (w) => (location.hash = `#/ward/${w.no}`) });
}

export function pageStreets(app) {
  setNav("streets");
  const S = D.stops;
  app.innerHTML = `${crumbs("Streets & bus stops")}<h1>Streets and bus stops</h1><p class="lead">Every city bus stop in the 2026 timetable, sized by buses a day. Road-by-road detail (lanes, footpaths, signals from OpenStreetMap) comes next.</p>
    <div class="card"><div class="slider" style="max-width:360px"><label><span>Show stops with at least</span><b><span class="mt">100</span> buses a day</b></label><input type="range" min="0" max="1000" step="10" value="100"></div><div class="mc"></div></div>
    <div class="g2"><div class="card"><h2>Busiest stops</h2><div class="top"></div></div><div class="card"><h2>Distribution of bus service</h2><div class="dist"></div><p class="small muted">Half of all stops have fewer than ${fmt(S.map((s) => s[2]).sort((a, b) => a - b)[Math.floor(S.length / 2)])} buses a day.</p></div></div>`;
  const draw = () => { const m = +$("input", app).value; $(".mt", app).textContent = m; wardMap($(".mc", app), D.wards, { points: S.filter((s) => s[2] >= m), pointValue: (s) => s[2], onClick: (w) => (location.hash = `#/ward/${w.no}`) }); };
  $("input", app).oninput = draw; draw();
  barChart($(".top", app), { bars: [...S].sort((a, b) => b[2] - a[2]).slice(0, 15).map((s) => ({ label: s[4], value: s[2], color: "var(--s4)", note: `${s[3]} routes` })), unit: "buses a day" });
  const bins = [[0, 10], [10, 50], [50, 100], [100, 300], [300, 1000], [1000, 1e9]];
  barChart($(".dist", app), { bars: bins.map(([a, b]) => ({ label: b > 1e8 ? `${a}+ buses` : `${a}–${b} buses`, value: S.filter((s) => s[2] >= a && s[2] < b).length, color: "var(--s4)" })), unit: "stops" });
}
