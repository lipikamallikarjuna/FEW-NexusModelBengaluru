# FEW-NexusSimulatorModelBengaluru: an open city twin for Bengaluru

**Website:** once GitHub Pages is on, it lives at `https://lipikamallikarjuna.github.io/FEW-NexusModelBengaluru/`. It covers:
- the problems in Bengaluru;
- what the city is doing now;
- what worked or failed elsewhere;
- step-by-step solutions;
- traditional practices;
- simulators at city, constituency, ward, bus-stop and household level.

**Status:** a working draft for review. Anything marked "to verify" is not yet checked against a primary source. Started as a Cornell FEW Nexus course project; hosted for Namma Kuteera.

## Repository layout
| Folder | What is in it |
|---|---|
| `site/` | The website: plain HTML, CSS and JavaScript, no build step. `site/js/models.js` holds the simulators, the same equations as the Python models, checked by `tests/test_site_models.mjs`. `site/data/` is generated. |
| `engine/` | Python models (water, waste, traffic, dogs, household, budget) and adapters (power, flood, leakage, groundwater, access, agent-based, uncertainty, weather), plus the issue briefs. |
| `authoring/` | Schemas, base registries and dated research batches, each a reviewable change. |
| `registry/`, `cities/bengaluru/` | Built registry: cases, methods, evidence, playbooks, traditions, projects, parameters and budgets. |
| `tools/build_site.py` | Turns the registry and models into `site/data/*.json`. |
| `tests/` | Python tests (pytest) and the JavaScript model check (node). |
| `docs/` | Sources, roadmap, manuscript outline, architecture and what data is still needed. |
| `data_raw/` | Raw files are not in git; see `data_raw/MANIFEST.md`. |

## Run it
```
pip install -r requirements.txt
python3 citytwin.py validate && python3 -m pytest -q tests && node tests/test_site_models.mjs
python3 citytwin.py sensitivity && python3 citytwin.py briefs && python3 tools/build_site.py
cd site && python3 -m http.server 8000      # then open http://localhost:8000
```
Rebuilding the registry from scratch (`python3 citytwin.py build`) needs the raw files listed in `data_raw/MANIFEST.md`. The committed registry works without them.

## Contribute
Use the issue templates (suggest a case, improve a guide, add a traditional practice, update a project, share data, report an error) or open a pull request. See `CONTRIBUTING.md`. Code is MIT; data licences are in `DATA_LICENSES.md`.

---

# citytwin: Bengaluru backend (v0.8, working draft, not published)

A reusable, growing backend for a city sustainability twin. Bengaluru is the first city.

| Part | Now |
|---|---|
| Topics | 23 (22 city systems plus **personal and household action**) |
| Methods and models | 268 in 18 families, including global FEW models (GGSM, World3, HANDY, IMAGE …) |
| Cases | 208 worldwide: worked 92, mixed 56, failed 24, new 15, ongoing 12, revived 6, abandoned 3 (46 verified) |
| Sources | 139 (16 peer-reviewed), plus 194 unverified AI-generated reading leads in `registry/leads.json` |
| Personal practices | 31: diet, energy, water, waste, travel, thrift and civic, each with cost, needs and who can realistically do it |
| Footprint factors | 25 (Indian farm-gate food, CEA grid 0.727 kg/kWh, LPG, transport, clothing) |
| Budget | 2026-27 by function for all five corporations (₹20,217 crore) plus the GBA's own ₹1,768 crore; BBMP line items for 2016-17, 2019-20 and 2020-21; BBMP by function for 2022-23 and 2023-24 (actuals), 2023-24, 2024-25 and 2025-26 (estimates); budget-versus-actual by function for 2023-24 |
| Household | HCES 2023-24 Karnataka urban: spending fractiles, category breakdown, cereal quantities; income segments derived from them. Grid factor CEA v22 (0.678 kg/kWh, 2025-26); India GHG Program vehicle factors; OWID global food footprints as an alternative set |
| Power | SLDC snapshot (28 Nov 2026) with ESCOM split; KPTCL grid procedures |
| Current projects | 21 Bengaluru projects (water, drains, metro, tunnel roads, signals, waste-to-energy, biogas, solar, animals, trees, canteens), each with status, cost, concerns, sources and an as-of date |
| Solution guides | 31 step-by-step playbooks (what to use, steps, who, cost, upkeep, rules, downsides): rainwater harvesting, STP reuse, leakage, water testing, sponge streets, segregation, biogas, waste-to-energy, bus priority, signals, complete streets, urban forest, heat, green buildings, wildlife crossings, solar, dogs, cattle, canteens, early warning, ward budgets and more |
| Traditional practices | 27, from kere cascades, kalyanis, kattas, madakas, suranga and Mangaluru's monsoon paddy to courtyards, windcatchers, qanats, subak and Japan's paddy-field dams, each with how it works, why it declined, modern use and cautions |
| Weather | `engine/adapters/weather.py`: Open-Meteo forecast, IMD-threshold alerts linked to playbooks (runs where network is available) |
| Transit access | Ward-level share of residents within 500 m of a bus stop (all stops, and frequent stops), from the 2026 BMTC GTFS and DataMeet ward maps |
| Models that run | water balance, waste and landfill methane, traffic (BPR), street dogs (calibrated to the 2019 and 2023 censuses), household footprint and adoption, budget against need |
| Open-source model adapters | PyPSA, OSeMOSYS/CLEWs, SWMM, EPANET/WNTR, MODFLOW/FloPy, OSMnx+GTFS, Mesa, SALib, EMA Workbench; fallbacks run until the packages are installed |

## Run

```
python3 citytwin.py build        # JSON from authoring files (core + every batch in authoring/batches/)
python3 citytwin.py validate     # schemas and cross-references
python3 citytwin.py ask "what can I do about water?"
python3 citytwin.py demo         # outputs/*.csv and outputs/example_answers.md
python3 citytwin.py ingest       # add contributions from contrib/inbox (see contrib/README.md)
python3 citytwin.py export       # dist/bundle.json, everything a frontend needs in one file
python3 citytwin.py coverage
python3 citytwin.py models       # real engine or fallback, per adapter
python3 -m pytest -q tests       # 44 checks
```

Needs Python 3.10+: `pip install -r requirements.txt`. For the real model engines: `pip install -r requirements-models.txt`.

## Issue briefs (the dashboard's core)
Thirteen issues: water (supply, wastewater, rainwater harvesting, quality), flooding, food, power, roads, waste, poverty, stray and free-roaming animals, traffic, trees and heat, buildings and large projects, weather, and budget.

`python3 citytwin.py sensitivity` then `python3 citytwin.py briefs` writes one brief per issue (water, flooding, food, power, roads, waste, poverty, dogs, traffic, budget). Each brief covers:
- the issue, with Bengaluru data;
- what is spent now, against what was actually spent;
- what worked and what failed elsewhere;
- solutions by who can act;
- a suggested package tested in the twin;
- how sure we are, separating facts to find out from choices to make.

Output: `cities/bengaluru/briefs/*.json` for the frontend, and `dist/briefs.md` to read.

## Contributing
See `CONTRIBUTING.md`. GitHub issue templates in `.github/` let anyone suggest a case, improve a guide, add a traditional practice, update a project, share data or report an error. Plans for animal law and the representatives layer are in `docs/ROADMAP.md`.

## Working outside this chat
- **Your computer:** unzip, open a terminal in the folder, then run `python3 -m venv .venv`, activate it, and `pip install -r requirements.txt -r requirements-models.txt`. Then `python3 citytwin.py models` should show REAL for each engine.
- **GitHub repository (recommended):** create a private repo, push this folder, and keep large PDFs out of git (`.gitignore` already excludes them). Store PDFs in OneDrive or Zenodo with a manifest. Then open it in GitHub Codespaces or with Claude Code, where package installs work.

## How it grows

- **Research batches:** each batch of literature is one file in `authoring/batches/` and carries a `batch` tag. This round's is `b2026_11_27_nexus_literature.py`.
- **Contributions:** CSV or JSON files go into `contrib/inbox/` and are checked against the schemas and existing records. Accepted ones are merged and logged in `CHANGELOG.jsonl`, and `registry/VERSION` is bumped. Observations update parameters and keep their history.
- **New city:** copy `authoring/bengaluru.py`; the global registries are shared.

## Honesty flags

- **Cases:** 152 of 185 are still `to_verify`.
- **Context codes:** these are one coder's judgement.
- **Capabilities:** Bengaluru's are assumptions.
- **Parameters:** 102 of 134 are placeholders or assumptions; 17 are sourced and 15 derived. `ask` reports this with each answer.
- **Adapter fallbacks are screening models:** the CLEWs fallback is a single-period LP, and the flood fallback applies the rational method to whole valleys. Use the real engines for anything published.
- **Food factors:** farm-gate values × an assumed 1.25 uplift until the Poore & Nemecek life-cycle values are loaded.
- **Income segments and feasibility:** footprint multipliers and the feasibility shares are placeholders. They show the shape of the privilege argument, not measured values.
- **Thin coverage:** topic-specific methods are below 20 for wastewater, flooding, roads, air, heat, nutrition, urban farming, poverty, housing, health, dogs, governance, traditional knowledge and household action. Transport, heat, nutrition, urban farming, finance and roads have no recorded failures.

Docs:
- `docs/NOVELTY.md`: the publication argument.
- `docs/ARCHITECTURE.md`: how the parts fit.
- `docs/SOURCES.md`: this batch's source map and lessons for the paper.
- `docs/RESOURCES_TO_GET.md`: what to collect next, which models to add, and where Hugging Face helps.
- `docs/WHAT_I_NEED.md`: the download checklist and the one setting to change.
