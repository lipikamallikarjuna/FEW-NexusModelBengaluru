# Bengaluru Nexus Model

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24698519.svg)](https://doi.org/10.5281/zenodo.24698519)


*Repository: FEW-NexusSimulatorModelBengaluru*

**A simulator for Bengaluru's food, energy and water nexus and the problems around it.** It covers flooding, waste and landfills, traffic, road safety, roads, crime, women's safety, street animals, underserved communities, trees and heat, buildings, weather and the city budget. For each problem it shows:
- what is happening;
- what the city is doing now;
- what has worked or failed elsewhere;
- step-by-step solutions;
- traditional practices;
- what-if simulators.

It works from the whole city down to a constituency, a ward, a bus stop, a home and one person. Each ward can build a costed plan (in rupees) from the options, combine issues that are best solved together, and share it by link.

**Website:** https://lipikamallikarjuna.github.io/FEW-NexusModelBengaluru/

This is a simulator, not an official forecast. Numbers link to their sources; anything marked *to verify* is still being checked. **Anyone can suggest changes** through the [issue forms](../../issues/new/choose): a case, a better step in a guide, a traditional practice, a project update, a data source or a correction. Suggestions are reviewed and added in regular updates.

Started as a Cornell FEW Nexus course project.

## What is inside

| | |
|---|---|
| Topics | 17: water, flooding, food, energy, traffic, road safety, roads, waste and landfills, air and carbon, animals, underserved communities, crime, women's safety, trees and heat, buildings, weather, budget |
| Levels | City, 28 assembly constituencies, 198 wards (2012 map), 4,655 bus stops, households, individuals |
| Map layers | Flood-prone spots (211 on the city's list), landfills and waste plants, busiest bus stops, accident black spots, ward shading |
| Simulators | Water balance, waste and landfill methane, traffic speed, street-dog population, flood screening, household footprint, rooftop solar, rainwater harvesting, ward-level water, waste and dog estimates, and a combined scenario |
| 2050 pathway | Business as usual against eight strategies (water, wet waste, rooftop solar and electric transport, shade trees, food, farms around the city, bioenergy, household habits) to 2050, with likely ranges, a drought-year stress test, who pays for water (tanker vs piped), each strategy scored on its own, and adaptive-pathway "sell-by" years for each step |
| Food–energy–water links | Farms around the city (alternate wetting and drying of rice, solar pumps, treated-water reuse like KC Valley, agrivoltaics), bioenergy (biogas vs compost, sewage sludge, dairy dung) |
| How the models work | A "How this model works" button beside every model: plain words, steps, formula, inputs, limits and the code |
| Cases | 235 from around the world (worked, failed, mixed, new, revived, abandoned), each with a transfer score for Bengaluru |
| Step-by-step guides | 67, each with the steps, who acts, indicative cost in rupees (scaled to each ward), upkeep, rules, downsides and money downsides |
| Traditional practices | 27 (kere cascades, kalyanis, kattas, madakas, suranga, monsoon paddy storage, courtyards and more) |
| Try it | Every guide with cost figures can be tried for a home, a street, a ward or the whole city, showing cost and effect |
| Current projects | 24 Bengaluru projects with status, cost, concerns and sources |
| Budgets | 2026-27 by function for all five city corporations; BBMP budget against actual spending |
| Methods | 288 models and methods catalogued by topic, including ideas taken from CLEWs, the WEF Nexus Tool, MuSIASEM and DAPP (adaptive pathways) |

## Repository layout

| Folder | What is in it |
|---|---|
| `site/` | The website: plain HTML, CSS and JavaScript, no build step. `site/js/config.js` holds topics, colours, map layers and other settings; `site/js/models.js` holds the simulators; `site/js/pathway.js` is the browser twin of the 2050 model; `site/js/explain.js` holds the "How this model works" texts; `site/data/` is generated. See `docs/WEBSITE.md` to change it. |
| `engine/` | Python models (water, waste, traffic, dogs, household, budget) and add-ons (power, flood, leakage, groundwater, bus access, adoption, uncertainty, weather), the 2050 pathway (`pathway.py`), food (`food.py`) and the nexus links (`nexus.py`), plus the issue briefs. |
| `authoring/` | Schemas and dated batches of records; each batch is one reviewable change. |
| `registry/`, `cities/bengaluru/` | The built library: cases, methods, sources, guides, practices, projects, parameters and budgets. |
| `tools/build_site.py` | Turns the library and models into `site/data/*.json`. |
| `tests/` | Python tests and a check that the website's simulators match the Python models. |
| `docs/` | Models and data (`MODELS_AND_DATA.md`), course sources (`COURSE_SOURCES.md`), website guide (`WEBSITE.md`), roadmap and manuscript outline. |
| `data_raw/` | Raw source files are not stored here; `data_raw/MANIFEST.md` lists them. |

## Run it locally
```
pip install -r requirements.txt
python3 citytwin.py validate && python3 -m pytest -q tests && node tests/test_site_models.mjs
python3 citytwin.py sensitivity && python3 citytwin.py briefs && python3 tools/build_site.py
cd site && python3 -m http.server 8000        # open http://localhost:8000
```
The website runs on the project's own small models. Larger open-source engines (for example PyPSA for the grid, SWMM for storm drains, OSMnx for roads) can be added later for street- and pipe-level detail; see `docs/ROADMAP.md`. Rebuilding the library from scratch (`python3 citytwin.py build`) needs the raw files in `data_raw/MANIFEST.md`; the committed library works without them.

## Publishing the website
**Settings → Pages → Source: GitHub Actions.** The workflow in `.github/workflows/pages.yml` publishes the `site/` folder on every push to `main` that changes `site/`. If a publish fails, re-run it from the Actions tab ("Publish website" → Run workflow).

Optional map keys go in `site/js/config.js`: `CARTO_KEY` removes the CARTO watermark on the basemap; `TRAFFIC_KEY` (TomTom) turns on live traffic. These keys are visible to visitors, so restrict them to the site's domain in the provider's dashboard.

## Licences and disclaimer
Copyright © 2026 Lipika Mallikarjuna.

- **Code:** GNU Affero General Public License v3 or later (`LICENSE`, `NOTICE`). Anyone may use, study, change and share it, but changed versions, including ones run as a website, must stay open under the same licence and keep the copyright notice. The licence includes a disclaimer of warranty and a limitation of liability.
- **Written content:** CC BY-SA 4.0 (`LICENSE-CONTENT.md`): credit "Lipika Mallikarjuna, Bengaluru Nexus Model" and share adaptations alike.
- Releases up to v1.0.0 were published under Apache-2.0 and CC BY 4.0.
- Third-party data keeps its own licence (`DATA_LICENSES.md`). This is a research simulator, not advice; see `DISCLAIMER.md`. Ward maps © DataMeet (CC BY-SA); bus data from Vonter/bmtc-gtfs.
- **Safety, privacy and conduct:** not for emergencies or real-time decisions (`DISCLAIMER.md`); no cookies or trackers, and choices stay in your browser (`PRIVACY.md`); report security problems privately (`SECURITY.md`); contributors follow `CODE_OF_CONDUCT.md`.


## Used it? Please let me know

Using this in a class, project, report, article or decision? Please [tell me how](https://github.com/lipikamallikarjuna/FEW-NexusModelBengaluru/issues/new?template=7_i_used_this.yml). It takes a minute, helps show the project is useful, and guides what to improve. If you publish something that uses it, please cite it as below.

## How to cite

Mallikarjuna, L. (2026). *Bengaluru Nexus Model: an open, multi-scale simulator of Bengaluru's food, energy and water nexus* [Software]. Zenodo. https://doi.org/10.5281/zenodo.24698519

This DOI covers all versions and always opens the latest; each release also has its own DOI on Zenodo (v1.0.0: 10.5281/zenodo.24698520), for citing the exact version used.

See also [`CITATION.cff`](CITATION.cff) (GitHub shows a "Cite this repository" button). Author ORCID: [0009-0002-4468-6895](https://orcid.org/0009-0002-4468-6895).

## More detail

See [`docs/PROJECT_GUIDE.md`](docs/PROJECT_GUIDE.md): what exists, how the models work, how to run and test it, the weekly data jobs, map keys and what comes next.
