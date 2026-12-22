import json, subprocess, sys
sys.path.insert(0, "pipelines/features")
from make_manifest import describe

def test_rebuild_matches_manifest():
    out = "data/processed/features_check"
    subprocess.run([sys.executable, "pipelines/features/build_dataset.py", out],
                   check=True)
    manifest = json.load(open("manifest_v1.json"))
    assert describe(out) == manifest["files"]