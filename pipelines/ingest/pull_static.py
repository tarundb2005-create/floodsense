import ee, h3
import pandas as pd
from pathlib import Path

ee.Initialize(project="floodsense-518212")

grid = pd.read_parquet("grid.parquet")
cell_ids = grid.cell_id.tolist()

def cell_feature(cid):
    ring = [[lng, lat] for lat, lng in h3.cell_to_boundary(cid)]
    ring.append(ring[0])
    return ee.Feature(ee.Geometry.Polygon([ring]), {"cell_id": cid})

dem = ee.Image("USGS/SRTMGL1_003").select("elevation")
slope = ee.Terrain.slope(dem).rename("slope_deg")
wc = ee.ImageCollection("ESA/WorldCover/v200").first().select("Map")
jrc = (ee.Image("JRC/GSW1_4/GlobalSurfaceWater").select("occurrence")
       .gt(50).unmask(0).rename("perm_water_frac"))

stack = ee.Image.cat([
    slope,
    wc.eq(50).rename("built_frac"),
    wc.eq(10).rename("tree_frac"),
    wc.eq(40).rename("crop_frac"),
    wc.eq(80).rename("wc_water_frac"),
    jrc,
])
elev_reducer = (ee.Reducer.mean()
                .combine(ee.Reducer.min(), None, True)
                .combine(ee.Reducer.stdDev(), None, True))

def run_batch(ids):
    fc = ee.FeatureCollection([cell_feature(c) for c in ids])
    a = dem.reduceRegions(collection=fc, reducer=elev_reducer,
                          scale=30, tileScale=4)
    b = stack.reduceRegions(collection=fc, reducer=ee.Reducer.mean(),
                            scale=30, tileScale=4)
    ra = pd.DataFrame([f["properties"] for f in a.getInfo()["features"]])
    rb = pd.DataFrame([f["properties"] for f in b.getInfo()["features"]])
    ra = ra.rename(columns={"mean": "elev_mean", "min": "elev_min",
                            "stdDev": "elev_std"})
    return ra.merge(rb, on="cell_id")

if __name__ == "__main__":
    out = Path("data/static"); out.mkdir(parents=True, exist_ok=True)
    parts = []
    for i in range(0, len(cell_ids), 100):
        parts.append(run_batch(cell_ids[i:i + 100]))
        print("done", min(i + 100, len(cell_ids)), "of", len(cell_ids))
    df = pd.concat(parts, ignore_index=True)
    df.to_parquet(out / "cell_static.parquet", index=False)
    print(df.shape); print(df.describe().T)