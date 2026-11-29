# What is new, and what it can be published as

## The gap

Three bodies of work exist, and none joins the other two:

| What exists | What it does well | What it leaves out |
|---|---|---|
| **City case libraries** (C40 Case Study Library, C40 Good Practice Guides, OECD toolkits) | Hundreds of curated city solutions | Mostly successes; climate-centred; no failures; no link to models; no way to judge fit with *your* city |
| **Urban digital twins** | 3D/sensor models of infrastructure | Mostly single-domain and technical; social issues (poverty, informal work, animals, budgets) largely absent, as recent reviews note |
| **Policy-transfer research** | Theory of why policies travel or fail | Mostly qualitative; no reusable scoring of context fit |

## The contribution: an open "what worked where" scenario simulator

1. **A knowledge graph that records outcomes honestly.** Every intervention case carries an outcome status: *worked, mixed, failed, ongoing, new, revived*. Failures and abandoned practices are first-class data, and so are traditional practices brought back (lake cascades, community wells).
2. **Transparent transferability scoring.** Each case records the context it worked or failed in (income, climate, density, governance capacity, informality, fiscal capacity, water stress, and more). The engine scores how similar that context is to the target city. It also flags which preconditions are missing, which turns a qualitative step into an explainable number.
3. **Cases linked to runnable models.** A case changes the parameters of an executable module, such as reuse share, segregation rate, sterilisation coverage or congestion charge. So "what if Bengaluru did what Indore did with waste" runs, rather than just being read.
4. **Many urban systems in one city.** Water, waste and landfills, energy, traffic, roads, food, local farms, poverty, health, stray animals, heat, housing, budget and traditional knowledge. They share indicators and cross-links: waste ↔ energy, traffic ↔ air ↔ health, budget ↔ every outcome.
5. **A methods library mapped to topics.** It covers 20–30 established methods per topic, spanning engineering, ecological, economic, financial, social and philosophical/ethical frameworks, so users can pick and compare analytical lenses.
6. **City-agnostic and forkable.** Bengaluru is the first city configuration. Another city needs only a new `cities/<name>/` folder; the registries and engine are shared.

## Papers this can support

| Paper | Type | Possible venues (check scope) |
|---|---|---|
| The schema, registries and transferability method | Data descriptor or methods paper | *Scientific Data*; *Environmental Modelling & Software*; *Data & Policy* |
| The software | Software paper | *Journal of Open Source Software* (needs a public repo and tests) |
| Bengaluru application: which global practices fit, and what they would change | Research article | *npj Urban Sustainability*; *Sustainable Cities and Society*; *Cities*; *Environment and Urbanization* |
| Failures and revivals: what the record shows | Review or perspective | *Global Environmental Change*; *World Development* |

## What reviewers will test

- **Coding reliability:** two people should code the same case to the same outcome status and context values. Report inter-coder agreement, for example Cohen's kappa.
- **Validation of transferability scores:** do high scores predict success in known transfers? Backtest on documented transfers (for example, bus rapid transit from Curitiba and Bogotá to other cities).
- **Evidence grading:** every case is linked to a source, with an evidence grade (randomised trial, quasi-experimental, before–after, descriptive, news).
- **Transparency:** an open repository with a DOI, versioned data and a methods statement.


## Added in v0.3

- **Person-to-city coupling.** Household practices, with their costs and the barriers that differ by income, feed the city models. This makes "what can I do?" answerable in city units (MLD, tonnes, peak speed), and it shows that responsibility scales with consumption. We found no urban simulator that does this.
- **Budget against need.** Line budgets are tagged to the same topics as the cases and models, so the simulator can put a model's needs next to what the city actually allocates.
- **Answerable with provenance.** Every answer lists its records, its sources (flagged peer-reviewed or not) and the share of placeholder parameters behind it.
- **A living registry.** Research batches and validated contributions carry versions, a changelog and parameter histories. This suits a data paper (Scientific Data) or a software paper (JOSS) that can be updated.
- **Responding to the literature's critiques.** Leck et al. (2015) and Shah (2023) both say nexus work ignores politics and institutions; GGSM's reviewers asked for concrete numbers and policy recommendations. Coded preconditions, failures and the transfer score respond to both.
