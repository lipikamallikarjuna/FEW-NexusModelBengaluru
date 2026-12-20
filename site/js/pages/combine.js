// Combine page sections: where needs overlap (ward map), comparing two ward measures (scatter) and problems better solved together.
import { scatterChart, barChart } from "../charts.js";
import { wardMap, RAMP_WARM } from "../map.js";
import { D, $, $$, esc, fmt, pct, chip, tstyle, icon } from "../util.js";
import { T, COMBOS } from "../config.js";
import { INDICATORS, NO_WARD_DATA, overlap } from "../overlap.js";

const F = { pct: (x) => pct(x), int: (x) => fmt(x, 0), c1: (x) => fmt(x, 1) + " °C", r2: (x) => fmt(x, 2), r1: (x) => fmt(x, 1) };
const I = Object.fromEntries(INDICATORS.map((x) => [x.id, x]));

export function overlapSection(host) {
  const { byWard } = overlap(), used = INDICATORS.filter((x) => x.overlap !== false), N = used.length;
  const rows = D.wards.map((w) => ({ w, ...byWard[w.no] })).sort((a, b) => b.n - a.n || a.w.name.localeCompare(b.w.name));
  const many = rows.filter((r) => r.n >= 4), none = rows.filter((r) => r.n === 0);
  const avg = D.city.scst, aboveAvg = rows.slice(0, 20).filter((r) => r.w.scst > avg).length;
  host.innerHTML = `<h2>Where needs overlap</h2>
    <p>Each ward is shaded by the number of measures on which it is among the 20% of the city's 198 wards with the greatest need, for example the least tree cover or the fewest frequent buses. A darker ward faces several needs at once, which is where coordinated action across departments would achieve the most; a pale ward is not in that group on any of the measures used here.</p>
    <div class="g2"><div class="ovmap"></div><div><h3>Wards where the most needs overlap</h3><div class="ovtop"></div></div></div>
    <p class="small">${many.length} wards are in the highest-need group on four or more of the ${N} measures, and ${none.length} wards are in it on none. Select a ward on the map or in the list to open its page and build a plan for it.</p>
    <p class="small"><b>Who is affected.</b> Of the 20 wards where the most needs overlap, ${aboveAvg} have a larger share of Scheduled Caste and Scheduled Tribe residents than the city as a whole (${pct(avg)}). The share is not counted as a need; it is shown to ask whether shortfalls in services fall more heavily on these communities.</p>
    <details class="more"><summary>The measures used and how the count is made</summary>
      <table class="ptable"><thead><tr><th>Measure</th><th>Topic</th><th>Greater need when</th><th>Source</th></tr></thead><tbody>${used.map((x) => `<tr><td>${esc(x.label)}</td><td>${chip(x.topic)}</td><td>${x.worse === "high" ? "higher" : "lower"}</td><td class="small">${esc(x.src)}</td></tr>`).join("")}</tbody></table>
      <p class="small muted">Note: each measure counts equally, and a ward counts towards a measure when it is among the 20% of wards with the greatest need on it (for flood-prone locations, when it has at least one and is among the 20% with the most). The count shows where needs coincide, not how severe each one is. The share of Scheduled Caste and Scheduled Tribe residents is not counted, because who lives in a ward is not a need; it is used only to examine whether needs fall unequally. Measures from OpenStreetMap depend on how completely volunteers have mapped each ward. Ward boundaries are those of 2012 and populations those of the 2001 and 2011 Censuses. No ward-level data are yet available for ${NO_WARD_DATA.map((t) => esc(T[t].name.toLowerCase())).join(", ")}, so those topics are not represented.</p></details>`;
  wardMap($(".ovmap", host), D.wards, { value: (w) => byWard[w.no].n, fmt: (v) => `${fmt(v, 0)} of ${N}`, label: "Measures on which the ward is among the 20% of wards with the greatest need", breaks: [1, 2, 3, 4, 5, 6], ramp: RAMP_WARM,
    onClick: (w) => (location.hash = `#/ward/${w.no}`) });
  $(".ovtop", host).innerHTML = `<ol class="ovlist">${rows.slice(0, 12).map((r) => `<li><a href="#/ward/${r.w.no}"><b>${esc(r.w.name)}</b></a> <span class="muted small">(${r.n} of ${r.measured})</span><div class="ovchips">${r.hits.map((h) => `<span class="ovh" style="${tstyle(I[h].topic)}" title="${esc(I[h].label)}">${icon(I[h].topic, 12)}${esc(SHORT[h])}</span>`).join("")}</div></li>`).join("")}</ol>`;
}
const SHORT = { bus: "limited frequent buses", flood: "flood-prone locations", heat: "high surface heat", trees: "low tree cover", built: "highly built up", crowd: "high population density", scst: "SC/ST residents", footpath: "limited footpaths", toilets: "few mapped public toilets", parks: "limited park space" };

// Pairs worth comparing, each with the question it answers.
const PAIRS = [
  ["trees", "heat", "Do wards with less tree cover have hotter surfaces in the hot season?"],
  ["built", "heat", "Do more heavily built-up wards have hotter surfaces?"],
  ["scst", "bus", "Do wards where more Scheduled Caste and Scheduled Tribe residents live have less access to frequent buses?"],
  ["crowd", "parks", "Do the most densely populated wards have the least park space?"],
  ["crowd", "trees", "Do the most densely populated wards have the least tree cover?"],
  ["scst", "toilets", "Do wards where more Scheduled Caste and Scheduled Tribe residents live have fewer public toilets?"],
  ["crowd", "footpath", "Do densely populated wards have more or less footpath per kilometre of road?"],
];
const strength = (r) => { const a = Math.abs(r); return a < 0.1 ? "no meaningful" : a < 0.3 ? "a weak" : a < 0.5 ? "a moderate" : "a strong"; };

export function wardCompare(host) {
  const opt = (sel) => INDICATORS.map((x) => `<option value="${x.id}" ${x.id === sel ? "selected" : ""}>${esc(x.label)}</option>`).join("");
  host.innerHTML = `<h2>Compare two ward measures</h2>
    <p>Choosing two measures plots every ward against both, so that one can see whether the two tend to occur together. The suggested comparisons each answer a specific question.</p>
    <div class="row-btns pairs">${PAIRS.map(([a, b, q], i) => `<button type="button" class="chip" data-i="${i}">${esc(SHORT[a])} and ${esc(SHORT[b])}</button>`).join(" ")}</div>
    <div class="row-f"><label class="small">Horizontal axis <select class="sx">${opt("trees")}</select></label><label class="small">Vertical axis <select class="sy">${opt("heat")}</select></label></div>
    <p class="q small"></p><div class="sc"></div><p class="interp"></p>
    <p class="small muted">Note: each point is one ward, and the line is the least-squares fit. A correlation between wards does not show that one causes the other, and an association across wards need not hold for the households within them. OpenStreetMap measures reflect how fully each ward has been mapped.</p>`;
  const draw = () => {
    const X = I[$(".sx", host).value], Y = I[$(".sy", host).value];
    const pts = D.wards.map((w) => ({ x: X.get(w), y: Y.get(w), label: w.name, no: w.no })).filter((p) => p.x != null && p.y != null && Number.isFinite(p.x) && Number.isFinite(p.y));
    const pr = PAIRS.find(([a, b]) => a === X.id && b === Y.id);
    $(".q", host).textContent = pr ? pr[2] : "";
    const { r, n } = scatterChart($(".sc", host), { points: pts, xLabel: X.label, yLabel: Y.label, xFmt: F[X.f], yFmt: F[Y.f], color: T[Y.topic].ink, onClick: (p) => (location.hash = `#/ward/${p.no}`) });
    const dir = r > 0 ? "rises" : "falls";
    $(".interp", host).innerHTML = `Across ${n} wards there is ${strength(r)} association (Pearson's r = ${fmt(r, 2)})${Math.abs(r) >= 0.1 ? `: as the ${esc(X.label.charAt(0).toLowerCase() + X.label.slice(1))} increases, the ${esc(Y.label.charAt(0).toLowerCase() + Y.label.slice(1))} generally ${dir}` : ""}.`;
  };
  $$("select", host).forEach((s) => (s.onchange = draw));
  $$(".pairs button", host).forEach((b) => (b.onclick = () => { const [a, c] = PAIRS[+b.dataset.i]; $(".sx", host).value = a; $(".sy", host).value = c; draw(); }));
  draw();
}

// Problems better solved together: the reason, the guides that serve both topics, and how often the two coincide in wards.
export function combosSection(host) {
  const { byWard } = overlap();
  const topicHits = (t) => (w) => byWard[w.no].hits.some((h) => I[h].topic === t);
  host.innerHTML = `<h2>Problems that are better solved together</h2>
    <p>Some problems share causes or remedies, so that one intervention can address both. For each pair below, the reason is given together with the intervention guides that apply to both topics and, where ward data exist for both, the number of wards in which the two problems coincide.</p>
    <div class="combos2">${COMBOS.map((c) => { const [a, b] = c.ids;
      const shared = (D.byIssue[a]?.playbooks || []).filter((p) => (D.byIssue[b]?.playbooks || []).includes(p)).map((p) => D.pb[p]).filter(Boolean);
      const both = NO_WARD_DATA.includes(a) || NO_WARD_DATA.includes(b) ? null : D.wards.filter((w) => topicHits(a)(w) && topicHits(b)(w)).length;
      return `<div class="combo2"><div class="combo2-h">${chip(a)} <span class="muted">and</span> ${chip(b)}</div><p class="small">${esc(c.why)}</p>
        ${shared.length ? `<p class="small"><b>Guides that address both.</b> ${shared.map((p) => `<a href="#/guide/${p.id}">${esc(p.title)}</a>`).join("; ")}.</p>` : `<p class="small"><b>Starting points.</b> ${[a, b].map((t) => { const p = D.pb[(D.byIssue[t]?.playbooks || [])[0]]; return p ? `<a href="#/guide/${p.id}">${esc(p.title)}</a> (${esc(T[t].name.toLowerCase())})` : ""; }).filter(Boolean).join("; ")}. No single guide yet addresses both topics.</p>`}
        ${both != null ? `<p class="small muted">The two problems coincide in ${both} of the city's 198 wards.</p>` : ""}</div>`; }).join("")}</div>`;
}
