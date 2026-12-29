"""Evaluate unchanged FIDES selectors on the independently sourced A2O cohort.

Every selection is saved before the expert-positive annotation table is read.
"""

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
from evaluate_wabad_2023_fusion_v1 import write_gzip_csv
from fides_strc_afc_fusion_v1 import POLICY, hybrid_selection
from selection_benchmark import (BUDGET_PERCENTAGES, FEATURE_CONFIG, audio_features,
                                 corpus_similarity, mel_filterbank, select_indices)


ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "dataset/external_a2o_v1"
SCORES = ROOT / "results/birdnet_scores_a2o_v1"
OUTPUT = ROOT / "results/a2o_fusion_v1"
SITE_POLICY = "site_proportional_hybrid_50_50_per_byte"
BASELINES = ("smallest_first", "fifo_filename_artificial", "acoustic_facility_per_byte")


def positive_reference(manifest: list[dict[str, str]]):
    expected = {r["source_recording_key"]: r for r in manifest}
    source = rows(BASE / "reference/hoplite_annotations.csv")
    species_table = rows(BASE / "reference/species.csv")
    scientific = {r["ScientificName"] for r in species_table}
    if (len(source) != 45_971 or {r["recording"] for r in source} != set(expected)
            or Counter(r["label_type"] for r in source) !=
            {"positive": 22_668, "negative": 23_303}):
        raise RuntimeError("A2O expert reference membership/schema changed")
    by_file, windows = defaultdict(set), defaultdict(set)
    for row in source:
        if row["label_type"] == "negative":
            continue
        key, label = row["recording"], row["label"]
        if label not in scientific:
            raise RuntimeError(f"Unmapped positive scientific name: {label}")
        begin, end = float(row["start_offset_s"]), float(row["end_offset_s"])
        if not 0 <= begin < end <= float(expected[key]["duration_seconds"]) + 1e-6:
            raise RuntimeError(f"Positive interval outside decoded FLAC: {key}")
        name = expected[key]["filename"]
        by_file[name].add(label)
        for k in range(int(begin // 5), int((end - 1e-9) // 5) + 1):
            windows[name].add((label, k))
    if set().union(*by_file.values()) != {r["label"] for r in source
                                         if r["label_type"] == "positive"}:
        raise RuntimeError("Positive scientific-name coverage changed")
    return by_file, windows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=BASE / "manifest.csv")
    parser.add_argument("--audio-dir", type=Path, default=BASE / "audio")
    parser.add_argument("--score-dir", type=Path, default=SCORES)
    parser.add_argument("--output-dir", type=Path, default=OUTPUT)
    args = parser.parse_args()
    if args.output_dir.exists():
        raise FileExistsError(args.output_dir)
    audit = json.loads((BASE / "source_audit.json").read_text(encoding="utf-8"))
    manifest = sorted(rows(args.manifest), key=lambda r: r["filename"])
    names = [r["filename"] for r in manifest]
    if (audit["status"] != "source_validated_before_inference" or len(names) != 156
            or len(set(names)) != 156 or audit["manifest_sha256"] != digest(args.manifest)
            or {p.name for p in args.audio_dir.iterdir() if p.is_file()} != set(names)):
        raise RuntimeError("Validated A2O source set changed")
    for row in manifest:
        audio = args.audio_dir / row["filename"]
        if audio.stat().st_size != int(row["file_size_bytes"]) or digest(audio) != row["sha256"]:
            raise RuntimeError(f"A2O audio hash differs: {audio.name}")
    profiles, confidence, _, score_info = load_scores(args.score_dir, args.manifest, names)
    if (score_info["model_precision"] != "fp32" or score_info["backend"] != "LiteRT"
            or score_info["processed_files"] != 156):
        raise RuntimeError("Pinned BirdNET configuration changed")
    bank = mel_filterbank()
    features = np.vstack([audio_features(args.audio_dir / name, bank) for name in names])
    similarity, scaling = corpus_similarity(features)
    costs = np.array([int(r["file_size_bytes"]) for r in manifest], dtype=np.int64)
    hashes = [r["sha256"] for r in manifest]
    survivors, seen = [], set()
    for i, value in enumerate(hashes):
        if value not in seen:
            survivors.append(i); seen.add(value)
    if len(survivors) != len(names):
        raise RuntimeError("A2O exact duplicates require pre-outcome no-STRC matched analysis")
    sites = sorted({r["geographic_site"] for r in manifest})
    if len(sites) != 10 or {r["geographic_site"] for r in manifest} != set(audit["geographic_sites"]):
        raise RuntimeError("Source geographic-site crosswalk changed")
    other = similarity.copy()
    np.fill_diagonal(other, -np.inf)
    raw_novelty = 1 - np.max(other, axis=1)
    lo, hi = float(raw_novelty.min()), float(raw_novelty.max())
    novelty = (raw_novelty - lo) / (hi - lo) if hi > lo else np.zeros(len(names))
    tasks = [(p, 0) for p in (*POLICIES, *BASELINES, POLICY, SITE_POLICY)]
    tasks += [("random", seed) for seed in range(100)]
    selections, plans = [], []
    total = int(costs.sum())
    for percent in BUDGET_PERCENTAGES:
        cap = total * percent // 100
        for policy, seed in tasks:
            if policy == POLICY:
                chosen = hybrid_selection(names, costs, cap, profiles, similarity)
            elif policy == SITE_POLICY:
                chosen = []
                for site in sites:
                    members = [i for i, row in enumerate(manifest) if row["geographic_site"] == site]
                    site_cap = int(costs[members].sum()) * percent // 100
                    selected = hybrid_selection([names[i] for i in members], costs[members],
                                                site_cap, profiles[members],
                                                similarity[np.ix_(members, members)])
                    chosen.extend(members[i] for i in selected)
            elif policy in POLICIES:
                chosen = select_model(names, costs, cap, policy, confidence, novelty, profiles)
            else:
                chosen = select_indices(names, costs, cap, policy,
                                        similarity=similarity, seed=seed)
            used = sum(int(costs[i]) for i in chosen)
            if (used > cap or len(chosen) != len(set(chosen)) or
                    (percent == 0 and chosen) or (percent == 100 and len(chosen) != 156)):
                raise RuntimeError(f"Invalid A2O cap/selection: {policy}/{percent}/{seed}")
            run_id = f"ALL156_{policy}_s{seed:03d}_b{percent:03d}"
            ranks = {i: rank + 1 for rank, i in enumerate(chosen)}
            selections.extend({"run_id": run_id, "pool": "ALL156", "policy": policy,
                               "seed": seed, "budget_percent": percent,
                               "budget_bytes": cap, "filename": name,
                               "file_size_bytes": int(costs[i]), "sha256": hashes[i],
                               "strc_survivor": 1, "selected": int(i in ranks),
                               "selection_rank": ranks.get(i, "")}
                              for i, name in enumerate(names))
            plans.append((run_id, policy, seed, percent, cap, chosen))
        print(f"Saved label-blind A2O choices for {percent}%", flush=True)
    args.output_dir.mkdir(parents=True)
    np.save(args.output_dir / "acoustic_features.npy", features)
    np.save(args.output_dir / "similarity_ALL156.npy", similarity)
    strc = [{"pool": "ALL156", "input_files": 156, "input_bytes": total,
             "unique_sha256_files": 156, "exact_removed_files": 0, "exact_removed_bytes": 0}]
    write(args.output_dir / "strc_audit.csv", strc)
    write_gzip_csv(args.output_dir / "selections.csv.gz", selections)
    # Selection files exist on disk before any expert positive label is loaded.
    by_file, windows = positive_reference(manifest)
    expert_names = sorted(set().union(*(by_file[n] for n in names)))
    model_labels = ROOT / "models/birdnet_cache/acoustic-models/v2.4/tf/labels/en_us.txt"
    vocabulary = {line.split("_", 1)[0] for line in model_labels.read_text(encoding="utf-8").splitlines()}
    matched = set(expert_names) & vocabulary
    all_file = Counter(s for n in names for s in by_file[n])
    all_window = Counter(s for n in names for s, _ in windows[n])
    metrics, species_rows = [], []
    for run_id, policy, seed, percent, cap, chosen in plans:
        chosen_names = [names[i] for i in chosen]
        kept_file = Counter(s for n in chosen_names for s in by_file[n])
        kept_window = Counter(s for n in chosen_names for s, _ in windows[n])
        common = {"run_id": run_id, "pool": "ALL156", "policy": policy,
                  "seed": seed, "budget_percent": percent, "budget_bytes": cap}
        used = sum(int(costs[i]) for i in chosen)
        metrics.append({**common, "candidate_files": 156, "candidate_bytes": total,
                        "strc_exact_removed": 0, "selected_files": len(chosen),
                        "selected_bytes": used, "unused_budget_bytes": cap - used,
                        "named_species_represented": len(kept_file),
                        "named_species_denominator": len(expert_names),
                        "exact_vocab_species_represented": sum(s in kept_file for s in matched),
                        "exact_vocab_species_denominator": len(matched),
                        "species_file_presences_retained": sum(kept_file.values()),
                        "species_file_presences_total": sum(all_file.values()),
                        "species_window_presences_retained": sum(kept_window.values()),
                        "species_window_presences_total": sum(all_window.values()),
                        "macro_species_file_retention":
                        sum(kept_file[s] / all_file[s] for s in expert_names) / len(expert_names),
                        "macro_species_window_retention":
                        sum(kept_window[s] / all_window[s] for s in expert_names) / len(expert_names)})
        species_rows.extend({**common, "scientific_name": s,
                             "birdnet_exact_scientific_match": int(s in matched),
                             "candidate_files": all_file[s], "selected_files": kept_file[s],
                             "candidate_windows": all_window[s], "selected_windows": kept_window[s]}
                            for s in expert_names)
    write(args.output_dir / "metrics.csv", metrics)
    write_gzip_csv(args.output_dir / "per_species.csv.gz", species_rows)
    write(args.output_dir / "crosswalk.csv",
          [{"scientific_name": s, "birdnet_exact_scientific_match": int(s in matched)}
           for s in expert_names])
    provenance = {"status": "prospective_independent_source_a2o",
                  "protocol_sha256": digest(ROOT / "research/A2O_INDEPENDENT_FIELD_PROTOCOL_V1.md"),
                  "script_sha256": digest(Path(__file__)), "manifest_sha256": digest(args.manifest),
                  "source_audit_sha256": digest(BASE / "source_audit.json"),
                  "reference_csv_sha256": digest(BASE / "reference/hoplite_annotations.csv"),
                  "score_provenance_sha256": digest(args.score_dir / "provenance.json"),
                  "model_label_sha256": digest(model_labels),
                  "feature_config": FEATURE_CONFIG, "scaling": scaling,
                  "python": sys.version, "numpy": md.version("numpy"),
                  "scipy": md.version("scipy"), "soundfile": md.version("soundfile"),
                  "candidate_files": 156, "candidate_bytes": total,
                  "run_count": len(metrics), "positive_expert_species": len(expert_names),
                  "output_sha256": {name: digest(args.output_dir / name) for name in
                                    ("strc_audit.csv", "selections.csv.gz", "metrics.csv",
                                     "per_species.csv.gz", "crosswalk.csv")}}
    (args.output_dir / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n",
                                                      encoding="utf-8")
    print(json.dumps({"runs": len(metrics), "selection_rows": len(selections),
                      "expert_species": len(expert_names), "bytes": total}, indent=2))


if __name__ == "__main__":
    main()
