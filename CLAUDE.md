# Notes for Claude Code

Read `docs/PROJECT_GUIDE.md` first: what the project is, where everything lives, how to run it and what is open.

## Must-follow rules
- Commit as the repository owner only (Lipika Mallikarjuna, her GitHub no-reply email). Do **not** add `Co-Authored-By`, `Claude-Session` or any AI attribution lines to commits or PRs. Never write her personal email anywhere.
- The OneDrive course folder (`GlobalFSWnexus/Global-Few-Lectures`) is read-only: never modify it without explicit permission.
- No invented numbers: every figure needs a source in the library or a status of assumption / to verify / screening estimate.
- Keep the site readable for a layperson: visual first, plain words, key numbers kept; add technical terms to `GLOSSARY` in `site/js/config.js`.
- Secrets (`OPENAQ_KEY`, `HF_TOKEN`) live only in GitHub Actions secrets.
- Kannada translation is the last task.

## Before every push
```bash
python3 citytwin.py build && python3 citytwin.py validate && python3 citytwin.py briefs && python3 tools/build_site.py
python3 -m pytest -q && node tests/test_site_models.mjs
```
Then look at the changed pages locally (`cd site && python3 -m http.server 8765`).
