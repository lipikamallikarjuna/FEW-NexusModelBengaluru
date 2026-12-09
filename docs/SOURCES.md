# Source map for the 27 November 2026 batch

All 41 sources are in `registry/evidence.json` with `batch = 2026-11-27-nexus-literature`. Key points there are paraphrased. Peer-reviewed papers are flagged; grey literature is kept as leads, not as evidence of outcomes.

## Peer-reviewed: use as evidence

| Source | What it gives the simulator |
|---|---|
| Nisal et al. 2022, PLoS ONE (GGSM) | Compartment food web plus price-setting economy; policy levers solved by optimal control; Fisher information as an objective. Seven global models added as methods. |
| Shah 2023, Cambridge Prisms: Water | Groundwater sub-economy typology; 16 country cases (Iran, Saudi Arabia, Mexico, China, Bangladesh, Indian states), many of them failures; the "realpolitik" critique |
| D'Odorico et al. 2018, Reviews of Geophysics | Virtual water; a quarter of food lost or wasted; demand-side water savings of 10–24% |
| Leck et al. 2015, Geography Compass | Why nexus agendas stall: politics and institutions. Supports coding preconditions |
| Wicaksono et al. 2017, Water Policy | Model gaps (feedback, optimisation, visualisation) that the simulator addresses |
| Shahbaz et al. 2022, IJERPH | 35 household practices; who adopts them. Basis of the practice library |
| Vetter et al. 2017; Green et al. 2018 | Indian farm-gate food emission factors; diet-pattern totals for checking |
| Poore & Nemecek 2018, Science | Life-cycle food factors (values still to load) |
| Finley & Seiber 2014 | Background only |

## Books and chapters
Brouwer (ed.) 2022 handbook; Farah & Ibrahim 2022 (law); Salam et al. 2017 (AGU Monograph 229); Campana & Lawford 2022 (renewables, agrivoltaics, floating PV).

## Grey literature: leads only
FAO, IWMI, Future Earth, the EU WEFE pages, Cornell WRI, the Webber group, UMD and the Water Footprint Calculator are organisations, and each points to reports worth fetching. The WEF 2025 op-ed, Ecosystem Marketplace 2014 and JPI Urban Europe are useful leads, but each claim needs its primary source. Treat AIMultiple, AspenTech, SUMAS, DoSomething and Green Habitat as promotional; only their methods or leads carry over. The IRJMETS review (Pal 2023) is a low-tier venue, so cite the original model authors instead.

## Data documents
- **North corporation budget 2026-27:** function totals are exact and reconcile to ₹4,341.2 crore.
- **Janaagraha's BBMP 2025-26 analysis:** function shares, budget variance and the 98-lakh-tonne legacy waste figure, which is now a sourced parameter.
- **CEA v20:** grid factor 0.727 t/MWh (2023-24); superseded by **CEA v22:** 0.675 t/MWh (2025-26).
- **India GHG Program 2015:** scooter factor.
- **WRAP:** clothing life extension.
- **IPCC 2006:** LPG factor.

## Lessons for the manuscript from these sources
1. **GGSM's peer review** called its headline result obvious (more consumption depletes resources) and asked for numbers and policy recommendations. Our paper should lead with specific, testable outputs: transfer scores, warnings, and budget against need, not general conclusions.
2. **Shah and Leck et al.** both say nexus work ignores politics and institutions. Coding preconditions, capabilities and failures is a direct answer to that critique, so say so explicitly.
3. **Wicaksono et al.** list feedback, optimisation and visualisation as gaps. The simulator has the first, has the second catalogued (`to_couple`), and the frontend will supply the third.


## Batch 2026-11-27d (documents shared in the evening)

**Primary data loaded**
- Five corporation budgets: four by function, West by category.
- BBMP budget tables with actuals.
- 2023 dog survey, zone level.
- BMTC GTFS (2026) and DataMeet ward maps.
- CMP 2020 final report.

**Findings**
1. **Budget credibility by function (BBMP, 2023-24, actual vs estimate):**

   | Function | Actual vs estimate |
   |---|---|
   | Total | −21% |
   | Public works | −14% |
   | Solid waste | −24% |
   | Public health (general) | −31% |
   | Public education | −48% |
   | Social welfare | −81% |
   | Horticulture | +65% |

   Welfare allocations are announced but mostly not spent, while works spending holds up.
2. **Public works dominates** every 2026-27 corporation budget: 50% (East) to 61% (Central) of function-wise payments. Urban forestry gets 0.1-0.6%.
3. **Transit access** (2026 stops; ward populations from the 2001 Census, used as shares; straight-line distance):

   | Within 500 m of | Share of residents |
   |---|---|
   | Any bus stop | 91% |
   | A stop with 100+ trips a day | 73% |
   | A stop with 300+ trips a day | 61% |

   Ward coverage is weakly lower where the SC/ST share is higher (r ≈ −0.2). Peripheral wards are worst: Mallasandra, Varthuru, Ramamurthy Nagar and Horamavu.
4. **CMP 2020 (base year 2015):** public transport carried 48% of motorised peak-hour trips. Under business as usual this falls to 36% by 2031. The CAG audit shows BMTC ridership already falling between 2017 and 2020.



## Batch 2026-11-28 (power, household, factors)

**All five corporations by function (2026-27 estimates):**

| Corporation | Total (₹ crore) | Public works | Waste | Greening | Welfare/education |
|---|---|---|---|---|---|
| West | 4,733 | 69% | 11% | 2.0% | 5.4% |
| North | 4,341 | 56% | 12% | 2.2% | 7.2% |
| East | 3,890 | 50% | 11% | 1.6% | 6.4% |
| South | 3,826 | 53% | 12% | 1.9% | 7.3% |
| Central | 3,427 | 61% | 10% | 2.2% | 5.8% |

The GBA's own budget is ₹1,768 crore. It is separate from the corporations and is mostly grants, loans and contributions.

**Factor changes:**
- Grid factor 0.727 → 0.675 kg CO₂/kWh (CEA v22, 2025-26, Table S: adjusted for cross-border transfers). The 0.678 used until 7 Dec 2026 was v22's figure *not* adjusted for transfers. The value lives in `authoring/grid_factor.py`.
- Motorcycle, car, bus and auto factors replaced with India GHG Program values; the auto factor assumes 1.5 passengers.
- The metro factor is still a placeholder; it needs BMRCL traction energy.

**Income segments (HCES 2023-24, urban Karnataka):** the bottom 30% spend 0.50× the average (₹8,076), the middle 50% 0.94×, and the top 20% 1.91×. These replace the earlier placeholders.

**Power snapshot:** at 07:48 on 28 Nov 2026 the state drew 15,381 MW, 49% of it from central stations. BESCOM was 47% of ESCOM load.

**Rainfall:** from 1 Oct to 27 Nov 2026, 25 of Karnataka's 31 districts were deficient or large deficient (IMD).

**Metro audit:** CAG Report No. 7 of 2026 is confirmed from CAG's press release. The Smart Cities, JJM and Yettinahole figures are leads until checked in the report PDFs.
