"""Run the safe offline STRC → BirdNET → SNS → AFC path on 150 OGG files."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from birdnet_budget_compare import load_inputs, select_model
from selection_benchmark import verified_inputs


ROOT = Path(__file__).resolve().parents[1]
CAPS = (0, 1, 2, 5, 10, 25, 50, 75, 100)
POLICY = "fides_inspired_confidence_novelty_per_byte"
MODEL_SHA = "55f3e4055b1a13bfa9a2452731d0d34f6a02d6b775a334362665892794165e4c"


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, default=ROOT / "results/fides_integrated_150_v1")
    args = parser.parse_args()
    if args.output_dir.exists():
        raise FileExistsError(args.output_dir)
    manifest = ROOT / "dataset_manifest.csv"
    audio = ROOT / "dataset/audio"
    metadata = ROOT / "dataset/metadata/train_metadata.csv"
    baseline = ROOT / "results/pilot_budget_v1"
    scores = ROOT / "results/birdnet_scores_150_v1"
    prior = ROOT / "results/birdnet_budget_150_v1"
    protocol = ROOT / "research/FIDES_INTEGRATED_150_PROTOCOL_V1.md"
    birdnet_protocol = ROOT / "research/BIRDNET_PROTOCOL_V1.md"
    for file in (protocol, birdnet_protocol, manifest, metadata,
                 baseline / "SAVED_TABLE_VERIFICATION.json",
                 prior / "SAVED_TABLE_VERIFICATION.json"):
        if not file.is_file():
            raise FileNotFoundError(file)
    source_rows = verified_inputs(ROOT, manifest, audio, metadata)
    (rows, names, costs, labels, similarity, confidence, novelty, profiles,
     score_rows, provenance) = load_inputs(manifest, baseline, scores, birdnet_protocol)
    if source_rows != rows or len(names) != 150 or int(costs.sum()) != 32626231:
        raise AssertionError("Cohort or join mismatch")
    for path in (baseline / "SAVED_TABLE_VERIFICATION.json",
                 prior / "SAVED_TABLE_VERIFICATION.json"):
        if not json.loads(path.read_text(encoding="utf-8"))["status"].startswith("verified"):
            raise AssertionError(f"Prior table verifier did not pass: {path}")
    model_records = [r for r in provenance["model_cache_files"]
                     if Path(r["relative_path"]).name == "model-fp32.tflite"]
    if (len(model_records) != 1 or model_records[0]["sha256"] != MODEL_SHA
            or provenance["model_precision"] != "fp32"
            or provenance["backend"] != "LiteRT"):
        raise AssertionError("BirdNET model provenance differs")
    if sha(baseline / "similarity.npy") != json.loads(
            (prior / "run_config.json").read_text(encoding="utf-8"))["baseline_similarity_sha256"]:
        raise AssertionError("SNS similarity cache changed")

    by_hash: dict[str, list[int]] = defaultdict(list)
    for i, row in enumerate(rows):
        by_hash[row["sha256"]].append(i)
    representatives = {members[0] for members in by_hash.values()}
    if len(representatives) != 150:
        raise AssertionError("This frozen 150-source protocol expects zero exact duplicate hashes")
    stage_rows = []
    for i, row in enumerate(rows):
        stage_rows.append({"filename": names[i], "sha256": row["sha256"],
                           "original_ogg_bytes": int(costs[i]),
                           "strc_exact_hash_action": "retain" if i in representatives else "remove_exact_copy",
                           "strc_near_action": "disabled_failed_validation",
                           "birdnet_model_version": provenance["model_version"],
                           "birdnet_max_confidence": float(confidence[i]),
                           "birdnet_primary_prediction": score_rows[names[i]]["top_predicted_species"],
                           "sns_acoustic_difference_normalized": float(novelty[i]),
                           "afc_weighted_value": float(0.65 * confidence[i] + 0.35 * novelty[i]),
                           "afc_value_per_original_byte": float((0.65 * confidence[i] + 0.35 * novelty[i]) / costs[i])})
    prior_metrics = {int(r["budget_percent"]): r for r in read_csv(prior / "metrics.csv")
                     if r["policy"] == POLICY}
    if set(prior_metrics) != set(CAPS):
        raise AssertionError("Missing prior policy/cap metric")
    prior_selections = read_csv(prior / "selections.csv")
    output_selections: list[dict] = []
    output_metrics: list[dict] = []
    for pct in CAPS:
        cap = int(costs.sum()) * pct // 100
        chosen = select_model(names, costs, cap, POLICY, confidence, novelty, profiles)
        chosen_names = [names[i] for i in chosen]
        expected_rows = [r for r in prior_selections if r["policy"] == POLICY
                         and int(r["budget_percent"]) == pct and r["selected"] == "1"]
        expected_names = [r["filename"] for r in sorted(expected_rows,
                          key=lambda r: int(r["selection_rank"]))]
        if chosen_names != expected_names:
            raise AssertionError(f"Integrated AFC differs from verified earlier choice at {pct}%")
        sent = int(costs[chosen].sum())
        represented = len({labels[i] for i in chosen})
        expected = prior_metrics[pct]
        if (sent > cap or sent != int(expected["selected_bytes"])
                or represented != int(expected["species_represented"])
                or cap != int(expected["budget_bytes"])):
            raise AssertionError(f"Byte/label metric mismatch at {pct}%")
        output_metrics.append({"budget_percent": pct, "budget_bytes": cap,
                               "candidate_files": len(names), "candidate_bytes": int(costs.sum()),
                               "strc_exact_removed": len(names) - len(representatives),
                               "birdnet_cached_files": len(representatives),
                               "sns_scored_files": len(representatives),
                               "selected_files": len(chosen), "selected_bytes": sent,
                               "unused_budget_bytes": cap - sent,
                               "metadata_species_represented": represented,
                               "metadata_species_denominator": len(set(labels))})
        for rank, i in enumerate(chosen, start=1):
            output_selections.append({"budget_percent": pct, "selection_rank": rank,
                                      "filename": names[i], "original_ogg_bytes": int(costs[i]),
                                      "cumulative_bytes": int(costs[chosen[:rank]].sum())})

    args.output_dir.mkdir(parents=True)
    write_csv(args.output_dir / "stage_trace.csv", stage_rows, list(stage_rows[0]))
    write_csv(args.output_dir / "afc_selections.csv", output_selections,
              ["budget_percent", "selection_rank", "filename", "original_ogg_bytes", "cumulative_bytes"])
    write_csv(args.output_dir / "metrics.csv", output_metrics, list(output_metrics[0]))
    record = {"experiment_id": "FIDES-INTEGRATED-150-v1",
              "created_utc": datetime.now(timezone.utc).isoformat(),
              "status": "offline integration of previously evaluated heuristic",
              "python": sys.version, "numpy": np.__version__,
              "model_sha256": MODEL_SHA, "strc_near": "disabled after failed grouped benchmark",
              "sns_interpretation": "acoustic difference, not biological novelty",
              "afc_weights": {"confidence": 0.65, "sns": 0.35},
              "input_sha256": {"manifest": sha(manifest), "metadata": sha(metadata),
                               "score_provenance": sha(scores / "provenance.json"),
                               "similarity": sha(baseline / "similarity.npy"),
                               "prior_metrics": sha(prior / "metrics.csv"),
                               "prior_selections": sha(prior / "selections.csv"),
                               "protocol": sha(protocol), "script": sha(Path(__file__))},
              "output_sha256": {name: sha(args.output_dir / name) for name in
                                ("stage_trace.csv", "afc_selections.csv", "metrics.csv")}}
    (args.output_dir / "provenance.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"input_files": len(names), "exact_hash_removed": len(names) - len(representatives),
                      "model_cached_files": len(representatives),
                      "sns_scored_files": len(representatives),
                      "afc_5_percent": next(r for r in output_metrics if r["budget_percent"] == 5),
                      "afc_10_percent": next(r for r in output_metrics if r["budget_percent"] == 10)},
                     indent=2))


if __name__ == "__main__":
    main()
