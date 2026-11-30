# Second-coder guide (inter-coder reliability)

**Purpose.** A second person codes 40 cases independently, so the paper can report how far two coders agree (Cohen's kappa for outcome and evidence grade; weighted kappa for the ordinal context scales).

**Do not look at** `first_coder_key.csv`, the website's case cards or the registry while coding. Use only the sources listed for each case, plus a web search for the original reports.

**Fill in `second_coder_sheet.csv`:**

| Column | Values | Meaning |
|---|---|---|
| outcome | worked, mixed, failed, ongoing, new, revived, abandoned | Did it achieve its main stated aim where it was done? *mixed* = some aims met, others not, or results disputed |
| evidence_grade | rct, quasi_experimental, before_after, modelled, descriptive, expert_opinion, news | The strongest kind of evidence behind the outcome |
| income_level | low, lower_middle, upper_middle, high | World Bank group of the country at the time |
| climate | tropical_wet, tropical_savanna, arid, semi_arid, humid_subtropical, mediterranean, temperate_oceanic, continental | Main climate of the place |
| city_size | small (<0.5 M), medium (0.5-1 M), large (1-5 M), mega (>5 M) | Population of the place where it was done |
| density, governance_capacity, informality, fiscal_capacity, decentralisation, water_stress, civic_participation | 0 (very low) to 4 (very high) | Your best judgement for that place and time |
| notes | free text | Anything uncertain |

Roughly 15-20 minutes per case. Return the sheet; agreement is computed with `python3 tools/paper_analysis.py --kappa docs/paper/second_coder_sheet.csv` (to be added when the sheet comes back).
