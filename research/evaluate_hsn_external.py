"""Evaluate frozen HSN soundscape selectors against expert multi-label references."""
from __future__ import annotations

from collections import Counter, defaultdict
import argparse
import csv
import hashlib
import importlib.metadata as md
import json
from pathlib import Path
import sys

import numpy as np

from birdnet_budget_compare import POLICIES, select_model
from selection_benchmark import BUDGET_PERCENTAGES, FEATURE_CONFIG, audio_features, corpus_similarity, mel_filterbank, select_indices


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write(path, values):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(values[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(values)


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1048576), b""):
            h.update(block)
    return h.hexdigest()


def load_reference(reference, names):
    species_rows = rows(reference / "species.csv")
    lookup = {r["Species eBird Code"]: r for r in species_rows}
    if len(lookup) != 22 or "????" not in lookup:
        raise ValueError("Source species table changed")
    source = rows(reference / "annotations.csv")
    if len(source) != 10976 or {r["Filename"] for r in source} != set(names):
        raise ValueError("Source annotation coverage changed")
    by_file = defaultdict(set)
    windows = defaultdict(set)
    point_events = 0
    for r in source:
        name, code = r["Filename"], r["Species eBird Code"]
        if code not in lookup:
            raise ValueError(f"Unknown source code {code}")
        begin, end = float(r["Start Time (s)"]), float(r["End Time (s)"])
        if not (0 <= begin <= end <= 600):
            raise ValueError("Invalid source annotation interval")
        if begin == end:
            point_events += 1
        if code == "????":
            continue
        by_file[name].add(code)
        first = min(119, int(begin // 5))
        last = min(119, int((end - 1e-9) // 5)) if end > begin else first
        for window in range(first, max(first, last) + 1):
            windows[name].add((code, window))
    named = set(lookup) - {"????"}
    if len(named) != 21 or set.union(*(by_file[n] for n in names)) != named:
        raise ValueError("Named-source species denominator changed")
    return lookup, by_file, windows, point_events


def load_scores(score_dir, manifest, names):
    provenance = json.loads((score_dir / "provenance.json").read_text(encoding="utf-8"))
    if provenance["manifest_sha256"] != digest(manifest) or provenance["processed_files"] != len(names):
        raise ValueError("BirdNET score cohort mismatch")
    if provenance["segment_csv_sha256"] != digest(score_dir / "segment_predictions.csv"):
        raise ValueError("BirdNET score hash mismatch")
    if provenance["file_scores_csv_sha256"] != digest(score_dir / "file_scores.csv"):
        raise ValueError("BirdNET file-score hash mismatch")
    if provenance["birdnet_package"] != "1.4.0" or provenance["model_version"] != "2.4":
        raise ValueError("BirdNET runtime mismatch")
    file_scores = {r["filename"]: r for r in rows(score_dir / "file_scores.csv")}
    if set(file_scores) != set(names):
        raise ValueError("Incomplete BirdNET scores")
    input_hashes = {r["filename"]: r["sha256"] for r in rows(manifest)}
    if any(file_scores[n]["input_sha256"] != input_hashes[n] for n in names):
        raise ValueError("BirdNET scores do not match the source FLAC hashes")
    profiles = defaultdict(dict)
    segment_counts = Counter()
    for hit in rows(score_dir / "segment_predictions.csv"):
        name = Path(hit["input"]).name
        if name not in file_scores:
            raise ValueError("Unexpected score filename")
        label, score = hit["species_name"], float(hit["confidence"])
        if not label or not np.isfinite(score) or not 0 <= score <= 1:
            raise ValueError("Invalid BirdNET prediction")
        profiles[name][label] = max(score, profiles[name].get(label, 0.0))
        segment_counts[name] += 1
    labels = sorted(set().union(*(set(profiles[n]) for n in names)))
    if not labels or any(not profiles[n] for n in names):
        raise ValueError("Missing BirdNET segment scores")
    if any(int(file_scores[n]["segment_detection_rows"]) != segment_counts[n] for n in names):
        raise ValueError("BirdNET segment count mismatch")
    matrix = np.array([[profiles[name].get(label, 0.0) for label in labels] for name in names])
    confidence = np.array([float(file_scores[name]["max_confidence"]) for name in names])
    if not np.allclose(confidence, matrix.max(axis=1), atol=1e-6, rtol=0):
        raise ValueError("File-score confidence mismatch")
    return matrix, confidence, labels, provenance


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--manifest", type=Path, required=True)
    p.add_argument("--audio-dir", type=Path, required=True)
    p.add_argument("--reference-dir", type=Path, required=True)
    p.add_argument("--score-dir", type=Path, required=True)
    p.add_argument("--output-dir", type=Path, required=True)
    args = p.parse_args()
    if args.output_dir.exists():
        raise FileExistsError(args.output_dir)
    manifest_rows = sorted(rows(args.manifest), key=lambda r: r["filename"])
    names = [r["filename"] for r in manifest_rows]
    if len(names) != 100 or len(set(names)) != 100 or {p.name for p in args.audio_dir.iterdir()} != set(names):
        raise ValueError("Frozen 100-file audio membership mismatch")
    costs = np.array([int(r["file_size_bytes"]) for r in manifest_rows], dtype=np.int64)
    for r in manifest_rows:
        path = args.audio_dir / r["filename"]
        if path.stat().st_size != int(r["file_size_bytes"]) or digest(path) != r["sha256"]:
            raise ValueError(f"Audio identity mismatch: {path.name}")
    lookup, by_file, windows, point_events = load_reference(args.reference_dir, names)
    model_labels_path = Path("models/birdnet_cache/acoustic-models/v2.4/tf/labels/en_us.txt")
    model_scientific = {x.split("_", 1)[0] for x in model_labels_path.read_text(encoding="utf-8").splitlines()}
    crosswalk = [{"code": code, "scientific_name": lookup[code]["Scientific Name"],
                  "common_name": lookup[code]["Common Name"],
                  "birdnet_scientific_name_match": int(lookup[code]["Scientific Name"] in model_scientific)}
                 for code in sorted(lookup) if code != "????"]
    if sum(r["birdnet_scientific_name_match"] for r in crosswalk) != 21:
        raise ValueError("Not all 21 expert species map to the pinned BirdNET label list")
    profile_matrix, confidence, model_labels, model_provenance = load_scores(args.score_dir, args.manifest, names)
    bank = mel_filterbank()
    features = np.vstack([audio_features(args.audio_dir / name, bank) for name in names])
    similarity, scaling = corpus_similarity(features)
    other = similarity.copy()
    np.fill_diagonal(other, -np.inf)
    raw_novelty = 1 - np.max(other, axis=1)
    lo, hi = float(raw_novelty.min()), float(raw_novelty.max())
    novelty = (raw_novelty - lo) / (hi - lo) if hi > lo else np.zeros(len(names))
    all_species = sorted({code for name in names for code in by_file[name]})
    species_file_counts = Counter(code for name in names for code in by_file[name])
    species_window_counts = Counter(code for name in names for code, _ in windows[name])
    total_windows = sum(len(windows[name]) for name in names)
    total = int(costs.sum())
    metrics, selections, per_species = [], [], []
    baseline_policies = ("smallest_first", "fifo_filename_artificial", "acoustic_facility_per_byte")
    for percent in BUDGET_PERCENTAGES:
        cap = total * percent // 100
        tasks = [(policy, 0) for policy in (*POLICIES, *baseline_policies)] + [("random", seed) for seed in range(100)]
        for policy, seed in tasks:
            if policy in POLICIES:
                chosen = select_model(names, costs, cap, policy, confidence, novelty, profile_matrix)
            else:
                chosen = select_indices(names, costs, cap, policy, similarity=similarity, seed=seed)
            if len(chosen) != len(set(chosen)) or sum(int(costs[i]) for i in chosen) > cap:
                raise ValueError("Selection violates byte budget or uniqueness")
            if (percent == 0 and chosen) or (percent == 100 and len(chosen) != 100):
                raise ValueError("Selection boundary failure")
            selected = set(chosen)
            retained_species = set.union(*(by_file[names[i]] for i in chosen)) if chosen else set()
            retained_files = Counter(code for i in chosen for code in by_file[names[i]])
            retained_windows = Counter(code for i in chosen for code, _ in windows[names[i]])
            used = sum(int(costs[i]) for i in chosen)
            common = {"run_id": f"{policy}_s{seed:03d}_b{percent:03d}", "policy": policy,
                      "seed": seed, "budget_percent": percent, "budget_bytes": cap}
            metrics.append({**common, "selected_files": len(chosen), "selected_bytes": used,
                            "unused_budget_bytes": cap - used, "candidate_files": 100,
                            "candidate_bytes": total, "named_species_represented": len(retained_species),
                            "named_species_denominator": len(all_species),
                            "named_species_coverage": len(retained_species) / len(all_species),
                            "species_file_presences_retained": sum(retained_files.values()),
                            "species_file_presences_total": sum(species_file_counts.values()),
                            "species_window_presences_retained": sum(retained_windows.values()),
                            "species_window_presences_total": total_windows,
                            "macro_species_file_retention": float(np.mean([retained_files[c] / species_file_counts[c] for c in all_species])),
                            "macro_species_window_retention": float(np.mean([retained_windows[c] / species_window_counts[c] for c in all_species]))})
            rank = {i: k + 1 for k, i in enumerate(chosen)}
            selections.extend({**common, "filename": name, "file_size_bytes": int(costs[i]),
                               "selected": int(i in selected), "selection_rank": rank.get(i, "")}
                              for i, name in enumerate(names))
            per_species.extend({**common, "species_code": code,
                                "scientific_name": lookup[code]["Scientific Name"],
                                "candidate_files": species_file_counts[code],
                                "selected_files": retained_files[code],
                                "candidate_windows": species_window_counts[code],
                                "selected_windows": retained_windows[code]}
                               for code in all_species)
    args.output_dir.mkdir(parents=True, exist_ok=False)
    np.save(args.output_dir / "acoustic_features.npy", features)
    np.save(args.output_dir / "similarity.npy", similarity)
    write(args.output_dir / "crosswalk.csv", crosswalk)
    write(args.output_dir / "metrics.csv", metrics)
    write(args.output_dir / "selections.csv", selections)
    write(args.output_dir / "per_species.csv", per_species)
    provenance = {"protocol_sha256": digest(Path(__file__).with_name("HSN_EXTERNAL_PROTOCOL_V1.md")),
                  "script_sha256": digest(Path(__file__)), "manifest_sha256": digest(args.manifest),
                  "annotations_sha256": digest(args.reference_dir / "annotations.csv"),
                  "species_sha256": digest(args.reference_dir / "species.csv"),
                  "birdnet_segment_sha256": digest(args.score_dir / "segment_predictions.csv"),
                  "birdnet_file_scores_sha256": digest(args.score_dir / "file_scores.csv"),
                  "model_files": model_provenance["model_cache_files"], "model_label_file_sha256": digest(model_labels_path),
                  "selection_code_sha256": digest(Path(__file__).with_name("birdnet_budget_compare.py")),
                  "baseline_code_sha256": digest(Path(__file__).with_name("selection_benchmark.py")),
                  "feature_config": FEATURE_CONFIG, "scaling": scaling,
                  "python": sys.version, "numpy": md.version("numpy"),
                  "scipy": md.version("scipy"), "soundfile": md.version("soundfile"),
                  "files": 100, "source_annotation_rows": 10976,
                  "source_zero_duration_annotation_rows": point_events,
                  "source_unidentified_annotation_rows": 680,
                  "named_species": 21, "candidate_bytes": total,
                  "birdnet_profile_label_count": len(model_labels),
                  "run_count": len(metrics)}
    (args.output_dir / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")
    print(f"Saved {len(metrics)} fixed-policy runs over {len(names)} expert-labeled HSN soundscapes")


if __name__ == "__main__":
    main()
