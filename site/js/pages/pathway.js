// 2026 -> 2050: today from the models, then the same models to 2050, if nothing changes and with the strategies.
import { D, $, $$, esc, fmt, vals, crumbs, more, setNav, chip, tstyle, srcLinks } from "../util.js";
import { T } from "../config.js";
import { lineChart } from "../charts.js";
import { pathway } from "../pathway.js";
import { xbtn, modelsStrip, PATHWAY_MODELS } from "../explain.js";

const ROWS = [
  ["water", "Water", [["water_demand_mld", "Water needed", "MLD"], ["piped_mld", "Piped water that arrives", "MLD"], ["reuse_mld", "Treated water reused", "MLD"],
    ["overdraft_mld", "Over-pumped from the ground (borewells, tankers)", "MLD", "down"], ["water_energy_gwh", "Power to move water", "GWh a year", "down"],
    ["tanker_value_cr", "Over-pumped water, valued at the tanker price", "₹ crore a year", "down"]]],
  ["food", "Food and soil", [["food_blue_mld", "Irrigation water to grow the city's food (on farms elsewhere)", "MLD", "down"],
    ["food_ghg_mt", "Greenhouse gas to grow the city's food (on farms elsewhere)", "Mt CO₂e a year", "down"],
    ["food_waste_tpd", "Food wasted at home", "t/day", "down"], ["wet_returned_tpd", "Wet waste back to soil or biogas", "t/day", "up"],
    ["school_eggs_m", "Eggs in Bengaluru's school meals", "million a year", "up"], ["school_egg_cost_cr", "What those eggs cost the state", "₹ crore a year"]]],
  ["food", "Farms that feed the city (outside the city)", [["farm_gw_mld", "Groundwater pumped on farms to grow the city's food", "MLD", "down"],
    ["farm_pump_gwh", "Farm pump power for the city's food", "GWh a year", "down"], ["farm_pump_co2_mt", "CO₂ from that pump power (after solar pumps)", "Mt a year", "down"],
    ["farm_reuse_mld", "City's treated sewage sent to farm tanks (KC and HN Valley)", "MLD", "up"], ["agri_gwh", "Solar from panels over working farmland", "GWh a year", "up"],
    ["agri_land_ha", "Farmland that makes power and still grows food", "ha", "up"]]],
  ["waste", "Energy from waste, sewage and dung", [["cbg_tpd", "Bio-CNG from wet waste", "t/day", "up"], ["sewage_treated_mld", "Sewage treated", "MLD", "up"],
    ["sludge_gwh", "Power from sewage sludge", "GWh a year", "up"], ["milk_tpd", "Milk the city drinks", "t/day"], ["dairy_herd_k", "Cows and buffaloes behind it", "thousand"],
    ["dung_biogas_m3pd", "Biogas from their dung", "m³ a day", "up"]]],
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
  const P = { ...Object.fromEntries(["links", "water", "waste", "air", "traffic"].map((m) => [m, vals(m)])), ...(pw.food_inputs || {}), ...(pw.nexus_inputs || {}) };
  const strength = Object.fromEntries(pw.strategies.map((s) => [s.id, 1]));
  const band = (sc, k) => pw.bands[sc][k]?.at(-1);
  const n = NUM[pw.strategies.length] || pw.strategies.length, tr = pw.trees;
  app.innerHTML = `${crumbs("2050")}<h1>Bengaluru 2026 → 2050</h1>
    <p class="lead">The city today, from the simulator's models. Then the same models run to 2050 twice: once if nothing changes, and once with ${n} strategies in place by ${pw.full_year} (trees by 2050, as they take years to grow). Population, prices and the grid's carbon are the same in both runs, so every difference comes from the strategies.</p>
    ${modelsStrip(PATHWAY_MODELS, "How each part is worked out (click to read)")}
    <div class="card"><h2>Today and two futures</h2><div class="ptab"></div>
      <p class="small muted">Likely range: 10th to 90th percentile over ${fmt(pw.runs)} runs that vary every uncertain input across its tested range. The strategies' targets are choices, not forecasts. ${xbtn("monte_carlo", "How likely ranges work")}</p></div>
    <div class="card"><h2>What the nexus means in a city like this</h2><div class="nexus"></div></div>
    <div class="g2"><div class="card"><h2>Who pays for water</h2>${xbtn("who_pays", "How this is worked out")}<div class="equity"></div></div>
      <div class="card"><h2>A drought year (stress test)</h2>${xbtn("drought", "How this is worked out")}<div class="drought"></div></div></div>
    ${pw.equity.who_gains ? `<div class="card"><h2>Who each strategy reaches, by spending group</h2>${xbtn("who_gains", "How this is worked out")}<div class="wgains"></div></div>` : ""}
    <div class="g2"><div class="card"><h2>If the grid gets cleaner</h2>${xbtn("clean_grid", "How this is worked out")}<div class="cgrid"></div></div>
      <div class="card"><h2>Risks not yet in the numbers</h2><div class="risks"></div></div></div>
    <div class="card"><h2>${n[0].toUpperCase() + n.slice(1)} strategies</h2><p class="small muted">Move a slider to see how much each strategy is worth. 100% is the full target by ${pw.full_year}.</p><div class="strats"></div></div>
    <div class="g2"><div class="card"><h3>Greenhouse gas (Mt CO₂e a year)</h3><div class="c1"></div></div><div class="card"><h3>Over-pumped groundwater (MLD)</h3><div class="c2"></div></div>
      <div class="card"><h3>Waste to landfill (t/day)</h3><div class="c3"></div></div><div class="card"><h3>Rooftop solar (MW)</h3><div class="c4"></div></div>
      <div class="card"><h3>Tree cover (% of the city)</h3><div class="c5"></div></div><div class="card"><h3>Ground temperature on hot-season mornings (°C)</h3><div class="c6"></div></div></div>
    <div class="card"><h2>Each strategy on one card</h2>${xbtn("scorecard", "How this is worked out")}<p class="small muted">What each strategy changes in 2050 on its own, against "if nothing changes". Green is better, red is worse, grey is no change. Reading across shows the trade-offs.</p><div class="score"></div></div>
    <div class="card"><h2>How long each step holds (adaptive pathways)</h2><p class="small muted">Steps are added one at a time. A bar ends in the year the goal is first missed (the step's <b>tipping point</b>): before then the next step must be in place. A bar reaching 2050 holds to 2050. Method: Haasnoot et al. (2013). ${xbtn("adaptive", "How this is worked out")}</p><div class="adapt"></div></div>
    <div class="card">${more("How this is worked out", `<ul class="small">
      <li>Water: stock-and-flow balance. Demand grows with population and use per person; Cauvery supply is fixed by its pipes (Stage VI from 2030); whatever reuse, rain and the safe borewell yield cannot cover is over-pumped.</li>
      <li>Food: what the city eats (household survey, urban Karnataka) times the irrigation water to grow each kind of food (worked out from ${srcLinks("harris2017_diet_water")}) and its greenhouse gas (Indian farm figures, as on the You &amp; home page). Food is grown outside the city, so its water and carbon sit beside the city's own figures, not inside them. Food wasted at home: ${fmt(pw.food_inputs.food.household_waste_kg_yr)} kg a person a year (${srcLinks("unep_fwi_2024")}); food not wasted is also waste not made. Millets need far less irrigation per hectare than rice (${srcLinks("davis2018_alt_cereals")}) but yield less, so per kg the saving is an assumption (${fmt(pw.food_inputs.food.millet_vs_rice_blue * 100)}% of rice's water, tested ${fmt(20)}–100%).</li>
      <li>Waste: mass balance with IPCC first-order decay for landfill methane; old dumps cleared by biomining.</li>
      <li>Energy: rooftop solar ${fmt(pw.solar.mw_2026)} MW today (${srcLinks(pw.solar.mw_2026_source)}), growing ${fmt(pw.solar.bau_growth_pct)}% a year if nothing changes (assumption); 2050 target ${fmt(pw.solar.mw_2050_target)} MW (${esc(pw.solar.mw_2050_status)}). Electric vehicles from the linked city model.</li>
      <li>Trees and heat: tree cover ${fmt(tr.cover_2026_pct)}% today (satellite map, ESA WorldCover 2021), unchanged if nothing changes (assumption; tested from ${fmt(tr.bau_change_range[0])} to +${fmt(tr.bau_change_range[1])} points a year); the strategy adds ${fmt(tr.add_pp_2050)} points by 2050 (assumption). Each point of tree cover goes with about ${fmt(tr.cooling_c_per_pp)} °C cooler ground (comparing the 198 wards with each other, holding buildings and water fixed; likely ${fmt(tr.cooling_range[0])}–${fmt(tr.cooling_range[1])} °C). Ground temperature is the satellite's ${fmt(tr.surface_c_2026)} °C city middle value on spring mornings, not air temperature. Trees take up ${fmt(tr.sink_mt_2026)} Mt CO₂ a year today (${srcLinks(tr.sink_source)}), scaled with tree cover. Young trees need water and years to grow: not counted.</li>
      <li>Farms that feed the city: ${fmt(pw.nexus_inputs.hinterland.gw_share * 100)}% of the food's irrigation water is taken as groundwater (assumption), lifted ${fmt(pw.nexus_inputs.hinterland.pump_head_m)} m by pumps ${fmt(pw.nexus_inputs.hinterland.pump_eff * 100)}% efficient (assumptions), so about ${fmt(9.81 * pw.nexus_inputs.hinterland.pump_head_m / 3600 / pw.nexus_inputs.hinterland.pump_eff, 2)} kWh per m³. Alternate wetting and drying of rice saves ${fmt(pw.nexus_inputs.hinterland.awd_water_cut_pct)}% of its water (${srcLinks("carrijo2017_awd")}) and ${fmt(pw.nexus_inputs.hinterland.awd_ch4_cut_pct)}% of its methane (${srcLinks("jiang2019_awd_ghg")}); nitrous oxide rises and is not counted. Solar pumps that sell spare power back (${srcLinks("iwmi_dhundi")}) cut the pumps' grid carbon. Treated sewage to farm tanks: ${fmt(pw.nexus_inputs.hinterland.farm_reuse_mld)} MLD today, 730 designed (${srcLinks("dh_kc_hn_valley")}); its quality is disputed (${srcLinks("mongabay_kc_2023")}). Agrivoltaics: ${fmt(pw.nexus_inputs.hinterland.ha_per_mw)} ha per MW, the land density of the Pavagada solar park (${srcLinks("wri_pavagada")}), but the land keeps farming (${srcLinks("barron_gafford2019")}). All of this happens outside the city, so its carbon sits beside the city's figure.</li>
      <li>Energy from waste and sewage: bio-CNG ${fmt(pw.nexus_inputs.bioenergy.cbg_yield * 1000)} kg per tonne of wet waste (Indore, ${srcLinks("pmo_indore_biocng_2022")}), replacing natural gas (${srcLinks("ipcc2006_v2_ch1")}); composting and digesters leak some methane and nitrous oxide (${srcLinks("ipcc2006_v5_ch4")}). Sewage treated rises with the plan to ${fmt(pw.nexus_inputs.bioenergy.stp_cap_2029_mld)} MLD by 2029 (${srcLinks("dh_stp_2029")}); plants with sludge digesters meet about a third of their own power (${srcLinks("rsc2023_delhi_stp")}).</li>
      <li>Dairy: milk from the household survey; herd from milk per animal (${srcLinks("bahs2024_milk")}); dung ${fmt(pw.nexus_inputs.dairy.dung_kg_day)} kg a day and ${fmt(pw.nexus_inputs.dairy.biogas_m3_kg, 3)} m³ of biogas per kg (${srcLinks("iitd_biogas")}), replacing LPG. Animal health, antibiotics and diseases shared with people (One Health) are not modelled.</li>
      <li>Drought year: ${fmt(pw.nexus_inputs.stress.drought_gw_cut_pct)}% of the safe groundwater yield lost (in 2024, 6,900 of 14,000 borewells dried up), ${fmt(pw.nexus_inputs.stress.drought_rain_cut_pct)}% less rain caught, Cauvery held (${srcLinks("dh_500mld_2024")}). Tanker water ₹${fmt(pw.nexus_inputs.stress.tanker_rs_kl)} per kL at the 2024 price cap (${srcLinks("dh_tanker_cap_2024")}), ₹${fmt(pw.nexus_inputs.stress.tanker_drought_rs_kl)} in the drought (${srcLinks("hindu_tanker_2024")}); piped water ₹${fmt(pw.nexus_inputs.stress.piped_rs_kl)} per kL in the first slab (${srcLinks("cm_bwssb_tariff")}, to verify).</li>
      <li>Carbon: the 2019 city inventory split into electricity, other fuel, transport and waste, grown at the business-as-usual rate; each strategy takes off what the models above say it saves, and the extra CO₂ taken up by new trees. Bio-CNG and sludge power count inside the city; farm pumps, agrivoltaics and dung biogas sit beside it.</li>
      <li>Code: <code>engine/pathway.py</code> and <code>engine/nexus.py</code>, and their website twin <code>site/js/pathway.js</code>, tested against each other.</li></ul>`)}</div>`;

  const draw = () => {
    const all = Object.values(strength).every((v) => v === 1);
    const B = pw.bau, X = all ? pw.pathway : pathway(P, pw, strength), b = B.at(-1), x = X.at(-1), t = B[0];
    $(".ptab", app).innerHTML = `<table class="ptable"><thead><tr><th></th><th>2026</th><th>2050 if nothing changes</th><th>2050 with the strategies${all ? "" : " (your settings)"}</th></tr></thead><tbody>${
      ROWS.map(([tid, name, rows]) => `<tr class="grp" style="${tstyle(tid)}"><td colspan="4">${esc(name)}</td></tr>` + rows.map(([k, l, u, good]) => {
        const better = good === "down" ? x[k] < b[k] - 1e-9 : good === "up" ? x[k] > b[k] + 1e-9 : false;
        const r1 = band("bau", k), r2 = band("pathway", k), rng = (r) => (r && Math.abs(r[2] - r[1]) > 1e-6 * Math.max(1, Math.abs(r[2])) ? `<div class="tiny muted">likely ${fmt(r[1])}–${fmt(r[2])}</div>` : "");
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
    const XD = all ? pw.drought.pathway : pathway(P, pw, strength, undefined, true), BD = pw.drought.bau, d0 = BD[0], db = BD.at(-1), dx = XD.at(-1);
    $(".drought", app).innerHTML = `<p class="small">The same models with ${fmt(pw.nexus_inputs.stress.drought_gw_cut_pct)}% less safe groundwater and ${fmt(pw.nexus_inputs.stress.drought_rain_cut_pct)}% less rain caught, as in 2024.</p>
      <table class="ptable"><thead><tr><th>Over-pumped (MLD)</th><th>Normal year</th><th>Drought year</th></tr></thead><tbody>
      <tr><td>2026</td><td>${fmt(t.overdraft_mld)}</td><td><b>${fmt(d0.overdraft_mld)}</b></td></tr>
      <tr><td>2050 if nothing changes</td><td>${fmt(b.overdraft_mld)}</td><td><b>${fmt(db.overdraft_mld)}</b></td></tr>
      <tr><td>2050 with the strategies${all ? "" : " (your settings)"}</td><td>${fmt(x.overdraft_mld)}</td><td><b>${fmt(dx.overdraft_mld)}</b></td></tr></tbody></table>
      <p class="small">A drought in 2026 leaves about ${fmt(d0.overdraft_mld)} MLD to over-pump, close to the 500 MLD shortfall reported in 2024 (a rough check, not a match: the Cauvery Stage V pipeline was not yet running in 2024). At drought tanker prices that gap is worth ₹${fmt(dx.tanker_value_cr)} crore a year in 2050 even with the strategies (₹${fmt(db.tanker_value_cr)} crore if nothing changes). Strategies that only add supply in wet years do not hold in dry ones; cutting demand and reusing water do.</p>`;
    const XC = all ? pw.clean_grid.pathway : pathway(P, pw, strength, undefined, false, true), BC = pw.clean_grid.bau, cb = BC.at(-1), cx = XC.at(-1);
    $(".cgrid", app).innerHTML = `<p class="small">The city cannot clean the grid itself, so this is a background condition, not a strategy. The national plan expects each unit of power to carry ${fmt(cx.grid_kg_per_kwh, 3)} kg of CO₂ by 2029-30, against ${fmt(t.grid_kg_per_kwh, 3)} today (${srcLinks("cea_optimal_mix_2023")}; to verify). After 2030 it is held there, because no source gives later years.</p>
      <table class="ptable"><thead><tr><th>Greenhouse gas in 2050 (Mt CO₂e)</th><th>Today's grid</th><th>Cleaner grid</th></tr></thead><tbody>
      <tr><td>If nothing changes</td><td>${fmt(b.ghg_mt, 1)}</td><td><b>${fmt(cb.ghg_mt, 1)}</b></td></tr>
      <tr><td>With the strategies${all ? "" : " (your settings)"}</td><td>${fmt(x.ghg_mt, 1)}</td><td><b>${fmt(cx.ghg_mt, 1)}</b></td></tr>
      <tr><td>Per person, with the strategies</td><td>${fmt(x.ghg_t_per_person, 2)} t</td><td><b>${fmt(cx.ghg_t_per_person, 2)} t</b></td></tr></tbody></table>
      <p class="small">A cleaner grid makes electric scooters and buses cleaner still, but each unit of power saved, or made by rooftop and pump solar, now avoids less carbon. ${cb.ghg_mt > x.ghg_mt ? `The strategies still matter: the cleaner grid alone leaves ${fmt(cb.ghg_mt, 1)} Mt, more than the strategies on today's grid (${fmt(x.ghg_mt, 1)} Mt).` : ""}</p>`;
    $(".risks", app).innerHTML = `<ul class="small">
      <li><b>Treated sewage on farms (KC Valley).</b> It refills tanks and wells around Kolar, but an IISc report found heavy metals at two treatment outlets and two lakes, and the state says the water meets norms. Neither IISc nor the pollution board has published its test data (${srcLinks("dh_iisc_kolar_metals; cm_kc_monitoring; mongabay_kc_2023")}). Until it is public, the farm-reuse strategy carries an unmeasured health risk.</li>
      <li><b>Antibiotics in milk (One Health).</b> In a national survey 1.2% of milk samples had antibiotic residues above the limit (${srcLinks("fssai_nmqs_2019")}). Overuse in dairy animals feeds drug resistance in people; a bigger herd for a bigger city needs vets and testing, not only fodder.</li>
      <li><b>Now counted:</b> alternate wetting and drying of rice cuts methane but raises nitrous oxide (+${fmt(pw.nexus_inputs.hinterland.awd_n2o_rise_pct)}% from a small base, ${srcLinks("jiang2019_awd_ghg")}); the food carbon above is net of both.</li></ul>`;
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
  const eq = pw.equity, pc = (v) => fmt(v * 100, 1) + "%";
  $(".equity", app).innerHTML = `<p class="small">A low-income household (bottom 30% by spending, ${fmt(eq.household.household_size, 1)} people, about ₹${fmt(eq.normal.budget_rs)} a month) using ${fmt(eq.household.water_lpcd)} litres each a day needs about ${fmt(eq.normal.kl_month, 1)} kL a month.</p>
    <div class="out"><div class="o good"><span>On a piped connection</span><b>₹${fmt(eq.normal.piped_rs)} <small>a month</small></b><em>${pc(eq.normal.piped_share)} of its spending</em></div>
      <div class="o bad"><span>From tankers, normal year</span><b>₹${fmt(eq.normal.tanker_rs)} <small>a month</small></b><em>${pc(eq.normal.tanker_share)} of its spending</em></div>
      <div class="o bad"><span>From tankers, drought year</span><b>₹${fmt(eq.drought.tanker_rs)} <small>a month</small></b><em>${pc(eq.drought.tanker_share)} of its spending</em></div></div>
    <p class="small">The same water costs ${fmt(eq.normal.tanker_rs / eq.normal.piped_rs)} times more from a tanker, and homes off the piped network pay that gap. In 2018 about four in five people in every spending group had piped water; the highest-spending households relied on borewells and the lowest-spending on public taps (see the Underserved page). That is why the water strategy starts with leaks and a free first tier, and why the over-pumped water above is also shown in rupees. Real households off the network often use less than ${fmt(eq.household.water_lpcd)} litres; the shares scale with use.</p>`;

  const wg = pw.equity.who_gains;
  if (wg) {
    const sName = Object.fromEntries(pw.strategies.map((s) => [s.id, s.name])), host = $(".wgains", app), AREAS = { bengaluru_urban: "Bengaluru Urban district", urban_karnataka: "All towns and cities in Karnataka" };
    const LEAN = { poorer: ["sgood", "Reaches lower-income households more"], richer: ["sbad", "Reaches higher-income households more"], even: ["muted", "About even"] };
    const draw = (a) => { const A = wg.areas[a], linked = new Set(A.rows.map((r) => r.id));
      host.querySelector(".wgt").innerHTML = `<div class="scroll"><table class="ptable wg"><thead><tr><th>Strategy</th><th>Reaches homes where…</th>
        <th>Share of people, lowest-spending fifth → highest-spending fifth</th><th>Leans</th></tr></thead><tbody>${A.rows.map((r) => `<tr><td>${esc(sName[r.id])}</td>
        <td>${esc(r.reach)}<div class="tiny muted">${esc(r.why)}</div></td>
        <td><div class="wgbars">${r.fifths.map((v, i) => `<span title="Fifth ${i + 1}: ${Math.round(v * 100)}%"><i style="height:${Math.max(2, v * 100)}%"></i><b>${Math.round(v * 100)}%</b></span>`).join("")}</div></td>
        <td class="${LEAN[r.lean][0]}">${LEAN[r.lean][1]}<div class="tiny muted">gap ${r.gap_pts > 0 ? "+" : "−"}${Math.round(Math.abs(r.gap_pts))} points</div></td></tr>`).join("")}</tbody></table></div>
        <p class="small muted">Fifths have ${A.n_fifths.map((x) => fmt(x)).join(", ")} households in the survey (${fmt(A.n)} in all), spending about ₹${fmt(A.mpce[0])} to ₹${fmt(A.mpce.at(-1))} a person a month in 2018. Gaps under ${fmt(wg.gap_pts)} points are read as even.
        Not tied to a home, so not shown: ${pw.strategies.filter((s) => !linked.has(s.id)).map((s) => esc(s.name)).join("; ")}.</p>`; };
    host.innerHTML = `<p class="small">Each strategy works through something a home has, or lacks. The ${esc(wg.year)} national household survey (NSS 76th round) shows how common that is in each fifth of people, ranked from lowest to highest spending. A strategy that reaches the lowest-spending fifth as much as the highest-spending is fair by that measure; one that reaches higher-income households more needs a fix built in.</p>
      <label class="small">Area <select class="wga">${Object.entries(AREAS).map(([k, v]) => `<option value="${k}">${esc(v)}</option>`).join("")}</select></label><div class="wgt"></div>
      <p class="small">What this shows: city garbage pickup misses about a third of the lowest-spending fifth in Bengaluru, so waste sorting must start by extending collection there. Metal and asbestos sheet roofs are mostly on the lowest-income homes, so cool roofs and shade reach them first. Rooftop solar does not favour higher-income households by roof (lower-income households more often own an independent house), but paying for panels is a further barrier the survey does not show. The survey is from 2018, before the Cauvery Stage V extension.</p>`;
    const sel = host.querySelector(".wga"); sel.onchange = () => draw(sel.value); draw(sel.value);
  }

  const SC = [["overdraft_mld", "Over-pumped", "MLD", -1], ["overdraft_drought_mld", "…in a drought", "MLD", -1], ["tanker_value_cr", "At tanker prices", "₹ crore", -1],
    ["ghg_mt", "City carbon", "Mt", -1], ["landfilled_tpd", "Landfill", "t/day", -1], ["food_blue_mld", "Farm irrigation", "MLD", -1],
    ["farm_pump_gwh", "Farm pump power", "GWh", -1], ["ev_evening_mw", "Evening peak", "MW", -1], ["surface_c", "Ground heat", "°C", -1], ["agri_land_ha", "Farmland also making power", "ha", 1]];
  const nameOf = Object.fromEntries(pw.strategies.map((s) => [s.id, s.name]));
  $(".score", app).innerHTML = `<div class="scroll"><table class="ptable score"><thead><tr><th>Strategy</th>${SC.map(([, l, u]) => `<th>${esc(l)}<div class="tiny muted">${esc(u)}</div></th>`).join("")}</tr></thead><tbody>${
    pw.scorecard.map((r) => `<tr${r.id === "all" ? ' class="tot"' : ""}><td>${esc(r.id === "all" ? "All together" : nameOf[r.id])}</td>${SC.map(([k, , , good]) => {
      const v = r[k], small = Math.abs(v) < (k === "surface_c" || k === "ghg_mt" ? 0.005 : 0.5);
      return `<td class="${small ? "muted" : v * good > 0 ? "sgood" : "sbad"}">${small ? "–" : (v > 0 ? "+" : "−") + fmt(Math.abs(v), k === "surface_c" || k === "ghg_mt" ? 2 : 0)}</td>`; }).join("")}</tr>`).join("")}</tbody></table></div>`;

  const ad = pw.adaptive, Y0 = 2026, Y1 = 2050;
  const bars = (block, title) => {
    const rows = block.runs.flatMap((r) => [{ head: r.drought ? "In a drought year" : block.runs.length > 1 ? "In a normal year" : null }, ...r.rows]);
    const W = 640, L = 250, rh = 24, H = rows.length * rh + 26, X = (y) => L + (y - Y0) / (Y1 - Y0) * (W - L - 24);
    let yy = 0;
    const g = rows.map((r) => { const y = yy; yy += rh;
      if ("head" in r) return r.head ? `<text x="0" y="${y + 16}" class="ah">${esc(r.head)}</text>` : "";
      const end = r.sell_by ?? Y1, holds = r.sell_by == null;
      return `<text x="8" y="${y + 16}" class="al">${esc(r.name)}</text><rect x="${X(Y0)}" y="${y + 5}" width="${Math.max(2, X(end) - X(Y0))}" height="14" rx="3" class="${holds ? "ahold" : "abar"}"/>
        ${end > 2041 ? `<text x="${X(end) - 6}" y="${y + 16}" class="av in">${holds ? "holds to 2050" : "misses the goal in " + end}</text>`
          : `<text x="${X(end) + 4}" y="${y + 16}" class="av">${holds ? "holds to 2050" : "misses the goal in " + end}</text>`}`; }).join("");
    const ticks = [2026, 2030, 2035, 2040, 2045, 2050].map((y) => `<line x1="${X(y)}" x2="${X(y)}" y1="0" y2="${H - 22}" class="agrid"/><text x="${X(y)}" y="${H - 6}" class="at">${y}</text>`).join("");
    return `<h3>${esc(title)}</h3><p class="small muted">Goal: ${esc(block.label.toLowerCase())} (${fmt(block.goal, 2)} ${block.key === "overdraft_mld" ? "MLD" : "t CO₂e a person"}).</p>
      <svg class="adapt-svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(title)}">${ticks}${g}</svg>`;
  };
  $(".adapt", app).innerHTML = bars(ad.water, "Water: the order the steps come in") + bars(ad.carbon, "Carbon: strategies added one by one") +
    `<p class="small">Fixing leaks, saving water and catching rain still miss the goal by 2027: demand keeps growing and they phase in slowly. Adding reuse carries the set to 2049. In a drought year no combination keeps over-pumping at today's level, so a drought plan (stored water, demand limits, tanker price rules) has to be ready before the next dry year. Carbon per person stays at or below today's level once solar and electric vehicles are joined by saving energy; total carbon still grows with the city unless the grid gets cleaner.</p>`;

  $$(".strats input", app).forEach((inp) => (inp.oninput = () => { strength[inp.dataset.s] = +inp.value; inp.closest(".strat").querySelector(".v").textContent = Math.round(inp.value * 100) + "%"; draw(); }));
  draw();
}
