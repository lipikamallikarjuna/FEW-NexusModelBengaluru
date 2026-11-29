# FEW-NexusSimulatorModelBengaluru

**A simulator for Bengaluru's food, energy and water nexus and the problems around it.** It covers waste, traffic, roads, street animals, underserved communities, trees and heat, buildings, weather and the city budget. For each problem it shows:
- what is happening;
- what the city is doing now;
- what has worked or failed elsewhere;
- step-by-step solutions;
- traditional practices;
- what-if simulators.

It works from the whole city down to a constituency, a ward, a bus stop and a single home.

**Website:** https://lipikamallikarjuna.github.io/FEW-NexusModelBengaluru/ (live once GitHub Pages is switched on)

This is a simulator, not an official forecast. Numbers link to their sources; anything marked *to verify* is still being checked. **Anyone can suggest changes** through the [issue forms](../../issues/new/choose): a case, a better step in a guide, a traditional practice, a project update, a data source or a correction. Suggestions are reviewed and added in regular updates.

Started as a Cornell FEW Nexus course project; hosted for Namma Kuteera, Bengaluru.

## What is inside

| | |
|---|---|
| Topics | 13: water (supply, wastewater, rainwater harvesting, quality), flooding, food and farms, energy, traffic, roads, waste, street animals, underserved communities, trees and heat, buildings, weather, budget |
| Levels | City, 28 assembly constituencies, 198 wards (2012 map), 4,655 bus stops, households |
| Simulators | Water balance, waste and landfill methane, traffic speed, street-dog population, flood screening, household footprint, rooftop solar, rainwater harvesting, ward-level water, waste and dog estimates, and a combined scenario |
| Cases | 208 from around the world (worked, failed, mixed, new, revived, abandoned), each with a transfer score for Bengaluru |
| Step-by-step guides | 31, each with what to use, the steps, who acts, cost, upkeep, rules and downsides |
| Traditional practices | 27 (kere cascades, kalyanis, kattas, madakas, suranga, monsoon paddy storage, courtyards and more) |
| Current projects | 21 Bengaluru projects with status, cost, concerns and sources |
| Budgets | 2026-27 by function for all five city corporations; BBMP budget against actual spending |
| Methods | 268 models and methods catalogued by topic |

## Repository layout

| Folder | What is in it |
|---|---|
| `site/` | The website: plain HTML, CSS and JavaScript, no build step. `site/js/models.js` holds the simulators. `site/data/` is generated. |
| `engine/` | Python models (water, waste, traffic, dogs, household, budget) and add-ons (power, flood, leakage, groundwater, bus access, adoption, uncertainty, weather), plus the issue briefs. |
| `authoring/` | Schemas and dated batches of records; each batch is one reviewable change. |
| `registry/`, `cities/bengaluru/` | The built library: cases, methods, sources, guides, practices, projects, parameters and budgets. |
| `tools/build_site.py` | Turns the library and models into `site/data/*.json`. |
| `tests/` | Python tests and a check that the website's simulators match the Python models. |
| `docs/` | Sources, architecture, roadmap and manuscript outline. |
| `data_raw/` | Raw source files are not stored here; `data_raw/MANIFEST.md` lists them. |

## Run it locally
```
pip install -r requirements.txt
python3 citytwin.py validate && python3 -m pytest -q tests && node tests/test_site_models.mjs
python3 citytwin.py sensitivity && python3 citytwin.py briefs && python3 tools/build_site.py
cd site && python3 -m http.server 8000        # open http://localhost:8000
```
Optional full model engines (PyPSA, SWMM, WNTR, FloPy, OSMnx, Mesa, SALib, EMA Workbench): `pip install -r requirements-models.txt`. Rebuilding the library from scratch (`python3 citytwin.py build`) needs the raw files in `data_raw/MANIFEST.md`; the committed library works without them.

## Publishing the website
**Settings → Pages → Source: GitHub Actions.** The workflow in `.github/workflows/pages.yml` publishes the `site/` folder on every push to `main`.

## Licences
Code: MIT (`LICENSE`). Third-party data keeps its own licence (`DATA_LICENSES.md`). Ward maps © DataMeet (CC BY-SA); bus data from Vonter/bmtc-gtfs.
