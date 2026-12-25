# FloodSense | Chennai flood risk

Can satellite rainfall distinguish a flood from an unusually wet day in Chennai? This project compares historical rainfall with documented floods before training a forecasting model.

**Current stage** · Historical data checks. The model, dashboard and alerts are planned. There is no live forecast service.

## Data flow

```mermaid
flowchart TD
    A[IMERG rainfall] --> B[Daily regional totals]
    C[Documented events] --> D[Compare rainfall with event dates]
    B --> D
    D -.-> E[Planned training data]
    F[H3 grid and terrain] -.-> E
    E -.-> G[Planned time-based evaluation]
```

## Check the event catalog

Run this in Python 3 from the repository root. No Earth Engine credentials are needed.

```python
import csv
from datetime import date
with open("docs/events.csv", encoding="utf-8-sig", newline="") as file:
    rows = list(csv.DictReader(file))
assert rows and len({r["event_id"] for r in rows}) == len(rows)
for r in rows:
    assert r["event_id"] and r["verified"] == "yes"
    assert date.fromisoformat(r["start_date"]) <= date.fromisoformat(r["end_date"])
    sources = {r["source_1"], r["source_2"]}
    assert len(sources) == 2 and all(s.startswith("https://") for s in sources)
print(len(rows), "event records passed")
```

**Observed result** · Three records passed (2015, 2021 and 2023). This checks record structure and source URLs. It does not open the links or measure forecast accuracy. The 2020 rainfall comparison below has no matching row in [events.csv](docs/events.csv).

## Why this project

Existing global systems cover Chennai only at a coarse scale. In a check on
20 Dec 2026, Google Flood Hub's flash-flood coverage for Chennai was shown as
hexagons about 20 km across, so one hexagon spans many neighborhoods. Its riverine
forecasts near Chennai appeared as lower-confidence gauges with no inundation map
at the gauge I opened. Google describes its urban flash-flood model as excluding
dam and levee failures, and the 2015 flood was made worse by a release from the
Chembarambakkam reservoir.

Gap: neighborhood-scale, locally validated flood risk for Chennai, using open
data and open code, with rainfall-intensity and reservoir information, and alerts
adapted to a local organization's needs.

Details and screenshots: `docs/related_work.md`.

## Study area

H3 grid at resolution 7 over a bounding box of lon 79.7 to 80.4 and
lat 12.6 to 13.5: 1,373 cells (about 5 km2 each). Sea cells will be filtered out
using land-cover data.

## Data sources and planned layers

- NASA GPM IMERG: rainfall (via Google Earth Engine)
- NASA SMAP: soil moisture
- SRTM elevation, ESA WorldCover land cover, JRC permanent water
- Sentinel-1 radar and news or official reports for flood labels
- Verified flood events: `docs/events.csv`

## Status

- [x] Week 1: environment, Chennai grid, rainfall validation against known events,
      verified events file, related-work note
- [ ] Week 2: historical dataset (rainfall, soil moisture, static layers)
- [ ] Week 3: flood labels and leakage-safe splits
- [ ] Week 4: baselines, model, calibration
- [ ] Weeks 5 to 8: automated pipeline, API and map dashboard, alerts, agent,
      customer feedback, report

## Early result

Region-mean IMERG daily rainfall reproduces the known events: 259 mm on
1 Dec 2015, about 102 and 125 mm on 3 and 4 Dec 2023, about 106 mm on
10 Nov 2021 and about 87 mm on 25 Nov 2020. Region-mean totals alone do not
separate the events cleanly (a hypothesis to test later), and they understate
station-level extremes. See `docs/metrics_log.md`.

## Repository layout

```
docs/          events, related work, metrics log, screenshots
pipelines/     ingest/ and features/ (grid, rainfall pull)
tests/         tests (leakage checks planned)
```

## Earth Engine setup

```
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install earthengine-api h3 pandas pyarrow matplotlib
earthengine authenticate
```

Use your own Google Cloud project ID in the scripts. Earth Engine access here uses
a noncommercial (Community tier) registration.

## Limitations

- IMERG pixels are about 10 km, so many cells share one rainfall value, and very
  localized bursts are smoothed out.
- Flood labels are the hardest part: Sentinel-1 revisit time and urban radar
  limits mean labels will combine radar with reports.
- Flood Hub observations are a snapshot from one date and do not evaluate
  forecast accuracy.
