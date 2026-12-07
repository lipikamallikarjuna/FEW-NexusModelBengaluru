"""India's grid carbon factor, kept in one place so every batch uses the same value.

Source: CEA, CO2 Baseline Database for the Indian Power Sector, User Guide Version 22.0 (August 2026), Table S:
weighted average emission factor for FY 2025-26, adjusted for cross-border electricity transfers and including
renewables and captive power injected into the grid: 1189.04 Mt CO2 / 1761.28 BU = 0.675 t CO2/MWh.
Evidence id: cea_v22. When CEA publishes a new version, change the value here and the cea_v22 evidence record.
The site's JS default in site/js/models.js (rooftopSolar) must match.
"""
GRID_KG_PER_KWH = 0.675
GRID_EVIDENCE = "cea_v22"
GRID_LABEL = "CEA v22, FY 2025-26"
