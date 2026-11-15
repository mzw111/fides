"""Independently reconstruct saved model-policy selection metrics from tables."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
from datetime import datetime, timezone

import numpy as np


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def table(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def near(actual: str, expected: float, name: str) -> None:
    if not np.isclose(float(actual), expected, rtol=1e-9, atol=1e-9):
        raise AssertionError(f"{name}: {actual} != {expected}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--manifest", type=Path, required=True)
    p.add_argument("--baseline-dir", type=Path, required=True)
    p.add_argument("--score-dir", type=Path, required=True)
    p.add_argument("--results-dir", type=Path, required=True)
    args = p.parse_args()
    manifests = sorted(table(args.manifest), key=lambda r: r["filename"])
    labels = {r["filename"]: r["scientific_name"] for r in manifests}
    costs = {r["filename"]: int(r["file_size_bytes"]) for r in manifests}
    n, total = len(manifests), sum(costs.values())
    species_counts = Counter(labels.values())
    if not n or len(labels) != n:
        raise AssertionError("Invalid manifest")
    provenance = json.loads((args.score_dir / "provenance.json").read_text(encoding="utf-8"))
    if (provenance["processed_files"] != n or
        provenance["manifest_sha256"] != sha256(args.manifest) or
        provenance["segment_csv_sha256"] != sha256(args.score_dir / "segment_predictions.csv") or
        provenance["file_scores_csv_sha256"] != sha256(args.score_dir / "file_scores.csv")):
        raise AssertionError("Score provenance mismatch")
    similarity = np.load(args.baseline_dir / "similarity.npy", allow_pickle=False)
    order = [r["filename"] for r in table(args.baseline_dir / "feature_index.csv")]
    if order != list(labels) or similarity.shape != (n, n):
        raise AssertionError("Acoustic similarity/manifest order mismatch")
    hashes = table(args.results_dir / "artifact_hashes.csv")
    for row in hashes:
        path = args.results_dir / row["path"]
        if path.stat().st_size != int(row["bytes"]) or sha256(path) != row["sha256"]:
            raise AssertionError(f"Output hash mismatch: {path}")
    metrics = table(args.results_dir / "metrics.csv")
    selections = defaultdict(list)
    for row in table(args.results_dir / "selections.csv"):
        selections[row["run_id"]].append(row)
    per_species = defaultdict(list)
    for row in table(args.results_dir / "per_species_retention.csv"):
        per_species[row["run_id"]].append(row)
    if len(metrics) != 36 or len(selections) != 36 or len(per_species) != 36:
        raise AssertionError("Expected four model policies at nine caps")
    for metric in metrics:
        run_id = metric["run_id"]
        rows = selections[run_id]
        if len(rows) != n or {r["filename"] for r in rows} != set(labels):
            raise AssertionError(f"Selection membership mismatch: {run_id}")
        chosen = [r for r in rows if r["selected"] == "1"]
        if sorted(int(r["selection_rank"]) for r in chosen) != list(range(1, len(chosen) + 1)):
            raise AssertionError(f"Selection rank mismatch: {run_id}")
        names = [r["filename"] for r in sorted(chosen, key=lambda r: int(r["selection_rank"]))]
        cap = total * int(metric["budget_percent"]) // 100
        used = sum(costs[name] for name in names)
        if used > cap or cap != int(metric["budget_bytes"]):
            raise AssertionError(f"Byte cap mismatch: {run_id}")
        if int(metric["budget_percent"]) == 0 and names or int(metric["budget_percent"]) == 100 and len(names) != n:
            raise AssertionError(f"Boundary mismatch: {run_id}")
        if any(int(r["file_size_bytes"]) != costs[r["filename"]] for r in rows):
            raise AssertionError(f"Saved file size mismatch: {run_id}")
        kept = Counter(labels[name] for name in names)
        near(metric["selected_files"], len(names), "selected_files")
        near(metric["selected_bytes"], used, "selected_bytes")
        near(metric["species_represented"], len(kept), "species_represented")
        near(metric["species_denominator"], len(species_counts), "species_denominator")
        near(metric["species_coverage"], len(kept) / len(species_counts), "species_coverage")
        near(metric["micro_recording_retention"], len(names) / n, "micro_recording_retention")
        macro = np.mean([kept[s] / count for s, count in species_counts.items()])
        near(metric["macro_species_recording_retention"], macro, "macro_species_recording_retention")
        indices = [order.index(name) for name in names]
        acoustic = float(similarity[:, indices].max(axis=1).mean()) if indices else 0.0
        near(metric["acoustic_facility_objective"], acoustic, "acoustic_facility_objective")
        species_rows = per_species[run_id]
        if len(species_rows) != len(species_counts):
            raise AssertionError(f"Per-species row count mismatch: {run_id}")
        for row in species_rows:
            label = row["scientific_name"]
            near(row["candidate_recordings"], species_counts[label], "candidate_recordings")
            near(row["selected_recordings"], kept[label], "selected_recordings")
            near(row["recording_retention"], kept[label] / species_counts[label], "recording_retention")
    report = {"status": "verified from saved artifacts by independent metric reconstruction",
                      "verified_utc": datetime.now(timezone.utc).isoformat(),
                      "verification_script_sha256": sha256(Path(__file__)),
                      "manifest_sha256": sha256(args.manifest),
                      "score_provenance_sha256": sha256(args.score_dir / "provenance.json"),
                      "candidate_files": n, "metadata_species": len(species_counts),
                      "policy_budget_runs": len(metrics), "selection_rows": sum(map(len, selections.values())),
                      "hashed_artifacts": len(hashes)}
    (args.results_dir / "SAVED_TABLE_VERIFICATION.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
