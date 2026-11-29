// "Try it": put any guide in your home, a street, a ward or the whole city and see the cost and the effect.
import { D, $, esc, fmt, inr, vals } from "./util.js";
import { SIMS } from "./config.js";
import { MODELS } from "./widgets.js";
import { qtyFor, placeFor } from "./plan.js";

const big = (x) => (x >= 1e7 ? fmt(x / 1e7, 1) + " crore" : x >= 1e5 ? fmt(x / 1e5, 1) + " lakh" : fmt(x));
const LEVELS = [["home", "Your home"], ["street", "A street (1 km, ~200 homes)"], ["ward", "A ward"], ["city", "The whole city"]];
const SHARE_RULES = new Set(["households_share", "road_km_share", "waste_tpd_share", "solar_kw", "roof_m2_share", "people_share", "meals_per_day"]);
const HOME_RULES = new Set(["households_share", "solar_kw", "roof_m2_share", "people_share"]);

function levelsFor(p) {
  if (p.scope === "city") return ["ward", "city"];
  if (HOME_RULES.has(p.rule)) return ["home", "street", "ward", "city"];
  if (p.rule === "fixed") return ["ward", "city"];
  return ["street", "ward", "city"];
}

export function tryPanel(host, pb) {
  const p = pb.plan; if (!p) { host.innerHTML = `<p class="muted">No cost and effect figures for this guide yet. <a href="#/about">Suggest them</a>.</p>`; return; }
  const lv = levelsFor(p);
  let level = lv.includes("ward") ? "ward" : lv[0];
  let wardNo = +(sessionStorage.getItem?.("bnm-ward") || 150);
  const shareable = SHARE_RULES.has(p.rule);
  let share = p.param ?? 1;
  host.innerHTML = `<div class="tryp"><div class="try-l">${LEVELS.filter(([k]) => lv.includes(k)).map(([k, l]) => `<button data-l="${k}">${l}</button>`).join("")}</div>
    <div class="try-w" hidden><label>Ward <select>${[...D.wards].sort((a, b) => a.name.localeCompare(b.name)).map((w) => `<option value="${w.no}" ${w.no === wardNo ? "selected" : ""}>${esc(w.name)} (${w.no})</option>`).join("")}</select></label></div>
    <div class="try-s slider" hidden><label><span>${esc(p.param_label || "How much is adopted")}</span><b><span class="v"></span></b></label><input type="range"></div>
    <div class="out try-o"></div><p class="small muted try-n"></p></div>`;
  const sl = $(".try-s input", host);
  const isShare = (x) => x <= 1 && p.rule !== "fixed" && p.rule !== "meals_per_day";
  if (shareable || p.rule === "fixed") {
    const max = isShare(share) ? 1 : Math.max(10, share * 5);
    sl.min = isShare(share) ? 0.01 : 1; sl.max = max; sl.step = isShare(share) ? 0.01 : 1; sl.value = share;
  }
  const draw = () => {
    host.querySelectorAll(".try-l button").forEach((b) => b.classList.toggle("on", b.dataset.l === level));
    $(".try-w", host).hidden = level !== "ward";
    const showShare = (shareable || p.rule === "fixed") && level !== "home" && !(level === "street" && !shareable);
    $(".try-s", host).hidden = !showShare;
    const w = D.wards.find((x) => x.no === wardNo) || D.wards[0];
    const q = placeFor(level, w);
    const k = level === "home" ? 1 : level === "street" && p.rule === "fixed" ? 1 : share;
    $(".try-s .v", host).textContent = isShare(share) ? Math.round(share * 100) + "%" : fmt(share);
    let [n, label] = qtyFor(pb, q, k);
    let f = 1, note = "";
    if (p.scope === "city" && level !== "city") { f = q.popShare; note = `City-wide item: this is the ${level}'s share by population.`; }
    if (p.scope !== "city" && p.rule === "fixed" && level === "city") { f = D.wards.length; note = `The same in all ${D.wards.length} wards.`; }
    const lo = p.low * n * f, hi = p.high * n * f, yr = p.recurring === "per year";
    const e = pb.effect, total = e ? e.value * n * f : null;
    let simOut = "";
    if (e?.sim && level === "city") {
      const cfg = Object.values(SIMS).find((s) => s.module === e.sim.module);
      if (cfg) { const base = vals(e.sim.module), o = cfg.outputs[0];
        const A = MODELS[e.sim.module](base).find((r) => r.year === 2035)[o.k], B = MODELS[e.sim.module]({ ...base, [e.sim.param]: base[e.sim.param] + total * e.sim.scale }).find((r) => r.year === 2035)[o.k];
        simOut = `<div class="o ${B < A ? "good" : ""}"><span>${esc(o.l)} in 2035</span><b>${fmt(A)} → ${fmt(B)} <small>${esc(o.u)}</small></b><em>from the city simulator</em></div>`; }
    }
    $(".try-o", host).innerHTML = `<div class="o"><span>How much</span><b style="font-size:16px">${esc(label)}</b></div>
      <div class="o"><span>Cost${yr ? " each year" : ""}</span><b>${inr(lo, true)} – ${inr(hi, true)}</b><em>${level === "city" || level === "ward" ? inr(lo / q.pop) + " – " + inr(hi / q.pop) + " per resident" : ""}</em></div>
      ${e ? `<div class="o good"><span>${esc(e.what)}</span><b>${big(total)}</b><em>${esc(e.unit.replace(/^per .*$/, "").replace(/ per [^,]*$/, "")) || ""}${e.note ? " · " + esc(e.note) : ""}</em></div>` : ""}${simOut}`;
    $(".try-n", host).textContent = `${note} Indicative: ${p.basis}. Unit cost ${inr(p.low)} – ${inr(p.high)} ${p.unit}.`;
  };
  host.querySelectorAll(".try-l button").forEach((b) => (b.onclick = () => { level = b.dataset.l; draw(); }));
  $(".try-w select", host).onchange = (ev) => { wardNo = +ev.target.value; try { sessionStorage.setItem("bnm-ward", wardNo); } catch { /* ignore */ } draw(); };
  sl.oninput = () => { share = +sl.value; draw(); };
  draw();
}
