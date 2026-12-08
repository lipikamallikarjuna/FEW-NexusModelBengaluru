# Raw data (not in the repository)

The repository holds code, the built registry and the website. The raw source files below were used to build them and are kept out of git.
To rebuild the registry from scratch, place them at these paths. Sources are listed in `docs/SOURCES.md` and in each evidence record.

| Path | Size |
|---|---|
| `data_raw/budgets/bbmp_budget_tables_2024_25.xlsx` | 222 KB |
| `data_raw/budgets/bbmp_budget_tables_2025_26.xlsx` | 421 KB |
| `data_raw/budgets/bbmp_line_items/bbmp_budget_2016_17.csv` | 226 KB |
| `data_raw/budgets/bbmp_line_items/bbmp_budget_2019_20.csv` | 225 KB |
| `data_raw/budgets/bbmp_line_items/bbmp_budget_2020_21.csv` | 236 KB |
| `data_raw/budgets/bccc_2026_27.xlsx` | 49 KB |
| `data_raw/budgets/bncc_2026_27.txt` | 366 KB |
| `data_raw/budgets/bncc_lines_raw.json` | 42 KB |
| `data_raw/budgets/bwcc_2026_27.xlsx` | 57 KB |
| `data_raw/budgets/bwcc_financial_position_2026_27.csv` | 1 KB |
| `data_raw/docs/ai_generated_paper_leads.json` | 37 KB |
| `data_raw/dogs/dog_census_2023_zones.csv` | 1 KB |
| `data_raw/energy/cea_co2_baseline_v22.xlsx` | 986 KB |
| `data_raw/food/owid_ghg_per_kg_food.csv` | 1 KB |
| `data_raw/food/owid_readme.md` | 6 KB |
| `data_raw/gtfs/bmtc_2015_gtfs.zip` | 296 KB |
| `data_raw/gtfs/bmtc_2026/aggregated.csv` | 229 KB |
| `data_raw/gtfs/bmtc_2026/aggregated.geojson` | 12,327 KB |
| `data_raw/gtfs/bmtc_2026/bmtc.zip` | 165 KB |
| `data_raw/gtfs/bmtc_2026/routes.csv` | 22,143 KB |
| `data_raw/gtfs/bmtc_2026/routes.geojson` | 28,910 KB |
| `data_raw/gtfs/bmtc_2026/stops.csv` | 433 KB |
| `data_raw/gtfs/bmtc_2026/stops.geojson` | 13,145 KB |
| `data_raw/gtfs/ward_access_results.json` | 129 KB |
| `data_raw/household/hces_2023_24_karnataka_mpce.xlsx` | 18 KB |
| `data_raw/wards/README_datameet.md` | 1 KB |
| `data_raw/wards/bbmp_wards_2012_census2011.geojson` | 1,837 KB |
| `data_raw/wards/bbmp_wards_2022.geojson` | 2,054 KB |
| `data_raw/nss76/CSV_DSHH_76.zip` (NSS 76th round Schedule 1.2 unit data; `python3 tools/nss76_water.py`) | 16,240 KB |
| `data_raw/nss76/NSS_76_sch_1.2.pdf` | 213 KB |

## Restored on 7 Dec 2026
The full build (`citytwin.py build` and `tools/build_site.py`) was re-run on this date and reproduced the published registry and site data exactly. Where each file came from:
- `wards/*.geojson`, `wards/README_datameet.md`: DataMeet, https://github.com/datameet/Municipal_Spatial_Data (`Bangalore/BBMP_oldWards.geojson` is the 2012 map, `Bangalore/BBMP.geojson` the 2022 map).
- `budgets/bbmp_budget_tables_2024_25.xlsx`, `budgets/bbmp_budget_tables_2025_26.xlsx`: OpenCity, BBMP budget book tables (sheet "Table 5").
- `budgets/bccc_2026_27.xlsx`, `budgets/bwcc_2026_27.xlsx`: corporation budget workbooks (compiled from the budget books).
- `budgets/bwcc_financial_position_2026_27.csv`: written from sheet `1_Financial_Position` of the West workbook (Ref, Particulars, Budget Estimate 2026-27). OpenCity's CSV with the same layout is the Central corporation's, not the West's.
- `dogs/dog_census_2023_zones.csv`: OpenCity, BBMP dog census 2023 by zone.
- `food/owid_ghg_per_kg_food.csv`: Our World in Data, `ghg-per-kg-poore` (Poore and Nemecek 2018).
- `energy/cea_co2_baseline_v22.xlsx`: CEA CO2 Baseline Database v22.0 (August 2026).
- **Reconstructed, not original downloads:** `gtfs/ward_access_results.json` (copied from `cities/bengaluru/data/ward_transit_access.json`, which the build writes from it unchanged) and `gtfs/bmtc_2026/aggregated.csv` (rebuilt from `site/data/stops.json`; both round-trip exactly). To refresh them from source, use https://github.com/Vonter/bmtc-gtfs.
- Not restored (not read by the build): `bbmp_line_items/`, `bncc_*`, `docs/ai_generated_paper_leads.json`, `gtfs/bmtc_2015_gtfs.zip`, the other `gtfs/bmtc_2026/` files, `household/hces_2023_24_karnataka_mpce.xlsx`.
