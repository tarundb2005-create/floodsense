import ee
import pandas as pd

ee.Initialize(project="floodsense-518212")

city = ee.Geometry.Point([80.27, 13.08])   # central Chennai

events = {
    "2015-dec": ("2015-11-27", "2015-12-14"),
    "2020-nov": ("2020-11-20", "2020-12-08"),
    "2021-nov": ("2021-11-03", "2021-11-23"),
    "2023-dec": ("2023-11-30", "2023-12-17"),
}

def scenes(start, end):
    col = (ee.ImageCollection("COPERNICUS/S1_GRD")
           .filterBounds(city)
           .filterDate(start, end)
           .filter(ee.Filter.eq("instrumentMode", "IW"))
           .filter(ee.Filter.listContains("transmitterReceiverPolarisation", "VV")))
    feats = col.map(lambda im: ee.Feature(None, {
        "utc": im.date().format("YYYY-MM-dd HH:mm"),
        "pass": im.get("orbitProperties_pass"),
        "orbit": im.get("relativeOrbitNumber_start"),
        "sat": im.get("platform_number"),
    }))
    return pd.DataFrame([f["properties"] for f in feats.getInfo()["features"]])

for name, (s, e) in events.items():
    df = scenes(s, e)
    print("\n", name, s, "to", e)
    print(df.sort_values("utc").to_string(index=False) if len(df) else "NO SCENES")