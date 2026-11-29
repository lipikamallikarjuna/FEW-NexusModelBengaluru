# Adding to the simulator

1. Copy a template from `templates/`, rename it `<entity>__<your-label>.csv` (keep the double underscore), fill rows, and put it in `inbox/`.
2. Add the source first (`evidence__...csv`); other rows cite it by `id` in `evidence_ids` or `source`.
3. Run `python3 citytwin.py ingest --contributor "your name"` (add `--dry-run` to check without changing anything).
4. Read the report. Accepted rows join the registry; rejected rows and the reasons are in `rejected/`.

Every accepted change is logged in `CHANGELOG.jsonl`, and `registry/VERSION` goes up by one minor version per run.
An `observations__` row updates a parameter value, marks it `sourced` and keeps the old value in its history.
Fields that take several values use `;` between them. Practice effects are `parameter:op:value` with op = set, add or scale.
