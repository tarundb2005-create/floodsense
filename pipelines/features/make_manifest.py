import hashlib, json, subprocess, sys
from pathlib import Path
import pandas as pd

def content_hash(df):
    h = pd.util.hash_pandas_object(df, index=False).values
    return hashlib.sha256(h.tobytes()).hexdigest()

def describe(root):
    files = {}
    for f in sorted(Path(root).glob("year=*/part.parquet")):
        df = pd.read_parquet(f)
        files[f.parent.name] = {
            "rows": len(df),
            "content_sha256": content_hash(df),
            "date_min": str(df.date.min().date()),
            "date_max": str(df.date.max().date()),
        }
    return files

if __name__ == "__main__":
    root = sys.argv[1] if len(sys.argv) > 1 else "data/processed/features_v1"
    try:
        commit = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    except Exception:
        commit = "unknown"
    manifest = {
        "dataset": "features_v1",
        "git_commit": commit,
        "pandas": pd.__version__,
        "land_mask": "wc_water_frac < 0.5 (1,132 cells)",
        "sources": {
            "rain": "NASA/GPM_L3/IMERG_V07 precipitation, 63 pixels, 2015-01-01..2026-11-30",
            "soil": "NASA/SMAP/SPL4SMGP/008 sm_surface, sm_rootzone, 50 pixels, 2015-04-01..2026-10-31",
            "static": "USGS/SRTMGL1_003, ESA/WorldCover/v200, JRC/GSW1_4/GlobalSurfaceWater",
        },
        "files": describe(root),
    }
    Path("manifest_v1.json").write_text(json.dumps(manifest, indent=2))
    print("wrote manifest_v1.json:", len(manifest["files"]), "year files")