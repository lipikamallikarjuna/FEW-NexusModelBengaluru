// Animals page: rabies simulator, strategy comparison, welfare evidence and records (model: models.js rabies, twin of engine/modules/rabies.py).
import * as M from "./models.js";
import { lineChart, barChart } from "./charts.js";
import { D, $, esc, fmt, vals, inr, g, srcLinks, more } from "./util.js";
import { sliderBlock } from "./widgets.js";

const YRS = M.YEARS(2026, 2035);
const split = (st) => [Object.fromEntries(Object.keys(D.params.rabies).map((k) => [k, st[k]])), Object.fromEntries(Object.keys(D.params.dogs).map((k) => [k, st[k]]))];
const RISK_N = 80;
const SHORT = { present: "Present programme", half: "Campaign halved", mass: "Vaccinate 70%", neuter: "Neuter 60,000", both: "Vaccinate and neuter", shelter: "Shelter 10% a year" };

// Every uncertain input is drawn from its tested range with a fixed seed; each strategy meets the same draws.
function draws(st) {
  let s = 2026; const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  const q = { ...D.params.dogs, ...D.params.rabies }, ids = Object.keys(q).filter((k) => q[k].low != null && q[k].high > q[k].low && q[k].kind !== "lever");
  return Array.from({ length: RISK_N }, () => { const o = { ...st }; ids.forEach((k) => { o[k] = q[k].low + rnd() * (q[k].high - q[k].low); }); return o; });
}

const WELFARE = [
  ["Neutering with vaccination and return", "Dogs in Rajasthan cities with programmes had better body condition and fewer open wounds and fleas, but more ticks. In a Goa trial there were fewer puppies, fewer deaths of young dogs and less barking at first.",
    "Surgery carries some risk, and small programmes did not reduce the number of dogs in Goa.", "abc_secondary_benefits_2014; goa_neuter_trial_2025"],
  ["Vaccination alone", "Vaccinated dogs are spared a disease that is always painful and fatal, and stay in the place they know.", "It does not change births, food or injuries.", "gibson_goa_2022"],
  ["Fewer births", "In West Bengal only about 19% of 364 street pups survived to adulthood, and people influenced 63% of the deaths, so fewer births means fewer pups dying young.", "The survival figure has not been measured in Bengaluru.", "paul_pups_2016"],
  ["Moving dogs to shelters", "Dogs are fed and treated where shelters are well run.", "Dogs lose their territory and live in confinement; no study of welfare in Bengaluru's shelters was found.", "hansindia_shelter_cost_2025"],
  ["Killing dogs", "No benefit for rabies control was found.", "It was ineffective in Bali, where vaccinated dogs were killed too, and India's rules require neutering, vaccination and return instead.", "bali_rabies_2013; morters_density_2013"],
];

export function rabiesCard(host) {
  const base = { ...vals("dogs"), ...vals("rabies") }, st = { ...base }, now = M.rabiesNow(...split(base));
  host.innerHTML = `<p>Rabies in people is prevented in two ways: by vaccinating dogs, so that the disease cannot spread among them, and by treating people promptly after a bite. This simulator follows rabies through the city's street dogs to 2035.</p>
    <div class="grid-sim"><div class="sim-in"><div class="note-case" hidden></div><h3>Decisions</h3><div class="sl1"></div><h3>Facts that are uncertain</h3><div class="sl2"></div><button class="reset">Reset to present values</button></div>
    <div><div class="out"></div><h3>Dogs infected by each rabid dog</h3><div class="ch"></div>
      <p class="small muted">This is the ${g("Reproduction number", "reproduction number")}. While the line stays below 1, outbreaks fade and only arrivals from outside the city keep rabies present. Above 1, rabies spreads on its own.</p></div></div>
    <h3>Six strategies over ten years, 2026 to 2035</h3><p class="small">Each strategy changes only what its name says; everything else, including the uncertain facts, stays as set above. The first row uses the present programme.</p>
    <div class="cmp"></div><div class="figs"><figure class="fig"><h3>Human deaths over ten years</h3><div class="b1"></div></figure><figure class="fig"><h3>Chance that too few dogs are protected by 2035</h3><div class="b2"></div>
      <p class="small muted">Note: the percentage of ${RISK_N} runs in which vaccination alone leaves the reproduction number at 1 or more in 2035, so that rabies could spread on its own, when every uncertain input varies across its tested range. It shows how robust a strategy is and is not a forecast.</p></figure></div>
    <div class="find"></div>
    <h3>What each approach means for the dogs</h3><p class="small">Welfare is described here from studies and is not scored, because no measurement exists that would support a single number.</p>
    <div class="laws">${WELFARE.map(([a, b, c, s]) => `<div class="law"><b>${esc(a)}</b><p class="small">${esc(b)}</p><p class="small"><b>Limits.</b> ${esc(c)}</p><p class="src">Source: ${srcLinks(s)}</p></div>`).join("")}</div>
    <h3>Comparison with recorded deaths</h3><p class="rec"></p>
    ${more("Assumptions and sources", `<ul class="small"><li>The spread of rabies uses values fitted to Tamil Nadu: ${srcLinks("fitzpatrick_rabies_tn_2016")}. The range tested comes from outbreaks worldwide: ${srcLinks("hampson_rabies_2009")}.</li>
      <li>Doses given are the city's figures for April to September 2024, doubled to a year: ${srcLinks("dh_bbmp_arv_2024")}. Earlier years were higher: ${srcLinks("dh_challenge_street_dogs_2023")}.</li>
      <li>Protection after vaccination is set between two tests on 240 street dogs in Bengaluru: ${srcLinks("blr_dog_immunity_2023")}.</li>
      <li>The share of bitten people who are treated is a national figure: ${srcLinks("icmr_bites_theprint_2024")}. Counting one dose as protection is optimistic.</li>
      <li>Costs cover doses, neutering and shelter upkeep: ${srcLinks("hansindia_shelter_cost_2025; awbi_abc_rate_2025")}. They leave out shelter construction, land and the treatment of bitten people.</li>
      <li>The length of protection, the number of rabid dogs arriving from outside and several ranges are assumptions, marked as such in the data.</li></ul>`)}`;
  const inputs = {};
  function draw() {
    const [p, d] = split(st), [p0, d0] = split(base), A = M.rabies(p0, d0, YRS, now), B = M.rabies(p, d, YRS, now), a = M.rabiesTotals(A), b = M.rabiesTotals(B), z = B.at(-1);
    const deaths = (t) => t.grows ? "not estimated" : fmt(t.human_deaths, 1);
    const cls = (x, y) => Math.abs(x - y) < 1e-9 ? "" : x < y ? "good" : "bad";
    $(".out", host).innerHTML = `<div class="o ${b.grows ? "bad" : "good"}"><span>Rabies among dogs</span><b>${b.grows ? "Spreads" : "Fades"}</b><em>${b.grows ? "in at least one year each rabid dog infects one or more others" : "each rabid dog infects fewer than one other"}</em></div>
      <div class="o ${cls(-z.immune_pct, -A.at(-1).immune_pct)}"><span>${g("Immune share", "Dogs protected")} in 2035</span><b>${fmt(z.immune_pct)} <small>%</small></b><em>${fmt(A.at(-1).immune_pct)}% under the present programme</em></div>
      <div class="o ${b.grows ? "bad" : cls(b.human_deaths, a.human_deaths)}"><span>Human deaths in ten years</span><b>${deaths(b)}</b><em>${b.grows ? "the model overstates deaths once rabies spreads on its own" : `${deaths(a)} under the present programme`}</em></div>
      <div class="o"><span>Cost over ten years</span><b>${inr(b.cost_cr * 1e7)}</b><em>${inr(a.cost_cr * 1e7)} under the present programme</em></div>`;
    lineChart($(".ch", host), { series: [{ name: "Present programme", points: A.map((r) => [r.year, r.re]), dashed: true, color: "var(--text-2)" }, { name: "Selected values", points: B.map((r) => [r.year, r.re]), color: "var(--ink)" },
      { name: "Level above which rabies spreads", points: YRS.map((y) => [y, 1]), color: "var(--critical)" }], unit: "dogs", yLabel: "Dogs infected by each rabid dog", yMin: 0, decimals: 2 });
  }
  function compare() {
    // the comparison starts from present decisions and uses the uncertain facts as set by the reader
    const q = { ...st }; M.RABIES_LEVERS.forEach((k) => { q[k] = base[k]; });
    const R = M.rabiesCompare(...split(q), YRS), grow = Object.fromEntries(R.map((r) => [r.id, 0]));
    draws(q).forEach((o) => M.rabiesCompare(...split({ ...o, imported_rabid_per_yr: 0 }), YRS).forEach((r) => { if (r.re_end >= 1) grow[r.id] += 100 / RISK_N; }));
    $(".cmp", host).innerHTML = `<table class="ptable"><thead><tr><th>Strategy</th><th>Human deaths</th><th>Dog bites</th><th>Street dogs in 2035</th><th>Total cost</th><th>Extra cost per death prevented</th></tr></thead><tbody>${R.map((r, i) => `<tr><td>${esc(r.name)}</td>
      <td><b>${r.grows ? "not estimated" : fmt(r.human_deaths, 1)}</b></td><td>${fmt(r.bites / 1e5, 2)} lakh</td><td>${fmt(Math.round(r.dogs_end / 1000) * 1000)}</td><td>${inr(r.cost_cr * 1e7)}</td>
      <td>${i === 0 ? "baseline" : r.cost_per_death_averted_cr != null && r.deaths_averted >= 0.5 ? inr(r.cost_per_death_averted_cr * 1e7) : r.grows ? "–" : r.deaths_averted <= -0.5 ? "more deaths" : "almost no change in deaths"}</td></tr>`).join("")}</tbody></table>`;
    const ok = R.filter((r) => !r.grows);
    barChart($(".b1", host), { bars: ok.map((r) => ({ label: SHORT[r.id], value: r.human_deaths, color: r.id === "present" ? "var(--text-2)" : "var(--ink)" })), unit: "deaths", decimals: 1 });
    barChart($(".b2", host), { bars: R.map((r) => ({ label: SHORT[r.id], value: grow[r.id], color: r.id === "present" ? "var(--text-2)" : "var(--ink)" })), unit: "% of runs", max: 100, valueFmt: (v) => Math.round(v) + "%" });
    const by = Object.fromEntries(R.map((r) => [r.id, r])), m = by.mass, s = by.shelter, n = by.neuter, pr = by.present;
    $(".find", host).innerHTML = pr.grows || m.grows ? `<p>With these values rabies can spread on its own even under the present programme, so the number of deaths is not estimated. The chart on the right shows which strategies hold up best.</p>`
      : `<p>In this model, vaccinating 70% of street dogs a year changes ten-year human deaths from about ${fmt(pr.human_deaths, 1)} to about ${fmt(m.human_deaths, 1)}, at an extra ${inr(m.extra_cost_cr * 1e7)}. It also lowers the chance that too few dogs are protected by 2035 from ${Math.round(grow.present)}% to ${Math.round(grow.mass)}% of runs, which is the sturdier result because it does not depend on a count of deaths. Neutering 60,000 dogs a year instead of ${fmt(base.sterilisations_per_yr)} leaves deaths at about ${fmt(n.human_deaths, 1)}, and its value lies in fewer births and fewer bites. Moving 10% of dogs to shelters every year costs ${inr(s.cost_cr * 1e7)} in all and leaves deaths at about ${s.grows ? "an uncertain level" : fmt(s.human_deaths, 1)}, because it removes protected and unprotected dogs alike, although bites fall with the number of dogs.</p>`;
    const y1 = M.rabies(...split(q), YRS)[0];
    $(".rec", host).innerHTML = `${y1.grows ? "With these values the model gives no usable count of deaths." : `The model gives about ${fmt(y1.human_deaths, 1)} deaths in 2026 from street dogs in the city.`} An independent study that began from bites and treatment, not from dogs, estimated 1.17 a year for the district; it has not been peer reviewed (${srcLinks("blr_pep_preprint_2025")}). Reported deaths are higher and disagree with each other: 16 or 6 for Bengaluru Urban district in 2024, depending on the report (${srcLinks("ka_rabies_deaths_2024")}). The city's isolation hospital receives patients from other districts, and the model leaves out pets, so the figures do not measure the same thing. The model should be used to compare strategies and not to predict a number of deaths.`;
  }
  let timer; const change = () => { draw(); clearTimeout(timer); timer = setTimeout(compare, 250); };
  const add = (el, mod, ids) => Object.assign(inputs, sliderBlock($(el, host), mod, ids, st, change));
  add(".sl1", "rabies", ["campaign_pct_per_yr"]); add(".sl1", "dogs", ["sterilisations_per_yr"]); add(".sl1", "rabies", ["sheltered_pct_per_yr", "treated_pct"]);
  add(".sl2", "rabies", ["r0", "immunity_years", "vaccine_take_pct", "imported_rabid_per_yr"]);
  $(".reset", host).onclick = () => { Object.assign(st, base); Object.entries(inputs).forEach(([k, f]) => f(base[k])); $(".note-case", host).hidden = true; draw(); compare(); };
  draw(); compare();
  return { apply(values, note) {
    const q = { ...D.params.dogs, ...D.params.rabies };
    Object.entries(values).forEach(([k, v]) => { if (!q[k]) return; st[k] = Math.min(q[k].high, Math.max(q[k].low, v)); inputs[k] && inputs[k](st[k]); });
    const n = $(".note-case", host); n.hidden = false; n.innerHTML = note; draw(); host.scrollIntoView({ behavior: "smooth", block: "start" });
  } };
}
