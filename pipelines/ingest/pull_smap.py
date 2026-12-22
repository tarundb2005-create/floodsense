import sys, time
from pathlib import Path
import ee
import pandas as pd
from pull_pixels import points   # same 63 pixel centers as the rainfall pull

smap = (ee.ImageCollection("NASA/SMAP/SPL4SMGP/008")
        .select(["sm_surface", "sm_rootzone"]))

def month_smap(year, month):
    start = ee.Date.fromYMD(year, month, 1)
    end = start.advance(1, "month")
    n = end.difference(start, "day").int()

    def per_day(i):
        d = start.advance(ee.Number(i), "day")
        img = smap.filterDate(d, d.advance(1, "day")).mean()   # mean of 3-hourly images
        samp = img.sampleRegions(collection=points, scale=11000,
                                 geometries=False)
        return samp.map(lambda f: f.set("date", d.format("YYYY-MM-dd")))

    fc = ee.FeatureCollection(
        ee.List.sequence(0, n.subtract(1)).map(per_day)).flatten()
    rows = [f["properties"] for f in fc.getInfo()["features"]]
    return pd.DataFrame(rows)

if __name__ == "__main__":
    y0, y1 = int(sys.argv[1]), int(sys.argv[2])
    for year in range(y0, y1 + 1):
        for month in range(1, 13):
            if (year, month) < (2015, 4) or (year, month) > (2026, 10):
                continue
            f = Path(f"data/raw/smap/year={year}/month={month:02d}/part.parquet")
            if f.exists():
                print("skip", year, month); continue
            df = None
            for attempt in range(3):
                try:
                    t = time.time()
                    df = month_smap(year, month); break
                except Exception as e:
                    print("retry", year, month, attempt + 1, str(e)[:120])
                    time.sleep(10 * (attempt + 1))
            if df is None or df.empty:
                print("FAILED", year, month); continue
            f.parent.mkdir(parents=True, exist_ok=True)
            df.to_parquet(f, index=False)
            print(year, month, df.shape, round(time.time() - t, 1), "s")