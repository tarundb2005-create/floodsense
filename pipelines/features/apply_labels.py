import pandas as pd

ev = pd.read_csv("docs/candidate_events.csv")
dl = pd.read_csv("docs/draft_labels.csv")

ev = ev.set_index("event")
dl = dl.set_index("event")
for col in ["severity", "source_1", "source_2", "notes"]:
    ev[col] = ev[col].astype("object")
    ev.loc[dl.index, col] = dl[col]
ev["severity"] = ev["severity"].fillna("unknown")
ev.reset_index().to_csv("docs/candidate_events.csv", index=False)
print(ev.severity.value_counts())