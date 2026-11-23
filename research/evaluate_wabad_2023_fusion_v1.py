"""Fixed STRC/AFC and baseline evaluation on the prospective 180-WAV cohort.

All selection decisions are written before expert species outcomes are opened.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
import gzip
import importlib.metadata as md
import io
import json
from pathlib import Path
import sys

import numpy as np

from birdnet_budget_compare import POLICIES, select_model
from evaluate_hsn_external import digest, load_scores, rows, write
from fides_strc_afc_fusion_v1 import POLICY, hybrid_selection
from selection_benchmark import (BUDGET_PERCENTAGES, FEATURE_CONFIG, audio_features,
                                 corpus_similarity, mel_filterbank, select_indices)


ROOT = Path(__file__).resolve().parents[1]
SITES = ("DUNAS", "GLEN", "SCHF")
EXPECTED_ROWS = {"DUNAS": 1718, "GLEN": 753, "SCHF": 884}
SITE_POLICY = "site_proportional_hybrid_50_50_per_byte"


def write_gzip_csv(path: Path, content: list[dict]) -> None:
    """Deterministic compressed CSV keeps complete decisions practical in Git."""
    if not content:
        raise ValueError("Cannot serialize empty policy table")
    with path.open("wb") as raw:
        with gzip.GzipFile(fileobj=raw, mode="wb", filename="", mtime=0) as compressed:
            with io.TextIOWrapper(compressed, encoding="utf-8", newline="", write_through=True) as text:
                writer = csv.DictWriter(text, fieldnames=list(content[0]), lineterminator="\n")
                writer.writeheader()
                writer.writerows(content)


def independent_reference(path: Path, manifest: list[dict[str, str]]):
    with path.open(encoding="latin1", newline="") as stream:
        source = [r for r in csv.DictReader(stream) if r["Site"] in SITES]
    expected = {r["filename"]: r for r in manifest}
    if (len(source) != sum(EXPECTED_ROWS.values()) or
            Counter(r["Site"] for r in source) != EXPECTED_ROWS or
            {r["Recording"] for r in source} != set(expected)):
        raise ValueError("Frozen reference row, site, or filename join changed")
    by_file, windows = defaultdict(set), defaultdict(set)
    excluded = Counter()
    for row in source:
        name, species = row["Recording"], row["Species"]
        data = expected[name]
        start, end = float(row["Begin_Time_(s)"]), float(row["End_Time_(s)"])
        low, high = float(row["Low_Freq_(Hz)"]), float(row["High_Freq_(Hz)"])
        if row["Site"] != data["site_id"] or not species.strip():
            raise ValueError(f"Invalid source annotation join/label: {name}")
        if not 0 <= start < end:
            excluded[(row["Site"], "zero_or_negative_time_width")] += 1
            continue
        if end > 60 + 1e-6:
            excluded[(row["Site"], "end_beyond_nominal_60s")] += 1
            continue
        if not 0 <= low < high:
            excluded[(row["Site"], "zero_or_negative_frequency_width")] += 1
            continue
        if (end > float(data["duration_seconds"]) + 1e-6 or
                high > int(data["sample_rate_hz"]) / 2 + 1e-6):
            raise ValueError(f"Valid source box outside decoded WAV: {name}")
        by_file[name].add(species)
        for k in range(int(start // 5), int((end - 1e-9) // 5) + 1):
            windows[name].add((species, k))
    if excluded != Counter({("DUNAS", "zero_or_negative_frequency_width"): 1,
                            ("SCHF", "zero_or_negative_time_width"): 1,
                            ("GLEN", "end_beyond_nominal_60s"): 18}):
        raise ValueError("Frozen geometry anomaly rule changed")
    return by_file, windows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path,
                        default=ROOT / "dataset/external_wabad2023_v1/manifest.csv")
    parser.add_argument("--audio-dir", type=Path,
                        default=ROOT / "dataset/external_wabad2023_v1/audio")
    parser.add_argument("--reference-csv", type=Path,
                        default=ROOT / "dataset/external_wabad_v4/reference/Pooled annotations.csv")
    parser.add_argument("--score-dir", type=Path,
                        default=ROOT / "results/birdnet_scores_wabad2023_v1")
    parser.add_argument("--output-dir", type=Path,
                        default=ROOT / "results/wabad2023_fusion_v1")
    args = parser.parse_args()
    if args.output_dir.exists():
        raise FileExistsError(args.output_dir)
    manifest = sorted(rows(args.manifest), key=lambda r: r["filename"])
    names = [r["filename"] for r in manifest]
    if (len(names) != 180 or len(set(names)) != 180 or
            Counter(r["site_id"] for r in manifest) != {site: 60 for site in SITES} or
            {p.name for p in args.audio_dir.iterdir() if p.is_file()} != set(names)):
        raise ValueError("Frozen 180-WAV cohort differs")
    for row in manifest:
        path = args.audio_dir / row["filename"]
        if path.stat().st_size != int(row["file_size_bytes"]) or digest(path) != row["sha256"]:
            raise ValueError(f"Original audio identity failed: {path.name}")
    profiles_all, confidence_all, _, model_provenance = load_scores(args.score_dir, args.manifest, names)
    if (model_provenance["birdnet_package"] != "1.4.0" or
            model_provenance["model_version"] != "2.4" or
            model_provenance["processed_files"] != 180):
        raise ValueError("Pinned model output differs")
    bank = mel_filterbank()
    features_all = np.vstack([audio_features(args.audio_dir / name, bank) for name in names])
    pools = {"ALL180": list(range(180))}
    pools.update({site + "60": [i for i, row in enumerate(manifest) if row["site_id"] == site]
                  for site in SITES})
    baseline_policies = ("smallest_first", "fifo_filename_artificial", "acoustic_facility_per_byte")
    tasks = [(p, 0) for p in (*POLICIES, *baseline_policies, POLICY)] + [
        ("random", s) for s in range(100)]
    selection_rows, audit_rows, plans = [], [], []
    similarities, scalings = {}, {}
    for pool, indices in pools.items():
        local_names = [names[i] for i in indices]
        costs = np.array([int(manifest[i]["file_size_bytes"]) for i in indices], dtype=np.int64)
        hashes = [manifest[i]["sha256"] for i in indices]
        representatives, seen = [], set()
        for i, value in enumerate(hashes):
            if value not in seen:
                representatives.append(i)
                seen.add(value)
        audit_rows.append({"pool": pool, "input_files": len(local_names),
                           "input_bytes": int(costs.sum()), "unique_sha256_files": len(representatives),
                           "exact_removed_files": len(local_names) - len(representatives),
                           "exact_removed_bytes": int(costs.sum() - costs[representatives].sum())})
        similarity, scaling = corpus_similarity(features_all[indices])
        similarities[pool], scalings[pool] = similarity, scaling
        survivors = np.array(representatives, dtype=int)
        unique_names = [local_names[i] for i in survivors]
        unique_costs = costs[survivors]
        unique_similarity = similarity[np.ix_(survivors, survivors)]
        unique_profiles = profiles_all[indices][survivors]
        unique_confidence = confidence_all[indices][survivors]
        other = unique_similarity.copy()
        np.fill_diagonal(other, -np.inf)
        raw_novelty = 1 - np.max(other, axis=1)
        lo, hi = float(raw_novelty.min()), float(raw_novelty.max())
        novelty = (raw_novelty - lo) / (hi - lo) if hi > lo else np.zeros(len(survivors))
        for percent in BUDGET_PERCENTAGES:
            cap = int(costs.sum()) * percent // 100
            pool_tasks = tasks + ([(SITE_POLICY, 0)] if pool == "ALL180" else [])
            for policy, seed in pool_tasks:
                if policy == POLICY:
                    chosen_unique = hybrid_selection(unique_names, unique_costs, cap,
                                                     unique_profiles, unique_similarity)
                elif policy == SITE_POLICY:
                    chosen_unique = []
                    for site in SITES:
                        original_site = [i for i in range(len(indices))
                                         if manifest[indices[i]]["site_id"] == site]
                        site_cap = int(costs[original_site].sum()) * percent // 100
                        local_site = [u for u, original_i in enumerate(survivors)
                                      if original_i in original_site]
                        site_picks = hybrid_selection(
                            [unique_names[u] for u in local_site], unique_costs[local_site],
                            site_cap, unique_profiles[local_site],
                            unique_similarity[np.ix_(local_site, local_site)])
                        chosen_unique.extend(local_site[i] for i in site_picks)
                elif policy in POLICIES:
                    chosen_unique = select_model(unique_names, unique_costs, cap, policy,
                                                 unique_confidence, novelty, unique_profiles)
                else:
                    chosen_unique = select_indices(unique_names, unique_costs, cap, policy,
                                                   similarity=unique_similarity, seed=seed)
                chosen = [int(survivors[i]) for i in chosen_unique]
                if (len(chosen) != len(set(chosen)) or sum(int(costs[i]) for i in chosen) > cap or
                        (percent == 0 and chosen) or (percent == 100 and len(chosen) != len(survivors))):
                    raise AssertionError(f"Invalid byte-cap choice: {pool}/{policy}/{percent}")
                run_id = f"{pool}_{policy}_s{seed:03d}_b{percent:03d}"
                ranks = {i: rank + 1 for rank, i in enumerate(chosen)}
                selection_rows.extend({"run_id": run_id, "pool": pool, "policy": policy,
                                       "seed": seed, "budget_percent": percent, "budget_bytes": cap,
                                       "filename": name, "file_size_bytes": int(costs[i]),
                                       "sha256": hashes[i], "strc_survivor": int(i in representatives),
                                       "selected": int(i in ranks), "selection_rank": ranks.get(i, "")}
                                      for i, name in enumerate(local_names))
                plans.append((run_id, pool, indices, percent, cap, policy, seed, chosen))
        print(f"Frozen label-blind choices for {pool}", flush=True)

    args.output_dir.mkdir(parents=True)
    np.save(args.output_dir / "acoustic_features.npy", features_all)
    for pool, similarity in similarities.items():
        np.save(args.output_dir / f"similarity_{pool}.npy", similarity)
    write(args.output_dir / "strc_audit.csv", audit_rows)
    write_gzip_csv(args.output_dir / "selections.csv.gz", selection_rows)
    # Expert references enter only after every candidate decision is saved.
    by_file, windows = independent_reference(args.reference_csv, manifest)
    digest_groups = defaultdict(list)
    for row in manifest:
        digest_groups[row["sha256"]].append(row["filename"])
    for group in digest_groups.values():
        if len(group) > 1 and any(by_file[n] != by_file[group[0]] or
                                  windows[n] != windows[group[0]] for n in group[1:]):
            raise ValueError(f"Identical audio has inconsistent expert annotation joins: {group}")
    model_labels = ROOT / "models/birdnet_cache/acoustic-models/v2.4/tf/labels/en_us.txt"
    vocabulary = {line.split("_", 1)[0] for line in model_labels.read_text(encoding="utf-8").splitlines()}
    metrics, per_species, crosswalk = [], [], []
    for pool, indices in pools.items():
        species = sorted(set().union(*(by_file[names[i]] for i in indices)))
        crosswalk.extend({"pool": pool, "scientific_name": name,
                          "birdnet_exact_scientific_match": int(name in vocabulary)}
                         for name in species)
    for run_id, pool, indices, percent, cap, policy, seed, chosen in plans:
        local_names = [names[i] for i in indices]
        chosen_names = [local_names[i] for i in chosen]
        species = sorted(set().union(*(by_file[n] for n in local_names)))
        supported = set(species) & vocabulary
        all_file = Counter(s for n in local_names for s in by_file[n])
        all_window = Counter(s for n in local_names for s, _ in windows[n])
        kept_file = Counter(s for n in chosen_names for s in by_file[n])
        kept_window = Counter(s for n in chosen_names for s, _ in windows[n])
        costs = [int(manifest[i]["file_size_bytes"]) for i in indices]
        used = sum(costs[i] for i in chosen)
        common = {"run_id": run_id, "pool": pool, "policy": policy, "seed": seed,
                  "budget_percent": percent, "budget_bytes": cap}
        metrics.append({**common, "candidate_files": len(indices), "candidate_bytes": sum(costs),
                        "strc_exact_removed": next(r["exact_removed_files"] for r in audit_rows if r["pool"] == pool),
                        "selected_files": len(chosen), "selected_bytes": used,
                        "unused_budget_bytes": cap - used,
                        "named_species_represented": len(kept_file), "named_species_denominator": len(species),
                        "exact_vocab_species_represented": sum(s in kept_file for s in supported),
                        "exact_vocab_species_denominator": len(supported),
                        "species_file_presences_retained": sum(kept_file.values()),
                        "species_file_presences_total": sum(all_file.values()),
                        "species_window_presences_retained": sum(kept_window.values()),
                        "species_window_presences_total": sum(all_window.values()),
                        "macro_species_file_retention": sum(kept_file[s] / all_file[s] for s in species) / len(species),
                        "macro_species_window_retention": sum(kept_window[s] / all_window[s] for s in species) / len(species)})
        per_species.extend({**common, "scientific_name": s,
                            "birdnet_exact_scientific_match": int(s in supported),
                            "candidate_files": all_file[s], "selected_files": kept_file[s],
                            "candidate_windows": all_window[s], "selected_windows": kept_window[s]}
                           for s in species)
    write(args.output_dir / "crosswalk.csv", crosswalk)
    write(args.output_dir / "metrics.csv", metrics)
    write_gzip_csv(args.output_dir / "per_species.csv.gz", per_species)
    provenance = {"status": "prospective_frozen_three_site_followup",
                  "protocol_sha256": digest(ROOT / "research/FIDES_STRC_AFC_FUSION_PROTOCOL_V1.md"),
                  "script_sha256": digest(Path(__file__)), "manifest_sha256": digest(args.manifest),
                  "reference_csv_sha256": digest(args.reference_csv),
                  "score_provenance_sha256": digest(args.score_dir / "provenance.json"),
                  "model_label_sha256": digest(model_labels),
                  "model_cache_files": model_provenance["model_cache_files"],
                  "feature_config": FEATURE_CONFIG, "scaling_by_pool": scalings,
                  "python": sys.version, "numpy": md.version("numpy"), "scipy": md.version("scipy"),
                  "soundfile": md.version("soundfile"), "candidate_files": 180,
                  "candidate_bytes": sum(int(r["file_size_bytes"]) for r in manifest),
                  "run_count": len(metrics),
                  "output_sha256": {name: digest(args.output_dir / name) for name in
                                    ("strc_audit.csv", "selections.csv.gz", "metrics.csv", "per_species.csv.gz", "crosswalk.csv")}}
    (args.output_dir / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"runs": len(metrics), "selection_rows": len(selection_rows),
                      "source_species": len(set().union(*by_file.values()))}, indent=2))


if __name__ == "__main__":
    main()
