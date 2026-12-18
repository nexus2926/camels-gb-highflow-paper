"""Verify the bundled publication results against the original file manifest."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"


def verify():
    manifest = json.loads((ROOT / "provenance/results_manifest.json").read_text(encoding="utf-8"))
    expected = {entry["path"]: entry for entry in manifest["files"]}
    actual = {path.relative_to(RESULTS).as_posix() for path in RESULTS.rglob("*") if path.is_file()}
    if actual != expected.keys():
        raise ValueError(f"Result inventory differs. Missing: {sorted(expected.keys() - actual)}; extra: {sorted(actual - expected.keys())}")
    for name, entry in expected.items():
        path = RESULTS / name
        with path.open("rb") as stream:
            checksum = hashlib.file_digest(stream, "sha256").hexdigest()
        if path.stat().st_size != entry["bytes"] or checksum != entry["sha256"]:
            raise ValueError(f"Result file differs: {name}")
    print(f"Verified {len(expected)} result files.")


if __name__ == "__main__":
    verify()
