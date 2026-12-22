import glob
import numpy as np
import pandas as pd
from pathlib import Path
import sys

grid = pd.read_parquet("grid.parquet")
static = pd.read_parquet("data/static/cell_static.parquet")

# Provisional land mask: cells that are mostly water are dropped
static["is_land"] = static.wc_water_frac < 0.5
cells = grid.merge(static, on="cell_id")
cells = cells[cells.is_land].copy()
print("land cells:", len(cells))

def read_all(pattern):
    return pd.concat(pd.read_parquet(f) for f in
                     glob.glob(pattern, recursive=True))

imerg = read_all("data/raw/imerg/**/*.parquet")
smap = read_all("data/raw/smap/**/*.parquet")
imerg["date"] = pd.to_datetime(imerg.date)
smap["date"] = pd.to_datetime(smap.date)

# Rain pixel for each cell (pixel centers sit at x.x5)
cells["rain_plat"] = (np.floor(cells.lat * 10) / 10 + 0.05).round(2)
cells["rain_plon"] = (np.floor(cells.lon * 10) / 10 + 0.05).round(2)
rain_pix = set(zip(imerg.plat, imerg.plon))
missing = [p for p in zip(cells.rain_plat, cells.rain_plon) if p not in rain_pix]
assert not missing, f"cells with no rain pixel: {len(missing)}"

# SMAP pixel: same pixel if it has data, otherwise the nearest one that does
sm_pix = (smap[["plat", "plon"]].drop_duplicates()
          .reset_index(drop=True))
def nearest_sm(lat, lon):
    d = (sm_pix.plat - lat) ** 2 + (sm_pix.plon - lon) ** 2
    r = sm_pix.loc[d.idxmin()]
    return r.plat, r.plon

sm_set = set(zip(sm_pix.plat, sm_pix.plon))
sm_lat, sm_lon, filled = [], [], []
for lat, lon, rp, rl in zip(cells.lat, cells.lon,
                            cells.rain_plat, cells.rain_plon):
    if (rp, rl) in sm_set:
        sm_lat.append(rp); sm_lon.append(rl); filled.append(0)
    else:
        a, b = nearest_sm(lat, lon)
        sm_lat.append(a); sm_lon.append(b); filled.append(1)
cells["sm_plat"], cells["sm_plon"], cells["smap_filled"] = sm_lat, sm_lon, filled
print("cells using filled soil moisture:", sum(filled))

# Join rainfall and soil moisture, keep the overlap period only
rain = imerg.rename(columns={"plat": "rain_plat", "plon": "rain_plon"})
sm = smap.rename(columns={"plat": "sm_plat", "plon": "sm_plon"})
df = cells.merge(rain, on=["rain_plat", "rain_plon"])
df = df.merge(sm, on=["sm_plat", "sm_plon", "date"], how="left")
df = df[(df.date >= "2015-04-01") & (df.date <= "2026-10-31")]

keep = ["cell_id", "date", "lat", "lon", "rain_mm", "sm_surface", "sm_rootzone",
        "smap_filled", "elev_mean", "elev_std", "slope_deg", "built_frac",
        "tree_frac", "crop_frac", "wc_water_frac", "perm_water_frac"]
df = df[keep].sort_values(["cell_id", "date"]).reset_index(drop=True)

out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data/processed/features_v1")
for year, g in df.groupby(df.date.dt.year):
    p = out / f"year={year}"
    p.mkdir(parents=True, exist_ok=True)
    g.to_parquet(p / "part.parquet", index=False)

print(df.shape, df.date.min(), df.date.max())
print("nulls:\n", df.isna().sum()[lambda s: s > 0])