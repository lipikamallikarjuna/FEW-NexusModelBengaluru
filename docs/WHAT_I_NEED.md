# What I still need (updated 27 Nov 2026, night)

## Received and loaded ✓
- Budget books 2026-27: North, South, East (PDF); Central (workbook); West (financial-position CSV only)
- BBMP Budget Book Tables 2024-25 and 2025-26 (Excel, with actuals for 2022-23 and 2023-24)
- 2023 dog survey: report (scanned), English and Kannada press notes, zone table
- BMTC GTFS (via the Vonter/bmtc-gtfs repository) and the CMP 2020 final report; Govind's CMP project tracker (link)
- CAG audits: BMTC, disaster management 2025, PDS, public health, 73rd amendment, KRIDL, IPDS, primary education, monuments, RPWD; Odisha and UP waste audits
- Papers: GTFS2STN, Nagpur 2SFCA, Kuriakose (metro access), Thomsen (DRT), Newmark (GTFS accuracy), ITF inequality and mobility, XV FC urban infrastructure, MSW deep dive

Notes on what you sent:
- `bmtc.zip` inside `archive_1.zip` is an HTML page saved from GitHub, not the feed. The real 93 MB feed came from the repository, so nothing more is needed.
- `bmtc.zip` and `mdb-2013-…zip` are the old 2015 BMTC feed, the one whose validation report shows 38,893 row-length errors. It's kept for history only.
- The Google AI Mode reading lists are stored as 190 unverified leads in `registry/leads.json`. In a spot check only 1 of 4 titles existed (worded differently). Verify each title before citing it.
- The AuditIndia index is a third-party site, and many of its records are marked "imported, unverified". Use it to find reports, then cite the cag.gov.in originals.

## Still needed (download, then attach here or put in OneDrive)

| Priority | Item | Where | Unlocks |
|---|---|---|---|
| 1 | The GBA's own 2026-27 budget document (₹1,768 crore; approved 20 March 2026) | GBA website or OpenCity | What the GBA itself spends on (only the total is known) |
| 2 | BBMP budget line items for 2017-18, 2018-19 and 2021-22 to 2023-24 (same format as the 2016-17/2019-20/2020-21 CSVs) | OpenCity "BBMP Budget" datasets | A ten-year series by department |
| 3 | Ward-wise dog survey 2023 table (CSV, if OpenCity has it) | OpenCity | Ward-level dog density; the scanned report won't OCR cleanly |
| 4 | GBA Wards Delimitation 2025 (369 wards, KML or GeoJSON) and GBA 2026 voter rolls by ward | OpenCity "GBA Datasets" | Current wards and a population proxy (no newer census exists) |
| 5 | CAG Report No. 2 of 2021 (storm water, Bengaluru) and the CAG Karnataka urban SWM audit | cag.gov.in | Flood model inputs and waste failures |
| 6 | PDFs of CAG Report No. 7 of 2026 (Metro), No. 11 of 2025 (Smart Cities), No. 12 of 2025 (JJM) and No. 10 of 2025 (Yettinahole) | cag.gov.in or OpenCity (the Metro report is also on OpenCity) | Turns the AI-summary leads into verified cases |
| 7 | BWSSB annual report / water audit; BESCOM ARR to KERC | BWSSB; kerc.karnataka.gov.in | Leakage, NRW, electricity by category |
| 8 | SLDC daily load curves for 2-4 weeks (the "SLDC Load Curve" or "Load-Wind-Solar Profile" pages, saved as PDF or CSV each day), or an Energy Atlas student key | kptclsldc.in; energymap.in | Hourly demand, solar and wind shapes (one snapshot is loaded) |
| 9 | CGWB groundwater resources of Karnataka and the NAQUIM Bengaluru report | cgwb.gov.in | Groundwater model inputs |
| 11 | BCAP 2023 (climate action plan); IMD/KSNDMC rainfall intensity data | BBMP/WRI India; KSNDMC | Emissions check; design storm |
| 12 | BMRCL annual report (traction energy and ridership) | english.bmrc.co.in | Metro emission factor |

## Received in the night batch ✓
West's full budget workbook, BBMP line items (2016-17, 2019-20, 2020-21), CEA v22, the OWID food footprints, the HCES 2023-24 report and Karnataka table, India GHG Program road, rail and air papers, IMD district rainfall, the SLDC snapshot, and the KPTCL FTC, FSDSM and AMR procedures. Five of the seven CSVs were the same 2016-17 file.

## The one setting
Turn on network access for package installs in your Claude settings, then start a new chat. The adapters will then run the real PyPSA, SWMM, WNTR, FloPy, OSMnx, Mesa, SALib and EMA Workbench. Alternatively, run the project on your own computer or in GitHub Codespaces (see the README).

## Only you can do
- A second person rates the context codes (inter-coder agreement).
- Interviews with BWSSB, a ward committee, Hasiru Dala, a lake trust and an ABC NGO.
- Contact the GGSM authors (IIT Bombay) about their code.
