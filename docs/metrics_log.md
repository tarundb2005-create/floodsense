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

SMAP L4 (SPL4SMGP v008) sm_surface and sm_rootzone, daily mean of 3-hourly images, sampled at the 63 IMERG pixel centers: 50 land pixels have data, 13 coastal and sea pixels are empty. Dec 2023 behaves as expected. The satellite instrument had outages (19 Jun to 23 Jul 2019, 6 Aug to 20 Sep 2022), when the product is model-only.

SMAP L4 soil moisture (sm_surface, sm_rootzone), 50 land pixels, 2015-04-01 to 2026-10-31: 211,600 rows, 0 nulls, all 4,232 dates complete. 13 coastal and sea pixels have no data (4 of them at lon 80.25, lat 12.65 to 12.95; cells there will use nearest-pixel values with a smap_filled flag). Instrument outages: 19 Jun to 23 Jul 2019 and 6 Aug to 20 Sep 2022 are model-only.

Land mask: wc_water_frac < 0.5 keeps 1,132 of 1,373 cells. 12 of the dropped cells are above 2 m elevation and mostly water (likely reservoirs, lakes and coastal creeks, including what appear to be Chembarambakkam and Puzhal); saved in docs/water_bodies_inland.csv. Their water extent over time is a candidate reservoir-state feature. elev_min excluded: cells show implausible minima (down to -42 m) in a coastal plain.

features_v1: 1,132 land cells × 4,232 days = 4,790,624 rows (2015-04-01 to 2026-10-31); rebuild from raw files matches manifest_v1.json (content hashes), pytest 1 passed in 21 s.