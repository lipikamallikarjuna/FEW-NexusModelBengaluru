// SVG map of Bengaluru wards (2012 delimitation, 198 wards, DataMeet) with a sequential colour scale, hover and click.
const NS = "http://www.w3.org/2000/svg";
const el = (tag, attrs = {}, parent) => { const e = document.createElementNS(NS, tag); for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v); if (parent) parent.appendChild(e); return e; };
export const RAMP = ["#e6f0ea", "#c7e1d3", "#a1ccb8", "#76b29c", "#4f9480", "#327563", "#1f5749"];
export const RAMP_WARM = ["#f6eee4", "#f0d9bd", "#e8bd8f", "#dc9a63", "#c97545", "#a9533a", "#7c3a2e"];   // for burdens: darker = more problems
const LAT0 = 12.97, KX = Math.cos(LAT0 * Math.PI / 180);

export function wardMap(host, wards, { value, fmt = (v) => v, label = "", onClick, selected, highlight, points, pointValue, pointLabel, onPointClick, reverse = false, note = "", breaks: fixedBreaks, ramp }) {
  const RAMP_ = ramp || RAMP;
  host.innerHTML = ""; host.classList.add("map");
  const all = wards.flatMap((w) => w.rings.flat());
  const xs = all.map((p) => p[0] * KX), ys = all.map((p) => p[1]);
  const minx = Math.min(...xs), maxx = Math.max(...xs), miny = Math.min(...ys), maxy = Math.max(...ys);
  const W = 640, H = Math.round(W * (maxy - miny) / (maxx - minx));
  const P = ([lon, lat]) => [((lon * KX - minx) / (maxx - minx)) * (W - 20) + 10, ((maxy - lat) / (maxy - miny)) * (H - 20) + 10];
  const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": `Map of Bengaluru wards: ${label}` }, host);
  const vals = value ? wards.map(value).filter((v) => v != null && !Number.isNaN(v)).sort((a, b) => a - b) : [];
  const q = (p) => vals[Math.min(vals.length - 1, Math.floor(p * vals.length))];
  const breaks = fixedBreaks || (vals.length ? [1, 2, 3, 4, 5, 6].map((i) => q(i / 7)) : []);
  const color = (v) => { if (v == null || Number.isNaN(v)) return "var(--nodata)"; let k = breaks.findIndex((b) => v < b); if (k < 0) k = 6; return RAMP_[reverse ? 6 - k : k]; };
  const tip = document.createElement("div"); tip.className = "tip"; host.appendChild(tip);
  const show = (html, ev) => { tip.innerHTML = html; tip.style.display = "block"; const r = host.getBoundingClientRect();
    tip.style.left = Math.min(ev.clientX - r.left + 12, r.width - tip.offsetWidth - 4) + "px"; tip.style.top = (ev.clientY - r.top + 12) + "px"; };
  const gW = el("g", {}, svg);
  wards.forEach((w) => {
    const d = w.rings.map((r) => r.map((p, i) => (i ? "L" : "M") + P(p).map((v) => v.toFixed(1)).join(",")).join("") + "Z").join("");
    const v = value ? value(w) : null;
    const isSel = selected != null && w.no === selected, isHi = highlight && highlight(w);
    const path = el("path", { d, fill: value ? color(v) : "var(--land)", class: "ward" + (isSel ? " sel" : "") + (isHi ? " hi" : ""), tabindex: onClick ? 0 : -1 }, gW);
    path.addEventListener("pointermove", (ev) => show(`<div class="tip-h">${w.name} (ward ${w.no})</div><div class="muted">${w.ac} constituency</div>${value ? `<div>${label}: <b>${v == null ? "no data" : fmt(v)}</b></div>` : ""}`, ev));
    path.addEventListener("pointerleave", () => (tip.style.display = "none"));
    if (onClick) { path.addEventListener("click", () => onClick(w)); path.addEventListener("keydown", (e) => { if (e.key === "Enter") onClick(w); }); }
  });
  // draw selected/highlighted outlines on top
  [...gW.querySelectorAll(".hi"), ...gW.querySelectorAll(".sel")].forEach((p) => gW.appendChild(p));
  if (points) {
    const g = el("g", {}, svg); const pv = points.map(pointValue || (() => 1)); const pmax = Math.max(...pv);
    points.forEach((pt, i) => { const [x, y] = P([pt[0], pt[1]]); const r = 1 + 4.5 * Math.sqrt(pv[i] / pmax);
      const c = el("circle", { cx: x.toFixed(1), cy: y.toFixed(1), r: r.toFixed(2), class: "stop" }, g);
      c.addEventListener("pointermove", (ev) => show(pointLabel ? pointLabel(pt) : `<div class="tip-h">${pt[4]}</div><div>${pt[2].toLocaleString("en-IN")} buses a day, ${pt[3]} routes</div>`, ev));
      c.addEventListener("pointerleave", () => (tip.style.display = "none"));
      if (onPointClick) c.addEventListener("click", () => onPointClick(pt)); });
  }
  if (value && vals.length) {
    const L = document.createElement("div"); L.className = "map-legend";
    const edges = [vals[0], ...breaks, vals[vals.length - 1]];
    L.innerHTML = `<div class="muted">${label}${note ? ` · ${note}` : ""}</div><div class="ramp">${RAMP_.map((c, i) => `<span style="background:${reverse ? RAMP_[6 - i] : c}" title="${fmt(edges[i])} to ${fmt(edges[i + 1])}"></span>`).join("")}</div><div class="ramp-l"><span>${fmt(vals[0])}</span><span>${fmt(vals[vals.length - 1])}</span></div>`;
    host.appendChild(L);
  }
  return svg;
}
