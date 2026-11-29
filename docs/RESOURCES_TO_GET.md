# What to collect next, in order

Each item says what it unlocks in the twin. The download checklist is in `docs/WHAT_I_NEED.md`.

## 1. Documents that turn placeholders into data (highest value)

| # | Document | Where | Unlocks |
|---|---|---|---|
| 1 | 2026-27 budget books of the other four corporations (Central, South, East, West) and the Greater Bengaluru Authority | Each corporation's website / GBA | Whole-city budget by topic (only North is in so far) |
| 2 | BBMP budget books 2019-20 to 2025-26 **with actuals**, as Excel if possible | BBMP site, OpenCity.in, cityfinance.in | Budget credibility over time; line items (the PDF layout scrambles them) |
| 3 | BWSSB annual report, tariff order and billing by category | BWSSB, KERC-style tariff orders | Non-revenue water, domestic share of demand, energy per m³ |
| 4 | BESCOM tariff petition / ARR to KERC | kerc.karnataka.gov.in | Household electricity by slab; Gruha Jyothi cost |
| 5 | CGWB Bengaluru Urban groundwater resource assessment (latest) and KGWA notifications | cgwb.gov.in, India-WRIS | Safe groundwater yield, stage of extraction |
| 6 | Solid waste: SWM bye-laws 2020, BSWML reports, legacy-dump tenders with Rs/t rates | BSWML / corporations | Waste per person, segregation, biomining cost (now a placeholder) |
| 7 | 2023 street-dog census and ABC programme reports | BBMP Animal Husbandry | Dog numbers, sterilised share, cost per dog |
| 8 | Comprehensive Mobility Plan 2020 (DULT), BMTC and BMRCL ridership, BMTC GTFS | DULT, OpenCity | Mode shares, trip lengths, bus and metro emission factors |
| 9 | Bengaluru Climate Action and Resilience Plan (2023) | BBMP / WRI India | City emissions inventory to check the household totals against |
| 10 | MoSPI Household Consumption Expenditure Survey 2023-24 (Karnataka urban, by MPCE class) | mospi.gov.in | Food basket and income segments in the household model |
| 11 | NFHS-5 Bengaluru Urban district fact sheet | rchiips.org/nfhs | Nutrition indicators, household size |
| 12 | CAG audit reports on BBMP (storm drains, SWM, lakes) | cag.gov.in | Documented failures, which the registry is short of |
| 13 | Revised Master Plan 2041 draft, lake inventories (KTCDA) | BDA, KTCDA | Land use, lake area |
| 14 | Our World in Data CSV of Poore & Nemecek food footprints; India GHG Program transport factor table; CEA CO₂ database v22 | URLs in `registry/evidence.json` | Life-cycle food factors, car/auto/bus factors, current grid factor |

## 2. Papers to fetch (grow the evidence base and the failure record)

- Shah & Rai (2021) and IWMI's solar.iwmi.org studies of SKY. Also Varshney et al. (2026), already cited.
- FAO SOLAW21 groundwater governance report (2023) and the JRC WEFE–SDG position paper.
- Daher et al. (2017) seven-question guideline and Shinde (2017) tool review, both in Salam et al., AGU Monograph 229.
- Evaluations behind the weak-grade cases: Indore and Ambikapur (Swachh Survekshan, CSE), SWaCH, Hasiru Dala, Jaipur ABC (Reece & Chawla), Mission Rabies Goa, Ahmedabad Heat Action Plan (Hess et al.).
- **Failures, deliberately.** Search for "evaluation", "audit" and "lessons" on smart-city projects, waste-to-energy plants, BRTS closures and slum resettlement. Transport and heat have no recorded failures yet.
- India diet studies: the EAT-Lancet India analysis and ICMR-NIN 2024 dietary guidelines (for diet optimisation constraints).

## 3. Models and computational tools worth adding (all open-source)

| Need | Tool | Why |
|---|---|---|
| Power system | PyPSA (PyPSA-India) | Replace the 24-hour dispatch sketch with a real model |
| Energy-water-land | OSeMOSYS / CLEWs | Standard nexus model family; reviewers know it |
| Flooding | EPA SWMM via PySWMM, plus a DEM (Cartosat/SRTM) | Storm-drain and lake overflow scenarios |
| Water networks | EPANET via WNTR | Leakage and pressure management (NRW) |
| Groundwater | MODFLOW via FloPy | Replace the bucket aquifer |
| Mobility | OSMnx + BMTC GTFS (r5py or UrbanAccess) | Accessibility and bus-network analysis |
| Agents | Mesa | Household adoption and dog-population agent models |
| System dynamics | PySD | Run Vensim-style models such as World3 or GGSM-like compartments |
| Uncertainty | SALib (Sobol), EMA Workbench (robust decision making) | The global sensitivity and robustness a journal will ask for |
| Optimisation | Pyomo or pymoo; scipy linprog | Optimal control and diet optimisation (already listed as `to_couple`) |
| Remote sensing | Google Earth Engine (Landsat LST, Sentinel-2, Dynamic World), GHSL, WorldPop | Heat islands, lake area, built-up growth by ward |

GGSM itself has data on Zenodo (record 6331602); ask the authors (Diwekar, Shastri at IIT Bombay) for code. That's a natural collaboration lead.

## 4. Hugging Face models and public repositories

Use whatever helps: language models, OCR, translation, embeddings, remote-sensing models. The only rule is provenance: numbers extracted or estimated by a model enter as `to_verify` with their source document until checked.

Useful now:
- **Kannada budget books:** AI4Bharat IndicTrans2 for translation; Tesseract (Kannada) or a document-OCR model for scans; Table Transformer, camelot or pdfplumber for tables. camelot and pdfplumber are already installed here.
- **Semantic search over the registry:** a multilingual embedding model (e5 or BGE family) behind `engine/ask.py`.
- **Language models:** draft case summaries from papers (as `to_verify`), extract numbers from reports and phrase `ask` answers. A model can phrase the record-built answer, but every fact must trace to a record.
- **Remote sensing:** NASA-IBM Prithvi foundation models for flood extent and land cover. Use Google Earth Engine for heat islands and lake area.

Public repositories: OpenCity.in, cityfinance.in, India-WRIS, data.gov.in, the IPCC Emission Factor Database, Our World in Data, the C40 Knowledge Hub, and GitHub topics `digital-twin`, `urban-modelling`, `water-energy-food-nexus`.

## 5. How the student can strengthen the work most

1. **Recode contexts with a second person.** Ten variables for 120 places; report Cohen's kappa. This is the single biggest reviewer test.
2. **Verify ten cases a week.** Move them from `to_verify` to `verified` with a source id, starting with Bengaluru's own 27 cases.
3. **Collect failures:** aim for one failed or abandoned case for every three that worked.
4. **Backtest the transfer score.** Code known transfers (BRT Curitiba → Bogotá → Ahmedabad; ABC Jaipur → other cities) and check whether the score predicts the outcomes.
5. **Talk to people:** BWSSB, a ward committee, Hasiru Dala, a lake trust, an ABC NGO. Interviews turn capability guesses into evidence and give the paper its local voice.
