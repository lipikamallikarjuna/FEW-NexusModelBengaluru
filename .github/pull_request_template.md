## What this changes
<!-- one or two lines -->

## Checklist
- [ ] New records are in a new file under `authoring/batches/` (one batch per contribution), or in `contrib/inbox/`
- [ ] Every number has a source; AI-generated text is not used as a source
- [ ] New records start as `to_verify` unless checked against a primary source
- [ ] `python3 citytwin.py build && python3 citytwin.py validate` shows 0 problems
- [ ] `python3 -m pytest -q tests` passes
- [ ] No personal details of private individuals
