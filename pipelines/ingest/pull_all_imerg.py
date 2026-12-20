import sys
import time
from pathlib import Path
from pull_pixels import month_rain

start_year, end_year = int(sys.argv[1]), int(sys.argv[2])

for year in range(start_year, end_year + 1):
    for month in range(1, 13):
        out = Path(f"data/raw/imerg/year={year}/month={month:02d}")
        f = out / "part.parquet"
        if f.exists():
            print("skip", year, month)
            continue

        df = None
        for attempt in range(3):
            try:
                t = time.time()
                df = month_rain(year, month)
                break
            except Exception as e:
                print("retry", year, month, attempt + 1, str(e)[:120])
                time.sleep(10 * (attempt + 1))

        if df is None or df.empty:
            print("FAILED", year, month)
            continue

        out.mkdir(parents=True, exist_ok=True)
        df.to_parquet(f, index=False)
        print(year, month, df.shape, round(time.time() - t, 1), "s")