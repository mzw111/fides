"""Check a regenerated run against the archived conference summaries."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path

root = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("output", type=Path)
args = parser.parse_args()
provenance = json.loads((root / "inputs/provenance.json").read_text(encoding="utf-8"))
for pool, info in provenance.items():
    for path, key in ((root / f"inputs/{pool}.npz", "snapshot_sha256"),
                      (root / f"inputs/{pool}_labels.json", "labels_sha256")):
        if hashlib.sha256(path.read_bytes()).hexdigest() != info[key]:
            raise ValueError(f"Input hash mismatch: {path}")

for filename in ("metrics.csv", "weights.csv", "a2o_subsamples.csv"):
    with (root / "results" / filename).open(encoding="utf-8", newline="") as f:
        expected = list(csv.DictReader(f))
    with (args.output / filename).open(encoding="utf-8", newline="") as f:
        actual = list(csv.DictReader(f))
    if len(expected) != len(actual):
        raise ValueError(f"Row count differs: {filename}")
    for a, b in zip(expected, actual):
        if a.keys() != b.keys():
            raise ValueError(f"Columns differ: {filename}")
        for key in a:
            try:
                same = math.isclose(float(a[key]), float(b[key]), rel_tol=1e-10, abs_tol=1e-10)
            except ValueError:
                same = a[key] == b[key]
            if not same:
                raise ValueError(f"{filename}: {key}: {a[key]} != {b[key]}")
    print(filename, len(actual), "rows verified")
