import ee
import pandas as pd

ee.Initialize(project="floodsense-518212")
box = ee.Geometry.Rectangle([79.7, 12.6, 80.4, 13.5])

def s1(start, end):
    col = ee.ImageCollection("COPERNICUS/S1_GRD").filterBounds(box).filterDate(start, end)
    f = col.map(lambda im: ee.Feature(None, {
        "utc": im.date().format("YYYY-MM-dd HH:mm"),
        "mode": im.get("instrumentMode"),
        "pol": im.get("transmitterReceiverPolarisation"),
        "pass": im.get("orbitProperties_pass"),
        "orbit": im.get("relativeOrbitNumber_start"),
        "sat": im.get("platform_number")}))
    return pd.DataFrame([x["properties"] for x in f.getInfo()["features"]])

def s2(start, end):
    col = (ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
           .filterBounds(ee.Geometry.Point([80.27, 13.08]))
           .filterDate(start, end))
    f = col.map(lambda im: ee.Feature(None, {
        "date": im.date().format("YYYY-MM-dd"),
        "cloud_pct": im.get("CLOUDY_PIXEL_PERCENTAGE")}))
    return pd.DataFrame([x["properties"] for x in f.getInfo()["features"]])

print("S1 over the study box, 2023-11-25 to 2024-01-05")
print(s1("2023-11-25", "2024-01-05").sort_values("utc").to_string(index=False))

for name, (a, b) in {"2015-dec": ("2015-11-27", "2015-12-14"),
                     "2020-nov": ("2020-11-20", "2020-12-08"),
                     "2021-nov": ("2021-11-03", "2021-11-23"),
                     "2023-dec": ("2023-11-30", "2023-12-17")}.items():
    d = s2(a, b)
    print("\nSentinel-2", name)
    print(d.sort_values("date").to_string(index=False) if len(d) else "NO SCENES")