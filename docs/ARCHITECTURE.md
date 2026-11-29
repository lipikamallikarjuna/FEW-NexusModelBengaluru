# City simulator backend: architecture

The backend is plain data and a small Python engine, so another city can fork it by changing one folder.

## Layers

| Layer | Where | What it holds |
|---|---|---|
| Schemas | `schema/*.schema.json` | JSON Schema 2020-12 for topic, method, case, evidence, city, parameter and budget line |
| Global registries | `registry/` | 23 topics, 233 methods, 185 cases, evidence, the capability vocabulary. Shared by every city |
| City configuration | `cities/<city>/` | context profile, capabilities (present / partial / absent / unknown), module parameters with source status |
| Engine | `engine/` | registry loader and validator, transferability scoring, scenario modules, scenario runner |
| Authoring | `authoring/` | Python files you edit; `build.py` writes the JSON. The JSON is generated, so don't edit it by hand |

## The three ideas the paper rests on

1. **Cases record their outcome, and failure counts.** Every case has a status: worked, mixed, failed, ongoing, new, revived or abandoned. It also has an evidence grade, from RCT down to news report, and a verification flag. Failed or abandoned cases from contexts like the target city come back as warnings.

2. **Transferability is a score you can audit.** Promise = 100 × similarity × (0.5 + 0.5 × readiness) × outcome weight × evidence weight.
   - Similarity compares ten context variables. Weights depend on the kind of intervention and the topic: regulation leans on governance capacity, traditional practice on climate.
   - Readiness is the share of a case's preconditions the city already has.
   - All weights sit at the top of `engine/transfer.py`, so they can be argued with and recalibrated. The planned test is to back-cast transfers that already happened, such as BRT spreading from Curitiba to Bogotá to Ahmedabad.

3. **Cases drive runnable models.** A case can carry levers, such as Indore's 90% segregation. Borrowing a case sets those levers in the city's modules. By default the change is scaled by the case's transfer factor, so an effect seen elsewhere doesn't arrive whole. Turning discounting off (`discount=False`) shows how much the scaling matters.

## Modules (`engine/modules/`)

| Module | Method(s) | Main outputs | Calibration |
|---|---|---|---|
| water | urban water balance, IWA audit | supply gap, groundwater overdraft, pumping energy | 2026 gap 448 MLD vs ~500 reported |
| waste | material flow, IPCC first-order decay, biomining | landfilled t/day, legacy stock, landfill CH₄ | placeholders: needs city corporation data |
| traffic | BPR volume-delay | peak speed, suppressed peak trips | α fitted to the observed peak speed (placeholder 18 km/h) |
| dogs | birth-death model with sterilisation | population, bites, rabies threshold (70% vaccination) | birth rate set so the baseline is roughly stable |

Coupling: when less waste reaches streets and dumps, dog carrying capacity falls. The 50% food-from-waste share is an assumption.

To add a module, write a file with `ID`, `METHODS`, `REQUIRES` and `run(p, years)`. Then register it in `engine/modules/__init__.py` and add its parameters to the city.

## Adding things

- **A case:** add a `C(...)` line in `authoring/cases.py`, give the place a context row in `authoring/contexts.py` if it's new, then run `python3 run_demo.py`. Validation flags unknown topics, unknown capabilities and levers that point at a missing parameter.
- **A method:** add an `M(...)` line in `authoring/methods.py`.
- **A new city:** copy `authoring/bengaluru.py`, set its context, capabilities and parameters, and add it to `build.py`.

## People to city (household module)

`engine/modules/household.py` turns a resident's month into kg CO₂e by domain: food, electricity, cooking, water, travel, clothing and waste. It uses the factor table and the household parameters.

- **Practices:** each is a list of parameter changes with a cost class and needs such as money, space, home ownership or safe streets.
- **Feasibility:** each need reduces the share of each income segment for whom the practice is realistic.
- **City link:** `city_levers()` turns adoption shares into levers for the water, waste and traffic modules. A household choice therefore shows up as MLD, landfill tonnes, methane and even dog numbers, through the waste-to-food link.
- **Who carries the footprint:** `segments()` reports each income segment's share of the household footprint.
- **Adoption over time:** the Bass diffusion model.

## Budget module

`engine/modules/budget.py`:
- allocation by primary topic for any body and year;
- comparison across bodies;
- budget credibility (estimate vs actual variance);
- `needs()`, which sets rough costs of named needs (legacy waste biomining, one round of dog sterilisation) against the matching allocation.

The city is now five corporations under the GBA, so `body` is a first-class field.

## Answers (`engine/ask.py`)

A question is matched to topics and intents (personal, failed, budget, traditional, data). The answer is assembled only from records:
- the city's own track record;
- the most transferable cases, with missing preconditions;
- warnings from similar failures;
- topic-specific methods;
- budget figures;
- personal actions with feasibility;
- data gaps, and sources.

No text is generated beyond what the registry holds. A language-model front end could phrase it, but should not add facts.

## Growth and provenance

| Layer | Where | Who edits |
|---|---|---|
| Core registries | `authoring/*.py` → `registry/*.json` | Authors, via build |
| Research batches | `authoring/batches/b<date>_<label>.py` | One file per literature batch, tagged `batch` |
| Contributions | `contrib/inbox` → `registry/contrib/`, `cities/<city>/contrib_*.json` | Anyone, via `ingest` (validated, logged) |
| Log | `CHANGELOG.jsonl`, `registry/VERSION`, parameter `history` | Automatic |
| Frontend snapshot | `dist/bundle.json` | `export` |

## Adapters to open-source models (`engine/adapters/`)

There is one interface per model. The real package runs when it's installed (`requirements-models.txt`); otherwise a reduced-form fallback runs, and each result names its engine.

| Adapter | Real engine | Fallback (runs now) | Feeds |
|---|---|---|---|
| power | PyPSA | 24-hour LP dispatch with storage (scipy HiGHS) | unserved energy, curtailment, CO₂ |
| clews | OSeMOSYS via otoole (CSV writer included) | Least-cost LP with water, land and carbon price | energy-water-land trade-offs |
| flood | SWMM via pyswmm (.inp writer included) | Rational method with time-of-concentration scaling | overflow ratio by valley |
| leakage | EPANET via WNTR | FAVAD pressure-leakage | water `nrw_pct` lever |
| groundwater | MODFLOW 6 via FloPy (model builder included) | 2D finite-difference steady state, with a dewatering check | drawdown, implied decline |
| access | OSMnx + GTFS | Haversine × circuity from stops | share within walking distance |
| abm | Mesa | Threshold adoption on a small-world network (networkx) | adoption paths for `city_levers()` |
| sensitivity | SALib | Saltelli/Jansen Sobol indices | which parameters matter |
| robustness | EMA Workbench | Latin hypercube, regret, satisficing | which policy holds up across futures |

## Not built yet

- **Budget:** the other four corporations and the GBA; line items (the PDF layout needs table extraction).
- **Power module:** the 24-hour Karnataka dispatch from the v0.1 site still has to be ported.
- **Food, heat and flood modules.**
- **Uncertainty:** Monte Carlo over each parameter's low–high range.
- **Inter-coder reliability** for the context codes.
- **The frontend.**
