import glob
import pandas as pd

df = pd.concat(pd.read_parquet(f, columns=["date", "cell_id", "rain_mm"])
               for f in glob.glob("data/processed/features_v1/**/*.parquet",
                                  recursive=True))
g = df.groupby("date").rain_mm
daily = pd.DataFrame({"mean": g.mean(), "max": g.max()}).reset_index()
cand = daily[(daily["mean"] >= 30) | (daily["max"] >= 100)].copy()
cand["event"] = (cand.date.diff().dt.days.fillna(99) > 3).cumsum()
ev = cand.groupby("event").agg(start=("date", "min"), end=("date", "max"),
                               peak_mean=("mean", "max"),
                               peak_max=("max", "max"))
ev = ev.reset_index()
ev[["peak_mean", "peak_max"]] = ev[["peak_mean", "peak_max"]].round(1)
ev["severity"] = ""      # major / significant / minor / none / unknown
ev["source_1"] = ""
ev["source_2"] = ""
ev["notes"] = ""
ev.to_csv("docs/candidate_events.csv", index=False)
print(len(ev), "candidate periods")
print(ev.to_string())