# Metrics log

## Week 1
- IMERG daily rainfall (region mean, Chennai box) reproduces known events:
  - 2015: Dec 1 = 259 mm
  - 2023: Dec 3 = 102 mm, Dec 4 = 125 mm
  - 2021: Nov 10 = 106 mm (multiple spells)
  - 2020 (ower-impact event): Nov 25 = 87 mm
- Daily region-mean totals alone do not cleanly separate floods from the 2020 near-miss (hypothesis to test later).
- Region mean understates station-level extremes; features will use per-cell land values.
- Grid: Chennai H3 resolution 7, 1373 cells.

Pixel-level IMERG pull (63 pixels × 31 days, Dec 2023) reproduces Week 1 region means: Dec 3 = 103.0 mm, Dec 4 = 124.8 mm (Week 1: 101.9, 124.6).

IMERG pixel-level daily rainfall, 63 pixels, 2015-01-01 to 2026-11-30: 274,176 rows, 0 nulls, 0 negatives, all 4,352 dates complete. Dec 2026 not yet available in Earth Engine. Earth Engine quota used: [fill in from the Cloud console].