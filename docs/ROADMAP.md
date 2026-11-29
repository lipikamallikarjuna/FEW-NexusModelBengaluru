# Roadmap

## Now (v0.8)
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
- [ ] **Licences:** choose one for the code (for example MIT or Apache-2.0) and one for the data. DataMeet ward maps are CC BY-SA, which may require share-alike for derived ward data. OWID and Open-Meteo are CC BY.
- [ ] **Frontend:** one codebase reading `dist/bundle.json`, with briefs, maps, the household calculator and live weather.
- [ ] **Namma Kuteera:** decide how the simulator sits inside it (a section, a linked site or a shared repo).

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
