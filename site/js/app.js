// Loads the data, draws the header and sends each address (#/…) to its page.
import { D, $, esc, icon, tstyle, issueURL } from "./util.js";
import { getJSON } from "./fetch.js";
import { TOPICS, REPO, DEFAULT_PALETTE, GLOSSARY } from "./config.js";
import { t, lang, loadLang, watch, setLang, showSwitch } from "./i18n.js?v=2";
import { pageHome, pageCity, pageConstituencies, pageConstituency, pageStreets } from "./pages/levels.js";
import { pageTopic } from "./pages/topic.js";
import { pageWards, pageWard } from "./pages/ward.js";
import { pageYou, pageHousehold } from "./pages/people.js";
import { pagePathway } from "./pages/pathway.js";
import { pageTimeline } from "./pages/timeline.js";
import { pageLife } from "./pages/life.js";
import "./explain.js";   // "How this model works" pop-ups
import { pageGuide, pageTrends, pageSearch, pageCombine, pageAbout, pageModels } from "./pages/other.js";

async function load() {
  const files = ["wards", "constituencies", "stops", "content", "params", "sensitivity", "trends", "city", "model_fixtures", "layers", "calibration"];
  const res = await Promise.all(files.map((f) => getJSON(`data/${f}.json`)));
  files.forEach((f, i) => (D[f] = res[i]));
  D.linkcheck = await getJSON("data/linkcheck.json").catch(() => ({}));   // filled weekly by the link check
  D.pathway = await getJSON("data/pathway.json").catch(() => null);   // 2026 -> 2050 (engine/pathway.py)
  D.timeline = await getJSON("data/timeline.json").catch(() => null);   // projects planned against actual (engine/timeline.py)
  D.open = await getJSON("data/open.json").catch(() => ({}));   // filled weekly by the open-data job; may be empty
  D.byIssue = Object.fromEntries(D.content.issues.map((b) => [b.id, b]));
  D.pb = Object.fromEntries(D.content.playbooks.map((p) => [p.id, p]));
  D.tr = Object.fromEntries(D.content.traditions.map((t) => [t.id, t]));
  D.cs = Object.fromEntries(D.content.cases.map((c) => [c.id, c]));
  D.pop2011 = D.wards.reduce((s, w) => s + w.pop, 0);
  D.growth = D.params.waste.population_m.value * 1e6 / D.pop2011;   // city-wide growth since 2011, applied evenly
  D.city = { ...D.city, cov500: D.params.access.pop_within_500m_any_stop.value, covf100: D.params.access.pop_within_500m_frequent_stop.value,
    scst: D.wards.reduce((s, w) => s + w.sc + w.st, 0) / D.pop2011, density: D.pop2011 / D.wards.reduce((s, w) => s + w.area, 0) };
}

const PAGES = { "": pageHome, city: pageCity, constituencies: pageConstituencies, wards: pageWards, streets: pageStreets, household: pageHousehold, you: pageYou,
  combine: pageCombine, trends: pageTrends, life: pageLife, about: pageAbout, models: pageModels, 2050: pagePathway, timeline: pageTimeline,
  topic: (x, b) => pageTopic(x, b === "poverty" ? "underserved" : b), ward: (x, b) => pageWard(x, b), constituency: (x, b) => pageConstituency(x, b),
  guide: (x, b) => pageGuide(x, b), search: (x, b) => pageSearch(x, b || "") };

// "Words on this page": short forms and technical terms found in the page, explained at the bottom.
const esc2 = (x) => x.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
const TERMS = Object.keys(GLOSSARY).sort((a, b) => b.length - a.length)
  .map((k) => [k, new RegExp((/^\w/.test(k) ? "(^|[^\\w])" : "()") + esc2(k) + (/[a-z]$/.test(k) ? "s?" : "") + (/\w$/.test(k) ? "(?![\\w])" : ""), /^[A-Z0-9]/.test(k) && k === k.toUpperCase() ? "" : "i")]);
function wordsBox(app) {
  app.querySelector(".words")?.remove();
  const text = app.innerText || "", found = TERMS.filter(([k, re]) => re.test(text)).map(([k]) => k);
  if (!found.length) return;
  const box = document.createElement("details"); box.className = "card words"; box.open = true;
  box.innerHTML = `<summary><h2>Words on this page</h2><span class="small muted">${esc(t("{n} short forms and technical terms explained", { n: found.length }))}</span></summary><dl>${found.sort((a, b) => a.localeCompare(b, "en", { sensitivity: "base" })).map((k) => `<div><dt>${esc(k)}</dt><dd>${esc(GLOSSARY[k])}</dd></div>`).join("")}</dl>`;
  app.appendChild(box);
}

// On every page: the choice of what to suggest, each opening its own GitHub form with the page named.
const SUGGEST = [["8_model_or_method.yml", "a model or method"], ["5_data_source.yml", "data"], ["1_solution_or_case.yml", "a plan, solution or case"],
  ["3_traditional_practice.yml", "a practice or tradition"], ["4_project_update.yml", "a project update"], ["6_correction.yml", "a correction"]];
function suggestBar(app, a, b) {
  app.querySelector(".suggestbar")?.remove();
  const where = [a || "home", b].filter(Boolean).join(" / "), box = document.createElement("div");
  box.className = "card suggestbar";
  box.innerHTML = `<p class="small"><b>Suggest for this page:</b> ${SUGGEST.map(([t, l]) => `<a href="${issueURL(t, `[${where}] `)}" target="_blank" rel="noopener">${l}</a>`).join(" · ")}</p>`;
  app.appendChild(box);
}

let last = "";
function route() {
  const app = $("#app"), path = location.hash.replace(/^#\/?/, "").split("?")[0], parts = path.split("/").map(decodeURIComponent);
  if (path !== last) window.scrollTo(0, 0); last = path;
  const [a, b] = parts;
  (PAGES[a] || pageHome)(app, b);
  setTimeout(() => { wordsBox(app); suggestBar(app, a, b); }, 400);   // after charts and tables have drawn
  document.title = (a === "topic" && b ? `${TOPICS.find((t) => t.id === b)?.name || ""} · ` : a === "timeline" ? t("Promises") + " · " : a === "life" ? t("Living in Bengaluru") + " · " : "") + "Bengaluru Nexus Model";
}

function header() {
  $("#topicnav").innerHTML = TOPICS.map((t) => `<a href="#/topic/${t.id}" data-nav="topic-${t.id}" style="${tstyle(t.id)}">${icon(t.id, 14)}${esc(t.name)}</a>`).join("");
  $("#suggest").href = `${REPO}/issues/new/choose`;
  $("#theme").onclick = () => { const r = document.documentElement; const dark = r.dataset.theme ? r.dataset.theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
    r.dataset.theme = dark ? "light" : "dark"; try { localStorage.setItem("bnm-theme", r.dataset.theme); } catch { /* ignore */ } route(); };
  if (showSwitch()) {
    const b = $("#lang"); b.hidden = false; b.textContent = lang() === "kn" ? "English" : "ಕನ್ನಡ";
    b.setAttribute("aria-label", lang() === "kn" ? "Read in English" : "ಕನ್ನಡದಲ್ಲಿ ಓದಿ"); b.onclick = () => setLang(lang() === "kn" ? "en" : "kn");
  }
  if (lang() === "kn") $("#kn-note").hidden = false;
  $("#q").onkeydown = (e) => { if (e.key === "Enter") location.hash = "#/search/" + encodeURIComponent(e.target.value); };
}
try { const th = localStorage.getItem("bnm-theme"); if (th) document.documentElement.dataset.theme = th; } catch { /* ignore */ }
{ const q = new URLSearchParams(location.search).get("palette"); document.documentElement.dataset.palette = q || DEFAULT_PALETTE; }
await loadLang();
if (lang() !== "en") TOPICS.forEach((x) => { x.name = t(x.name); x.blurb = t(x.blurb); if (x.intro) x.intro = t(x.intro); });   // topic names and one-line descriptions
header();
watch();
load().then(() => { window.addEventListener("hashchange", route); route(); }).catch((e) => { $("#app").innerHTML = `<p>Could not load the simulator's data (${esc(e.message)}). Please reload the page in a moment.</p>`; });
