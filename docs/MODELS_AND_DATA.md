# Models and data

Every topic uses the type of mathematical model that suits it. The Python versions live in `engine/`. The website versions in `site/js/models.js` use the same equations, and `tests/test_site_models.mjs` checks that the two agree.

## Models used on the website

Every model on the website has a "How this model works" button that explains it in plain words (`site/js/explain.js`).


| Topic | Model type | What it computes | Code |
|---|---|---|---|
| Water | Stock-and-flow **mass balance**: a deterministic difference equation, one step per year | Demand = people × litres per person × (1 − savings). Supply = Cauvery water × (1 − losses) + treated wastewater reused + rainwater harvested. The rest is pumped from the ground; pumping above the safe yield counts as overdraft. Pumping energy = volume × kWh/m³. | `engine/modules/water.py` |
| Waste and landfills | Mass balance plus the **IPCC 2006 first-order decay (FOD)** model | Waste generated is sorted, processed or landfilled. Landfill methane comes from the degradable carbon that decays each year at rate *k*. Old dumps shrink with biomining. | `engine/modules/waste.py` |
| Traffic | **BPR volume–delay function**, t = t₀(1 + α(v/c)⁴), from the US Bureau of Public Roads | Rush-hour speed from vehicles against road capacity. Mode shift to bus and metro and road pricing remove trips. Demand above capacity is reported as suppressed. | `engine/modules/traffic.py` |
| Street dogs | **Population dynamics**: a discrete-time birth–death model with density dependence (logistic carrying capacity) and a sterilised compartment | Births = b × fertile dogs × (1 − N/K). Deaths = d × N. Inflow comes from abandoned pets. Bites follow dog numbers and vaccination. | `engine/modules/dogs.py` |
| Flooding | **Rational method**, Q = C·i·A, with an intensity–duration–frequency (IDF) curve | Peak storm flow in each valley against drain capacity. A screening check, not a drain-network model. | `engine/adapters/flood.py` |
| Flooding, K&C valley | **Routed network**: four sub-catchments as linear reservoirs, drains capped at capacity with street ponding, four lakes in series (level-pool routing with spill), 5-minute steps; also written as an EPA SWMM 5 input (`write_kc_swmm_inp`, not yet run in SWMM) | Where a storm overflows first, how high lakes rise, what sponge measures, bigger drains and lowered lakes do. Areas from IISc, CSE, Citizen Matters; drain and outlet capacities are placeholders. | `engine/adapters/flood.py` |
| Household and personal footprint | **Emission-factor (life-cycle) accounting** | kg CO₂e from food, electricity, travel and waste, using factors for India (CEA grid factor and published food factors). | `engine/modules/household.py` |
| Rooftop solar, rainwater, ward estimates | Engineering **rules of thumb** | Solar: kW × kWh per kW per day. Rain: roof area × annual rainfall × runoff coefficient. Ward water, waste and dogs: people × per-person rates. | `site/js/models.js` |
| Road safety calculator | **Nilsson power model** | Deaths change with roughly the fourth power of average speed. | `site/js/pages/topic.js` |
| Cases from elsewhere | **Weighted similarity (multi-criteria) score** | "Fit for Bengaluru" = similarity of 10 context variables × readiness × outcome weight × evidence weight. | `engine/transfer.py` |
| How sure we are | **Variance-based global sensitivity analysis (Sobol indices)**: Saltelli sampling with Jansen estimators (SALib method) | The share of the spread in each result that each input explains. | `engine/adapters/uncertainty.py` |
| 2050 pathway | **Linked scenario model** (yearly steps, strategies phased in linearly to 2040) with **Monte Carlo** likely ranges (300 runs, 10th–90th percentile) | Water gap, groundwater over-pumping, food water and land, electricity, carbon per person, under business as usual and eight strategies | `engine/pathway.py`, `site/js/pathway.js` |
| Farms around the city | **Pump energy** kWh/m³ = 9.81 × head / (3600 × efficiency); **alternate wetting and drying** factors on rice water and methane; solar-pump and agrivoltaic output | Farm electricity and water, rice carbon, solar MW | `engine/nexus.py` |
| Bioenergy | **Energy balance** of biogas against compost (IPCC 2006 compost and digester emission factors; GWP 27 for methane, 273 for nitrous oxide); sewage treated = min(0.8 × water used, plant capacity); dairy dung biogas | Bio-CNG, sludge electricity, avoided LPG and carbon | `engine/nexus.py` |
| Drought stress test | **Stress test** (one bad year: groundwater recharge × 0.51, rainwater × 0.7, Cauvery held) | Over-pumping in a drought year, today and in 2050 | `engine/pathway.py` |
| Who pays | **Affordability ratio** | Water bill as a share of spending, tanker against piped, low-income household | `engine/nexus.py` → `water_bill` |
| Each strategy on its own | **One-at-a-time scorecard** | What each strategy changes alone by 2050 | `engine/pathway.py` → `scorecard()` |
| How long each step holds | **Dynamic adaptive policy pathways (DAPP)**: the "sell-by" year when a step stops meeting its goal | Sell-by years for water and carbon, normal and drought years | `engine/pathway.py` → `adaptive()` |
| Cleaner grid | **Scenario on the grid emission factor**: today's factor to the CEA 2029-30 projection (0.477 kg/kWh, to verify) by 2030, then held | 2050 carbon with and without a cleaner grid; electric vehicles recounted | `engine/pathway.py` → `grid_at()` |
| Your commute | **Travel-time index**: your speed = distance ÷ time, against TomTom and traffic-police averages | Hours a year in traffic and lost to it, carbon by mode | `site/js/pages/topic.js` → `commuteCalc()` |
| Potholes | Reported counts side by side (no model; the city's data is not published) | The backlog, repairs claimed, ward roads against main roads | `site/js/pages/topic.js` → `potholesView()` |
| Groundwater under the city | **Steady 2D finite-difference aquifer** (41 × 41 grid, fixed edge level); the browser uses the grid's shape numbers worked out in Python, since the model is linear | Water-table drop in the middle and on average, or the yearly fall when it cannot settle | `engine/adapters/groundwater.py`, `site/js/models.js` → `groundwater()` |
| Who each strategy reaches | **Distributional reach** by spending fifth from household survey microdata | Share of people in each fifth whose home has what a 2050 strategy works through (piped water, city garbage pickup, own house, sheet roof); richest-minus-poorest gap; gaps under 8 points read as even | `engine/nexus.py` → `who_gains()`, `site/js/models.js` → `whoGains`, `tools/nss76_water.py` |
| Water bills by spending group | **Affordability ratio** over the 12 spending groups of the household survey (urban Karnataka) | The same water as a share of spending: piped, tanker, tanker in a drought | `engine/nexus.py` → `water_bills_by_group()`, `site/js/models.js` |
| Ward food-energy-water ledger | **Urban metabolism, scaled down**: the city's 2026 figures × the ward's share of people, plus household averages and roof rain | A day's water, pumping power, home power, gas, food, farm water and waste in each ward | `site/js/models.js` → `wardLedger()` |
| Ward plans | **Unit-cost scaling** | Cost = unit cost × quantity in the ward (homes, km of road, roof area, tonnes of waste, dogs). | `site/js/plan.js` |

| Uncertainty ranges on every simulator chart | **Monte Carlo simulation** (120 seeded draws; every uncertain input varied uniformly across its tested range; choices held fixed) | The shaded likely range (10th–90th percentile) around each line | `site/js/links.js` → `bands()` |
| Linked city | **Coupled modules**: one population path drives water, waste and traffic; EV charging and water pumping add to the power peak | Water, waste, speed, evening MW added, CO₂ saved by EVs | `engine/links.py`, `site/js/links.js` |
| Checked against the past | **Hindcasting** (run from an earlier year with what was known then, compare with records) | Dogs 2019→2023, Cauvery draw after Stage V, waste generation, rush-hour speed | `engine/calibration.py` → `site/data/calibration.json` |

## Checks against the past (calibration)

| Check | Model | Recorded | Result |
|---|---|---|---|
| Street dogs in 2023, starting from the 2019 count | 278,627 (72.1% neutered) | 279,335 (71.85% neutered) | matches |
| Cauvery water drawn after Stage V | 2,225 MLD | about 2,275 MLD | matches; Stage V uptake was set to full use from this check |
| Waste made per day | 5,740 t/day (2026) | 4,300–6,000 t/day in reports | matches the range |
| Rush-hour speed | 18.0 km/h, slowing about 1.5 km/h a year | 13.9 (TomTom) to 18.2 (traffic police) km/h, about 1 km/h slower each year | matches the level; slows a little faster than recorded |

Still to check, once data are available: groundwater levels and pumping, pipe losses over time, bus ridership, power demand.

## Models in the code that are not yet on the website

| Model | Type | Used for |
|---|---|---|
| Power dispatch | **Linear programming** (least-cost dispatch over 24 hours, HiGHS solver; PyPSA when installed) | Which plants run, curtailment, unserved energy, CO₂ |
| Energy–water–land planning | **Linear programming** (CLEWs-style capacity expansion; OSeMOSYS export) | Rooftop vs ground solar, coal water use, land use |
| Groundwater | **Finite-difference** solution of the 2-D steady-state aquifer equation (MODFLOW/FloPy when installed) | Drawdown from pumping and recharge |
| Pipe leakage | **FAVAD** power law, L₁ = L₀(P₁/P₀)^N | Leak reduction from pressure management |
| Adoption of practices | **Bass diffusion** model and **agent-based** model (Mesa when installed; networkx otherwise) | How fast households take up a practice, by income group |
| Robustness | **Latin hypercube** scenarios with regret and satisficing (EMA Workbench when installed) | Choices that work across many futures |
| Combined scenario | **Coupled modules**: waste → dogs (less street food lowers carrying capacity) | The "Combine" page |

The tools that are not used: Markov chains, machine-learning forecasts and black-box AI models. Every equation is open and short enough to check by hand.

## Data

| Data | Source | Year | Used for |
|---|---|---|---|
| Ward boundaries (198), population, SC/ST, area | DataMeet (CC BY-SA), Census of India | 2012 map, 2011 Census | Ward pages, ward maps |
| Bus stops (4,655) and trips per day | BMTC timetable via Vonter/bmtc-gtfs | 2026 | Bus access, busiest-stops layer |
| Corporation budgets (5 corporations) | GBA budget books via OpenCity | 2026-27 | Money sections, ward budget share |
| BBMP budget against actual spending | BBMP budget tables | 2023-24 | Spending credibility |
| Street dogs by zone | BBMP / WVS / ICAR-NIVEDI survey | 2023 (and 2019) | Animals |
| Household spending by group | NSS Household Consumption Expenditure Survey | 2023-24 | Food, underserved, footprint |
| Water source, tenure, house and roof type, garbage pickup by spending fifth | NSS 76th round unit data (Schedule 1.2), urban Karnataka and Bengaluru Urban | 2018 | Water, underserved, 2050 (who each strategy reaches) |
| Milking herd and milk per animal, Karnataka | Basic Animal Husbandry Statistics 2025 (DAHD) | 2024-25 | Dairy herd and dung biogas in the 2050 pathway |
| Water tariff (domestic slabs, sewerage and meter charges; apartments) | BWSSB ready reckoner (April 2025) and notification (September 2025) | 2025 | Water bills by spending group, cost of water in the 2050 pathway |
| Power supply snapshot | Karnataka SLDC | 28 Nov 2026 | Energy |
| Rainfall by district | IMD | 2026 post-monsoon | Weather |
| Flood-prone spots (211, with coordinates) | BBMP storm-water drain department | 2020 | Flood layer, ward flood counts |
| Landfills and waste plants | News reports (TNM, Deccan Herald); approximate locations | 2024–26 | Waste layer |
| Accident black spots | Bengaluru Traffic Police via Deccan Herald (6 of 64 named) | 2023–25 | Road-safety layer |
| Crime, crimes against women, cybercrime | City police and NCRB, via news reports | 2021–25 | Crime and women's safety trends |
| Road accidents | Bengaluru Traffic Police via news reports | 2022–25 | Road-safety trends |
| Grid emission factor | Central Electricity Authority (CO₂ database v22) | 2025 | Footprints, solar |
| Water facts (losses, Cauvery supply, reuse, rainwater-harvesting compliance) | BWSSB via news reports; CGWB | 2024–26 | Water |
| Weather forecast | Open-Meteo (CC BY 4.0) | live | Weather page |
| Cases, guides, traditional practices, methods | Literature, course lectures and reports; each record lists its sources | – | Every topic |

How solid the inputs are: of 137 simulator inputs, 45 come from data (27 sourced, 18 derived), 32 are reasoned assumptions and 60 are still placeholders. Each topic's "How sure we are" section shows which ones matter most.

## Open data refreshed every week

`tools/fetch_open_data.py` runs on GitHub Actions every Monday (`.github/workflows/open-data.yml`) and can be run by hand. It uses only the Python standard library. It saves summaries in `cities/bengaluru/data/open/` and `site/data/open.json`; the website republishes automatically afterwards.

| Source | What we take | Where it shows | Caveat |
|---|---|---|---|
| OpenStreetMap (Overpass API) | Per ward: km of road, km of footpath, streetlights, bus stops and shelters, public toilets, parks and park area | Ward page card; map shading for roads, women's safety, underserved, trees and traffic | Counts only what volunteers have mapped; streetlights and toilets are under-mapped |
| Open-Meteo air quality (Copernicus CAMS) | Monthly PM2.5, PM10, NO2 since Aug 2022; days over WHO and Indian limits | Trends on traffic, trees, weather and underserved pages; city page | Model estimate on a ~40 km grid, not ground monitors |
| NASA POWER | Yearly temperature, rain and sunshine since 1991 | Weather and power/buildings pages | Satellite and model estimate on a ~50 km grid |

Planned next: WorldPop population per ward, satellite tree cover and land-surface heat (Sentinel-2/Landsat).

## Health and environment figures

Each topic now has a "Health and the environment" row beside its money figures (greenhouse gas share, air pollution share, lake quality, harm near landfills). Sources: BCAP 2023 summary, Guttikunda et al. 2019 (Atmospheric Pollution Research), KSPCB lake monitoring 2025, CEA CO2 Baseline Database v20, and reporting on Mavallipura and Mandur. See `authoring/batches/b2026_11_29d_pollution_carbon.py`.
