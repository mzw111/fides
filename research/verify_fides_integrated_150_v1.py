"""Independent reconstruction of the saved 150-file integrated stage trace."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
CAPS = (0, 1, 2, 5, 10, 25, 50, 75, 100)


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--results-dir", type=Path, default=ROOT / "results/fides_integrated_150_v1")
    args = parser.parse_args()
    output = args.results_dir / "verification.json"
    if output.exists():
        raise FileExistsError(output)
    provenance = json.loads((args.results_dir / "provenance.json").read_text(encoding="utf-8"))
    inputs = {"manifest": ROOT / "dataset_manifest.csv",
              "metadata": ROOT / "dataset/metadata/train_metadata.csv",
              "score_provenance": ROOT / "results/birdnet_scores_150_v1/provenance.json",
              "similarity": ROOT / "results/pilot_budget_v1/similarity.npy",
              "prior_metrics": ROOT / "results/birdnet_budget_150_v1/metrics.csv",
              "prior_selections": ROOT / "results/birdnet_budget_150_v1/selections.csv",
              "protocol": ROOT / "research/FIDES_INTEGRATED_150_PROTOCOL_V1.md",
              "script": ROOT / "research/fides_integrated_150_v1.py"}
    for key, path in inputs.items():
        if sha(path) != provenance["input_sha256"][key]:
            raise AssertionError(f"Input hash mismatch: {key}")
    for name, expected in provenance["output_sha256"].items():
        if sha(args.results_dir / name) != expected:
            raise AssertionError(f"Output hash mismatch: {name}")
    manifest = sorted(read_csv(inputs["manifest"]), key=lambda r: r["filename"])
    trace = read_csv(args.results_dir / "stage_trace.csv")
    scores = {r["filename"]: r for r in read_csv(ROOT / "results/birdnet_scores_150_v1/file_scores.csv")}
    if (len(manifest) != 150 or len(trace) != 150 or len(scores) != 150
            or [r["filename"] for r in manifest] != [r["filename"] for r in trace]):
        raise AssertionError("Stage identity/count mismatch")
    names = [r["filename"] for r in manifest]
    costs = np.array([int(r["file_size_bytes"]) for r in manifest], dtype=np.int64)
    labels = [r["scientific_name"] for r in manifest]
    similarity = np.load(inputs["similarity"], allow_pickle=False)
    if similarity.shape != (150, 150) or not np.isfinite(similarity).all():
        raise AssertionError("Similarity shape/finite mismatch")
    other = similarity.copy()
    np.fill_diagonal(other, -np.inf)
    raw = 1 - np.max(other, axis=1)
    novelty = (raw - raw.min()) / (raw.max() - raw.min()) if raw.max() > raw.min() else np.zeros(150)
    confidence = np.array([float(scores[n]["max_confidence"]) for n in names])
    value = 0.65 * confidence + 0.35 * novelty
    if len({r["sha256"] for r in manifest}) != 150:
        raise AssertionError("Unexpected exact duplicate hash")
    for i, stage in enumerate(trace):
        fixed = {"sha256": manifest[i]["sha256"], "original_ogg_bytes": str(costs[i]),
                 "strc_exact_hash_action": "retain",
                 "strc_near_action": "disabled_failed_validation",
                 "birdnet_model_version": "2.4",
                 "birdnet_primary_prediction": scores[names[i]]["top_predicted_species"]}
        if any(stage[key] != expected for key, expected in fixed.items()):
            raise AssertionError(f"Stage fixed-field mismatch: {names[i]}")
        for key, expected in (("birdnet_max_confidence", confidence[i]),
                              ("sns_acoustic_difference_normalized", novelty[i]),
                              ("afc_weighted_value", value[i]),
                              ("afc_value_per_original_byte", value[i] / costs[i])):
            if not np.isclose(float(stage[key]), expected, rtol=1e-12, atol=1e-12):
                raise AssertionError(f"Stage score mismatch: {names[i]}, {key}")
    order = sorted(range(150), key=lambda i: (-value[i] / costs[i], names[i]))
    selection_rows = read_csv(args.results_dir / "afc_selections.csv")
    metrics = read_csv(args.results_dir / "metrics.csv")
    if len(metrics) != len(CAPS):
        raise AssertionError("Metric row count")
    cursor = 0
    for pct, metric in zip(CAPS, metrics):
        cap = int(costs.sum()) * pct // 100
        chosen = []
        remaining = cap
        for i in order:
            if costs[i] <= remaining:
                chosen.append(i)
                remaining -= int(costs[i])
        expected_metric = {"budget_percent": pct, "budget_bytes": cap,
                           "candidate_files": 150, "candidate_bytes": int(costs.sum()),
                           "strc_exact_removed": 0, "birdnet_cached_files": 150,
                           "sns_scored_files": 150, "selected_files": len(chosen),
                           "selected_bytes": cap - remaining, "unused_budget_bytes": remaining,
                           "metadata_species_represented": len({labels[i] for i in chosen}),
                           "metadata_species_denominator": len(set(labels))}
        if any(int(metric[key]) != number for key, number in expected_metric.items()):
            raise AssertionError(f"Metric mismatch at {pct}%")
        cumulative = 0
        for rank, i in enumerate(chosen, start=1):
            if cursor >= len(selection_rows):
                raise AssertionError("Missing selection")
            item = selection_rows[cursor]
            cumulative += int(costs[i])
            expected = {"budget_percent": str(pct), "selection_rank": str(rank),
                        "filename": names[i], "original_ogg_bytes": str(costs[i]),
                        "cumulative_bytes": str(cumulative)}
            if any(item[key] != val for key, val in expected.items()):
                raise AssertionError(f"Selection mismatch at {pct}% rank {rank}")
            cursor += 1
    if cursor != len(selection_rows):
        raise AssertionError("Extra selection rows")
    verification = {"status": "passed", "experiment_id": provenance["experiment_id"],
                    "stage_rows_reconstructed": len(trace),
                    "selection_rows_reconstructed": len(selection_rows),
                    "metric_rows_reconstructed": len(metrics),
                    "manifest_sha256": provenance["input_sha256"]["manifest"],
                    "stage_trace_sha256": provenance["output_sha256"]["stage_trace.csv"],
                    "verifier_sha256": sha(Path(__file__))}
    output.write_text(json.dumps(verification, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(verification, indent=2))


if __name__ == "__main__":
    main()
