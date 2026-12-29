"""Replay safe exact STRC and frozen hybrid AFC on three inspected field cohorts.

This is exploratory on these already inspected collections. It reads the pinned
BirdNET scores and frozen acoustic similarities; it does not rerun inference.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

from evaluate_hsn_external import digest, load_reference as hsn_reference, load_scores, rows, write
from evaluate_ceb_external import load_valid_reference as ceb_reference
from evaluate_wabad_2024 import load_reference as wabad_reference
from selection_benchmark import BUDGET_PERCENTAGES, select_indices


ROOT = Path(__file__).resolve().parents[1]
POLICY = "fides_hybrid_semantic_acoustic_50_50_per_byte"
COHORTS = {
    "HSN": {
        "manifest": "dataset/external_hsn/manifest.csv",
        "score_manifest": "dataset/external_hsn/manifest_for_birdnet.csv",
        "audio": "dataset/external_hsn/audio",
        "scores": "results/birdnet_scores_hsn_v1",
        "prior": "results/hsn_external_v1",
        "reference": "dataset/external_hsn/reference",
        "expected": 100,
        "pools": {"ALL": None},
    },
    "CEB": {
        "manifest": "dataset/external_ceb/manifest.csv",
        "audio": "dataset/external_ceb/audio",
        "scores": "results/birdnet_scores_ceb_v1",
        "prior": "results/ceb_external_v1",
        "reference": "dataset/external_ceb/reference/test_soundscape.csv",
        "expected": 147,
        "pools": {"ALL": None},
    },
    "WABAD2024": {
        "manifest": "dataset/external_wabad_v4/manifest.csv",
        "audio": "dataset/external_wabad_v4/audio",
        "scores": "results/birdnet_scores_wabad2024_v1",
        "prior": "results/wabad2024_external_v1",
        "reference": "dataset/external_wabad_v4/reference/Pooled annotations.csv",
        "expected": 60,
        "pools": {"ALL60": None, "DEVA30": "DEVA", "PGF30": "PGF"},
    },
}


def hybrid_selection(names: list[str], costs: np.ndarray, cap: int,
                     profiles: np.ndarray, similarity: np.ndarray) -> list[int]:
    """Fixed half-semantic, half-acoustic marginal gain per original byte."""
    n = len(names)
    if (n != len(set(names)) or costs.shape != (n,) or profiles.shape[0] != n
            or similarity.shape != (n, n) or np.any(costs <= 0)
            or not np.isfinite(profiles).all() or not np.isfinite(similarity).all()
            or np.any(profiles < 0) or np.any(similarity < 0) or np.any(similarity > 1)):
        raise ValueError("Invalid frozen selection inputs")
    semantic_denominator = float(np.max(profiles, axis=0).sum())
    if semantic_denominator <= 0:
        raise ValueError("Empty model-output profile")
    prediction_covered = np.zeros(profiles.shape[1])
    acoustic_covered = np.zeros(n)
    remaining = set(range(n))
    chosen = []
    available = int(cap)
    while remaining:
        feasible = sorted((i for i in remaining if costs[i] <= available), key=lambda i: names[i])
        if not feasible:
            break
        semantic_gain = np.maximum(profiles[feasible] - prediction_covered, 0).sum(axis=1)
        semantic_gain /= semantic_denominator
        acoustic_gain = np.maximum(similarity[:, feasible] - acoustic_covered[:, None], 0).sum(axis=0)
        acoustic_gain /= n
        score = (0.5 * semantic_gain + 0.5 * acoustic_gain) / costs[feasible]
        winner = feasible[int(np.argmax(score))]
        chosen.append(winner)
        remaining.remove(winner)
        available -= int(costs[winner])
        prediction_covered = np.maximum(prediction_covered, profiles[winner])
        acoustic_covered = np.maximum(acoustic_covered, similarity[:, winner])
    return chosen


def source_checks(config: dict) -> tuple[list[dict[str, str]], np.ndarray, np.ndarray, set[str]]:
    manifest_path = ROOT / config["manifest"]
    manifest = sorted(rows(manifest_path), key=lambda r: r["filename"])
    names = [r["filename"] for r in manifest]
    if len(names) != config["expected"] or len(set(names)) != len(names):
        raise ValueError("Manifest membership differs from frozen cohort")
    audio = ROOT / config["audio"]
    if {p.name for p in audio.iterdir()} != set(names):
        raise ValueError("Audio directory membership differs from manifest")
    for row in manifest:
        path = audio / row["filename"]
        if path.stat().st_size != int(row["file_size_bytes"]) or digest(path) != row["sha256"]:
            raise ValueError(f"Original audio failed size/hash check: {path}")
    score_manifest = ROOT / config.get("score_manifest", config["manifest"])
    profiles, confidence, model_labels, provenance = load_scores(
        ROOT / config["scores"], score_manifest, names)
    if provenance["model_precision"] != "fp32" or provenance["backend"] != "LiteRT":
        raise ValueError("Pinned BirdNET model differs")
    prior = ROOT / config["prior"]
    verification = json.loads((prior / "verification.json").read_text(encoding="utf-8"))
    if (verification["status"] != "passed"
            or verification["metrics_sha256"] != digest(prior / "metrics.csv")
            or verification["selections_sha256"] != digest(prior / "selections.csv")):
        raise ValueError("Prior baseline outputs failed independent-verifier/hash gate")
    return manifest, profiles, confidence, set(label.split("_", 1)[0] for label in model_labels)


def load_labels(cohort: str, config: dict, manifest: list[dict[str, str]], model_scientific: set[str]):
    if cohort == "HSN":
        lookup, by_file, windows, _ = hsn_reference(ROOT / config["reference"],
                                                     [r["filename"] for r in manifest])
        return by_file, windows, set(lookup) - {"????"}
    if cohort == "CEB":
        # This expert-derived vocabulary crosswalk is opened only after selections are saved.
        model_scientific = {r["scientific_name"] for r in rows(
            ROOT / config["prior"] / "crosswalk.csv")
            if r["birdnet_exact_scientific_match"] == "1"}
        by_file, windows, species, _, _ = ceb_reference(
            ROOT / config["reference"], manifest, model_scientific)
        return by_file, windows, set(species)
    by_file, windows = wabad_reference(ROOT / config["reference"], manifest)
    return by_file, windows, set().union(*by_file.values())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "results/fides_strc_afc_fusion_v1")
    args = parser.parse_args()
    if args.output_dir.exists():
        raise FileExistsError(args.output_dir)
    plans = []
    source = {}
    strc_rows = []
    selection_rows = []
    for cohort, config in COHORTS.items():
        manifest, profiles, confidence, model_scientific = source_checks(config)
        prior = ROOT / config["prior"]
        source[cohort] = (config, manifest, model_scientific)
        for pool, site in config["pools"].items():
            indices = [i for i, r in enumerate(manifest) if site is None or r.get("site_id") == site]
            if not indices:
                raise ValueError(f"Empty frozen pool {cohort}/{pool}")
            pool_manifest = [manifest[i] for i in indices]
            names = [r["filename"] for r in pool_manifest]
            costs = np.array([int(r["file_size_bytes"]) for r in pool_manifest], dtype=np.int64)
            digests = [r["sha256"] for r in pool_manifest]
            representatives = []
            seen = set()
            for i, audio_sha in enumerate(digests):
                if audio_sha not in seen:
                    representatives.append(i)
                    seen.add(audio_sha)
            duplicate_count = len(names) - len(representatives)
            retained_bytes = int(costs[representatives].sum())
            strc_rows.append({"cohort": cohort, "pool": pool,
                              "input_files": len(names), "input_bytes": int(costs.sum()),
                              "unique_sha256_files": len(representatives),
                              "exact_removed_files": duplicate_count,
                              "exact_removed_bytes": int(costs.sum()) - retained_bytes})
            similarity_file = (f"similarity_{pool}.npy" if cohort == "WABAD2024"
                               else "similarity.npy")
            similarity = np.load(prior / similarity_file, allow_pickle=False)
            if (similarity.shape != (len(names), len(names))
                    or not np.allclose(np.diag(similarity), 1, atol=1e-8)):
                raise ValueError(f"Frozen similarity alignment invalid: {cohort}/{pool}")
            # A saved acoustic-policy decision checks matrix order against prior selection rows.
            cap5 = int(int(costs.sum()) * 0.05)
            acoustic = select_indices(names, costs, cap5, "acoustic_facility_per_byte",
                                      similarity=similarity)
            prior_rows = [r for r in rows(prior / "selections.csv")
                          if r["policy"] == "acoustic_facility_per_byte"
                          and int(r["budget_percent"]) == 5
                          and (cohort != "WABAD2024" or r["pool"] == pool)
                          and r["selected"] == "1"]
            prior_names = [r["filename"] for r in sorted(prior_rows, key=lambda r: int(r["selection_rank"]))]
            if [names[i] for i in acoustic] != prior_names:
                raise ValueError(f"Similarity/manifest ordering differs from verified baseline: {cohort}/{pool}")
            survivors = np.array(representatives, dtype=int)
            unique_names = [names[i] for i in survivors]
            unique_costs = costs[survivors]
            unique_profiles = profiles[indices][survivors]
            unique_similarity = similarity[np.ix_(survivors, survivors)]
            for percent in BUDGET_PERCENTAGES:
                cap = int(int(costs.sum()) * percent / 100)
                chosen_local = hybrid_selection(unique_names, unique_costs, cap,
                                                unique_profiles, unique_similarity)
                chosen = [int(survivors[i]) for i in chosen_local]
                run_id = f"{cohort}_{pool}_{POLICY}_b{percent:03d}"
                rank = {i: k + 1 for k, i in enumerate(chosen)}
                for i, name in enumerate(names):
                    selection_rows.append({"run_id": run_id, "cohort": cohort, "pool": pool,
                                           "policy": POLICY, "budget_percent": percent,
                                           "budget_bytes": cap, "filename": name,
                                           "file_size_bytes": int(costs[i]),
                                           "sha256": digests[i], "strc_survivor": int(i in representatives),
                                           "selected": int(i in rank),
                                           "selection_rank": rank.get(i, "")})
                plans.append((run_id, cohort, pool, percent, cap, names, costs, digests,
                              representatives, chosen))
            print(f"fixed label-blind choices: {cohort}/{pool} ({len(names)} files)", flush=True)

    args.output_dir.mkdir(parents=True)
    write(args.output_dir / "strc_audit.csv", strc_rows)
    write(args.output_dir / "selections.csv", selection_rows)

    # The expert references enter only after the complete decision table is on disk.
    references = {cohort: load_labels(cohort, *source[cohort]) for cohort in COHORTS}
    metric_rows = []
    per_species_rows = []
    for run_id, cohort, pool, percent, cap, names, costs, digests, survivors, chosen in plans:
        by_file, windows, all_species = references[cohort]
        pool_species = set().union(*(by_file[name] for name in names))
        kept = {names[i] for i in chosen}
        represented = set().union(*(by_file[name] for name in kept)) if kept else set()
        actual_bytes = int(costs[chosen].sum())
        species_file_total = sum(len(by_file[name]) for name in names)
        species_window_total = sum(len(windows[name]) for name in names)
        metric_rows.append({"run_id": run_id, "cohort": cohort, "pool": pool,
                            "policy": POLICY, "budget_percent": percent,
                            "budget_bytes": cap, "candidate_files": len(names),
                            "candidate_bytes": int(costs.sum()),
                            "strc_exact_removed": len(names) - len(survivors),
                            "selected_files": len(chosen), "selected_bytes": actual_bytes,
                            "unused_budget_bytes": cap - actual_bytes,
                            "named_species_represented": len(represented),
                            "named_species_denominator": len(pool_species),
                            "species_file_presences_retained": sum(len(by_file[name]) for name in kept),
                            "species_file_presences_total": species_file_total,
                            "species_window_presences_retained": sum(len(windows[name]) for name in kept),
                            "species_window_presences_total": species_window_total})
        if actual_bytes > cap or not represented <= pool_species:
            raise AssertionError("Selection exceeds cap or reference species")
        for species in sorted(pool_species):
            per_species_rows.append({"run_id": run_id, "cohort": cohort, "pool": pool,
                                     "budget_percent": percent, "scientific_or_source_code": species,
                                     "candidate_files_with_species": sum(species in by_file[n] for n in names),
                                     "selected_files_with_species": sum(species in by_file[n] for n in kept),
                                     "represented": int(species in represented)})
    write(args.output_dir / "metrics.csv", metric_rows)
    write(args.output_dir / "per_species.csv", per_species_rows)
    evidence = {}
    for cohort, config in COHORTS.items():
        evidence[cohort] = {key: digest(ROOT / path) for key, path in {
            "manifest": config["manifest"],
            "scores": config["scores"] + "/file_scores.csv",
            "segments": config["scores"] + "/segment_predictions.csv",
            "prior_metrics": config["prior"] + "/metrics.csv",
            "prior_selections": config["prior"] + "/selections.csv",
        }.items()}
    provenance = {"status": "exploratory_replay_on_inspected_collections",
                  "protocol_sha256": digest(ROOT / "research/FIDES_STRC_AFC_FUSION_PROTOCOL_V1.md"),
                  "script_sha256": digest(Path(__file__)),
                  "source_sha256": evidence,
                  "output_sha256": {f: digest(args.output_dir / f) for f in
                                    ("strc_audit.csv", "selections.csv", "metrics.csv", "per_species.csv")}}
    (args.output_dir / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n",
                                                      encoding="utf-8")
    print(json.dumps({"pools": len(strc_rows), "hybrid_runs": len(metric_rows),
                      "selection_rows": len(selection_rows),
                      "exact_removed": sum(r["exact_removed_files"] for r in strc_rows)}, indent=2))


if __name__ == "__main__":
    main()
