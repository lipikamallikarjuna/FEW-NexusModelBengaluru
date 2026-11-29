import * as M from "../models.js";
import { barChart } from "../charts.js";
import { D, $, esc, fmt, vals, chip, setNav, crumbs, g } from "../util.js";
import { sliderBlock } from "../widgets.js";

const PERSONAL = ["car_km", "two_wheeler_km", "bus_km", "metro_km", "two_wheeler_ev", "rice_kg", "milk_kg", "chicken_kg", "mutton_kg", "food_waste_pct", "water_lpcd"];
const HOME = ["household_size", "electricity_kwh", "water_lpcd", "car_km", "two_wheeler_km", "bus_km", "metro_km", "rice_kg", "milk_kg", "chicken_kg", "mutton_kg", "food_waste_pct", "wet_kg_day", "dry_waste_kg_day", "segregates", "two_wheeler_ev"];

// Things one person can do, beyond the footprint: civic, safety, animals, products.
const ACTIONS = [
  ["food", "One change a week: pick one habit and keep it for a month", "A plant-forward day, planning meals, fixing a leak, a bus day. Small changes kept add up."],
  ["traffic", "Take the bus or metro for one regular trip a week", "Check routes in the Namma BMTC app."],
  ["waste", "Sort waste into wet, dry and hazardous", "It is the law (SWM Rules 2016) and the cheapest fix there is."],
  ["roads", "Report a pothole, dark streetlight or garbage spot", "Use the city's Sahaaya complaint app or helpline; note the complaint number."],
  ["womens_safety", "Save 112 and install the Suraksha app; share it with family", "SOS reaches the police control room."],
  ["crime", "Report online fraud on 1930 within the first hour", "Fast reports help freeze stolen money."],
  ["animals", "Report animal cruelty to the police (112) or the Animal Welfare Board", "Beating, abandoning or cruel tying are offences under the PCA Act 1960."],
  ["animals", "Choose cruelty-free products where you can", "Cosmetics and cleaners not tested on animals, with a recognised label."],
  ["animals", "Feed street dogs only at agreed spots, and help get them neutered", "Feeding near play areas causes conflict; ABC Rules 2023 ask for agreed feeding spots."],
  ["water", "Fix leaks and reuse RO reject water", "A dripping tap wastes thousands of litres a year."],
  ["greening", "Adopt and water a young street tree for three summers", "Most new trees die from lack of water."],
  ["underserved", "Join your ward committee or area sabha meetings", "Ward plans are made there."],
  ["budget", "Look up what your ward spends", "Budgets for all five corporations are on OpenCity."],
];

function footprintView(app, ids, perPerson) {
  const base = vals("household"), st = { ...base }, F = D.model_fixtures.factors, chosen = new Set();
  const prs = D.content.practices.filter((x) => !perPerson || ["food", "mobility", "goods", "waste", "water", "civic"].includes(x.domain));
  const draw = () => { const p = M.applyPractices(st, prs.filter((x) => chosen.has(x.id))), a = M.footprint(st, F), b = M.footprint(p, F);
    $(".out", app).innerHTML = `<div class="o ${chosen.size ? "good" : ""}"><span>Footprint</span><b>${fmt(b.kgco2e_month)} <small>kg ${g("CO₂e")} a month</small></b>${chosen.size ? `<em>${fmt(b.kgco2e_month - a.kgco2e_month)} from your choices</em>` : `<em>city average about ${fmt(M.footprint(base, F).kgco2e_month)}</em>`}</div>
      <div class="o"><span>Water</span><b>${fmt(b.water_lpcd)} <small>litres a day</small></b></div><div class="o"><span>Waste to landfill</span><b>${fmt(b.waste_to_landfill_kg_day, 2)} <small>kg a day</small></b></div>`;
    barChart($(".ch", app), { bars: Object.entries(b.by_domain).map(([k, v]) => ({ label: k, value: v, color: "var(--s3)", note: `before your choices: ${fmt(a.by_domain[k])}` })).sort((x, y) => y.value - x.value), unit: "kg CO₂e per person a month" }); };
  const renderPr = () => { const a = M.footprint(st, F).kgco2e_month;
    $(".pr", app).innerHTML = prs.map((x) => { const s = a - M.footprint(M.applyPractices(st, [x]), F).kgco2e_month; const f = ["low", "mid", "high"].map((g2) => Math.round(100 * M.feasibility(x, g2)));
      return `<label class="act"><input type="checkbox" data-id="${x.id}" ${chosen.has(x.id) ? "checked" : ""}><div><b>${esc(x.name)}</b>${x.traditional ? ' <span class="status">traditional</span>' : ""}<p class="small">${s > 0.05 ? `saves ${fmt(s)} kg CO₂e a month · ` : ""}cost: ${esc(String(x.cost).replace(/_/g, " "))}</p>
        <div class="feas" title="How realistic for lower, middle and higher-income homes"><span style="width:${f[0]}%"></span><span style="width:${f[1]}%"></span><span style="width:${f[2]}%"></span></div><p class="tiny muted">realistic for ${f[0]}% / ${f[1]}% / ${f[2]}% of lower / middle / higher-income homes</p></div></label>`; }).join("");
    app.querySelectorAll(".pr input").forEach((i) => (i.onchange = () => { i.checked ? chosen.add(i.dataset.id) : chosen.delete(i.dataset.id); draw(); })); };
  sliderBlock($(".sl", app), "household", ids, st, () => { renderPr(); draw(); });
  renderPr(); draw();
}

export function pageYou(app) {
  setNav("you");
  app.innerHTML = `${crumbs("You")}<div class="tabs2"><a class="on" href="#/you">Just me</a><a href="#/household">My home</a></div><h1>What one person can do</h1>
    <p class="lead">Your own travel, food and habits, and the actions that need only you.</p>
    <div class="card"><h2>Do this week</h2><div class="acts">${ACTIONS.map(([t, a, d]) => `<div class="actc">${chip(t)}<b>${esc(a)}</b><span class="small">${esc(d)}</span></div>`).join("")}</div></div>
    <div class="grid-sim"><div class="card"><h3>My week</h3><div class="sl"></div></div><div><div class="card"><div class="out"></div><div class="ch"></div></div><div class="card"><h3>Habits I could change</h3><div class="pr"></div></div></div></div>`;
  footprintView(app, PERSONAL, true);
}

export function pageHousehold(app) {
  setNav("you");
  app.innerHTML = `${crumbs("Your home")}<div class="tabs2"><a href="#/you">Just me</a><a class="on" href="#/household">My home</a></div><h1>Your home</h1>
    <p class="lead">Set your household's numbers, then tick what you could do. Each action shows how realistic it is for lower, middle and higher-income homes, so nobody is told to do what they cannot.</p>
    <div class="grid-sim"><div class="card"><h3>Our household</h3><div class="sl"></div></div><div><div class="card"><div class="out"></div><div class="ch"></div></div><div class="card"><h3>What we could do</h3><div class="pr"></div></div></div></div>`;
  footprintView(app, HOME, false);
}
