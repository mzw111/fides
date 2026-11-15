"""Evaluate frozen BirdNET policies at the exact existing OGG byte caps.

Selection functions receive model outputs, bytes and unlabeled acoustics only.
Metadata labels enter after all selections have been frozen.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

from selection_benchmark import BUDGET_PERCENTAGES, evaluate_selection, write_csv


POLICIES = ("confidence_first", "confidence_per_byte",
            "predicted_species_coverage_per_byte", "fides_inspired_confidence_novelty_per_byte")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def select_model(names: list[str], costs: np.ndarray, cap: int, policy: str,
                 confidence: np.ndarray, novelty: np.ndarray,
                 profiles: np.ndarray) -> list[int]:
    """Pure policy: deliberately no metadata labels in this signature."""
    if policy not in POLICIES:
        raise ValueError(policy)
    if cap < 0 or len(names) != len(set(names)) or np.any(costs <= 0):
        raise ValueError("Invalid names, costs or cap")
    n = len(names)
    if confidence.shape != (n,) or novelty.shape != (n,) or profiles.shape[0] != n:
        raise ValueError("Model feature dimensions differ from candidates")
    if not np.isfinite(confidence).all() or not np.isfinite(novelty).all() or not np.isfinite(profiles).all():
        raise ValueError("Nonfinite model score")
    if policy == "confidence_first":
        order = sorted(range(n), key=lambda i: (-confidence[i], names[i]))
    elif policy == "confidence_per_byte":
        order = sorted(range(n), key=lambda i: (-confidence[i] / costs[i], names[i]))
    elif policy == "fides_inspired_confidence_novelty_per_byte":
        values = (0.65 * confidence + 0.35 * novelty) / costs
        order = sorted(range(n), key=lambda i: (-values[i], names[i]))
    else:
        chosen, remaining = [], set(range(n))
        covered = np.zeros(profiles.shape[1], dtype=float)
        available = int(cap)
        while remaining:
            feasible = sorted((i for i in remaining if costs[i] <= available), key=lambda i: names[i])
            if not feasible:
                break
            gains = np.maximum(profiles[feasible] - covered, 0).sum(axis=1)
            scores = gains / costs[feasible]
            winner = feasible[int(np.argmax(scores))]
            chosen.append(winner)
            remaining.remove(winner)
            available -= int(costs[winner])
            covered = np.maximum(covered, profiles[winner])
        return chosen
    chosen, available = [], int(cap)
    for i in order:
        if costs[i] <= available:
            chosen.append(i)
            available -= int(costs[i])
    return chosen


def load_inputs(manifest: Path, baseline: Path, scores: Path, protocol: Path):
    original = sorted(read_csv(manifest), key=lambda r: r["filename"])
    frozen = read_csv(baseline / "input_manifest.csv")
    if len(original) != len(frozen) or original != frozen:
        raise ValueError("Original manifest and prior run input manifest differ")
    names = [r["filename"] for r in original]
    if len(set(names)) != len(names):
        raise ValueError("Duplicate input name")
    costs = np.array([int(r["file_size_bytes"]) for r in original], dtype=np.int64)
    labels = [r["scientific_name"] for r in original]
    provenance = json.loads((scores / "provenance.json").read_text(encoding="utf-8"))
    if provenance["manifest_sha256"] != sha256(manifest) or provenance["processed_files"] != len(names):
        raise ValueError("Score cache does not cover this exact manifest")
    if provenance["segment_csv_sha256"] != sha256(scores / "segment_predictions.csv"):
        raise ValueError("Segment score hash mismatch")
    if provenance["file_scores_csv_sha256"] != sha256(scores / "file_scores.csv"):
        raise ValueError("File score hash mismatch")
    if provenance["birdnet_package"] != "1.4.0" or provenance["model_version"] != "2.4":
        raise ValueError("BirdNET package/model version differs from frozen protocol")
    if not protocol.exists():
        raise FileNotFoundError(protocol)
    all_scores = read_csv(scores / "file_scores.csv")
    score_rows = {r["filename"]: r for r in all_scores}
    if len(score_rows) != len(all_scores) or set(score_rows) != set(names):
        raise ValueError("Missing or extra file score")
    profiles = defaultdict(dict)
    segment_counts = Counter()
    for hit in read_csv(scores / "segment_predictions.csv"):
        name = Path(hit["input"]).name
        if name not in score_rows:
            raise ValueError(f"Unexpected segment input {name}")
        species = hit["species_name"]
        value = float(hit["confidence"])
        if not species or not np.isfinite(value) or not 0 <= value <= 1:
            raise ValueError(f"Invalid segment score for {name}")
        profiles[name][species] = max(profiles[name].get(species, 0), value)
        segment_counts[name] += 1
    species_list = sorted(set().union(*(set(profiles[name]) for name in names)))
    if not species_list:
        raise ValueError("No model labels in cache")
    confidence = np.empty(len(names), dtype=float)
    for i, row in enumerate(original):
        name = row["filename"]
        score = score_rows[name]
        if score["input_sha256"] != row["sha256"] or int(score["segment_detection_rows"]) != segment_counts[name]:
            raise ValueError(f"Score identity/count mismatch: {name}")
        if not segment_counts[name]:
            raise ValueError(f"No BirdNET rows: {name}")
        confidence[i] = float(score["max_confidence"])
        if not np.isclose(confidence[i], max(profiles[name].values()), atol=1e-6, rtol=0):
            raise ValueError(f"Max score differs from saved segments: {name}")
    profile_matrix = np.array([[profiles[name].get(species, 0.) for species in species_list]
                               for name in names], dtype=float)
    index = read_csv(baseline / "feature_index.csv")
    if [r["filename"] for r in index] != names:
        raise ValueError("Acoustic similarity order differs")
    similarity = np.load(baseline / "similarity.npy", allow_pickle=False)
    if similarity.shape != (len(names), len(names)) or not np.isfinite(similarity).all():
        raise ValueError("Invalid saved similarity matrix")
    # Self similarity must not erase the nearest other recording's novelty.
    other = similarity.copy()
    np.fill_diagonal(other, -np.inf)
    raw_novelty = 1 - np.max(other, axis=1) if len(names) > 1 else np.zeros(1)
    lo, hi = float(raw_novelty.min()), float(raw_novelty.max())
    novelty = (raw_novelty - lo) / (hi - lo) if hi > lo else np.zeros(len(names))
    return original, names, costs, labels, similarity, confidence, novelty, profile_matrix, score_rows, provenance


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--manifest", type=Path, required=True)
    p.add_argument("--baseline-dir", type=Path, required=True)
    p.add_argument("--score-dir", type=Path, required=True)
    p.add_argument("--output-dir", type=Path, required=True)
    args = p.parse_args()
    if args.output_dir.exists():
        raise FileExistsError(f"Use a new output directory: {args.output_dir}")
    protocol = Path(__file__).with_name("BIRDNET_PROTOCOL_V1.md")
    (rows, names, costs, labels, similarity, confidence, novelty, profiles,
     score_rows, provenance) = load_inputs(args.manifest, args.baseline_dir, args.score_dir, protocol)
    total = int(costs.sum())
    counts = Counter(labels)
    plans = []
    for percent in BUDGET_PERCENTAGES:
        cap = total * percent // 100
        for policy in POLICIES:
            chosen = select_model(names, costs, cap, policy, confidence, novelty, profiles)
            if sum(int(costs[i]) for i in chosen) > cap or (percent == 0 and chosen) or (percent == 100 and len(chosen) != len(names)):
                raise AssertionError(f"Budget boundary failed: {policy} {percent}")
            if chosen != select_model(names, costs, cap, policy, confidence, novelty, profiles):
                raise AssertionError("Nondeterministic selection")
            plans.append((percent, cap, policy, chosen))
    # No metadata label is passed into or read by the selection routine above.
    args.output_dir.mkdir(parents=True, exist_ok=False)
    metrics, species_metrics, selections = [], [], []
    for percent, cap, policy, chosen in plans:
        run_id = f"{policy}_b{percent:03d}"
        common = {"run_id": run_id, "policy": policy, "budget_percent": percent,
                  "budget_bytes": cap, "seed": 0}
        values = evaluate_selection(chosen, costs, labels, similarity)
        metrics.append({**common, **values, "candidate_files": len(names),
                        "candidate_bytes": total, "selected_byte_fraction": values["selected_bytes"] / total})
        ranks = {i: rank + 1 for rank, i in enumerate(chosen)}
        for i, name in enumerate(names):
            selections.append({**common, "filename": name, "file_size_bytes": int(costs[i]),
                               "selected": int(i in ranks), "selection_rank": ranks.get(i, "")})
        retained = Counter(labels[i] for i in chosen)
        for label in sorted(counts):
            species_metrics.append({**common, "scientific_name": label,
                                    "candidate_recordings": counts[label],
                                    "selected_recordings": retained[label],
                                    "recording_retention": retained[label] / counts[label]})
    write_csv(args.output_dir / "metrics.csv", metrics)
    write_csv(args.output_dir / "per_species_retention.csv", species_metrics)
    write_csv(args.output_dir / "selections.csv", selections)
    # Retain the original pilot baselines verbatim; do not merge cohorts.
    original_summary = read_csv(args.baseline_dir / "summary.csv")
    if any(int(r["budget_bytes"]) != total * int(r["budget_percent"]) // 100 for r in original_summary):
        raise ValueError("Prior baseline caps differ")
    combined = [{"source": "existing_saved_run", **r} for r in original_summary]
    combined += [{"source": "birdnet_model_run", "policy": r["policy"],
                  "budget_percent": r["budget_percent"], "budget_bytes": r["budget_bytes"],
                  "runs": 1, **{k + "_mean": r[k] for k in ("selected_files", "selected_bytes",
                      "selected_byte_fraction", "species_represented", "species_coverage",
                      "macro_species_recording_retention", "micro_recording_retention",
                      "acoustic_facility_objective")}} for r in metrics]
    fields = list(dict.fromkeys(k for row in combined for k in row))
    write_csv(args.output_dir / "combined_summary.csv", combined, fields)
    cross_tab = Counter((labels[i], score_rows[name]["top_predicted_species"])
                        for i, name in enumerate(names))
    write_csv(args.output_dir / "primary_label_vs_model_top_label.csv",
              ({"metadata_primary_scientific_name": truth,
                "model_top_label_raw": predicted, "recordings": count}
               for (truth, predicted), count in sorted(cross_tab.items())))
    run = {"status": "exploratory; cohorts previously inspected", "script_sha256": sha256(Path(__file__)),
           "protocol_sha256": sha256(protocol), "manifest_sha256": sha256(args.manifest),
           "baseline_summary_sha256": sha256(args.baseline_dir / "summary.csv"),
           "baseline_similarity_sha256": sha256(args.baseline_dir / "similarity.npy"),
           "score_provenance_sha256": sha256(args.score_dir / "provenance.json"),
           "score_cache": provenance, "argv": sys.argv, "candidate_files": len(names),
           "candidate_bytes": total, "metadata_species": len(counts),
           "budget_unit": "original OGG bytes", "budget_percentages": BUDGET_PERCENTAGES,
           "policies": POLICIES, "selection_label_blind": True,
           "interpretation": "metadata primary-label retention, not complete audible biodiversity; BirdNET may have XC training overlap"}
    (args.output_dir / "run_config.json").write_text(json.dumps(run, indent=2) + "\n", encoding="utf-8")
    write_csv(args.output_dir / "artifact_hashes.csv",
              ({"path": path.name, "bytes": path.stat().st_size, "sha256": sha256(path)}
               for path in sorted(args.output_dir.iterdir()) if path.is_file()))
    print(f"Saved {len(metrics)} frozen model policy/budget runs for {len(names)} recordings")


if __name__ == "__main__":
    main()
