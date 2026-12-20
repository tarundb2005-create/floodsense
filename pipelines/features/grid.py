import h3
import pandas as pd

# Chennai, Tiruvallur, Chengalpattu, Kancheepuram: adjust after plotting
LON_MIN, LAT_MIN, LON_MAX, LAT_MAX = 79.7, 12.6, 80.4, 13.5
RES = 7

outer = [(LAT_MIN, LON_MIN), (LAT_MIN, LON_MAX),
         (LAT_MAX, LON_MAX), (LAT_MAX, LON_MIN)]
cells = h3.polygon_to_cells(h3.LatLngPoly(outer), RES)

df = pd.DataFrame({"cell_id": sorted(cells)})
df["lat"], df["lon"] = zip(*[h3.cell_to_latlng(c) for c in df.cell_id])
df.to_parquet("grid.parquet", index=False)
print(len(df), "cells")