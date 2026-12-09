# Contributing to the Bengaluru city simulator

The simulator is a public place for sustainable solutions: what is wrong, what Bengaluru is doing, what worked or failed elsewhere, how to do it step by step, and who can act. It grows from suggestions.

## Ways to contribute (no coding needed)
Open an issue and pick a template:
- **Suggest a solution or case:** something that worked, failed or is new, anywhere in the world.
- **Improve a step-by-step guide:** fix steps, costs, downsides or the rules that apply.
- **Add a traditional or local practice:** for example kattas, kalyanis, courtyard houses or millet diets.
- **Update a current Bengaluru project:** status, cost, dates or concerns, with a source.
- **Share a data source:** budgets, censuses, maps or reports.
- **Report an error.**
- **Tell us you used it:** in a class, project, report, article or decision (the "I used this" form).

A maintainer turns accepted suggestions into records. Each record says who suggested it, unless you ask to stay anonymous.

## Rules for everything in the simulator
1. **Every number needs a source.** Official documents and peer-reviewed papers come first, then reports and news. Summaries without the original document are leads, not sources: link the original.
2. **New entries start as `to_verify`.** They become `verified` once checked against a primary or strong secondary source.
3. **Show downsides.** Every solution lists its risks and who might lose out.
4. **Mind who can act.** Household actions show how feasible they are for lower-, middle- and higher-income households. Don't present a privileged option as the default.
5. **Stay neutral on people.** Elected representatives and officials appear only in their public role, with sourced facts. Private individuals do not appear.
6. **Respect licences.** Say where data came from and under what licence.

## For people who code
```
pip install -r requirements.txt             # core
pip install -r requirements-models.txt      # optional: real PyPSA, SWMM, WNTR, FloPy, OSMnx, Mesa, SALib, EMA Workbench
python3 citytwin.py build && python3 citytwin.py validate
python3 -m pytest -q tests
python3 citytwin.py sensitivity && python3 citytwin.py briefs
```
- **Adding records:** put a new file in `authoring/batches/` named `bYYYY_MM_DD_topic.py`. It may define:
  - `EVIDENCE`, `CASES`, `METHODS`, `PROJECTS`, `PLAYBOOKS`, `TRADITIONS`, `PRACTICES`, `FACTORS`, `BUDGET_LINES` or `NEW_PARAMETERS`;
  - `PARAM_UPDATES`, `FACTOR_UPDATES`, `CASE_UPDATES` or `METHOD_UPDATES`, which keep history.
- **Schemas:** they live in `schema/`. Validation must show 0 problems.
- **Pull requests:** fill in the checklist in the template.

## Licence of contributions
By contributing you agree that your contribution is released under the project's licences: code under AGPL-3.0-or-later and written content under CC BY-SA 4.0 (see `NOTICE`). You keep the copyright in your own contribution and are credited in the history.

## Review
Maintainers check sources and the licence, then merge. Records that turn out wrong are corrected with a note in `CHANGELOG.jsonl`, not silently deleted.

## Conduct and privacy
Please follow the [code of conduct](CODE_OF_CONDUCT.md). Issues are public: do not include personal information about yourself or others ([privacy](PRIVACY.md)). Report security problems privately ([security](SECURITY.md)).
