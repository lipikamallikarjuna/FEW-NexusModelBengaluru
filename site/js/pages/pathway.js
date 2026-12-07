// 2026 -> 2050: today from the models, then the same models to 2050, if nothing changes and with the strategies.
import { D, $, $$, esc, fmt, vals, crumbs, more, setNav, chip, tstyle, srcLinks } from "../util.js";
import { T } from "../config.js";
import { lineChart } from "../charts.js";
import { pathway } from "../pathway.js";

const ROWS = [
  ["water", "Water", [["water_demand_mld", "Water needed", "MLD"], ["piped_mld", "Piped water that arrives", "MLD"], ["reuse_mld", "Treated water reused", "MLD"],
    ["overdraft_mld", "Over-pumped from the ground (borewells, tankers)", "MLD", "down"], ["water_energy_gwh", "Power to move water", "GWh a year", "down"]]],
  ["food", "Food and soil", [["food_blue_mld", "Irrigation water to grow the city's food (on farms elsewhere)", "MLD", "down"],
    ["food_ghg_mt", "Greenhouse gas to grow the city's food (on farms elsewhere)", "Mt CO₂e a year", "down"],
    ["food_waste_tpd", "Food wasted at home", "t/day", "down"], ["wet_returned_tpd", "Wet waste back to soil or biogas", "t/day", "up"]]],
  ["waste", "Waste", [["landfilled_tpd", "Waste to landfill", "t/day", "down"], ["legacy_mt", "Old waste still in dumps", "million t", "down"], ["ch4_kt", "Landfill methane", "kt a year", "down"]]],
  ["power", "Energy", [["solar_mw", "Rooftop solar", "MW", "up"], ["ev_evening_mw", "Evening power for electric vehicles", "MW"]]],
  ["greening", "Trees and heat", [["tree_cover_pct", "Tree cover", "% of the city", "up"], ["surface_c", "Ground temperature on hot-season mornings (city middle value)", "°C", "down"],
    ["tree_sink_mt", "CO₂ taken up by trees", "Mt a year", "up"]]],
  ["air", "Carbon", [["ghg_mt", "Greenhouse gas", "Mt CO₂e a year", "down"], ["ghg_t_per_person", "Per person", "t CO₂e a year", "down"]]],
];
const NUM = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"];

export function pagePathway(app) {
  setNav("2050");
  const pw = D.pathway;
  if (!pw) { app.innerHTML = `${crumbs("2050")}<p>The 2050 data has not been built yet.</p>`; return; }
  const P = { ...Object.fromEntries(["links", "water", "waste", "air", "traffic"].map((m) => [m, vals(m)])), ...(pw.food_inputs || {}) };
  const strength = Object.fromEntries(pw.strategies.map((s) => [s.id, 1]));
  const band = (sc, k) => pw.bands[sc][k].at(-1);
  const n = NUM[pw.strategies.length] || pw.strategies.length, tr = pw.trees;
  app.innerHTML = `${crumbs("2050")}<h1>Bengaluru 2026 → 2050</h1>
    <p class="lead">The city today, from the simulator's models. Then the same models run to 2050 twice: once if nothing changes, and once with ${n} strategies in place by ${pw.full_year} (trees by 2050, as they take years to grow). Population, prices and the grid's carbon are the same in both runs, so every difference comes from the strategies.</p>
    <div class="card"><h2>Today and two futures</h2><div class="ptab"></div>
      <p class="small muted">Likely range: 10th to 90th percentile over ${fmt(pw.runs)} runs that vary every uncertain input across its tested range. The strategies' targets are choices, not forecasts.</p></div>
    <div class="card"><h2>What the nexus means in a city like this</h2><div class="nexus"></div></div>
    <div class="card"><h2>${n[0].toUpperCase() + n.slice(1)} strategies</h2><p class="small muted">Move a slider to see how much each strategy is worth. 100% is the full target by ${pw.full_year}.</p><div class="strats"></div></div>
    <div class="g2"><div class="card"><h3>Greenhouse gas (Mt CO₂e a year)</h3><div class="c1"></div></div><div class="card"><h3>Over-pumped groundwater (MLD)</h3><div class="c2"></div></div>
      <div class="card"><h3>Waste to landfill (t/day)</h3><div class="c3"></div></div><div class="card"><h3>Rooftop solar (MW)</h3><div class="c4"></div></div>
      <div class="card"><h3>Tree cover (% of the city)</h3><div class="c5"></div></div><div class="card"><h3>Ground temperature on hot-season mornings (°C)</h3><div class="c6"></div></div></div>
    <div class="card">${more("How this is worked out", `<ul class="small">
      <li>Water: stock-and-flow balance. Demand grows with population and use per person; Cauvery supply is fixed by its pipes (Stage VI from 2030); whatever reuse, rain and the safe borewell yield cannot cover is over-pumped.</li>
      <li>Food: what the city eats (household survey, urban Karnataka) times the irrigation water to grow each kind of food (worked out from ${srcLinks("harris2017_diet_water")}) and its greenhouse gas (Indian farm figures, as on the You &amp; home page). Food is grown outside the city, so its water and carbon sit beside the city's own figures, not inside them. Food wasted at home: ${fmt(pw.food_inputs.food.household_waste_kg_yr)} kg a person a year (${srcLinks("unep_fwi_2024")}); food not wasted is also waste not made. Millets need far less irrigation per hectare than rice (${srcLinks("davis2018_alt_cereals")}) but yield less, so per kg the saving is an assumption (${fmt(pw.food_inputs.food.millet_vs_rice_blue * 100)}% of rice's water, tested ${fmt(20)}–100%).</li>
      <li>Waste: mass balance with IPCC first-order decay for landfill methane; old dumps cleared by biomining.</li>
      <li>Energy: rooftop solar ${fmt(pw.solar.mw_2026)} MW today (${srcLinks(pw.solar.mw_2026_source)}), growing ${fmt(pw.solar.bau_growth_pct)}% a year if nothing changes (assumption); 2050 target ${fmt(pw.solar.mw_2050_target)} MW (${esc(pw.solar.mw_2050_status)}). Electric vehicles from the linked city model.</li>
      <li>Trees and heat: tree cover ${fmt(tr.cover_2026_pct)}% today (satellite map, ESA WorldCover 2021), unchanged if nothing changes (assumption; tested from ${fmt(tr.bau_change_range[0])} to +${fmt(tr.bau_change_range[1])} points a year); the strategy adds ${fmt(tr.add_pp_2050)} points by 2050 (assumption). Each point of tree cover goes with about ${fmt(tr.cooling_c_per_pp)} °C cooler ground (comparing the 198 wards with each other, holding buildings and water fixed; likely ${fmt(tr.cooling_range[0])}–${fmt(tr.cooling_range[1])} °C). Ground temperature is the satellite's ${fmt(tr.surface_c_2026)} °C city middle value on spring mornings, not air temperature. Trees take up ${fmt(tr.sink_mt_2026)} Mt CO₂ a year today (${srcLinks(tr.sink_source)}), scaled with tree cover. Young trees need water and years to grow: not counted.</li>
      <li>Carbon: the 2019 city inventory split into electricity, other fuel, transport and waste, grown at the business-as-usual rate; each strategy takes off what the models above say it saves, and the extra CO₂ taken up by new trees.</li>
      <li>Code: <code>engine/pathway.py</code> and its website twin <code>site/js/pathway.js</code>, tested against each other.</li></ul>`)}</div>`;

  const draw = () => {
    const all = Object.values(strength).every((v) => v === 1);
    const B = pw.bau, X = all ? pw.pathway : pathway(P, pw, strength), b = B.at(-1), x = X.at(-1), t = B[0];
    $(".ptab", app).innerHTML = `<table class="ptable"><thead><tr><th></th><th>2026</th><th>2050 if nothing changes</th><th>2050 with the strategies${all ? "" : " (your settings)"}</th></tr></thead><tbody>${
      ROWS.map(([tid, name, rows]) => `<tr class="grp" style="${tstyle(tid)}"><td colspan="4">${esc(name)}</td></tr>` + rows.map(([k, l, u, good]) => {
        const better = good === "down" ? x[k] < b[k] - 1e-9 : good === "up" ? x[k] > b[k] + 1e-9 : false;
        const r1 = band("bau", k), r2 = band("pathway", k), rng = (r) => (Math.abs(r[2] - r[1]) > 1e-6 * Math.max(1, Math.abs(r[2])) ? `<div class="tiny muted">likely ${fmt(r[1])}–${fmt(r[2])}</div>` : "");
        return `<tr><td>${esc(l)} <span class="muted small">${esc(u)}</span></td><td>${fmt(t[k])}</td><td>${fmt(b[k])}${rng(r1)}</td>
          <td class="${better ? "goodc" : ""}"><b>${fmt(x[k])}</b>${all ? rng(r2) : ""}</td></tr>`; }).join("")).join("")}</tbody></table>`;
    const saved = b.overdraft_mld - x.overdraft_mld, eSaved = b.water_energy_gwh - x.water_energy_gwh;
    $(".nexus", app).innerHTML = `<p>In textbook terms, food, energy and water meet in pipes, power lines and markets that work. In Bengaluru many of the links run through channels nobody measures: borewells and private tankers fill the gap the pipes leave, and households that are not on the network pay the most.</p>
      <div class="out"><div class="o"><span>Water over-pumped in 2026</span><b>${fmt(t.overdraft_mld)} <small>MLD</small></b><em>more than the ground can safely give; met by borewells and tankers</em></div>
        <div class="o bad"><span>…in 2050 if nothing changes</span><b>${fmt(b.overdraft_mld)} <small>MLD</small></b></div>
        <div class="o good"><span>Saved by the strategies in 2050</span><b>${fmt(saved)} <small>MLD</small></b><em>but only ${fmt(eSaved)} GWh of pumping power</em></div></div>
      <p class="small">Because Cauvery supply is capped by its pipes, water saved or reused goes first to demand that is not being met today, so it relieves the aquifer and the tanker bill more than the power bill. Where supply already meets demand, the same saving would show up mostly as less pumping.</p>
      ${t.food_blue_mld ? `<div class="out"><div class="o"><span>Water from the city's taps, 2026</span><b>${fmt(t.water_demand_mld)} <small>MLD</small></b></div>
        <div class="o"><span>Irrigation water to grow the city's food, 2026</span><b>${fmt(t.food_blue_mld)} <small>MLD</small></b><em>${fmt(t.food_blue_mld / t.water_demand_mld, 1)} times the taps, drawn from farms and aquifers elsewhere</em></div>
        <div class="o good"><span>Saved by the strategies in 2050</span><b>${fmt(b.food_blue_mld - x.food_blue_mld)} <small>MLD</small></b><em>less food wasted, some rice swapped for millets</em></div></div>
      <p class="small">The city's biggest water use is on the plate, not in the pipe. Much of that irrigation runs on free or cheap farm power for pumps, so a kilo of food not wasted saves water and power on farms the city never sees.</p>` : ""}`;
    const S = (k, unit, d, o = {}) => lineChart($(`.c${d}`, app), { series: [
      { name: "If nothing changes", points: B.map((r) => [r.year, r[k]]), band: pw.bands.bau[k], color: "var(--text-2)", dashed: true },
      { name: "With the strategies", points: X.map((r) => [r.year, r[k]]), band: all ? pw.bands.pathway[k] : null, color: T.water.ink }], unit, height: 200, markerX: pw.full_year, markerLabel: "full by " + pw.full_year, ...o });
    S("ghg_mt", "Mt", 1); S("overdraft_mld", "MLD", 2); S("landfilled_tpd", "t/day", 3); S("solar_mw", "MW", 4); const lowC = Math.min(...X.map((r) => r.surface_c), ...pw.bands.pathway.surface_c.map((r) => r[1]));
    S("tree_cover_pct", "%", 5, { markerX: null }); S("surface_c", "°C", 6, { markerX: null, yMin: Math.floor(lowC) - 0.5, decimals: 1 });   // trees grow to 2050; zoom in on a ~1 °C change
  };

  $(".strats", app).innerHTML = pw.strategies.map((s) => `<div class="strat" style="${tstyle(s.topic)}"><div class="sh">${chip(s.topic)}<b>${esc(s.name)}</b></div>
    <p class="small">${esc(s.what)}</p>${s.levers.length ? `<div class="slider"><label><span>How far by ${pw.full_year}</span><b><span class="v">100%</span></b></label><input type="range" min="0" max="1" step="0.05" value="1" data-s="${s.id}"></div>
    ${more("What changes", `<table class="small"><tbody>${s.levers.map((l) => `<tr><td>${esc(l.label)}</td><td>${fmt(l.today)} → <b>${fmt(l.target)}</b> ${esc(l.unit || "")}</td><td class="muted">${esc(l.status)}</td></tr>`).join("")}</tbody></table>`)}`
    : `<p class="small muted"><b>Not counted yet.</b> ${esc(s.needs || "")}</p>`}</div>`).join("");
  $$(".strats input", app).forEach((inp) => (inp.oninput = () => { strength[inp.dataset.s] = +inp.value; inp.closest(".strat").querySelector(".v").textContent = Math.round(inp.value * 100) + "%"; draw(); }));
  draw();
}
