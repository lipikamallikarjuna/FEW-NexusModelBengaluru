# Bengaluru Nexus Model: project guide

*What the simulator is, how it works, how to run it and what comes next. Last updated 8 December 2026. Author: Lipika Mallikarjuna (Cornell University), ORCID [0009-0002-4468-6895](https://orcid.org/0009-0002-4468-6895).*

**Citation DOI (all versions, opens the latest):** [10.5281/zenodo.24698519](https://doi.org/10.5281/zenodo.24698519). Each GitHub release gets its own version DOI from Zenodo automatically (v1.0.0: [10.5281/zenodo.24698520](https://doi.org/10.5281/zenodo.24698520)). To publish a new version: on GitHub, Releases → Draft a new release → new tag (e.g. v1.1.0) → Publish; Zenodo archives it within minutes using `.zenodo.json`.

The project is an open simulator and public website for Bengaluru's food, energy and water nexus and the problems around it, from the whole city down to one person.

- **Website:** https://lipikamallikarjuna.github.io/FEW-NexusModelBengaluru/
- **Code:** https://github.com/lipikamallikarjuna/FEW-NexusModelBengaluru
- **Licences:** © 2026 Lipika Mallikarjuna; code AGPL-3.0-or-later (`LICENSE`, `NOTICE`); written content CC BY-SA 4.0 (`LICENSE-CONTENT.md`); releases up to v1.0.0 were Apache-2.0 / CC BY 4.0; third-party data keep their own licences (`DATA_LICENSES.md`).

## 1. What it does

- **17 topics:** water, flooding, food, energy, traffic, road safety, roads, waste, air & carbon, animals, underserved communities, crime, women's safety, trees & heat, buildings, weather, budget.
- **Six levels:** city, 28 constituencies, 198 wards (2012 map), 4,655 bus stops ("streets"), households, individuals ("You").
- **For each topic:**
  - headline numbers, with a "Health and the environment" row;
  - trends;
  - a "Try it" simulator;
  - step-by-step options with ₹ costs, carbon and fine-dust effects;
  - cases from elsewhere, ranked by fit;
  - current projects, money, tech and apps, laws, traditional practices;
  - "how sure we are";
  - a "Words on this page" glossary at the end.
- **Ward pages:**
  - signals;
  - combined issues;
  - a costed plan with carbon saved, shareable by link;
  - OpenStreetMap counts;
  - satellite tree cover, heat and population.
- **2050 pathway page:**
  - business as usual against eight strategies (water, wet waste, rooftop solar and electric transport, shade trees, food, farms, bioenergy, household habits), phased in to 2040, with likely ranges (300 Monte Carlo runs);
  - a drought-year stress test (groundwater recharge and rainwater cut, Cauvery held);
  - who pays: tanker against piped water as a share of a low-income household's spending;
  - each strategy on its own (scorecard) and adaptive-pathway "sell-by" years (DAPP);
  - Python `engine/pathway.py`, `engine/food.py`, `engine/nexus.py`; browser twin `site/js/pathway.js`, kept equal by `tests/test_pathway.mjs`.
- **Promises page (#/timeline):** the city's big projects and schemes in eight sectors on one timeline, planned against actual: year announced, budget then, first deadline, status, deadline and cost now, with years late and cost overrun (`cities/bengaluru/data/projects_timeline.json` from batch `b2026_12_09_project_timeline.py`; rules in `engine/timeline.py`, browser twin `timelineDerive` in `site/js/models.js`). Values not yet found are marked "to find".
- **How this model works:** a button beside each model opens a plain-language explanation (`site/js/explain.js`).
- **Weekly open data:** OpenStreetMap, Open-Meteo air, NASA POWER, OpenAQ monitors, ESA WorldCover, Landsat heat, WorldPop.
- **Weekly link check:** every source shows its year, a flag if more than five years old, and whether its link still opens.

## 2. How it is built (the "backbone", five layers)

| Layer | What | Where |
|---|---|---|
| 1. Data | City facts: wards, budgets, census, GTFS, flood list, layers; weekly open data | `cities/bengaluru/`, `cities/bengaluru/data/open/` |
| 2. Library | Sources (380), cases (242), options (70), methods (291), practices, traditions, parameters (259). Written as Python "batches" and compiled into JSON | `authoring/` → `registry/` |
| 3. Models | Small transparent models in Python, each with a JavaScript twin for the website | `engine/modules/`, `engine/links.py`, `site/js/models.js`, `site/js/links.js` |
| 4. Checks | Hindcasts against records, Monte Carlo bands, Sobol sensitivity, Python ↔ JS parity tests, unit tests | `engine/calibration.py` (seven checks), `tests/`; missing records are listed in `docs/DATA_GAPS.md` |
| 5. Website | Plain ES modules, no build step, Leaflet maps, SVG charts | `site/` |

### Models (all open; equations short enough to check by hand)

| Topic | Model |
|---|---|
| Water | Stock-and-flow mass balance: demand vs Cauvery supply after losses, reuse and rain; the rest is pumped from the ground |
| Waste | Mass balance plus IPCC 2006 first-order decay for landfill methane |
| Traffic | BPR volume-delay function t = t₀(1 + α(v/c)^β) |
| Dogs | Birth-death population with logistic carrying capacity and neutering coverage |
| Rabies | Daily epidemic model of street dogs (unprotected, incubating, rabid, vaccinated) on top of the dog model: human deaths, cost and cost per death prevented under vaccination, neutering and sheltering. Use it to compare strategies; when `grows` is true its counts are not a forecast |
| Flooding | Rational method Q = CiA per valley against drain capacity; a routed drain-and-lake model of the Koramangala–Challaghatta valley |
| Household | Emission-factor footprint (food, energy, transport, goods) |
| Power | Nilsson-style supply mix; linear-programming dispatch adapter |
| 2050 pathway | Linked water, food, energy, waste and carbon to 2050; farms around the city; biogas, sludge and dairy energy; drought stress test; who pays; scorecard; adaptive pathways |
| School eggs | Children × uptake × egg days × school weeks → eggs, ₹ cost, feed, irrigation water, carbon and land; city, state and ward (`engine/food.py` `school_eggs`; inputs in batch `b2026_12_08e_school_eggs.py`, Bengaluru children and uptake still placeholders) |
| Project timeline | Delay = year finished (or later of deadline now and this year) − first deadline; overrun = cost now ÷ budget then − 1; median delay of late projects (`engine/timeline.py`) |
| Air & carbon | Greenhouse-gas pathway (2019 inventory by sector, phased cuts) and proportional rollback for PM2.5 |
| Linked city | Population drives water, waste and traffic; EV charging and pumping add to the evening peak |

Cross-cutting methods:
- Monte Carlo likely ranges (10th–90th percentile);
- Sobol sensitivity;
- hindcast calibration;
- unit-cost plan scaling (₹ per unit × ward quantity);
- transfer (context-similarity) score for cases.

Details are in `docs/MODELS_AND_DATA.md`.

## 3. How to run it

```bash
# Rebuild the library and the website data (run after any change in authoring/ or engine/)
python3 citytwin.py build        # authoring batches -> registry/*.json
python3 citytwin.py validate     # schema checks; must say "0 problems"
python3 citytwin.py briefs       # topic briefs -> cities/bengaluru/briefs/, dist/briefs.md
python3 tools/build_site.py      # registry + models -> site/data/*.json

# Tests (both must pass before every push)
python3 -m pytest -q                       # Python: models, calibration, open data, link check
node tests/test_site_models.mjs            # JS models match Python (358 checks)

# See the site locally
cd site && python3 -m http.server 8765     # then open http://localhost:8765

# Open data by hand (normally weekly on GitHub)
python3 tools/fetch_open_data.py air power osm         # standard library only
pip install -r tools/requirements-data.txt             # for land, heat, pop
python3 tools/fetch_open_data.py land heat pop
python3 tools/check_links.py
```

### Adding things

- **A new fact, case, option or parameter:** add a batch file `authoring/batches/bYYYY_MM_DD_<name>.py` (copy the pattern of `b2026_11_30_air_carbon.py`). Then build, validate, briefs, `build_site`, and the tests.
- **A new model:**
  - Python in `engine/modules/<id>.py`, registered in `engine/modules/__init__.py`;
  - its JS twin in `site/js/models.js`;
  - a fixture in `tools/build_site.py` (`fixtures()`);
  - a parity check in `tests/test_site_models.mjs`.
- **A new topic:**
  - an `ISSUES` entry in `engine/briefs.py`;
  - in `site/js/config.js`: `TOPICS` (colours, key and harm tiles), `ICONS`, `TECH`, `LAWS`, and optionally `CHORO` in `site/js/citymap.js`.
- **An option's cost, carbon or fine dust:**
  - `plan` gives ₹ per unit and a quantity rule;
  - `effect` gives the outcome per unit;
  - `carbon` gives kg CO₂e a year per unit;
  - `pm` gives the source and its % cut if done citywide.

## 4. Automation (GitHub Actions)

| Workflow | When | What |
|---|---|---|
| `tests.yml` | Every push | Python and JS tests |
| `pages.yml` | Push to `site/`, or after the data and link jobs | Publishes the website |
| `open-data.yml` | Mondays 03:17 UTC, or by hand | air, power, openaq, osm, land, pop, heat → `site/data/open.json` |
| `links.yml` | Sundays | Checks every source link → `site/data/linkcheck.json` |

Data commits reuse the last human author's name, so contributors stay as they are.

## 5. Keys and secrets

| What | Where | Note |
|---|---|---|
| TomTom traffic | `TRAFFIC_KEY` in `site/js/config.js` | Public by design; restricted to the site's domain; free tier only, no card on the account |
| OpenAQ | GitHub secret `OPENAQ_KEY` | Never in code or chat |
| Hugging Face (later) | GitHub secret `HF_TOKEN` | Never in code or chat |

## 6. Principles

- **No made-up numbers.** Every figure has a source, or is marked *assumption* / *to verify* / *screening estimate*.
- **Plain words first:** show rather than explain, keep the key numbers, and put technical terms in the glossary (`GLOSSARY` in `site/js/config.js`).
- **Show downsides** and who might lose out, for every option.
- **Colours** are earthy on the Garden palette. Topic colours are set inline as `--ink0` / `--tint0`.
- **Kannada translation comes last**, after everything else is finished.

## 7. Status and what comes next

**Done:**
- 17 topics, every level, ward plans, Try it on every option;
- the linked city model with likely ranges;
- calibration checks and sensitivity;
- the weekly open data and the source-age and link checks.

**Done:** release v1.0.0 archived on Zenodo with a DOI; ORCID added to the citation.

The `OPENAQ_KEY` secret is set: 4 government monitors have at least 120 days of readings in the last year (average 41.5 µg/m³). Many Bengaluru stations have no recent readings in OpenAQ.

**Next:**
1. Ward population: WorldPop's own total for the 198 wards is only 6.0 million, so the site uses its pattern scaled to the city estimate; compare with a better source if one appears.
2. Calibration checks for groundwater, pipe losses, bus ridership and power demand, once data exist.
3. Coding reliability for cases: a second coder and Cohen's kappa. A transfer-score backtest.
4. ~~Update the grid carbon factor to CEA v22.~~ Done 7 Dec 2026: 0.675 kg/kWh (FY 2025-26, checked against the v22 User Guide, August 2026). It lives in `authoring/grid_factor.py`; the JS default in `site/js/models.js` (`rooftopSolar`) and `engine/adapters/power.py` must match it.
5. A Hugging Face chat assistant or semantic search (`HF_TOKEN`).
6. Animal-law enforcement and a representatives layer (MLAs, ward officers).
7. Kannada translation: phase 1 (interface) built and awaiting review; see `translation/README.md`. The ಕನ್ನಡ / English button is public; Kannada pages say the translation is still being reviewed.

**Known limits:**
- OpenStreetMap streetlights are only about 1% mapped; toilets and footpaths are under-mapped.
- Air figures from Open-Meteo are model estimates on a roughly 40 km grid.
- The fine-dust source shares date from 2019.
- Ward boundaries are the 2012 map of 198 wards.
- Option costs are indicative.
