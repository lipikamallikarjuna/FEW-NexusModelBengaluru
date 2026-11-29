// Small shared helpers and the loaded data (D).
import { REPO, GLOSSARY, T, ICONS } from "./config.js";
export { fmt } from "./charts.js";
import { fmt } from "./charts.js";

export const D = {};
export const $ = (s, r = document) => r.querySelector(s);
export const $$ = (s, r = document) => [...r.querySelectorAll(s)];
export const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
export const node = (html) => { const t = document.createElement("template"); t.innerHTML = html.trim(); return t.content.firstElementChild; };
export const issueURL = (tpl, title, body) => `${REPO}/issues/new?template=${tpl}&title=${encodeURIComponent(title)}${body ? "&body=" + encodeURIComponent(body) : ""}`;
export const pct = (v, d = 0) => v == null ? "–" : (100 * v).toFixed(d) + "%";
export const vals = (m) => Object.fromEntries(Object.entries(D.params[m] || {}).map(([k, v]) => [k, v.value]));

// Rupees in the Indian way: ₹ 4,500 · ₹ 2.3 lakh · ₹ 14 crore.
export function inr(x, short = false) {
  if (x == null || Number.isNaN(x)) return "–";
  const a = Math.abs(x), s = x < 0 ? "−" : "";
  if (a >= 1e7) return `${s}₹${fmt(a / 1e7, a >= 1e9 ? 0 : 1)}${short ? " cr" : " crore"}`;
  if (a >= 1e5) return `${s}₹${fmt(a / 1e5, 1)} lakh`;
  return `${s}₹${Math.round(a).toLocaleString("en-IN")}`;
}
export const inrRange = (lo, hi) => (Math.abs(hi - lo) / Math.max(1, hi) < 0.02 ? inr(lo) : `${inr(lo)} – ${inr(hi)}`);
// Text from the library still writes "Rs"; show it as ₹.
export const rs = (s) => esc(s).replace(/\bRs\.?\s?/g, "₹");

export const icon = (id, size = 20) => ICONS[id] ? `<svg class="ic" width="${size}" height="${size}" viewBox="0 0 24 24" aria-hidden="true"><path d="${ICONS[id]}"/></svg>` : "";
export const tstyle = (id) => { const t = T[id]; return t ? `--ink0:${t.ink};--tint0:${t.tint}` : ""; };
export const chip = (id) => { const t = T[id]; return t ? `<span class="tchip" style="${tstyle(id)}">${icon(id, 14)}${esc(t.name)}</span>` : ""; };

// Glossary tooltip: g("MLD") -> <abbr title="...">MLD</abbr>
export const g = (term, text) => GLOSSARY[term] ? `<abbr tabindex="0" title="${esc(GLOSSARY[term])}">${esc(text || term)}</abbr>` : esc(text || term);
// Add tooltips to units that appear in plain text.
export const gl = (s) => esc(s).replace(/\b(MLD|NRW|RWH|STP|GBA|BWSSB|BESCOM|BMTC|KSNDMC|DWCC|EPR)\b|t\/day|SC\/ST|CO₂e/g, (m) => GLOSSARY[m] ? `<abbr tabindex="0" title="${esc(GLOSSARY[m])}">${m}</abbr>` : m);

const STATUS_WORDS = { worked: "worked", failed: "failed", mixed: "mixed results", ongoing: "ongoing", new: "new", revived: "revived", abandoned: "abandoned",
  operational: "running", partly_operational: "partly running", under_construction: "being built", approved: "approved", proposed: "proposed", tendered: "tendered",
  stalled: "stalled", cancelled: "cancelled", completed: "completed", to_verify: "to verify", verified: "checked" };
export const statusChip = (s) => `<span class="status ${esc(s)}">${esc(STATUS_WORDS[s] || String(s).replace(/_/g, " "))}</span>`;

export const evLink = (id) => { const e = D.content.evidence[id]; return e ? (e.url ? `<a href="${esc(e.url)}" target="_blank" rel="noopener">${esc(e.title)}</a>` : esc(e.title)) : esc(id); };
export const srcLinks = (s) => String(s || "").split(";").map((x) => x.trim()).filter(Boolean).map(evLink).join("; ");
export const srcNote = (s) => s ? `<p class="src">Source: ${srcLinks(s)}</p>` : "";

export function setNav(key) { $$("nav a").forEach((a) => a.classList.toggle("on", a.dataset.nav === key)); }
export const crumbs = (...parts) => `<div class="crumbs"><a href="#/">Home</a>${parts.map((p) => ` › ${p}`).join("")}</div>`;
export const more = (title, html, open = false) => `<details class="more"${open ? " open" : ""}><summary>${title}</summary><div class="more-b">${html}</div></details>`;

// Flood-prone spots inside a ward (point-in-polygon on the ward's rings).
export function floodCount(w) {
  if (w._fc != null) return w._fc;
  const inside = (x, y, r) => { let c = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) { const [xi, yi] = r[i], [xj, yj] = r[j]; if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) c = !c; } return c; };
  return (w._fc = D.layers.flood_points.rows.filter(([lon, lat]) => w.rings.some((r) => inside(lon, lat, r))).length);
}
