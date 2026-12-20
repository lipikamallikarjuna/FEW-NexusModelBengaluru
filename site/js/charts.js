// Small dependency-free SVG charts with hover tooltips. Colours come from CSS variables (light and dark themes).
const NS = "http://www.w3.org/2000/svg";
const el = (tag, attrs = {}, parent) => { const e = document.createElementNS(NS, tag); for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v); if (parent) parent.appendChild(e); return e; };
export const SERIES = ["var(--s1)", "var(--s2)", "var(--s3)", "var(--s4)"];
export const fmt = (v, d) => {
  if (v == null || Number.isNaN(v)) return "–";
  const a = Math.abs(v); const dd = d ?? (a >= 100 ? 0 : a >= 10 ? 1 : 2);
  return v.toLocaleString("en-IN", { maximumFractionDigits: dd, minimumFractionDigits: 0 });
};
function niceTicks(lo, hi, n = 5) {
  if (lo === hi) { hi = lo + 1; }
  const span = hi - lo, step0 = span / n, mag = 10 ** Math.floor(Math.log10(step0));
  const step = [1, 2, 2.5, 5, 10].map((m) => m * mag).find((s) => span / s <= n) || 10 * mag;
  const t0 = Math.floor(lo / step) * step, out = [];
  for (let t = t0; t <= hi + step * 0.5; t += step) out.push(+t.toFixed(10));
  return out;
}
function tooltip(host) {
  let t = host.querySelector(".tip");
  if (!t) { t = document.createElement("div"); t.className = "tip"; host.appendChild(t); }
  return { show(html, x, y) { t.innerHTML = html; t.style.display = "block"; const r = host.getBoundingClientRect(); const w = t.offsetWidth;
             t.style.left = Math.min(Math.max(4, x - r.left + 12), r.width - w - 4) + "px"; t.style.top = (y - r.top + 12) + "px"; },
           hide() { t.style.display = "none"; } };
}
function legend(host, items) {
  const L = document.createElement("div"); L.className = "legend";
  items.forEach((it, i) => { const s = document.createElement("span"); s.innerHTML = `<i style="background:${it.color || SERIES[i]};${it.dashed ? "background:none;border-top:2px dashed " + (it.color || SERIES[i]) + ";height:0" : ""}"></i>${it.name}`; L.appendChild(s); });
  host.appendChild(L);
}

// series: [{name, points:[[x,y],...], dashed, color}]
export function lineChart(host, { series, unit = "", yLabel = "", xLabel = "", height = 240, yMin, markerX, markerLabel, decimals }) {
  host.innerHTML = ""; host.classList.add("chart");
  const W = Math.max(320, Math.round(host.clientWidth || 640)), H = Math.min(360, Math.max(height, Math.round(W * 0.2))), m = { l: 56, r: 16, t: 26, b: 32 };  // taller on wide screens
  const xs = series.flatMap((s) => s.points.map((p) => p[0])), ys = series.flatMap((s) => [...s.points.map((p) => p[1]), ...(s.band || []).flatMap((b) => [b[1], b[2]])]);
  const x0 = Math.min(...xs), x1 = Math.max(...xs);
  let y0 = yMin ?? Math.min(0, ...ys), y1 = Math.max(...ys); if (y1 === y0) y1 = y0 + 1;
  const yt = niceTicks(y0, y1); y0 = Math.min(y0, yt[0]); y1 = yt[yt.length - 1];
  const X = (v) => m.l + (x1 === x0 ? 0.5 : (v - x0) / (x1 - x0)) * (W - m.l - m.r), Y = (v) => H - m.b - (v - y0) / (y1 - y0) * (H - m.t - m.b);
  const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": yLabel || series.map((s) => s.name).join(", ") }, host);
  yt.forEach((t) => { el("line", { x1: m.l, x2: W - m.r, y1: Y(t), y2: Y(t), class: "grid" }, svg); const tx = el("text", { x: m.l - 6, y: Y(t) + 4, class: "tick", "text-anchor": "end" }, svg); tx.textContent = fmt(t); });
  const xt = niceTicks(x0, x1, 6).filter((t) => t >= x0 && t <= x1 && Number.isInteger(t));
  xt.forEach((t) => { const tx = el("text", { x: X(t), y: H - 10, class: "tick", "text-anchor": "middle" }, svg); tx.textContent = t; });
  if (yLabel) { const t = el("text", { x: 4, y: 12, class: "axis-label" }, svg); t.textContent = yLabel; }
  if (markerX != null && markerX >= x0 && markerX <= x1) { el("line", { x1: X(markerX), x2: X(markerX), y1: m.t, y2: H - m.b, class: "marker" }, svg);
    if (markerLabel) { const t = el("text", { x: X(markerX) + 4, y: m.t + 10, class: "tick" }, svg); t.textContent = markerLabel; } }
  // uncertainty bands (drawn first, under the lines)
  series.forEach((s, i) => { if (!s.band?.length) return; const c = s.color || SERIES[i % SERIES.length];
    const d = s.band.map((b, j) => `${j ? "L" : "M"}${X(b[0])},${Y(b[2])}`).join("") + [...s.band].reverse().map((b) => `L${X(b[0])},${Y(b[1])}`).join("") + "Z";
    el("path", { d, fill: c, "fill-opacity": 0.13, stroke: "none" }, svg); });
  series.forEach((s, i) => {
    const c = s.color || SERIES[i % SERIES.length];
    if (s.points.length === 1 || s.dots) s.points.forEach((p) => el("circle", { cx: X(p[0]), cy: Y(p[1]), r: 4.5, fill: c, stroke: "var(--surface)", "stroke-width": 2 }, svg));
    if (s.points.length > 1 && !s.dotsOnly) el("path", { d: s.points.map((p, j) => `${j ? "L" : "M"}${X(p[0])},${Y(p[1])}`).join(""), fill: "none", stroke: c, "stroke-width": 2,
      "stroke-dasharray": s.dashed ? "6 4" : "", "stroke-linejoin": "round", "stroke-linecap": "round" }, svg);
  });
  if (series.length > 1) legend(host, series.map((s, i) => ({ name: s.name, color: s.color || SERIES[i % SERIES.length], dashed: s.dashed })));
  // hover crosshair
  const tip = tooltip(host), cross = el("line", { y1: m.t, y2: H - m.b, class: "cross", visibility: "hidden" }, svg);
  const hit = el("rect", { x: m.l, y: m.t, width: W - m.l - m.r, height: H - m.t - m.b, fill: "transparent" }, svg);
  const allX = [...new Set(xs)].sort((a, b) => a - b);
  hit.addEventListener("pointermove", (ev) => {
    const pt = svg.createSVGPoint(); pt.x = ev.clientX; pt.y = ev.clientY; const loc = pt.matrixTransform(svg.getScreenCTM().inverse());
    const xv = allX.reduce((b, v) => Math.abs(X(v) - loc.x) < Math.abs(X(b) - loc.x) ? v : b, allX[0]);
    cross.setAttribute("x1", X(xv)); cross.setAttribute("x2", X(xv)); cross.setAttribute("visibility", "visible");
    const rows = series.map((s, i) => { const p = s.points.find((q) => q[0] === xv), b = s.band?.find((q) => q[0] === xv);
      return p ? `<div><i style="background:${s.color || SERIES[i % SERIES.length]}"></i>${s.name}: <b>${fmt(p[1], decimals)}</b> ${unit}${b ? ` <span class="muted">(likely ${fmt(b[1], decimals)}–${fmt(b[2], decimals)})</span>` : ""}</div>` : ""; }).join("");
    tip.show(`<div class="tip-h">${xv}</div>${rows}`, ev.clientX, ev.clientY);
  });
  hit.addEventListener("pointerleave", () => { tip.hide(); cross.setAttribute("visibility", "hidden"); });
  return svg;
}

// bars: [{label, value, color, note}]  horizontal bars with value labels
export function barChart(host, { bars, unit = "", max, decimals, height, refValue, refLabel, valueFmt }) {
  host.innerHTML = ""; host.classList.add("chart");
  const W = Math.max(320, Math.round(host.clientWidth || 640)), rowH = 26, m = { l: Math.min(240, Math.round(W * 0.36)), r: 64, t: 8, b: 8 }, H = height || m.t + m.b + rowH * bars.length;
  const maxChars = Math.floor((m.l - 10) / 6.6);
  let lo = Math.min(0, ...bars.map((b) => b.value)), hi = max ?? Math.max(...bars.map((b) => b.value), refValue ?? 0, 1e-9);
  if (lo < 0 && max == null) { const a = Math.max(-lo, hi); lo = -a; hi = Math.max(hi, a * 0.25); }
  const X = (v) => m.l + (v - lo) / (hi - lo) * (W - m.l - m.r);
  const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "img" }, host);
  const tip = tooltip(host);
  bars.forEach((b, i) => {
    const y = m.t + i * rowH;
    const lab = el("text", { x: m.l - 8, y: y + rowH / 2 + 4, class: "tick", "text-anchor": "end" }, svg); lab.textContent = b.label.length > maxChars ? b.label.slice(0, maxChars - 1) + "…" : b.label;
    const x0 = X(Math.min(0, b.value)), w = Math.max(1, Math.abs(X(b.value) - X(0)));
    const r = el("rect", { x: x0, y: y + 5, width: w, height: rowH - 10, rx: 3, fill: b.color || "var(--s1)" }, svg);
    const v = el("text", { x: X(Math.max(0, b.value)) + 6, y: y + rowH / 2 + 4, class: "tick val" }, svg); v.textContent = valueFmt ? valueFmt(b.value) : fmt(b.value, decimals) + (unit === "%" ? "%" : "");
    const h = el("rect", { x: 0, y, width: W, height: rowH, fill: "transparent" }, svg);
    h.addEventListener("pointermove", (ev) => tip.show(`<div class="tip-h">${b.label}</div><div><b>${valueFmt ? valueFmt(b.value) : fmt(b.value, decimals)}</b> ${unit}</div>${b.note ? `<div class="muted">${b.note}</div>` : ""}`, ev.clientX, ev.clientY));
    h.addEventListener("pointerleave", () => tip.hide());
  });
  if (lo < 0) el("line", { x1: X(0), x2: X(0), y1: m.t, y2: H - m.b, class: "axis0" }, svg);
  if (refValue != null) { el("line", { x1: X(refValue), x2: X(refValue), y1: m.t, y2: H - m.b, class: "marker" }, svg);
    if (refLabel) { const t = el("text", { x: X(refValue) + 4, y: H - 2, class: "tick" }, svg); t.textContent = refLabel; } }
  return svg;
}

export function statTiles(host, tiles) {
  host.innerHTML = ""; host.className = "tiles";
  tiles.forEach((t) => { const d = document.createElement("div"); d.className = "tile";
    d.innerHTML = `<div class="tile-v">${t.value}</div><div class="tile-l">${t.label}</div>${t.note ? `<div class="tile-n">${t.note}</div>` : ""}`; host.appendChild(d); });
}

// points: [{x, y, label, id}]  scatter with an ordinary least-squares line and Pearson's r
export function scatterChart(host, { points, xLabel = "", yLabel = "", color = "var(--s1)", xFmt = fmt, yFmt = fmt, onClick, height = 340 }) {
  host.innerHTML = ""; host.classList.add("chart");
  const W = Math.max(320, Math.round(host.clientWidth || 640)), H = height, m = { l: 56, r: 16, t: 24, b: 40 };
  const xs = points.map((p) => p.x), ys = points.map((p) => p.y);
  const xt = niceTicks(Math.min(...xs), Math.max(...xs)), yt = niceTicks(Math.min(...ys), Math.max(...ys));
  const x0 = xt[0], x1 = xt.at(-1), y0 = yt[0], y1 = yt.at(-1);
  const X = (v) => m.l + (v - x0) / (x1 - x0 || 1) * (W - m.l - m.r), Y = (v) => H - m.b - (v - y0) / (y1 - y0 || 1) * (H - m.t - m.b);
  const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": `${yLabel} against ${xLabel}` }, host);
  yt.forEach((t) => { el("line", { x1: m.l, x2: W - m.r, y1: Y(t), y2: Y(t), class: "grid" }, svg); const tx = el("text", { x: m.l - 6, y: Y(t) + 4, class: "tick", "text-anchor": "end" }, svg); tx.textContent = yFmt(t); });
  xt.forEach((t) => { const tx = el("text", { x: X(t), y: H - m.b + 16, class: "tick", "text-anchor": "middle" }, svg); tx.textContent = xFmt(t); });
  const a = el("text", { x: 4, y: 12, class: "axis-label" }, svg); a.textContent = yLabel;
  const b = el("text", { x: W - m.r, y: H - 4, class: "axis-label", "text-anchor": "end" }, svg); b.textContent = xLabel;
  const n = points.length, mx = xs.reduce((s, v) => s + v, 0) / n, my = ys.reduce((s, v) => s + v, 0) / n;
  const sxy = points.reduce((s, p) => s + (p.x - mx) * (p.y - my), 0), sxx = xs.reduce((s, v) => s + (v - mx) ** 2, 0), syy = ys.reduce((s, v) => s + (v - my) ** 2, 0);
  const r = sxx && syy ? sxy / Math.sqrt(sxx * syy) : 0, slope = sxx ? sxy / sxx : 0;
  if (sxx) el("line", { x1: X(x0), x2: X(x1), y1: Y(my + slope * (x0 - mx)), y2: Y(my + slope * (x1 - mx)), class: "marker" }, svg);
  const tip = tooltip(host);
  points.forEach((p) => { const c = el("circle", { cx: X(p.x), cy: Y(p.y), r: 4, fill: p.color || color, "fill-opacity": 0.7, stroke: "var(--surface)", "stroke-width": 1 }, svg);
    c.addEventListener("pointermove", (ev) => tip.show(`<div class="tip-h">${p.label}</div><div>${xLabel}: <b>${xFmt(p.x)}</b></div><div>${yLabel}: <b>${yFmt(p.y)}</b></div>`, ev.clientX, ev.clientY));
    c.addEventListener("pointerleave", () => tip.hide());
    if (onClick) { c.style.cursor = "pointer"; c.addEventListener("click", () => onClick(p)); } });
  return { r, n, slope };
}
