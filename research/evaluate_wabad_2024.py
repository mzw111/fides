"""Evaluate the frozen WABAD 2024 whole-WAV byte-budget protocol."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
import importlib.metadata as md
import json
from pathlib import Path
import sys

import numpy as np

from birdnet_budget_compare import POLICIES, select_model
from evaluate_hsn_external import digest, load_scores, rows, write
from selection_benchmark import (BUDGET_PERCENTAGES, FEATURE_CONFIG, audio_features,
                                 corpus_similarity, mel_filterbank, select_indices)


def reference_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="latin1", newline="") as stream:
        return list(csv.DictReader(stream))


def load_reference(path: Path, manifest: list[dict[str, str]]):
    source = [r for r in reference_rows(path) if r["Site"] in {"DEVA", "PGF"}]
    names = {r["filename"] for r in manifest}
    by_file: dict[str, set[str]] = defaultdict(set)
    windows: dict[str, set[tuple[str, int]]] = defaultdict(set)
    durations = {r["filename"]: float(r["duration_seconds"]) for r in manifest}
    rates = {r["filename"]: int(r["sample_rate_hz"]) for r in manifest}
    if len(source) != 1243 or {r["Recording"] for r in source} != names:
        raise ValueError("WABAD frozen reference row/file membership changed")
    for row in source:
        name, species = row["Recording"], row["Species"]
        start, end = float(row["Begin_Time_(s)"]), float(row["End_Time_(s)"])
        low, high = float(row["Low_Freq_(Hz)"]), float(row["High_Freq_(Hz)"])
        if (not species.strip() or not 0 <= start < end <= durations[name] + 1e-6
                or not 0 <= low < high <= rates[name] / 2 + 1e-6):
            raise ValueError(f"Invalid WABAD reference row: {name}")
        if row["Site"] != next(r["site_id"] for r in manifest if r["filename"] == name):
            raise ValueError("WABAD site/reference mismatch")
        by_file[name].add(species)
        for k in range(int(start // 5), int((end - 1e-9) // 5) + 1):
            windows[name].add((species, k))
    if len(set().union(*by_file.values())) != 33 or any(not by_file[n] for n in names):
        raise ValueError("WABAD primary species denominator changed")
    return by_file, windows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--audio-dir", type=Path, required=True)
    parser.add_argument("--reference-csv", type=Path, required=True)
    parser.add_argument("--score-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    if args.output_dir.exists():
        raise FileExistsError(args.output_dir)
    manifest = sorted(rows(args.manifest), key=lambda r: r["filename"])
    names = [r["filename"] for r in manifest]
    if (len(names) != 60 or len(set(names)) != 60
            or Counter(r["site_id"] for r in manifest) != {"DEVA": 30, "PGF": 30}
            or {p.name for p in args.audio_dir.iterdir()} != set(names)):
        raise ValueError("Frozen WABAD 30+30 file membership differs")
    for row in manifest:
        path = args.audio_dir / row["filename"]
        if path.stat().st_size != int(row["file_size_bytes"]) or digest(path) != row["sha256"]:
            raise ValueError(f"WABAD audio identity mismatch: {path.name}")
    costs_all = np.array([int(r["file_size_bytes"]) for r in manifest], dtype=np.int64)
    profiles_all, confidence_all, model_labels, model_provenance = load_scores(
        args.score_dir, args.manifest, names)
    bank = mel_filterbank()
    features_all = np.vstack([audio_features(args.audio_dir / n, bank) for n in names])
    pools = {"ALL60": list(range(60)),
             "DEVA30": [i for i, r in enumerate(manifest) if r["site_id"] == "DEVA"],
             "PGF30": [i for i, r in enumerate(manifest) if r["site_id"] == "PGF"]}
    similarity_by_pool, scaling_by_pool = {}, {}
    plans = []
    baselines = ("smallest_first", "fifo_filename_artificial", "acoustic_facility_per_byte")
    tasks = [(p, 0) for p in (*POLICIES, *baselines)] + [("random", s) for s in range(100)]
    for pool, indices in pools.items():
        local_names = [names[i] for i in indices]
        costs = costs_all[indices]
        profiles, confidence = profiles_all[indices], confidence_all[indices]
        similarity, scaling = corpus_similarity(features_all[indices])
        similarity_by_pool[pool], scaling_by_pool[pool] = similarity, scaling
        other = similarity.copy()
        np.fill_diagonal(other, -np.inf)
        raw_novelty = 1 - np.max(other, axis=1)
        lo, hi = float(raw_novelty.min()), float(raw_novelty.max())
        novelty = ((raw_novelty - lo) / (hi - lo) if hi > lo
                   else np.zeros(len(local_names)))
        total = int(costs.sum())
        for percent in BUDGET_PERCENTAGES:
            cap = total * percent // 100
            for policy, seed in tasks:
                if policy in POLICIES:
                    chosen = select_model(local_names, costs, cap, policy,
                                          confidence, novelty, profiles)
                else:
                    chosen = select_indices(local_names, costs, cap, policy,
                                            similarity=similarity, seed=seed)
                used = sum(int(costs[i]) for i in chosen)
                if (len(chosen) != len(set(chosen)) or used > cap
                        or (percent == 0 and chosen)
                        or (percent == 100 and len(chosen) != len(indices))):
                    raise ValueError("WABAD policy selection violates frozen budget")
                plans.append((pool, indices, percent, cap, policy, seed, chosen, used))

    # No expert reference is loaded until all label-blind plans exist.
    by_file, windows = load_reference(args.reference_csv, manifest)
    label_path = Path("models/birdnet_cache/acoustic-models/v2.4/tf/labels/en_us.txt")
    model_scientific = {line.split("_", 1)[0] for line in label_path.read_text(encoding="utf-8").splitlines()}
    metrics, selections, per_species, crosswalk = [], [], [], []
    for pool, indices in pools.items():
        local_names = [names[i] for i in indices]
        species = sorted(set().union(*(by_file[n] for n in local_names)))
        crosswalk.extend({"pool": pool, "scientific_name": s,
                          "birdnet_exact_scientific_match": int(s in model_scientific)}
                         for s in species)
    for pool, indices, percent, cap, policy, seed, chosen, used in plans:
        local_names = [names[i] for i in indices]
        costs = costs_all[indices]
        species = sorted(set().union(*(by_file[n] for n in local_names)))
        supported = set(species) & model_scientific
        total_files = Counter(s for n in local_names for s in by_file[n])
        total_windows = Counter(s for n in local_names for s, _ in windows[n])
        selected_files = Counter(s for i in chosen for s in by_file[local_names[i]])
        selected_windows = Counter(s for i in chosen for s, _ in windows[local_names[i]])
        common = {"run_id": f"{pool}_{policy}_s{seed:03d}_b{percent:03d}",
                  "pool": pool, "policy": policy, "seed": seed,
                  "budget_percent": percent, "budget_bytes": cap}
        metrics.append({**common, "selected_files": len(chosen), "selected_bytes": used,
                        "unused_budget_bytes": cap - used, "candidate_files": len(indices),
                        "candidate_bytes": int(costs.sum()),
                        "named_species_represented": len(selected_files),
                        "named_species_denominator": len(species),
                        "named_species_coverage": len(selected_files) / len(species),
                        "exact_vocab_species_represented": sum(s in selected_files for s in supported),
                        "exact_vocab_species_denominator": len(supported),
                        "exact_vocab_species_coverage": (sum(s in selected_files for s in supported)
                                                          / len(supported) if supported else 0),
                        "species_file_presences_retained": sum(selected_files.values()),
                        "species_file_presences_total": sum(total_files.values()),
                        "species_window_presences_retained": sum(selected_windows.values()),
                        "species_window_presences_total": sum(total_windows.values()),
                        "macro_species_file_retention": sum(selected_files[s] / total_files[s]
                                                            for s in species) / len(species),
                        "macro_species_window_retention": sum(selected_windows[s] / total_windows[s]
                                                              for s in species) / len(species)})
        ranks = {i: k + 1 for k, i in enumerate(chosen)}
        selections.extend({**common, "filename": n, "file_size_bytes": int(costs[i]),
                           "selected": int(i in ranks), "selection_rank": ranks.get(i, "")}
                          for i, n in enumerate(local_names))
        per_species.extend({**common, "scientific_name": s,
                            "birdnet_exact_scientific_match": int(s in supported),
                            "candidate_files": total_files[s], "selected_files": selected_files[s],
                            "candidate_windows": total_windows[s], "selected_windows": selected_windows[s]}
                           for s in species)
    args.output_dir.mkdir(parents=True, exist_ok=False)
    np.save(args.output_dir / "acoustic_features.npy", features_all)
    for pool, sim in similarity_by_pool.items():
        np.save(args.output_dir / f"similarity_{pool}.npy", sim)
    write(args.output_dir / "crosswalk.csv", crosswalk)
    write(args.output_dir / "metrics.csv", metrics)
    write(args.output_dir / "selections.csv", selections)
    write(args.output_dir / "per_species.csv", per_species)
    provenance = {"protocol_sha256": digest(Path(__file__).with_name("WABAD_2024_PROTOCOL_V1.md")),
                  "script_sha256": digest(Path(__file__)), "manifest_sha256": digest(args.manifest),
                  "reference_csv_sha256": digest(args.reference_csv),
                  "birdnet_segment_sha256": digest(args.score_dir / "segment_predictions.csv"),
                  "birdnet_file_scores_sha256": digest(args.score_dir / "file_scores.csv"),
                  "model_cache_files": model_provenance["model_cache_files"],
                  "model_label_file_sha256": digest(label_path),
                  "selection_code_sha256": digest(Path(__file__).with_name("birdnet_budget_compare.py")),
                  "baseline_code_sha256": digest(Path(__file__).with_name("selection_benchmark.py")),
                  "feature_config": FEATURE_CONFIG, "scaling_by_pool": scaling_by_pool,
                  "python": sys.version, "numpy": md.version("numpy"),
                  "scipy": md.version("scipy"), "soundfile": md.version("soundfile"),
                  "candidate_files": 60, "pool_files": {k: len(v) for k, v in pools.items()},
                  "source_annotation_rows": 1243, "primary_named_species": 33,
                  "candidate_bytes": int(costs_all.sum()),
                  "birdnet_profile_label_count": len(model_labels), "run_count": len(metrics)}
    (args.output_dir / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")
    print(f"Saved {len(metrics)} WABAD policy runs across three predeclared pools")


if __name__ == "__main__":
    main()
