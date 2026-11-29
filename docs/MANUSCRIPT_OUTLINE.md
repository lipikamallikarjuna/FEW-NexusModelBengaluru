# Manuscript: two possible framings (to decide)

Both use the same twin. They differ in what the paper claims as its contribution.

## A. Solutions paper: "What would work for Bengaluru, tested in a data-driven simulator"
The contribution is the recommendations. The simulator is the method that grounds them.
1. **Introduction:** Bengaluru's linked water, food, energy, waste and mobility problems; why one-off fixes fail.
2. **Data and simulator:**
   - city data (budgets, census, GTFS, HCES, audits);
   - the case registry and transfer scoring;
   - the models and their limits.
3. **Results by issue:** the ten briefs in `dist/briefs.md`. Each covers:
   - the problem;
   - current spending and how much of it is actually spent;
   - what worked and failed elsewhere;
   - a suggested package tested in the simulator;
   - who can act, including households by income group.
4. **Cross-cutting findings:**
   - budgets announced but not spent (social welfare −81%);
   - public works dominance;
   - periphery and SC/ST access gaps;
   - levers that serve several issues at once (segregation feeds waste and dogs; reuse feeds water and lakes).
5. **Uncertainty:** the sensitivity ranking, separating facts we need from choices the city can make.
6. **Discussion:** transferability, governance preconditions, privilege-aware household action, limits.

## B. Methods/tool paper: "An open, evidence-traceable city sustainability simulator"
The contribution is the simulator itself. Bengaluru is the demonstration.
1. Gap: dashboards show data but not solutions; twins model physics but ignore governance and transferability.
2. Design:
   - registries (cases, methods, evidence, factors);
   - context similarity and transfer scoring;
   - the model adapters, with open-source engines and fallbacks;
   - provenance rules, so every number carries a status and a source.
3. Demonstration on Bengaluru: the briefs as worked examples.
4. Validation:
   - dog model against the 2019 and 2023 censuses;
   - budget totals against the budget books;
   - access results against the GTFS;
   - transfer scores against known outcomes (to do).
5. Reuse for other cities (contexts and presets).

A could cite B as a later paper, or the reverse. Whichever comes first, the course's own requirements decide the scope.
