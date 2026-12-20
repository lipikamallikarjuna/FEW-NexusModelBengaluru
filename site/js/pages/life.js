// "Living in Bengaluru": population, health, learning, work and income, and housing, set out in the manner of Our World in Data.
// Every figure carries its source and a note on what it measures; most were read from summaries and are marked to verify.
import { barChart, statTiles } from "../charts.js";
import { $, esc, inr, srcNote, srcLinks, setNav, crumbs } from "../util.js";

const C = { a: "var(--s1)", b: "var(--s2)", c: "var(--s3)", d: "var(--s4)" };
const note = (s) => `<p class="src">Note: ${s}</p>`;
const VERIFY = "Most figures on this page were taken from news and summary reports of official surveys and are marked to verify against the original tables.";

// [section id, heading, introduction, tiles, figures: [title, draw(host)], sources of the tiles, what is missing]
const SECTIONS = [
  ["people", "Population", "Bengaluru has grown faster than almost any large Indian city, largely through people moving in for work. Counts differ because each source draws the city's boundary differently: the municipal area, the urban district or the wider metropolitan area.",
    [{ value: "84.4 lakh", label: "People in the municipal (BBMP) area at the 2011 Census", note: "58.4 lakh in 2001" },
     { value: "about 1.4 crore", label: "People in the metropolitan area, 2026 (estimate)", note: "UN-based projections; no census since 2011" },
     { value: "916", label: "Women for every 1,000 men, Bangalore Urban district, 2011", note: "Lowest in Karnataka; state average 968" },
     { value: "44.3 lakh", label: "Residents in 2011 who had moved to the city from elsewhere", note: "About half the population, including moves within Karnataka" }],
    [["Population of Bengaluru by source and boundary, 2001 to 2030 (lakh people)", (h) => {
      barChart(h, { bars: [
        { label: "2001, BBMP area", value: 58.4, color: C.a }, { label: "2011, BBMP area", value: 84.4, color: C.a },
        { label: "2011, urban district", value: 96.2, color: C.a, note: "The district includes villages and towns outside the city corporation." },
        { label: "2015, UN estimate", value: 100, color: C.b }, { label: "2026, metro estimate", value: 147.7, color: C.b, note: "Macrotrends, based on UN World Urbanization Prospects." },
        { label: "2030, UN projection", value: 160, color: C.c, note: "Projection made in 2018." }], unit: "lakh" });
      h.insertAdjacentHTML("beforeend", srcNote("census_bbmp_2001_2011; census2011_blr_district; un_wup2018_blr; macrotrends_blr_2026") + note("Bars in the second and third colours are estimates and projections rather than counts. The Census due in 2021 has not yet been published, so every current figure is an estimate.")); }]],
    "census_bbmp_2001_2011; census2011_blr_district; dh_migrants_2011; macrotrends_blr_2026",
    "Age structure, births and deaths for the city alone; the 2027 Census will provide them."],

  ["health", "Health", "Bengaluru has more hospital beds per person than most Indian cities, but the city's children are still often undernourished, while overweight among adults is rising quickly. Illnesses linked to the environment, such as dengue from standing water, return each monsoon.",
    [{ value: "3.6", label: "Hospital beds per 1,000 people, public and private together", note: "India: 1.3 in all hospitals, 0.79 in government hospitals" },
     { value: "16", label: "Infant deaths per 1,000 live births in urban Karnataka, 2020", note: "India: 28. No figure is published for the city alone" },
     { value: "45–53%", label: "Shortfall of doctors and specialists in some public health facilities in Karnataka", note: "Audit by the Comptroller and Auditor General, 2024" },
     { value: "40% → 55%", label: "Women aged 15 to 49 who are overweight or obese, NFHS-5 (2019–20) to NFHS-6", note: "Bengaluru Urban" }],
    [["Nutrition of young children in the Bangalore district, 2019–20 (%)", (h) => {
      barChart(h, { bars: [
        { label: "Stunted (short for age)", value: 31.3, color: C.b, note: "A sign of long-term undernutrition." }, { label: "Underweight", value: 28.1, color: C.b },
        { label: "Overweight for height", value: 4.3, color: C.c }, { label: "Adequate diet (6–23 months)", value: 7.4, color: C.a, note: "Enough variety of food, often enough, for the child's age." }], unit: "%", max: 100 });
      h.insertAdjacentHTML("beforeend", srcNote("nfhs5_blr_district") + note("Children under five unless stated. The fact sheet is headed 'Bangalore'; whether it covers only the urban district is to confirm.")); }],
     ["Dengue cases reported in Bengaluru, selected years", (h) => {
      barChart(h, { bars: [{ label: "2019", value: 44863, color: C.b }, { label: "2023", value: 14433, color: C.b, note: "Another report gives about 10,468 by December." }, { label: "2024 (to 20 November)", value: 15565, color: C.b }], unit: "cases" });
      h.insertAdjacentHTML("beforeend", srcNote("bengaluru_dengue_series") + note("Only cases that were tested and notified are counted, so the true number is higher. Reports differ on whether they cover the BBMP area or the wider city.")); }]],
    "tnm_beds_per_1000; srs_2020_karnataka_imr; cag_public_health_2024; southfirst_nfhs6_overweight",
    "Causes of death, mental health, suicides, tobacco and alcohol use, and spending on health by households. Medical certificates of cause of death for Bengaluru are published (OpenCity has 2015 to 2019) and could be added."],

  ["learning", "Learning", "Most adults in Bengaluru can read and write, but the gap between men and women persists. Families increasingly choose private schools: across Karnataka, private unaided schools now enrol more children than government schools.",
    [{ value: "87.7%", label: "Literacy rate, Bangalore Urban district, 2011" },
     { value: "56.6 lakh vs 47.3 lakh", label: "Children in private unaided and in government schools, Karnataka, 2024–25" }],
    [["Literacy rate in Bangalore Urban district, 2011, by sex (%)", (h) => {
      barChart(h, { bars: [{ label: "Men", value: 91.01, color: C.a }, { label: "Women", value: 84.01, color: C.b }, { label: "All", value: 87.67, color: C.c }], unit: "%", max: 100, decimals: 1 });
      h.insertAdjacentHTML("beforeend", srcNote("census2011_blr_district") + note("The Census counts as literate a person aged seven or more who can read and write with understanding in any language.")); }],
     ["Children enrolled in school in Karnataka, by type of school, 2024–25 (lakh)", (h) => {
      barChart(h, { bars: [{ label: "Private unaided", value: 56.64, color: C.b }, { label: "Government", value: 47.34, color: C.a }], unit: "lakh", decimals: 1 });
      h.insertAdjacentHTML("beforeend", srcNote("dh_ka_enrolment_2024_25") + note("Aided schools, which are privately run with public funds, are not shown. The UDISE+ files for the Bengaluru North and South education districts would give the city's own split.")); }]],
    "census2011_blr_district; dh_ka_enrolment_2024_25",
    "Learning outcomes, dropout, teachers per pupil and spending on schools in the city."],

  ["work", "Work, income and inequality", "Bengaluru Urban produces two-fifths of Karnataka's output, and its output per person is six times that of the lowest-income district. That figure, however, is not what households earn: half of the people in urban Karnataka spend less than ₹6,914 a month, and many workers are paid by the day.",
    [{ value: "40.4%", label: "Share of Karnataka's output (GSDP) produced in Bengaluru Urban, 2024–25" },
     { value: "₹6,914", label: "Median monthly consumption expenditure per person, urban Karnataka, 2023–24", note: "Half of residents spend less" },
     { value: "₹692.51", label: "Minimum daily wage for unskilled construction work in Bengaluru, 2025–26" },
     { value: "76%", label: "Women's average monthly earnings as a share of men's, salaried workers in urban India, 2024", note: "₹19,879 against ₹26,105" },
     { value: "26.1%", label: "Share of Karnataka's workers in casual labour", note: "India: 22.7%" }],
    [["Per capita income (district output per person) in Karnataka districts, current prices (₹ a year)", (h) => {
      barChart(h, { bars: [{ label: "Bengaluru, 2021–22", value: 541638, color: C.a }, { label: "Bengaluru, 2023–24", value: 760362, color: C.a }, { label: "Bengaluru, 2024–25", value: 855960, color: C.a },
        { label: "Kalaburagi, 2024–25", value: 144449, color: C.b, note: "The district with the lowest figure." }], valueFmt: (v) => inr(v) });
      h.insertAdjacentHTML("beforeend", srcNote("es_karnataka_2024_25_pci") + note("Per capita income here is the value of everything produced in the district divided by its population. Much of it is earned by companies and by people who live elsewhere, so it is far above what a typical household receives.")); }],
     ["Average monthly earnings of salaried workers in urban India, April to June 2024, by sex (₹)", (h) => {
      barChart(h, { bars: [{ label: "Men", value: 26105, color: C.a }, { label: "Women", value: 19879, color: C.b }, { label: "All", value: 24434, color: C.c }], valueFmt: (v) => inr(v) });
      h.insertAdjacentHTML("beforeend", srcNote("plfs_2023_24_urban_earnings") + note("These are national figures; the survey's state tables give urban Karnataka and are to be added.")); }]],
    "es_karnataka_2024_25_pci; hces_2023_24_report; kar_minwage_construction_2025; plfs_2023_24_urban_earnings; bs_karnataka_wage_employment",
    "Wages and unemployment for the city itself, working hours, and incomes by caste and gender."],

  ["housing", "Housing and living conditions", "About one resident in six lived in a slum at the last count, and the number of settlements officially declared as slums, which entitles them to public schemes, has changed with each survey.",
    [{ value: "597", label: "Slums in Bengaluru around 2011", note: "310 notified and 287 not notified" },
     { value: "about 15 lakh", label: "People living in slums, about 17.6% of the city's population in 2011" },
     { value: "413", label: "Declared slums in a later count", note: "Activists say official counts miss many settlements" }],
    [], "mohua_blr_slums_2011", "Rents and housing costs, homelessness, and access to water, toilets and clean cooking fuel by ward. The ward pages already show piped water, toilets and crowding where data exist."],
];

export function pageLife(app) {
  setNav("life");
  app.innerHTML = `${crumbs("Living in Bengaluru")}<h1>Living in Bengaluru</h1>
    <p class="lead">How many people live in the city, how healthy they are, how much they learn and earn, and where they live. The page follows the topics of <a href="https://ourworldindata.org" target="_blank" rel="noopener">Our World in Data ↗</a> for those on which Bengaluru figures are available, and states which are still missing.</p>
    <nav class="jump">${SECTIONS.map(([id, h]) => `<a href="#/life" data-go="${id}">${esc(h)}</a>`).join("")}</nav>
    ${SECTIONS.map(([id, h, intro, , figs, src, missing]) => `<div class="card" id="l-${id}"><h2>${esc(h)}</h2><p>${esc(intro)}</p><div class="tl"></div><p class="src">Figures above: ${srcLinks(src)}</p>
      ${figs.length ? `<div class="figs">${figs.map(([t], i) => `<figure class="fig"><h3>${esc(t)}</h3><div class="fg" data-i="${i}"></div></figure>`).join("")}</div>` : ""}
      <p class="small muted"><b>Not yet available for Bengaluru.</b> ${esc(missing)}</p></div>`).join("")}
    <p class="small muted">${VERIFY}</p>`;
  SECTIONS.forEach(([id, , , tiles, figs]) => { const card = $(`#l-${id}`, app); statTiles($(".tl", card), tiles);
    figs.forEach(([, draw], i) => draw(card.querySelector(`.fg[data-i="${i}"]`))); });
  app.querySelectorAll("[data-go]").forEach((a) => a.onclick = (e) => { e.preventDefault(); document.getElementById("l-" + a.dataset.go).scrollIntoView({ behavior: "smooth" }); });
}
