"""Evaluate frozen CEB test-soundscape policies against valid expert boxes."""
from __future__ import annotations

from collections import Counter, defaultdict
import argparse
import csv
import importlib.metadata as md
import json
from pathlib import Path, PurePosixPath
import sys

import numpy as np

from birdnet_budget_compare import POLICIES, select_model
from evaluate_hsn_external import digest, load_scores, rows, write
from selection_benchmark import BUDGET_PERCENTAGES, FEATURE_CONFIG, audio_features, corpus_similarity, mel_filterbank, select_indices


def load_valid_reference(csv_path, manifest_rows, model_scientific):
    source = rows(csv_path)
    if len(source) != 15064:
        raise ValueError("Official CEB test annotation row count changed")
    paths = {r["source_path"]: r for r in manifest_rows}
    if len(paths) != 147 or {r["filepath"] for r in source} != set(paths):
        raise ValueError("CEB reference/filepath join differs from frozen cohort")
    by_file = defaultdict(set)
    windows = defaultdict(set)
    valid_count = zero_count = 0
    species_row_counts = Counter()
    for row in source:
        status = row["label_status"]
        if status not in {"valid", "zero_area_box"}:
            raise ValueError(f"Unexpected CEB label status: {status}")
        name = paths[row["filepath"]]["filename"]
        begin, end = float(row["start_time"]), float(row["end_time"])
        duration = float(paths[row["filepath"]]["duration_seconds"])
        if not 0 <= begin <= end <= duration + 1e-6:
            raise ValueError(f"Annotation outside actual audio: {name}")
        if status == "zero_area_box":
            zero_count += 1
            if begin != end or float(row["low_freq"]) != float(row["high_freq"]):
                raise ValueError("Source zero-area status inconsistent with box")
            continue
        valid_count += 1
        if begin == end or not row["scientific_name"]:
            raise ValueError("Degenerate valid CEB label")
        species = row["scientific_name"]
        species_row_counts[species] += 1
        by_file[name].add(species)
        first, last = int(begin // 5), int((end - 1e-9) // 5)
        for window in range(first, max(first, last) + 1):
            windows[name].add((species, window))
    if valid_count != 15046 or zero_count != 18:
        raise ValueError("CEB source label status counts changed")
    names = [r["filename"] for r in manifest_rows]
    species = sorted(set().union(*(by_file[n] for n in names)))
    if len(species) != 58 or any(not by_file[n] for n in names):
        raise ValueError("CEB primary reference denominator changed")
    supported = sorted(set(species) & model_scientific)
    if len(supported) != 55:
        raise ValueError("CEB exact BirdNET vocabulary support changed")
    crosswalk = [{"scientific_name": s, "valid_annotation_rows": species_row_counts[s],
                  "birdnet_exact_scientific_match": int(s in model_scientific)} for s in species]
    return by_file, windows, species, supported, crosswalk


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--manifest", type=Path, required=True)
    p.add_argument("--audio-dir", type=Path, required=True)
    p.add_argument("--reference-csv", type=Path, required=True)
    p.add_argument("--score-dir", type=Path, required=True)
    p.add_argument("--output-dir", type=Path, required=True)
    args = p.parse_args()
    if args.output_dir.exists():
        raise FileExistsError(args.output_dir)
    manifest_rows = sorted(rows(args.manifest), key=lambda r: r["filename"])
    names = [r["filename"] for r in manifest_rows]
    if len(names) != 147 or len(set(names)) != 147 or {p.name for p in args.audio_dir.iterdir()} != set(names):
        raise ValueError("Frozen 147-file audio membership mismatch")
    costs = np.array([int(r["file_size_bytes"]) for r in manifest_rows], dtype=np.int64)
    for r in manifest_rows:
        path = args.audio_dir / r["filename"]
        if path.stat().st_size != int(r["file_size_bytes"]) or digest(path) != r["sha256"]:
            raise ValueError(f"Audio identity mismatch: {path.name}")
    profile_matrix, confidence, model_labels, model_provenance = load_scores(args.score_dir, args.manifest, names)
    bank = mel_filterbank()
    features = np.vstack([audio_features(args.audio_dir / name, bank) for name in names])
    similarity, scaling = corpus_similarity(features)
    other = similarity.copy()
    np.fill_diagonal(other, -np.inf)
    raw_novelty = 1 - np.max(other, axis=1)
    lo, hi = float(raw_novelty.min()), float(raw_novelty.max())
    novelty = (raw_novelty - lo) / (hi - lo) if hi > lo else np.zeros(len(names))
    total = int(costs.sum())
    baseline_policies = ("smallest_first", "fifo_filename_artificial", "acoustic_facility_per_byte")
    plans = []
    for percent in BUDGET_PERCENTAGES:
        cap = total * percent // 100
        tasks = [(policy, 0) for policy in (*POLICIES, *baseline_policies)] + [("random", seed) for seed in range(100)]
        for policy, seed in tasks:
            if policy in POLICIES:
                chosen = select_model(names, costs, cap, policy, confidence, novelty, profile_matrix)
            else:
                chosen = select_indices(names, costs, cap, policy, similarity=similarity, seed=seed)
            used = sum(int(costs[i]) for i in chosen)
            if len(chosen) != len(set(chosen)) or used > cap:
                raise ValueError("Selection violates byte cap or uniqueness")
            if (percent == 0 and chosen) or (percent == 100 and len(chosen) != 147):
                raise ValueError("Selection boundary failure")
            plans.append((percent, cap, policy, seed, chosen, used))
    # Reference labels enter only after every selection above is frozen.
    model_labels_path = Path("models/birdnet_cache/acoustic-models/v2.4/tf/labels/en_us.txt")
    model_scientific = {x.split("_", 1)[0] for x in model_labels_path.read_text(encoding="utf-8").splitlines()}
    by_file, windows, species, supported, crosswalk = load_valid_reference(args.reference_csv, manifest_rows, model_scientific)
    species_file_counts = Counter(s for n in names for s in by_file[n])
    species_window_counts = Counter(s for n in names for s, _ in windows[n])
    metrics, selections, per_species = [], [], []
    for percent, cap, policy, seed, chosen, used in plans:
        selected = set(chosen)
        kept_files = Counter(s for i in chosen for s in by_file[names[i]])
        kept_windows = Counter(s for i in chosen for s, _ in windows[names[i]])
        common = {"run_id": f"{policy}_s{seed:03d}_b{percent:03d}", "policy": policy,
                  "seed": seed, "budget_percent": percent, "budget_bytes": cap}
        metrics.append({**common, "selected_files": len(chosen), "selected_bytes": used,
                        "unused_budget_bytes": cap - used, "candidate_files": 147, "candidate_bytes": total,
                        "named_species_represented": len(kept_files), "named_species_denominator": 58,
                        "named_species_coverage": len(kept_files) / 58,
                        "exact_vocab_species_represented": sum(s in kept_files for s in supported),
                        "exact_vocab_species_denominator": 55,
                        "exact_vocab_species_coverage": sum(s in kept_files for s in supported) / 55,
                        "species_file_presences_retained": sum(kept_files.values()),
                        "species_file_presences_total": sum(species_file_counts.values()),
                        "species_window_presences_retained": sum(kept_windows.values()),
                        "species_window_presences_total": sum(species_window_counts.values()),
                        "macro_species_file_retention": float(np.mean([kept_files[s] / species_file_counts[s] for s in species])),
                        "macro_species_window_retention": float(np.mean([kept_windows[s] / species_window_counts[s] for s in species]))})
        ranks = {i: k + 1 for k, i in enumerate(chosen)}
        selections.extend({**common, "filename": name, "file_size_bytes": int(costs[i]),
                           "selected": int(i in selected), "selection_rank": ranks.get(i, "")}
                          for i, name in enumerate(names))
        per_species.extend({**common, "scientific_name": s, "birdnet_exact_scientific_match": int(s in supported),
                            "candidate_files": species_file_counts[s], "selected_files": kept_files[s],
                            "candidate_windows": species_window_counts[s], "selected_windows": kept_windows[s]}
                           for s in species)
    args.output_dir.mkdir(parents=True, exist_ok=False)
    np.save(args.output_dir / "acoustic_features.npy", features)
    np.save(args.output_dir / "similarity.npy", similarity)
    write(args.output_dir / "crosswalk.csv", crosswalk)
    write(args.output_dir / "metrics.csv", metrics)
    write(args.output_dir / "selections.csv", selections)
    write(args.output_dir / "per_species.csv", per_species)
    provenance = {"protocol_sha256": digest(Path(__file__).with_name("CEB_EXTERNAL_PROTOCOL_V1.md")),
                  "script_sha256": digest(Path(__file__)), "manifest_sha256": digest(args.manifest),
                  "reference_csv_sha256": digest(args.reference_csv),
                  "birdnet_segment_sha256": digest(args.score_dir / "segment_predictions.csv"),
                  "birdnet_file_scores_sha256": digest(args.score_dir / "file_scores.csv"),
                  "model_cache_files": model_provenance["model_cache_files"],
                  "model_label_file_sha256": digest(model_labels_path),
                  "selection_code_sha256": digest(Path(__file__).with_name("birdnet_budget_compare.py")),
                  "baseline_code_sha256": digest(Path(__file__).with_name("selection_benchmark.py")),
                  "feature_config": FEATURE_CONFIG, "scaling": scaling,
                  "python": sys.version, "numpy": md.version("numpy"),
                  "scipy": md.version("scipy"), "soundfile": md.version("soundfile"),
                  "files": 147, "source_annotation_rows": 15064,
                  "valid_annotation_rows": 15046, "zero_area_box_rows_excluded": 18,
                  "named_species": 58, "exact_vocab_species": 55,
                  "candidate_bytes": total, "birdnet_profile_label_count": len(model_labels),
                  "run_count": len(metrics)}
    (args.output_dir / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")
    print(f"Saved {len(metrics)} fixed-policy runs over {len(names)} CEB test soundscapes")


if __name__ == "__main__":
    main()
