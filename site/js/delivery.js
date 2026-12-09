// "What it takes": how a guide is delivered, from survey to upkeep. Stages and months, where the money goes (scaled to the
// Try-it total when there is one), the contract and who pays, resources and labour, and what it should cost against what
// it is costing. Data: playbook.delivery, written by authoring/batches/b2026_12_10_delivery.py.
import { D, esc, inr, rs, g, evLink } from "./util.js";

const ST = { sourced: "sourced", derived: "worked out", assumption: "assumption", "to verify": "to verify" };
const tag = (s, src) => `<span class="dv-st ${esc(String(s).replace(" ", "_"))}" title="${esc(s === "assumption" ? "A typical value, not from a source: check against a rate analysis or tender" : s === "derived" ? "Worked out from a stated specification" : s === "to verify" ? "From a source that should be checked against the original" : "From a source")}">${esc(ST[s] || s)}</span>${src && D.content.evidence[src] ? ` <span class="dv-src">${evLink(src)}</span>` : ""}`;
const GROUP = { direct: "Doing the work", contractor: "Contractor", tax: "Tax", owner: "Planning and safety margin" };
const UPKEEP = /defect|maintain|operate|run|care|use and|monitor/i;

export function deliveryCard(p) {
  const d = p.delivery; if (!d) return "";
  const build = d.stages.filter((s) => !UPKEEP.test(s.stage)), after = d.stages.filter((s) => UPKEEP.test(s.stage));
  const lo = build.reduce((a, s) => a + s.months[0], 0), hi = build.reduce((a, s) => a + s.months[1], 0);
  const mid = (s) => Math.max(0.5, (s.months[0] + s.months[1]) / 2), tot = build.reduce((a, s) => a + mid(s), 0);
  const mo = (a, b) => (b <= 1 && a === 0 ? "under a month" : a === b ? `${a} months` : `${a}–${b} months`);
  const timeline = `<div class="dv-tl">${build.map((s, i) => `<div class="dv-seg" style="flex:${mid(s) / tot};--i:${i}" title="${esc(s.stage)}: ${mo(...s.months)}"><b>${esc(s.stage)}</b><span>${mo(...s.months)}</span></div>`).join("")}</div>
    <ol class="dv-stages">${d.stages.map((s) => `<li><b>${esc(s.stage)}</b> <span class="muted small">${mo(...s.months)}</span><br><span class="small">${rs(s.what)}</span></li>`).join("")}</ol>`;
  const groups = [...new Set(d.build_up.map((b) => b.group))];
  const bar = `<div class="dv-bar">${d.build_up.map((b) => `<div class="dv-${b.group}" style="flex:${b.share}" title="${esc(b.part)}: ${b.share}%"></div>`).join("")}</div>
    <div class="dv-key">${groups.map((gr) => `<span><i class="dv-${gr}"></i>${GROUP[gr]}</span>`).join("")}</div>`;
  const rows = d.build_up.map((b) => `<tr><td><i class="dv-dot dv-${b.group}"></i>${esc(b.part)}</td><td class="num">${b.share.toFixed(0)}%</td><td class="num dv-amt" data-s="${b.share}"></td><td>${tag(b.status, b.source)}${b.note ? `<div class="muted small">${rs(b.note)}</div>` : ""}</td></tr>`).join("");
  const c = d.contract;
  const unit = p.plan ? `${inr(p.plan.low)} – ${inr(p.plan.high)} ${esc(p.plan.unit)}` : "";
  const cmp = d.compare.length || unit ? `<div class="card"><h2>What it should cost, and what it is costing</h2>
      ${unit ? `<p><b>This guide's estimate:</b> ${unit} <span class="muted small">(${rs(p.plan.basis)})</span></p>` : ""}
      ${d.compare_note ? `<p class="small"><b>Note:</b> ${rs(d.compare_note)}</p>` : ""}
      ${d.compare.length ? `<table class="dv-cmp"><tr><th>Paid elsewhere or in Bengaluru</th><th>Cost per unit</th><th>How sure</th></tr>${d.compare.map((x) => `<tr><td>${esc(x.label)}</td><td>${rs(x.value)}</td><td>${tag(x.status, x.source)}</td></tr>`).join("")}</table>
        <p class="small muted">Costs are rupees of the year reported. Scope differs between projects (a road rebuilt with footpaths and drains costs more per km than a resurfacing), so compare like with like before calling a price too high.</p>`
      : `<p class="muted small">No reported prices linked yet. Know one? Use "Suggest" below.</p>`}</div>` : "";
  return `<section class="dv">
    <div class="card"><h2>What it takes: from plan to finished</h2>
      <p>This is <b>${esc(d.kind_label.toLowerCase())}</b>. If all goes to plan, it takes about <b>${mo(lo, hi)}</b> from the first survey to a finished job, and then needs looking after${after.length ? ` (${after.map((s) => esc(s.stage.toLowerCase())).join(", ")})` : ""}.</p>
      ${timeline}<p class="small muted">${tag(d.stages_status)} ${rs(d.stages_note)}</p></div>
    <div class="card"><h2>Where the money goes</h2><p class="dv-total small"></p>${bar}
      <table class="dv-t"><tr><th>Part</th><th class="num">Share</th><th class="num">Amount</th><th>How sure</th></tr>${rows}</table>
      <p class="small muted">${d.build_type === "works" ? `For public works, the rate for each item is materials, labour and machines, plus the contractor's ${g("Overheads", "overheads")} and profit, plus ${g("GST")}; the city adds design, supervision and a ${g("Contingency", "contingency")}.` : d.build_type === "services" ? "A programme or rule is mostly people's time, every year: there is no contractor's profit or works tax in this split." : "Bought directly: the price includes the seller's margin and tax."}</p></div>
    <div class="g2"><div class="card"><h2>Contract and money</h2>
        <p><b>How it is bought:</b> ${rs(c.model)}</p><p><b>How it is paid:</b> ${rs(c.paid)}</p><p><b>${g("Defect liability period", "If it fails")}:</b> ${rs(c.defects)}</p>
        ${c.note ? `<p><b>Note:</b> ${rs(c.note)}</p>` : ""}<p><b>Who usually pays:</b> ${c.who_pays.map(esc).join(" · ")}</p><p class="small muted">${tag(d.contract_status)} Typical arrangements in Indian cities; a given project may differ.</p></div>
      <div class="card"><h2>Materials, equipment and people</h2><ul class="dv-res">${d.resources.map((r) => `<li><b>${esc(r.item)}:</b> ${rs(r.qty)} ${tag(r.status, r.source)}${r.note ? `<div class="muted small">${rs(r.note)}</div>` : ""}</li>`).join("")}
        <li><b>People:</b> ${rs(d.labour.text)} ${tag(d.labour.status, d.labour.source)}</li></ul>
        <p class="small">A labourer's legal minimum in Bengaluru: <b>₹${d.wage.value.toLocaleString("en-IN")} a day</b> ${tag(d.wage.status, d.wage.source)}</p></div></div>
    ${cmp}
    <div class="g2"><div class="card"><h2>Why it usually runs late</h2><ul>${d.risks.map((r) => `<li>${rs(r)}</li>`).join("")}</ul><p class="small"><a href="#/timeline">See how Bengaluru's big projects did →</a></p></div>
      <div class="card"><h2>What to check as a resident</h2><ul>${d.watch.map((r) => `<li>${rs(r)}</li>`).join("")}</ul></div></div>
  </section>`;
}

// Fill the amount column from the Try-it total (the guide's cost at the chosen level).
export function wireDelivery(app) {
  if (app._dv) app.removeEventListener("trycost", app._dv);   // the #app element is reused across pages
  app._dv = (e) => {
    const { lo, hi, yr, label } = e.detail, tot = app.querySelector(".dv-total");
    if (!tot) return;
    tot.innerHTML = `Split of <b>${inr(lo)} – ${inr(hi)}${yr ? " a year" : ""}</b> (${esc(label || "the level chosen above")}); change the level in "Try it" and this follows.`;
    app.querySelectorAll(".dv-amt").forEach((td) => { const s = +td.dataset.s / 100; td.textContent = `${inr(lo * s)} – ${inr(hi * s)}`; });
  };
  app.addEventListener("trycost", app._dv);
}
