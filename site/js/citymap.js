// City map on a light street basemap (Leaflet), with layers you can switch on and off.
// Layers are listed in LAYERS below: to add one, give it a label, a colour and a draw() that returns a Leaflet layer.
import { D, esc, pct, fmt } from "./util.js";
import { T } from "./config.js";

const L = window.L;
const RAMP = ["#e6f0ea", "#c7e1d3", "#a1ccb8", "#76b29c", "#4f9480", "#327563", "#1f5749"];

const wardsGeo = () => ({ type: "FeatureCollection", features: D.wards.map((w) => ({ type: "Feature", properties: w,
  geometry: { type: "MultiPolygon", coordinates: w.rings.map((r) => [r]) } })) });

const CHORO = {
  none: { label: "No shading" },
  covf100: { label: "Few people near a frequent bus (darker = fewer)", v: (w) => w.covf100 == null ? null : 1 - w.covf100, f: (w) => pct(w.covf100) + " near a frequent bus stop", topic: "traffic" },
  density: { label: "Crowding: people per km²", v: (w) => w.density, f: (w) => fmt(w.density) + " people per km² (2011)", topic: "buildings" },
  scst: { label: "SC/ST share of residents", v: (w) => w.scst, f: (w) => pct(w.scst) + " SC/ST", topic: "underserved" },
};

export const LAYERS = {
  flood: { label: "Flood-prone spots", color: T.flooding.ink, on: true, legend: "Large ring = severe; small = moderate (city list, 2020)",
    draw() { const g = L.layerGroup(); D.layers.flood_points.rows.forEach(([lon, lat, sev, name, r, zone]) => {
      L.circleMarker([lat, lon], { radius: sev === "severe" ? 7 : 4.5, color: "#fff", weight: 1, fillColor: sev === "severe" ? "#1e6a8f" : "#6fa8c8", fillOpacity: 0.9 })
        .bindTooltip(`<b>${esc(name)}</b><br>${sev === "severe" ? "Severely" : "Moderately"} flood-prone${zone ? " · " + esc(zone) : ""}<br>Area at risk: about ${r} m around`).addTo(g); }); return g; } },
  waste: { label: "Landfills and waste plants", color: T.waste.ink, on: true, legend: "Square = landfill (hollow if closed); circle = processing plant. Approximate locations.",
    draw() { const g = L.layerGroup(); D.layers.landfills.rows.forEach((x) => {
      const html = x.kind === "landfill" ? `<div class="lf ${x.status}"></div>` : `<div class="wp"></div>`;
      L.marker([x.lat, x.lon], { icon: L.divIcon({ className: "", html, iconSize: [16, 16], iconAnchor: [8, 8] }) })
        .bindTooltip(`<b>${esc(x.name)}</b><br>${x.kind === "landfill" ? (x.status === "closed" ? "Closed landfill" : "Active landfill") : "Waste processing plant"}<br>${esc(x.note)}`).addTo(g); }); return g; } },
  traffic: { label: "Busiest bus stops (where traffic is heaviest)", color: T.traffic.ink, on: false, legend: "Stops with 300+ buses a day; bigger = busier (2026 timetable)",
    draw() { const g = L.layerGroup(); const S = D.stops.filter((s) => s[2] >= 300), mx = Math.max(...S.map((s) => s[2]));
      S.forEach((s) => L.circleMarker([s[1], s[0]], { radius: 2 + 7 * Math.sqrt(s[2] / mx), weight: 0, fillColor: T.traffic.ink, fillOpacity: 0.55 })
        .bindTooltip(`<b>${esc(s[4])}</b><br>${s[2].toLocaleString("en-IN")} buses a day · ${s[3]} routes`).addTo(g)); return g; } },
  road_safety: { label: "Accident black spots", color: T.road_safety.ink, on: false, legend: "6 of the 64 black spots are named publicly; approximate locations",
    draw() { const g = L.layerGroup(); D.layers.black_spots.rows.forEach((x) => L.marker([x.lat, x.lon], { icon: L.divIcon({ className: "", html: `<div class="bs">!</div>`, iconSize: [18, 18], iconAnchor: [9, 9] }) })
      .bindTooltip(`<b>${esc(x.name)}</b><br>Black spot (${esc(x.station)} traffic police)`).addTo(g)); return g; } },
  crime: { label: "Crime by area", color: T.crime.ink, on: false, disabled: true, legend: "Not yet: police do not publish crime counts by area as open data. Have a source? Suggest it." },
};

export function cityMap(host, { height = 460, onWard } = {}) {
  host.innerHTML = `<div class="cm"><div class="cm-map" style="height:${height}px"></div><div class="cm-side">
    <h3>Show on the map</h3><div class="cm-layers"></div>
    <h3>Shade wards by</h3><select class="cm-ch">${Object.entries(CHORO).map(([k, v]) => `<option value="${k}">${v.label}</option>`).join("")}</select>
    <div class="cm-leg"></div><p class="small muted">Click a ward to open its page.</p></div></div>`;
  if (!L) { host.querySelector(".cm-map").innerHTML = `<p class="muted" style="padding:20px">The map library did not load.</p>`; return; }
  const map = L.map(host.querySelector(".cm-map"), { zoomControl: true, scrollWheelZoom: false, attributionControl: true }).setView([12.97, 77.59], 11);
  const dark = document.documentElement.dataset.theme === "dark" || (!document.documentElement.dataset.theme && matchMedia("(prefers-color-scheme: dark)").matches);
  L.tileLayer(`https://{s}.basemaps.cartocdn.com/${dark ? "dark_all" : "light_all"}/{z}/{x}/{y}{r}.png`, { maxZoom: 18, subdomains: "abcd",
    attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors © <a href="https://carto.com/attributions">CARTO</a>' }).addTo(map);
  let mode = "none", wl;
  const shade = () => {
    if (wl) wl.remove();
    const c = CHORO[mode], vs = c.v ? D.wards.map(c.v).filter((v) => v != null).sort((a, b) => a - b) : [];
    const brk = vs.length ? [1, 2, 3, 4, 5, 6].map((i) => vs[Math.floor(i / 7 * vs.length)]) : [];
    const col = (v) => { if (v == null) return "#ccc"; let k = brk.findIndex((b) => v < b); return RAMP[k < 0 ? 6 : k]; };
    wl = L.geoJSON(wardsGeo(), { style: (f) => ({ color: dark ? "#9aa" : "#5f6f68", weight: 0.6, fillColor: c.v ? col(c.v(f.properties)) : "#000", fillOpacity: c.v ? 0.6 : 0.02 }),
      onEachFeature: (f, ly) => { const w = f.properties;
        ly.bindTooltip(`<b>${esc(w.name)}</b> (ward ${w.no})<br>${esc(w.ac)}${c.f ? "<br>" + c.f(w) : ""}`, { sticky: true });
        ly.on("mouseover", () => ly.setStyle({ weight: 2 })); ly.on("mouseout", () => ly.setStyle({ weight: 0.6 }));
        ly.on("click", () => (onWard ? onWard(w) : (location.hash = `#/ward/${w.no}`))); } }).addTo(map);
    wl.bringToBack();
    host.querySelector(".cm-leg").innerHTML = c.v ? `<div class="ramp">${RAMP.map((x) => `<span style="background:${x}"></span>`).join("")}</div><div class="ramp-l"><span>low</span><span>high</span></div>` : "";
  };
  host.querySelector(".cm-ch").onchange = (e) => { mode = e.target.value; shade(); };
  shade();
  const box = host.querySelector(".cm-layers"), live = {};
  Object.entries(LAYERS).forEach(([k, Ly]) => {
    const row = document.createElement("label"); row.className = "cm-l" + (Ly.disabled ? " off" : "");
    row.innerHTML = `<input type="checkbox" ${Ly.on && !Ly.disabled ? "checked" : ""} ${Ly.disabled ? "disabled" : ""}><i style="background:${Ly.color}"></i><span>${esc(Ly.label)}<small>${esc(Ly.legend)}</small></span>`;
    const cb = row.querySelector("input");
    const set = () => { if (cb.checked) { live[k] = live[k] || Ly.draw(); live[k].addTo(map); } else if (live[k]) live[k].remove(); };
    cb.onchange = set; if (cb.checked) set(); box.appendChild(row);
  });
  setTimeout(() => map.invalidateSize(), 50);
  return map;
}
