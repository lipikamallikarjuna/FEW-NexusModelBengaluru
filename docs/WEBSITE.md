# Changing the website

The website is plain HTML, CSS and JavaScript in `site/`, with no build step. Open `site/index.html` through any local web server (`cd site && python3 -m http.server 8000`).

## Where things live

| To change | Edit |
|---|---|
| Topic names, colours, icons, one-line descriptions, the headline numbers on each topic | `site/js/config.js` → `TOPICS` |
| Which issues are suggested together on ward pages | `config.js` → `COMBOS` |
| "Try this here" settings for cases from other cities | `config.js` → `CASE_TRY` |
| Tech, apps and tools per topic | `config.js` → `TECH` |
| Laws and rules per topic | `config.js` → `LAWS` |
| "How it works elsewhere" diagrams | `config.js` → `DIAGRAMS` |
| Plain-language word explanations (tooltips and search) | `config.js` → `GLOSSARY` |
| Plain-language description of each simulator | `config.js` → `MODEL_EXPLAIN` |
| Simulator sliders and results | `config.js` → `SIMS`; equations in `site/js/models.js` (must match `engine/` — run `node tests/test_site_models.mjs`) |
| City map layers | `site/js/citymap.js` → `LAYERS` (each has a label, colour, legend and a `draw()` function) |
| Ward costs and plan rules | `site/js/plan.js`; unit costs are in each guide's `plan` in `authoring/batches/` |
| Colours and layout | `site/css/style.css` (light and dark themes at the top) |
| Pages | `site/js/pages/*.js`; addresses are matched in `site/js/app.js` → `PAGES` |

## Adding a topic

1. Add the topic to `authoring/topics.py` and an issue to `engine/briefs.py` → `ISSUES` (same id as on the site).
2. Add evidence, cases, guides and projects in a new dated batch in `authoring/batches/`.
3. Rebuild: `python3 citytwin.py build && python3 citytwin.py validate && python3 citytwin.py briefs && python3 tools/build_site.py`.
4. Add the topic to `TOPICS` in `site/js/config.js` with a soft `tint` (background) and darker `ink` (text and lines), an icon in `ICONS`, and its headline numbers with source ids.

## Libraries

- **Leaflet 1.9.4** (`site/vendor/leaflet/`, BSD-2-Clause) for the city map. The basemap is CARTO's light or dark tiles from OpenStreetMap data, loaded from the internet by visitors' browsers.
- Charts and the ward map are small hand-written SVG functions (`site/js/charts.js`, `site/js/map.js`), so there is nothing else to install.

## Rules for content

- Plain words; numbers carry a source; anything not yet checked is marked *to verify*.
- Money in rupees (₹, lakh and crore).
- Colours are soft and paired with text or icons, so nothing depends on colour alone.
