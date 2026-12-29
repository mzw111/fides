"""Independently reconstruct exact STRC, hybrid choices and expert endpoints."""

from __future__ import annotations

from collections import defaultdict
import csv
import hashlib
import json
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
RESULT = ROOT / "results/fides_strc_afc_fusion_v1"
CONFIG = {
    "HSN": ("dataset/external_hsn/manifest.csv", "dataset/external_hsn/manifest_for_birdnet.csv",
            "results/birdnet_scores_hsn_v1", "results/hsn_external_v1", {"ALL": None}),
    "CEB": ("dataset/external_ceb/manifest.csv", "dataset/external_ceb/manifest.csv",
            "results/birdnet_scores_ceb_v1", "results/ceb_external_v1", {"ALL": None}),
    "WABAD2024": ("dataset/external_wabad_v4/manifest.csv", "dataset/external_wabad_v4/manifest.csv",
                  "results/birdnet_scores_wabad2024_v1", "results/wabad2024_external_v1",
                  {"ALL60": None, "DEVA30": "DEVA", "PGF30": "PGF"}),
}


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def read(path: Path, encoding: str = "utf-8-sig") -> list[dict[str, str]]:
    with path.open(encoding=encoding, newline="") as stream:
        return list(csv.DictReader(stream))


def recompute(names: list[str], cost: list[int], cap: int,
              profile: np.ndarray, sim: np.ndarray) -> list[str]:
    """Scalar-candidate version, independent of the vectorized experiment selector."""
    n = len(names)
    denominator = float(profile.max(axis=0).sum())
    if denominator <= 0:
        raise AssertionError("Empty BirdNET profiles")
    pred_covered = np.zeros(profile.shape[1])
    sound_covered = np.zeros(n)
    remaining = set(range(n))
    picked = []
    available = cap
    while True:
        feasible = sorted((i for i in remaining if cost[i] <= available), key=lambda i: names[i])
        if not feasible:
            break
        best, best_score = None, -1.0
        for i in feasible:
            semantic = float(np.maximum(profile[i], pred_covered).sum() - pred_covered.sum()) / denominator
            acoustic = float(np.maximum(sim[:, i], sound_covered).sum() - sound_covered.sum()) / n
            value = (semantic + acoustic) / (2 * cost[i])
            if value > best_score:
                best, best_score = i, value
        assert best is not None
        picked.append(names[best])
        available -= cost[best]
        remaining.remove(best)
        pred_covered = np.maximum(pred_covered, profile[best])
        sound_covered = np.maximum(sound_covered, sim[:, best])
    return picked


def reference(cohort: str, manifest: list[dict[str, str]]):
    names = {r["filename"] for r in manifest}
    by_file = defaultdict(set)
    windows = defaultdict(set)
    if cohort == "HSN":
        source = read(ROOT / "dataset/external_hsn/reference/annotations.csv")
        valid = {r["Species eBird Code"] for r in read(
            ROOT / "dataset/external_hsn/reference/species.csv")} - {"????"}
        assert len(source) == 10976 and len(valid) == 21
        for row in source:
            name, species = row["Filename"], row["Species eBird Code"]
            if name not in names or species == "????":
                continue
            assert species in valid
            begin, end = float(row["Start Time (s)"]), float(row["End Time (s)"])
            assert 0 <= begin <= end <= 600
            by_file[name].add(species)
            first = min(119, int(begin // 5))
            last = min(119, int((end - 1e-9) // 5)) if end > begin else first
            for k in range(first, max(first, last) + 1):
                windows[name].add((species, k))
    elif cohort == "CEB":
        source = read(ROOT / "dataset/external_ceb/reference/test_soundscape.csv")
        path_to_name = {r["source_path"]: r["filename"] for r in manifest}
        assert len(source) == 15064 and len(path_to_name) == 147
        for row in source:
            name = path_to_name[row["filepath"]]
            if row["label_status"] == "zero_area_box":
                continue
            assert row["label_status"] == "valid"
            species = row["scientific_name"]
            assert species
            begin, end = float(row["start_time"]), float(row["end_time"])
            assert begin < end
            by_file[name].add(species)
            for k in range(int(begin // 5), max(int(begin // 5), int((end - 1e-9) // 5)) + 1):
                windows[name].add((species, k))
    else:
        source = read(ROOT / "dataset/external_wabad_v4/reference/Pooled annotations.csv", "latin1")
        source = [r for r in source if r["Site"] in {"DEVA", "PGF"}]
        assert len(source) == 1243
        for row in source:
            name, species = row["Recording"], row["Species"]
            assert name in names and species.strip()
            begin, end = float(row["Begin_Time_(s)"]), float(row["End_Time_(s)"])
            assert 0 <= begin < end <= 60
            by_file[name].add(species)
            for k in range(int(begin // 5), int((end - 1e-9) // 5) + 1):
                windows[name].add((species, k))
    return by_file, windows


def main() -> None:
    provenance = json.loads((RESULT / "provenance.json").read_text(encoding="utf-8"))
    if provenance["protocol_sha256"] != sha(ROOT / "research/FIDES_STRC_AFC_FUSION_PROTOCOL_V1.md"):
        raise AssertionError("Protocol hash differs")
    for name, expected in provenance["output_sha256"].items():
        if sha(RESULT / name) != expected:
            raise AssertionError(f"Output hash differs: {name}")
    metrics = read(RESULT / "metrics.csv")
    selections = read(RESULT / "selections.csv")
    species_rows = read(RESULT / "per_species.csv")
    audits = read(RESULT / "strc_audit.csv")
    by_run = defaultdict(list)
    for row in selections:
        by_run[row["run_id"]].append(row)
    metric_map = {r["run_id"]: r for r in metrics}
    assert len(metric_map) == len(metrics) == 45
    verified_files = 0
    for cohort, (manifest_rel, score_manifest_rel, score_rel, prior_rel, pools) in CONFIG.items():
        manifest_path = ROOT / manifest_rel
        score_path = ROOT / score_rel
        prior_path = ROOT / prior_rel
        manifest = sorted(read(manifest_path), key=lambda r: r["filename"])
        model_record = json.loads((score_path / "provenance.json").read_text(encoding="utf-8"))
        assert (model_record["manifest_sha256"] == sha(ROOT / score_manifest_rel)
                and model_record["segment_csv_sha256"] == sha(score_path / "segment_predictions.csv"))
        prior_check = json.loads((prior_path / "verification.json").read_text(encoding="utf-8"))
        assert prior_check["status"] == "passed"
        for row in manifest:
            audio = ROOT / manifest_rel.rsplit("/", 1)[0] / "audio" / row["filename"]
            assert audio.stat().st_size == int(row["file_size_bytes"])
            assert sha(audio) == row["sha256"]
            verified_files += 1
        file_names = {r["filename"] for r in manifest}
        prediction = defaultdict(dict)
        for row in read(score_path / "segment_predictions.csv"):
            name = Path(row["input"]).name
            if name not in file_names:
                raise AssertionError("Prediction has wrong source file")
            label, value = row["species_name"], float(row["confidence"])
            prediction[name][label] = max(value, prediction[name].get(label, 0))
        labels = sorted(set().union(*(set(prediction[n]) for n in file_names)))
        by_file, windows = reference(cohort, manifest)
        for pool, site in pools.items():
            selected_manifest = [r for r in manifest if site is None or r.get("site_id") == site]
            names = [r["filename"] for r in selected_manifest]
            cost = [int(r["file_size_bytes"]) for r in selected_manifest]
            source_sha = [r["sha256"] for r in selected_manifest]
            kept_idx = []
            encountered = set()
            for i, value in enumerate(source_sha):
                if value not in encountered:
                    kept_idx.append(i)
                    encountered.add(value)
            audit = [r for r in audits if r["cohort"] == cohort and r["pool"] == pool]
            assert len(audit) == 1
            assert int(audit[0]["exact_removed_files"]) == len(names) - len(kept_idx)
            assert int(audit[0]["exact_removed_bytes"]) == sum(cost) - sum(cost[i] for i in kept_idx)
            similarity_name = f"similarity_{pool}.npy" if cohort == "WABAD2024" else "similarity.npy"
            sim = np.load(prior_path / similarity_name, allow_pickle=False)
            assert sim.shape == (len(names), len(names))
            unique_names = [names[i] for i in kept_idx]
            unique_cost = [cost[i] for i in kept_idx]
            unique_sim = sim[np.ix_(kept_idx, kept_idx)]
            profile = np.array([[prediction[name].get(label, 0) for label in labels]
                                for name in unique_names])
            pool_species = set().union(*(by_file[n] for n in names))
            for percent in (0, 1, 2, 5, 10, 25, 50, 75, 100):
                run_id = (f"{cohort}_{pool}_fides_hybrid_semantic_acoustic_50_50_per_byte_"
                          f"b{percent:03d}")
                cap = int(sum(cost) * percent / 100)
                expected = recompute(unique_names, unique_cost, cap, profile, unique_sim)
                rows_for_run = by_run[run_id]
                assert len(rows_for_run) == len(names)
                actual = [r["filename"] for r in sorted(rows_for_run,
                          key=lambda r: int(r["selection_rank"]) if r["selection_rank"] else len(names) + names.index(r["filename"]))
                          if r["selected"] == "1"]
                assert actual == expected, run_id
                assert all(r["sha256"] == source_sha[names.index(r["filename"])]
                           and int(r["strc_survivor"]) == int(r["filename"] in unique_names)
                           for r in rows_for_run)
                metric = metric_map[run_id]
                represented = set().union(*(by_file[n] for n in expected)) if expected else set()
                actual_bytes = sum(cost[names.index(n)] for n in expected)
                checks = {
                    "budget_bytes": cap,
                    "candidate_files": len(names),
                    "candidate_bytes": sum(cost),
                    "strc_exact_removed": len(names) - len(kept_idx),
                    "selected_files": len(expected),
                    "selected_bytes": actual_bytes,
                    "unused_budget_bytes": cap - actual_bytes,
                    "named_species_represented": len(represented),
                    "named_species_denominator": len(pool_species),
                    "species_file_presences_retained": sum(len(by_file[n]) for n in expected),
                    "species_file_presences_total": sum(len(by_file[n]) for n in names),
                    "species_window_presences_retained": sum(len(windows[n]) for n in expected),
                    "species_window_presences_total": sum(len(windows[n]) for n in names),
                }
                assert all(int(metric[key]) == value for key, value in checks.items()), run_id
                present = {r["scientific_or_source_code"]: r for r in species_rows if r["run_id"] == run_id}
                assert set(present) == pool_species
                for species in pool_species:
                    row = present[species]
                    assert int(row["selected_files_with_species"]) == sum(species in by_file[n] for n in expected)
                    assert int(row["represented"]) == int(species in represented)
    output = {"status": "passed", "hybrid_runs": len(metric_map),
              "selection_rows": len(selections), "per_species_rows": len(species_rows),
              "audio_hashes_verified": verified_files,
              "metrics_sha256": sha(RESULT / "metrics.csv"),
              "selections_sha256": sha(RESULT / "selections.csv"),
              "per_species_sha256": sha(RESULT / "per_species.csv"),
              "verifier_sha256": sha(Path(__file__))}
    (RESULT / "verification.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
