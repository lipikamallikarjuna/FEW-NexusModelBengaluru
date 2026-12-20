// City map on a light street basemap (Leaflet), with layers you can switch on and off.
// Layers are listed in LAYERS below: to add one, give it a label, a colour and a draw() that returns a Leaflet layer.
import { D, esc, pct, fmt, floodCount } from "./util.js";
import { T, TOPICS, TRAFFIC_KEY, CARTO_KEY } from "./config.js";
import * as Mo from "./models.js";
import { osmCoverage } from "./widgets.js";

const L = window.L;
const RAMP = ["#e6f0ea", "#c7e1d3", "#a1ccb8", "#76b29c", "#4f9480", "#327563", "#1f5749"];

const wardsGeo = () => ({ type: "FeatureCollection", features: D.wards.map((w) => ({ type: "Feature", properties: w,
  geometry: { type: "MultiPolygon", coordinates: w.rings.map((r) => [r]) } })) });

// Ward shading for every topic. Options without ward-level data are listed as "data needed" so the gap is visible.
const roofShare = (w) => Math.min(0.6, Math.max(0.05, 0.6 * w.density / 25000));
const bsCount = (w) => (w._bs ??= D.layers.black_spots.rows.filter((b) => w.rings.some((r) => inPoly(b.lon, b.lat, r))).length);
const inPoly = (x, y, r) => { let c = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) { const [xi, yi] = r[i], [xj, yj] = r[j]; if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) c = !c; } return c; };
const CHORO = {
  none: { label: "No shading" },
  water: { topic: "water", label: "Water needed per km² (estimate)", v: (w) => Mo.wardWater(w, { growth: D.growth }).demandMld / w.area, f: (w) => fmt(Mo.wardWater(w, { growth: D.growth }).demandMld, 1) + " MLD needed (estimate)" },
  flooding: { topic: "flooding", label: "Flood-prone spots in the ward", v: (w) => floodCount(w), f: (w) => floodCount(w) + " flood-prone spots" },
  food: { topic: "food", label: "canteen and ration-shop locations", needs: true },
  power: { topic: "power", label: "Rooftop solar potential (estimate, MW)", v: (w) => w.area * 1e6 * roofShare(w) * 0.2 / 10 / 1000, f: (w) => fmt(w.area * 1e6 * roofShare(w) * 0.2 / 10 / 1000, 1) + " MW if 20% of roofs had solar" },
  traffic: { topic: "traffic", label: "Few people near a frequent bus (darker = fewer)", v: (w) => w.covf100 == null ? null : 1 - w.covf100, f: (w) => pct(w.covf100) + " near a frequent bus stop" },
  road_safety: { topic: "road_safety", label: "Named accident black spots in the ward", v: (w) => bsCount(w), f: (w) => bsCount(w) + " named black spots" },
  waste: { topic: "waste", label: "Waste made per km² (estimate)", v: (w) => Mo.wardWaste(w, { growth: D.growth, kgpc: D.params.waste.generation_kg_pc.value }).tpd / w.area, f: (w) => fmt(Mo.wardWaste(w, { growth: D.growth, kgpc: D.params.waste.generation_kg_pc.value }).tpd, 1) + " t/day (estimate)" },
  animals: { topic: "animals", label: "Street dogs by ward", needs: true },
  underserved: { topic: "underserved", label: "SC/ST share of residents", v: (w) => w.scst, f: (w) => pct(w.scst) + " SC/ST" },
  crime: { topic: "crime", label: "Crime by area", needs: true },
  womens_safety: { topic: "womens_safety", label: "dark spots and safety islands", needs: true },
  greening: { topic: "greening", label: "Crowding: people per km² (heat proxy)", v: (w) => w.density, f: (w) => fmt(w.density) + " people per km² (2011)" },
  buildings: { topic: "buildings", label: "Roof area that could harvest rain (estimate)", v: (w) => w.area * roofShare(w), f: (w) => fmt(w.area * roofShare(w), 2) + " km² of roof (estimate)" },
  weather: { topic: "weather", label: "Rain gauges and local rainfall", needs: true },
  budget: { topic: "budget", label: "Ward spending", needs: true },
};

// More shading options (from OpenStreetMap, refreshed weekly). Key: "<topic>:<name>".
const osmW = (w) => D.open?.osm?.wards?.[w.no];
const per = (a, b) => (b > 0 ? a / b : null);
const people = (w) => w.pop * D.growth;
Object.assign(CHORO, {
  "roads:footpath": { topic: "roads", osm: true, label: "Footpaths: km of footpath per km of road (mapped)", v: (w) => osmW(w) && per(osmW(w).footpath_km, osmW(w).road_km), f: (w) => `${fmt(osmW(w).footpath_km, 1)} km footpath on ${fmt(osmW(w).road_km, 1)} km road` },
  "womens_safety:lights": { topic: "womens_safety", osm: true, tooThin: () => (osmCoverage().streetlights ?? 0) < 0.3, label: "Streetlights mapped per km of road", v: (w) => osmW(w) && per(osmW(w).streetlights, osmW(w).road_km), f: (w) => `${fmt(osmW(w).streetlights)} streetlights mapped` },
  "underserved:toilets": { topic: "underserved", osm: true, label: "Public toilets mapped per 10,000 people (darker = fewer)", v: (w) => osmW(w) && 1 / (1 + 1e4 * osmW(w).toilets / people(w)), f: (w) => `${fmt(osmW(w).toilets)} public toilets mapped (${fmt(1e4 * osmW(w).toilets / people(w), 1)} per 10,000 people)` },
  "greening:parks": { topic: "greening", osm: true, label: "Park area as a share of the ward (darker = less)", v: (w) => osmW(w) && 1 - Math.min(1, osmW(w).park_ha / (w.area * 100)), f: (w) => `${fmt(osmW(w).park_ha, 1)} ha of parks, ${pct(osmW(w).park_ha / (w.area * 100))} of the ward` },
  "traffic:shelters": { topic: "traffic", osm: true, label: "Bus stops without a shelter (share, darker = more)", v: (w) => osmW(w) && per(osmW(w).bus_stops - osmW(w).bus_shelters, osmW(w).bus_stops), f: (w) => `${fmt(osmW(w).bus_shelters)} of ${fmt(osmW(w).bus_stops)} mapped stops have a shelter` },
});

// Satellite and population shading (filled by the weekly open-data job).
const land = (w) => D.open?.land?.wards?.[w.no], hot = (w) => D.open?.heat?.wards?.[w.no], wp = (w) => D.open?.pop?.wards?.[w.no];
const wps = (w) => wp(w) / D.open.pop.city * D.wards.reduce((t, u) => t + u.pop, 0) * D.growth;   // WorldPop share x city estimate
Object.assign(CHORO, {
  "greening:trees": { topic: "greening", open: "land", tag: "satellite", label: "Tree cover, share of the ward (darker = fewer trees)", v: (w) => land(w) && 1 - land(w).tree, f: (w) => `${pct(land(w).tree)} tree cover, ${pct(land(w).built)} built up (2021)` },
  "greening:heat": { topic: "greening", open: "heat", tag: "satellite", label: "Hot-season ground temperature vs the city (darker = hotter)", v: (w) => hot(w) && hot(w).vs_city, f: (w) => `${fmt(hot(w).lst_c, 1)} °C ground surface, ${hot(w).vs_city >= 0 ? "+" : ""}${fmt(hot(w).vs_city, 1)} °C vs the city` },
  "underserved:density": { topic: "underserved", open: "pop", tag: "WorldPop", label: "People per km² (darker = more densely populated)", v: (w) => wp(w) != null && wps(w) / w.area, f: (w) => `about ${fmt(Math.round(wps(w) / 100) * 100)} people (WorldPop ${D.open.pop.year} pattern scaled to the city), ${fmt(wps(w) / w.area)} per km²` },
});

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
  air_monitors: { label: "Air monitors (fine dust)", color: T.air.ink, on: false, get disabled() { return !D.open?.openaq?.stations?.length; },
    get legend() { return D.open?.openaq?.stations?.length ? "Last 12 months' PM2.5 at each government monitor; red = above India's yearly limit (40), all are above WHO's (5)" : "Arrives once the OpenAQ key is added and the weekly data job runs"; },
    draw() { const g = L.layerGroup(); (D.open.openaq.stations || []).filter((x) => x.monitor && x.pm25 != null && x.days >= 120).forEach((x) => L.circleMarker([x.lat, x.lon], { radius: 4 + x.pm25 / 8, color: "#fff", weight: 1.5, fillColor: x.pm25 > 40 ? "#a8432f" : "#c79a3a", fillOpacity: 0.9 })
      .bindTooltip(`<b>${esc(x.name)}</b><br>PM2.5 ${fmt(x.pm25, 0)} µg/m³ (last 12 months, ${x.days} days measured)<br>${x.over_india} days over India's daily limit · ${x.over_who} over WHO's<br><span class="small">${esc(x.provider || "")}, last reading ${esc(x.last || "")}</span>`).addTo(g)); return g; } },
  crime: { label: "Crime by area", color: T.crime.ink, on: false, disabled: true, legend: "Not yet: police do not publish crime counts by area as open data. Have a source? Suggest it." },
  live_traffic: { label: "Live traffic (TomTom)", color: "#b8433e", on: false, disabled: !TRAFFIC_KEY,
    legend: TRAFFIC_KEY ? "Green = free flow, red = jams; live from TomTom" : "Off until a free TomTom key is added in site/js/config.js",
    draw() { return L.tileLayer(`https://api.tomtom.com/maps/orbis/traffic/flow/raster/tile/{z}/{x}/{y}?apiVersion=2&style=light&key=${TRAFFIC_KEY}`, { maxZoom: 18, opacity: 0.8, attribution: "Traffic © TomTom" }); } },
};

export function cityMap(host, { height = 460, onWard } = {}) {
  // height: pixels, or any CSS length (e.g. "clamp(460px, 75vh, 780px)") so the map grows with the screen
  host.innerHTML = `<div class="cm"><div class="cm-map" style="height:${typeof height === "number" ? height + "px" : height}"></div><div class="cm-side">
    <h3>Show on the map</h3><div class="cm-layers"></div>
    <h3>Shade wards by topic</h3><select class="cm-ch"><option value="none">No shading</option>${TOPICS.map((t) => Object.entries(CHORO).filter(([k, c]) => c.topic === t.id && !(c.needs && Object.values(CHORO).some((o) => (o.osm || o.open) && o.topic === t.id))).map(([k, c]) => { const thin = c.tooThin?.(), off = c.needs || (c.osm && !D.open?.osm) || (c.open && !D.open?.[c.open]) || thin; return `<option value="${k}" ${off ? "disabled" : ""}>${esc(t.name)}: ${esc(c.label)}${c.needs ? " (data needed)" : thin ? ` (only ${pct(osmCoverage().streetlights)} mapped so far)` : c.osm ? (off ? " (OpenStreetMap, loading next refresh)" : " (OpenStreetMap)") : c.open ? (off ? ` (${c.tag}, loading next refresh)` : ` (${c.tag})`) : ""}</option>`; }).join("")).join("")}</select>
    <div class="cm-leg"></div><p class="small muted">Click a ward to open its page.</p></div></div>`;
  if (!L) { host.querySelector(".cm-map").innerHTML = `<p class="muted" style="padding:20px">The map library did not load.</p>`; return; }
  const map = L.map(host.querySelector(".cm-map"), { zoomControl: true, scrollWheelZoom: false, attributionControl: true, zoomSnap: 0.25 }).setView([12.97, 77.59], 11);
  const dark = document.documentElement.dataset.theme === "dark" || (!document.documentElement.dataset.theme && matchMedia("(prefers-color-scheme: dark)").matches);
  L.tileLayer(`https://{s}.basemaps.cartocdn.com/${dark ? "dark_all" : "light_all"}/{z}/{x}/{y}{r}.png${CARTO_KEY ? `?key=${encodeURIComponent(CARTO_KEY)}` : ""}`, { maxZoom: 18, subdomains: "abcd",
    attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors © <a href="https://carto.com/attributions">CARTO</a>' }).addTo(map);
  let mode = "none", wl, fitted = false;
  const shade = () => {
    if (wl) wl.remove();
    const c = CHORO[mode], vs = c.v ? D.wards.map(c.v).filter((v) => v != null).sort((a, b) => a - b) : [];
    const brk = vs.length ? [1, 2, 3, 4, 5, 6].map((i) => vs[Math.floor(i / 7 * vs.length)]) : [];
    const col = (v) => { if (v == null) return "#ccc"; let k = brk.findIndex((b) => v < b); return RAMP[k < 0 ? 6 : k]; };
    wl = L.geoJSON(wardsGeo(), { style: (f) => ({ color: dark ? "#9aa" : "#5f6f68", weight: 0.6, fillColor: c.v ? col(c.v(f.properties)) : "#000", fillOpacity: c.v ? 0.6 : 0.02 }),
      onEachFeature: (f, ly) => { const w = f.properties;
        ly.bindTooltip(`<b>${esc(w.name)}</b> (ward ${w.no})<br>${esc(w.ac)}${c.f && c.v(w) != null ? "<br>" + c.f(w) : ""}`, { sticky: true });
        ly.on("mouseover", () => ly.setStyle({ weight: 2 })); ly.on("mouseout", () => ly.setStyle({ weight: 0.6 }));
        ly.on("click", () => (onWard ? onWard(w) : (location.hash = `#/ward/${w.no}`))); } }).addTo(map);
    wl.bringToBack();
    if (!fitted) { const b = wl.getBounds(); if (b.isValid()) { map.fitBounds(b, { padding: [8, 8] }); fitted = true; } }   // show the whole city at any width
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
  setTimeout(() => { map.invalidateSize(); if (wl) { const b = wl.getBounds(); if (b.isValid()) map.fitBounds(b, { padding: [8, 8] }); } }, 50);
  return map;
}
