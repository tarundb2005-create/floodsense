import ee, pandas as pd
ee.Initialize(project="floodsense-518212")
box = ee.Geometry.Rectangle([79.7, 12.6, 80.4, 13.5])
col = (ee.ImageCollection("COPERNICUS/S1_GRD")
       .filterBounds(box).filterDate("2022-01-01", "2024-12-31"))
f = col.map(lambda im: ee.Feature(None, {
    "month": im.date().format("YYYY-MM"), "sat": im.get("platform_number")}))
df = pd.DataFrame([x["properties"] for x in f.getInfo()["features"]])
print(df.groupby(["month", "sat"]).size().unstack(fill_value=0).to_string())