"""Emit an all-cap A2O summary only from an independently verified result table."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from statistics import mean


ROOT = Path(__file__).resolve().parents[1]
RESULT = ROOT / "results/a2o_fusion_v1"
CAPS = (0, 1, 2, 5, 10, 25, 50, 75, 100)
POLICIES = (
    "fides_hybrid_semantic_acoustic_50_50_per_byte",
    "predicted_species_coverage_per_byte",
    "acoustic_facility_per_byte",
    "confidence_first",
    "confidence_per_byte",
    "fides_inspired_confidence_novelty_per_byte",
    "smallest_first",
    "fifo_filename_artificial",
    "site_proportional_hybrid_50_50_per_byte",
)


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def main() -> None:
    verification = json.loads((RESULT / "verification.json").read_text(encoding="utf-8"))
    if (verification["status"] != "passed" or
            verification["metrics_sha256"] != sha(RESULT / "metrics.csv")):
        raise RuntimeError("A2O metrics have not passed independent verification")
    with (RESULT / "metrics.csv").open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    if len(rows) != 981 or any(int(r["named_species_denominator"]) != 157 for r in rows):
        raise RuntimeError("Incomplete A2O metric grid or denominator")
    by_key = {(int(r["budget_percent"]), r["policy"], int(r["seed"])): r for r in rows}
    if len(by_key) != len(rows):
        raise RuntimeError("Duplicate A2O metric key")
    summary = {"status": "derived_from_independently_verified_metrics",
               "metrics_sha256": sha(RESULT / "metrics.csv"),
               "verification_sha256": sha(RESULT / "verification.json"),
               "script_sha256": sha(Path(__file__)),
               "candidate_files": 156, "candidate_bytes": 972609810,
               "expert_species": 157, "caps": []}
    for cap in CAPS:
        fixed = {}
        for policy in POLICIES:
            r = by_key[(cap, policy, 0)]
            fixed[policy] = {key: int(r[key]) for key in
                             ("budget_bytes", "selected_bytes", "selected_files",
                              "named_species_represented", "unused_budget_bytes")}
        random = [by_key[(cap, "random", seed)] for seed in range(100)]
        random_species = [int(r["named_species_represented"]) for r in random]
        summary["caps"].append({"budget_percent": cap, "fixed": fixed,
                                "random_100_seeds": {"species_mean": mean(random_species),
                                                     "species_min": min(random_species),
                                                     "species_max": max(random_species)}})
    output = RESULT / "all_cap_summary.json"
    output.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
