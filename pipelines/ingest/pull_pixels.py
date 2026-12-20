import ee
import numpy as np
import pandas as pd
from pathlib import Path

ee.Initialize(project="floodsense-518212")

# Pixel centers for the Chennai box (edges 79.7-80.4 and 12.6-13.5)
lons = np.round(79.75 + 0.1 * np.arange(7), 2)   # 79.75 ... 80.35
lats = np.round(12.65 + 0.1 * np.arange(9), 2)   # 12.65 ... 13.45

points = ee.FeatureCollection([
    ee.Feature(ee.Geometry.Point([float(x), float(y)]),
               {"plon": float(x), "plat": float(y)})
    for x in lons for y in lats
])  # 63 pixels

imerg = (ee.ImageCollection("NASA/GPM_L3/IMERG_V07")
         .select("precipitation"))

def month_rain(year, month):
    start = ee.Date.fromYMD(year, month, 1)
    end = start.advance(1, "month")
    n = end.difference(start, "day").int()

    def per_day(i):
        d = start.advance(ee.Number(i), "day")
        img = (imerg.filterDate(d, d.advance(1, "day"))
               .sum().multiply(0.5).rename("rain_mm"))      # mm/hr x 0.5 h
        samp = img.sampleRegions(collection=points, scale=11132,
                                 geometries=False)
        return samp.map(lambda f: f.set("date", d.format("YYYY-MM-dd")))

    fc = ee.FeatureCollection(
        ee.List.sequence(0, n.subtract(1)).map(per_day)).flatten()
    rows = [f["properties"] for f in fc.getInfo()["features"]]
    return pd.DataFrame(rows)

if __name__ == "__main__":
    out = Path("data/raw/imerg/year=2023/month=12")
    out.mkdir(parents=True, exist_ok=True)
    df = month_rain(2023, 12)
    df.to_parquet(out / "part.parquet", index=False)
    print(df.shape)
    print(df.head())