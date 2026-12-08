# Roadmap

## Done in v0.9 (29 Nov 2026)
- Warm theme with soft colours for each topic; visual-first pages in plain words; money in rupees.
- City map with switchable layers: flood-prone spots, landfills and waste plants, busiest bus stops, black spots (crime by area awaits open data).
- New topics: crime, women's safety and road safety.
- Ward plans: what each ward needs most, options with costs scaled to the ward, combined issues, a total compared with the ward's share of the budget, and a shareable link.
- "Try this here" for cases, a diagram of Singapore's four taps, tech and apps per topic, laws per topic, trend comparison, site search with a glossary, and an individual ("You") level.

## Earlier (v0.8)
- 13 issue briefs. Each covers:
  - the issue in Bengaluru;
  - spending against actual spending;
  - current projects;
  - what worked and failed elsewhere;
  - who can act;
  - step-by-step solutions;
  - traditional practices;
  - a solution package tested in the simulator;
  - how sure we are.
- Registries: cases, methods, evidence, projects, playbooks, traditions, household practices, factors and budgets.

## Next: going public
- [ ] **Repository:** create it (owner decides the name and organisation), push, and turn on Issues and Discussions. The issue templates are in `.github/`.
- [ ] **Licences:** done (8 Dec 2026): AGPL-3.0-or-later for code, CC BY-SA 4.0 for written content, © Lipika Mallikarjuna (v1.0.0 was Apache-2.0 / CC BY 4.0). DataMeet ward maps are CC BY-SA, which may require share-alike for derived ward data. OWID and Open-Meteo are CC BY.
- [ ] **Frontend:** one codebase reading `dist/bundle.json`, with briefs, maps, the household calculator and live weather.

## Done (29 Nov 2026, later)
- Course lectures and debates read and added (see `COURSE_SOURCES.md`): 17 new guides, 13 cases, readiness check for electrification, green ammonia, sewage energy and nutrients, fair tariffs and more.
- "Try it" at home, street, ward and city level for every guide with figures; map shading for every topic ("data needed" where missing); optional live-traffic layer (TomTom key); Models and data page.

## Next round: course material and "big transitions" (remaining)
- **Lectures and debates:** go through every lecture, debate and reading from the course. Add each example, method, invention and number to the right topic, with its source. Examples: ammonia and fertiliser recovered from wastewater, alternative resources, biofuels, One Health, irrigation, water reuse and healthy diets.
- **Readiness checks for big transitions:** for electrification (EVs, electric buses, electric cooking), water reuse, waste-to-energy and others, ask:
  - Can the grid or network handle it, for example extra evening-peak load on BESCOM substations?
  - How much infrastructure exists versus how much is needed, for example charging stations?
  - What does it cost, and how far along is Bengaluru now?
- **More per field:** carbon-cutting measures, sustainable and cruelty-free products, agriculture inventions, campus projects, and more cases that worked elsewhere.
- **Animals:** humane catching and handling, cruelty reporting, and enforcement of each law.

## Done: a stronger backbone (29 Nov 2026)
- Uncertainty bands on every simulator chart (Monte Carlo over each input's tested range).
- Checks against the past for dogs, Cauvery supply, waste and traffic speed; Stage V uptake calibrated.
- Linked city model: population drives water, waste and traffic; EV charging and water pumping add to the power peak.

## Next: backbone
- Ward-level versions of the models as ward data arrive; checks for groundwater, pipe losses, bus ridership and power demand.
- Keep adding models and methods: every new guide gets cost and effect figures so it works in "Try it"; every new model gets a Python version, a website version and a test that they match.

## Later: larger simulation engines (optional)
The site runs on the project's own small models. These open-source engines can add street- and pipe-level detail. They would run on GitHub's servers, with only their results published. Each result is labelled real data, partly real or illustrative.
- **OSMnx (roads):** OpenStreetMap roads, junctions and footpaths. The data exists and is free.
- **PyPSA (power grid):** substations and lines from OpenStreetMap, plus SLDC load data.
- **SWMM (storm drains):** a first step is done: the Koramangala–Challaghatta valley is modelled as four drains and four lakes, and the same network is written as a SWMM input (`engine/adapters/flood.py`, `write_kc_swmm_inp`; not yet run through SWMM). Next: drain sizes from the city's storm-water master plan (via OpenCity or an RTI request), terrain from SRTM or Cartosat, KSNDMC rain-gauge storms to check it, then the Hebbal and Vrishabhavathi valleys.
- **WNTR (water pipes):** BWSSB's pipe map, via an RTI request or a research partnership.
- **FloPy (groundwater):** Central Ground Water Board well levels, plus residents' borewell readings.
- **Mesa (individual households or animals):** synthetic households built from Census and HCES figures.
- **SALib and EMA Workbench:** testing assumptions and many futures (SALib is already used).

## Phase: animal law and enforcement
- **Laws and rules:**
  - Prevention of Cruelty to Animals Act 1960;
  - Animal Birth Control Rules 2023;
  - Karnataka Cattle Trespass Act 1966;
  - Karnataka Prevention of Slaughter and Preservation of Cattle Act 2020;
  - Wildlife (Protection) Act 1972;
  - the Supreme Court orders of 2025-26 (In Re: City Hounded by Strays).
- **For each rule:** what it requires, who enforces it, the penalties, and how well it is enforced in Bengaluru. Draw on sources such as RTI replies, court affidavits and pound records.
- **Other animals:** cattle, donkeys, horses and monkeys, plus pet shops and breeding, and wildlife at the city edge (elephants around Bannerghatta, leopards).

## Phase: who is responsible (representatives and officials)
Purpose: link each place and issue to the people and bodies responsible, so residents know whom to ask.
- **Bodies:** the GBA, the five corporations, BWSSB, BESCOM, BMTC, BMRCL, BDA and traffic police, with their responsibilities by issue (already partly in `projects.agency`).
- **Elected representatives:** MLAs (28 assembly constituencies in the city area), MPs, and corporators once corporation councils are elected. Public-role data only:
  - constituency and wards;
  - attendance and questions asked in the Assembly;
  - local area development fund use;
  - declared assets and criminal cases from election affidavits (ADR/MyNeta);
  - salary and allowances set by law.
- **Workers:** pourakarmikas, water and sewer workers, and Indira Canteen staff. This covers wages, contract status, safety and regularisation. Workers appear in aggregate only.
- **Principles:**
  - sourced facts only;
  - no composite "performance scores" without a published method;
  - a right of reply for corrections;
  - no private individuals.

## Phase: manuscript
- Framing A (solutions paper) or B (paper about the simulator itself); see `MANUSCRIPT_OUTLINE.md`.
- Before submission: a second coder rates the context codes, a practitioner reviews the playbooks, and someone outside the project checks the facts.
