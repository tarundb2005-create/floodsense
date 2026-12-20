import ee
import pandas as pd
import matplotlib.pyplot as plt

ee.Initialize(project="floodsense-518212")

region = ee.Geometry.Rectangle([79.7, 12.6, 80.4, 13.5])  # Chennai area

imerg = (ee.ImageCollection("NASA/GPM_L3/IMERG_V07")
         .filterBounds(region)
         .select("precipitation"))

def daily_rain(start, end):
    n = ee.Date(end).difference(ee.Date(start), "day").int()

    def per_day(i):
        d = ee.Date(start).advance(i, "day")
        total = (imerg.filterDate(d, d.advance(1, "day"))
                 .sum().multiply(0.5).rename("rain_mm"))  # mm/hr x 0.5 h
        v = total.reduceRegion(ee.Reducer.mean(), region, 10000).get("rain_mm")
        return ee.Feature(None, {"date": d.format("YYYY-MM-dd"), "rain_mm": v})

    fc = ee.FeatureCollection(ee.List.sequence(0, n.subtract(1)).map(per_day))
    return pd.DataFrame([f["properties"] for f in fc.getInfo()["features"]])

periods = [("2020", "2020-11-20", "2020-12-01"),
           ("2021", "2021-11-02", "2021-11-14")]

for name, s, e in periods:
    df = daily_rain(s, e)
    print(name)
    print(df.to_string(index=False))
    df.plot(x="date", y="rain_mm", kind="bar", title=f"Chennai mean daily rain, {name}")
    plt.tight_layout()
    plt.savefig(f"rain_{name}.png")

plt.show()