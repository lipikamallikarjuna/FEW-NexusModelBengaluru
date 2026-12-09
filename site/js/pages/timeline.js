// Promises and delivery: Bengaluru's big projects and schemes on one timeline, planned against actual.
// Data: site/data/timeline.json (engine/timeline.py export of cities/bengaluru/data/projects_timeline.json).
// Delay and cost overrun are recomputed here with M.timelineDerive, the twin of the Python rules (tests/test_site_models.mjs).
// Money bars: grey = budget then, red = extra cost on top, green = money saved; the "Where the extra money went" card puts all costed projects on one rupee scale.
import * as M from "../models.js";
import { D, $, $$, esc, rs, srcLinks, setNav, crumbs, more } from "../util.js";
import { statTiles } from "../charts.js";
import { xbtn } from "../explain.js";

const STATUS = {   // word shown, colour token, what it means
  done: ["Done", "var(--good)", "finished and in use"],
  ongoing: ["Ongoing", "var(--link)", "under way; no deadline missed yet, or none set"],
  delayed: ["Delayed", "var(--serious)", "past its first deadline and still not finished"],
  stalled: ["Stalled", "var(--warn)", "stopped, but not formally dropped"],
  revived: ["Revived", "#8a63b8", "stopped or shrunk, then brought back"],
  shelved: ["Shelved", "var(--text-2)", "dropped by the government"],
  failed: ["Failed", "var(--critical)", "did not deliver what it promised"],
};
const Y0 = 2005, Y1 = 2036;
const x = (y) => `${(100 * (y + 0.5 - Y0) / (Y1 - Y0)).toFixed(2)}%`;
const cr = (v) => (v == null ? null : `₹${v >= 1000 ? Math.round(v).toLocaleString("en-IN") : (+v.toFixed(2)).toLocaleString("en-IN")} crore`);
const yrs = (n) => `${n} year${n === 1 ? "" : "s"}`;

function money(p) {
  const a = cr(p.budget_cr_then), b = cr(p.cost_cr_now), na = p.not_applicable || [];
  if (na.includes("budget_cr_then") && na.includes("cost_cr_now")) return "";
  if (a && b) return `${a} then → ${b} now <b class="ov ${p.overrun_pct > 0 ? "up" : "down"}">${p.overrun_pct > 0 ? "+" : ""}${p.overrun_pct}%</b>`;
  if (a) return `${a} then · cost now <i>to find</i>`;
  if (b) return `budget then <i>to find</i> · ${b} now`;
  return `<i>Budget to find</i>`;
}

// Money bar: grey = what was planned, red = the extra on top (green = money saved), scaled to the larger of the two.
function moneyBar(p) {
  const a = p.budget_cr_then, b = p.cost_cr_now;
  if (a == null || b == null) return "";
  const top = Math.max(a, b), up = b > a, plan = 100 * Math.min(a, b) / top, diff = 100 - plan, d = Math.abs(b - a);
  const say = d === 0 ? `Same as planned so far` : up ? `<b class="ov up">${cr(d)} more than planned</b>: ₹${Math.round(100 * d / b)} of every ₹100 it costs now was not in the plan`
    : `<b class="ov down">${cr(d)} less than planned</b>`;
  return `<div class="tl-money" title="Planned ${cr(a)}; now ${cr(b)}"><span class="pl" style="width:${plan}%"></span><span class="${up ? "ex" : "sv"}" style="width:${diff}%"></span></div>
    <div class="tl-msay small">${say}</div>`;
}

function timing(p, asOf) {
  const fd = p.first_deadline, cd = p.current_deadline;
  if (p.status === "shelved" || p.status === "failed") return `Announced ${p.announced_year}; ${STATUS[p.status][0].toLowerCase()}${p.stopped_year ? ` in ${p.stopped_year}` : ""}`;
  const start = (p.talked_since ? `Talked about since the ${esc(p.talked_since)} · approved ` : "From ") + (p.announced_year ?? "");
  if (fd == null) return [start, (p.not_applicable || []).includes("first_deadline") ? "no deadline set" : "first deadline <i>to find</i>",
    p.completed_year ? `done ${p.completed_year}` : p.stopped_year ? `stopped ${p.stopped_year}` : ""].filter(Boolean).join(" · ");
  const late = p.delay_years > 0 ? ` <b class="late">${yrs(p.delay_years)} late${p.delay_basis === "still open" ? " and counting" : ""}</b>` : p.delay_years === 0 ? ` <b class="ontime">${p.completed_year ? "on time" : "on time so far"}</b>` : "";
  if (p.completed_year) return `${start} · due ${fd} · done ${p.completed_year}${late}`;
  return `${start} · first due ${fd}${cd != null && cd !== fd ? ` · now due ${cd}` : ""}${late}`;
}

function bar(p, asOf) {
  const col = STATUS[p.status][1], a = p.announced_year ?? asOf, end = p.completed_year ?? p.stopped_year ?? asOf;
  const parts = [`<span class="tl-tdy" style="left:${x(asOf)}"></span>`, `<span class="tl-bar" style="left:${x(a)};width:calc(${x(end)} - ${x(a)});background:${col}"></span>`];
  if (p.completed_year == null && p.stopped_year == null && p.current_deadline > asOf)
    parts.push(`<span class="tl-next" style="left:${x(asOf)};width:calc(${x(p.current_deadline)} - ${x(asOf)});border-color:${col}"></span>`);
  if (p.first_deadline != null) parts.push(`<span class="tl-m first" style="left:${x(p.first_deadline)}" title="First deadline ${p.first_deadline}"></span>`);
  if (p.current_deadline != null && p.current_deadline !== p.first_deadline) parts.push(`<span class="tl-m now" style="left:${x(p.current_deadline)};background:${col}" title="Current deadline ${p.current_deadline}"></span>`);
  return parts.join("");
}

function row(p, asOf, sectors) {
  const S = STATUS[p.status], tf = (p.to_find || []).map((k) => ({ budget_cr_then: "budget then", cost_cr_now: "cost now", first_deadline: "first deadline",
    current_deadline: "current deadline", announced_year: "year announced" }[k] || k));
  const det = `<p>${rs(p.what_happened)}</p>
    <p class="small"><b>Who:</b> ${esc(p.agency)} · <b>Sector:</b> ${esc(sectors[p.sector])}${p.announced_note ? ` · <b>Start year:</b> ${esc(p.announced_note)}` : ""}</p>
    ${p.notes ? `<p class="small muted">${rs(p.notes)}</p>` : ""}
    ${tf.length ? `<p class="small"><b>Still to find:</b> ${esc(tf.join(", "))}</p>` : ""}
    <p class="small src">Sources: ${srcLinks(p.sources.join(";"))}${p.cases?.length ? ` · Case notes: ${p.cases.map((c) => esc(D.cs[c]?.title || c)).join("; ")}` : ""}</p>`;
  return `<li class="tl-row" data-sector="${esc(p.sector)}">
    <div class="tl-h"><span class="tl-name">${esc(p.name)}</span><span class="tl-st" style="--c:${S[1]}">${S[0]}</span></div>
    <div class="tl-sub small">${timing(p, asOf)}${money(p) ? `<br>${money(p)}` : ""}</div>
    <div class="tl-track" aria-hidden="true">${bar(p, asOf)}</div>
    ${moneyBar(p)}
    ${more("What happened, and sources", det)}</li>`;
}

function axis(asOf) {
  const ticks = []; for (let y = 2005; y <= 2035; y += 5) ticks.push(`<span class="tl-tick${y % 10 ? " minor" : ""}" style="left:${x(y)}">${y}</span>`);
  return `<div class="tl-axis">${ticks.join("")}<span class="tl-today" style="left:${x(asOf)}">today</span></div>`;
}

export function pageTimeline(app) {
  setNav("timeline");
  const T = D.timeline;
  if (!T) { app.innerHTML = `${crumbs("Promises")}<p>The project timeline could not be loaded.</p>`; return; }
  const asOf = +String(T.as_of).slice(0, 4), sectors = T.sectors;
  const ps = T.projects.map((p) => ({ ...p, ...M.timelineDerive(p, asOf) })), S = M.timelineSummary(ps);
  const costed = ps.filter((p) => p.overrun_pct != null).sort((a, b) => b.overrun_pct - a.overrun_pct);
  const done = ps.filter((p) => p.status === "done"), doneLate = done.filter((p) => p.late);

  app.innerHTML = `${crumbs("Promises")}
    <section class="hero"><div class="hero-t"><div><h1>Promised, and delivered?</h1>
      <p>Bengaluru's big projects and schemes on one timeline: the year each was announced, its budget then, the first deadline, and where it stands today.
      Every number links to its source; gaps say <i>to find</i>.</p></div></div><div class="tl-tiles"></div></section>
    <div class="card"><h2>The timeline</h2>
      <p class="small muted">Each bar runs from the year a project was announced to the year it was finished or stopped, or to today. A hollow diamond is the first deadline; a filled one the deadline now; a dashed line the years still to wait. ${xbtn("project_timeline", "How this is worked out")}</p>
      <div class="tchips tl-f" role="group" aria-label="Show sector"><button type="button" class="tchip on" data-s="">All ${ps.length}</button>${Object.entries(sectors).map(([k, v]) => {
        const n = ps.filter((p) => p.sector === k).length; return n ? `<button type="button" class="tchip" data-s="${k}">${esc(v)} ${n}</button>` : ""; }).join("")}</div>
      <label class="small">Order: <select class="tl-sort"><option value="delay">Most late first</option><option value="start">Oldest first</option><option value="overrun">Biggest cost rise first</option><option value="status">By status</option></select></label>
      <div class="tl-legend small">${Object.entries(STATUS).filter(([k]) => ps.some((p) => p.status === k)).map(([k, [w, c, d]]) => `<span><i style="background:${c}"></i><b>${w}</b> ${esc(d)}</span>`).join("")}
        <span><i class="first"></i>first deadline</span><span><i class="now"></i>deadline now</span></div>
      <div class="tl-wrap">${axis(asOf)}<ol class="tl-list"></ol></div>
      <p class="small muted">As of ${esc(T.as_of)}. Rupees of the day, not adjusted for inflation. Years only: a project due in March 2030 counts as 2030.</p></div>
    <div class="card"><h2>Where the extra money went</h2>
      <p class="small muted">Grey is what each project was meant to cost; <b class="ov up">red</b> is what it costs on top of that; green is money saved. All on one rupee scale, for the ${costed.length} projects where both figures were found. Some of the rise is inflation over the years; the rest is changed plans, dearer land and delay.</p>
      <div class="tl-key small"><span><i class="pl"></i>Planned</span><span><i class="ex"></i>Extra cost</span><span><i class="sv"></i>Saved</span></div>
      <ul class="tl-ov">${[...costed].sort((p, q) => (q.cost_cr_now - q.budget_cr_then) - (p.cost_cr_now - p.budget_cr_then)).map((p) => {
        const top = Math.max(...costed.map((c) => Math.max(c.budget_cr_then, c.cost_cr_now))), a = p.budget_cr_then, b = p.cost_cr_now, up = b > a;
        return `<li><span class="small"><b>${esc(p.name)}</b></span>
          <span class="tl-money big"><span class="pl" style="width:${100 * Math.min(a, b) / top}%"></span><span class="${up ? "ex" : "sv"}" style="width:${100 * Math.abs(b - a) / top}%"></span></span>
          <span class="small">${cr(a)} planned → ${cr(b)} now · ${b === a ? "same as planned so far" : `<b class="ov ${up ? "up" : "down"}">${up ? "+" : "−"}${cr(Math.abs(b - a))} (${up ? "+" : ""}${p.overrun_pct}%)</b>`}</span></li>`; }).join("")}
        <li class="tot"><span class="small"><b>All ${costed.length} together</b></span>
          <span class="tl-money big"><span class="pl" style="width:${100 * S.budget_then_cr / S.cost_now_cr}%"></span><span class="ex" style="width:${100 * S.overrun_cr / S.cost_now_cr}%"></span></span>
          <span class="small">${cr(S.budget_then_cr)} planned → ${cr(S.cost_now_cr)} now · <b class="ov up">+${cr(S.overrun_cr)}</b>: ₹${Math.round(100 * S.overrun_cr / S.cost_now_cr)} of every ₹100 they now cost was not in the plans</span></li></ul></div>
    <div>
      <div class="card"><h2>What the record says</h2><ul>
        <li>Of the ${S.n_with_deadline} projects with a known deadline, <b>${S.n_late} are late</b> or finished late; the late ones are a median <b>${yrs(S.median_delay_late)}</b> behind, the worst ${yrs(S.max_delay)}.</li>
        <li>${done.length} of ${ps.length} are finished; ${doneLate.length} of those finished late.</li>
        <li>Where both costs are known, ${cr(S.budget_then_cr)} became ${cr(S.cost_now_cr)}: <b>${cr(S.overrun_cr)} more (+${S.overrun_pct}%)</b>.</li>
        <li>${ps.filter((p) => ["stalled", "shelved", "revived"].includes(p.status)).length} were stopped, dropped or brought back after a pause.</li>
        <li>The city council itself has gone without an election since September 2020.</li></ul>
        <p class="small muted">A start, not a census: ${ps.length} projects found so far. Help fill the gaps marked <i>to find</i> with the button at the top of the page.</p></div></div>`;

  statTiles($(".tl-tiles", app), [
    { value: `${S.n_late} of ${S.n_with_deadline}`, label: "projects late or finished late", note: "of those with a known deadline" },
    { value: yrs(S.median_delay_late), label: "median delay of the late ones", note: "half are later than this" },
    { value: `+${S.overrun_pct}%`, label: "cost overrun where both costs are known", note: `${S.n_costed} projects, ${cr(S.overrun_cr)} more` },
    { value: `${ps.length}`, label: "projects and schemes, 8 sectors" }]);

  let sector = "", order = "delay";
  const rank = { delayed: 0, stalled: 1, revived: 2, ongoing: 3, done: 4, shelved: 5, failed: 6 };
  const draw = () => {
    const xs = ps.filter((p) => !sector || p.sector === sector).sort((a, b) =>
      order === "start" ? (a.announced_year ?? 9999) - (b.announced_year ?? 9999)
        : order === "overrun" ? (b.overrun_pct ?? -1e9) - (a.overrun_pct ?? -1e9)
          : order === "status" ? rank[a.status] - rank[b.status] || (b.delay_years ?? -1) - (a.delay_years ?? -1)
            : (b.delay_years ?? -1) - (a.delay_years ?? -1) || (a.announced_year ?? 0) - (b.announced_year ?? 0));
    $(".tl-list", app).innerHTML = xs.map((p) => row(p, asOf, sectors)).join("");
  };
  $$(".tl-f button", app).forEach((b) => (b.onclick = () => { sector = b.dataset.s; $$(".tl-f button", app).forEach((c) => c.classList.toggle("on", c === b)); draw(); }));
  $(".tl-sort", app).onchange = (e) => { order = e.target.value; draw(); };
  draw();
}
