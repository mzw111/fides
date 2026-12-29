"""Independently replay all A2O choices and expert-species endpoints."""

from __future__ import annotations

from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path

import numpy as np

from verify_fides_strc_afc_fusion_v1 import recompute as scalar_hybrid


ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "dataset/external_a2o_v1"
SCORES = ROOT / "results/birdnet_scores_a2o_v1"
RESULT = ROOT / "results/a2o_fusion_v1"
CAPS = (0, 1, 2, 5, 10, 25, 50, 75, 100)
HYBRID = "fides_hybrid_semantic_acoustic_50_50_per_byte"
SITE = "site_proportional_hybrid_50_50_per_byte"
FIXED = ("confidence_first", "confidence_per_byte", "predicted_species_coverage_per_byte",
         "fides_inspired_confidence_novelty_per_byte", "smallest_first",
         "fifo_filename_artificial", "acoustic_facility_per_byte", HYBRID, SITE)


def read(path: Path):
    opener = gzip.open if path.suffix == ".gz" else Path.open
    with opener(path, mode="rt", encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def sha(path: Path, name: str = "sha256"):
    h = hashlib.new(name)
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def ordered_policy(policy, seed, names, costs, cap, confidence, novelty, profiles, sim):
    n = len(names)
    canonical = sorted(range(n), key=lambda i: names[i])
    if policy == "random":
        order = list(np.random.default_rng(seed).permutation(canonical))
    elif policy == "smallest_first":
        order = sorted(canonical, key=lambda i: (costs[i], names[i]))
    elif policy == "fifo_filename_artificial":
        order = canonical
    elif policy == "confidence_first":
        order = sorted(canonical, key=lambda i: (-confidence[i], names[i]))
    elif policy == "confidence_per_byte":
        order = sorted(canonical, key=lambda i: (-confidence[i] / costs[i], names[i]))
    elif policy == "fides_inspired_confidence_novelty_per_byte":
        order = sorted(canonical, key=lambda i: (
            -(0.65 * confidence[i] + 0.35 * novelty[i]) / costs[i], names[i]))
    else:
        order = None
    if order is not None:
        chosen, available = [], cap
        for i in order:
            if costs[i] <= available:
                chosen.append(names[i]); available -= costs[i]
        return chosen
    if policy not in {"predicted_species_coverage_per_byte", "acoustic_facility_per_byte"}:
        raise AssertionError(f"Unexpected policy: {policy}")
    covered = np.zeros(profiles.shape[1] if policy.startswith("predicted") else n)
    remaining, chosen, available = set(range(n)), [], cap
    while True:
        feasible = sorted((i for i in remaining if costs[i] <= available), key=lambda i: names[i])
        if not feasible:
            break
        best, value = None, -1.0
        for i in feasible:
            gain = (np.maximum(profiles[i] - covered, 0).sum()
                    if policy.startswith("predicted") else
                    np.maximum(sim[:, i] - covered, 0).sum())
            candidate = float(gain) / costs[i]
            if candidate > value:
                best, value = i, candidate
        assert best is not None
        chosen.append(names[best]); remaining.remove(best); available -= costs[best]
        covered = np.maximum(covered, profiles[best] if policy.startswith("predicted")
                             else sim[:, best])
    return chosen


def main() -> None:
    manifest = sorted(read(BASE / "manifest.csv"), key=lambda r: r["filename"])
    names = [r["filename"] for r in manifest]
    if len(names) != 156 or len(set(names)) != 156:
        raise AssertionError("Wrong A2O candidate set")
    costs = [int(r["file_size_bytes"]) for r in manifest]
    total = sum(costs)
    name_to_row = {r["filename"]: r for r in manifest}
    audit = json.loads((BASE / "source_audit.json").read_text(encoding="utf-8"))
    if audit["manifest_sha256"] != sha(BASE / "manifest.csv") or audit["audio_files"] != 156:
        raise AssertionError("Source audit differs")
    archive = BASE / "archive/doohan_a2o.zip"
    if archive.exists() and sha(archive, "md5") != audit["published_zip_md5"]:
        raise AssertionError("Official archive MD5 differs")
    for row in manifest:
        audio = BASE / "audio" / row["filename"]
        if audio.stat().st_size != int(row["file_size_bytes"]) or sha(audio) != row["sha256"]:
            raise AssertionError(f"Original FLAC identity differs: {audio.name}")
    provenance = json.loads((RESULT / "provenance.json").read_text(encoding="utf-8"))
    if (provenance["protocol_sha256"] != sha(ROOT / "research/A2O_INDEPENDENT_FIELD_PROTOCOL_V1.md")
            or provenance["manifest_sha256"] != sha(BASE / "manifest.csv")
            or provenance["source_audit_sha256"] != sha(BASE / "source_audit.json")
            or provenance["reference_csv_sha256"] != sha(BASE / "reference/hoplite_annotations.csv")
            or provenance["score_provenance_sha256"] != sha(SCORES / "provenance.json")):
        raise AssertionError("Experiment inputs differ")
    for file, expected in provenance["output_sha256"].items():
        if sha(RESULT / file) != expected:
            raise AssertionError(f"Saved output changed: {file}")
    labels_path = ROOT / "models/birdnet_cache/acoustic-models/v2.4/tf/labels/en_us.txt"
    if sha(labels_path) != provenance["model_label_sha256"]:
        raise AssertionError("Pinned model labels changed")
    vocabulary = {line.split("_", 1)[0] for line in labels_path.read_text(encoding="utf-8").splitlines()}
    score_info = json.loads((SCORES / "provenance.json").read_text(encoding="utf-8"))
    if (score_info["manifest_sha256"] != sha(BASE / "manifest.csv")
            or score_info["processed_files"] != 156
            or score_info["segment_csv_sha256"] != sha(SCORES / "segment_predictions.csv")
            or score_info["file_scores_csv_sha256"] != sha(SCORES / "file_scores.csv")):
        raise AssertionError("Pinned score cache differs")
    prediction = defaultdict(dict)
    for row in read(SCORES / "segment_predictions.csv"):
        name = Path(row["input"]).name
        if name not in name_to_row:
            raise AssertionError("Unexpected model score file")
        value = float(row["confidence"])
        if not row["species_name"] or not 0 <= value <= 1:
            raise AssertionError("Invalid model label/score")
        prediction[name][row["species_name"]] = max(
            prediction[name].get(row["species_name"], 0), value)
    if set(prediction) != set(names):
        raise AssertionError("Model score membership differs")
    model_labels = sorted(set().union(*(prediction[n] for n in names)))
    profiles = np.array([[prediction[n].get(label, 0) for label in model_labels] for n in names])
    file_scores = read(SCORES / "file_scores.csv")
    if (len(file_scores) != 156 or {r["filename"] for r in file_scores} != set(names)
            or any(r["input_sha256"] != name_to_row[r["filename"]]["sha256"]
                   for r in file_scores)):
        raise AssertionError("File-level score membership/hash differs")
    score_by_name = {r["filename"]: r for r in file_scores}
    confidence = np.array([float(score_by_name[n]["max_confidence"]) for n in names])
    if not np.allclose(confidence, profiles.max(axis=1), atol=1e-6, rtol=0):
        raise AssertionError("File-level confidence differs")
    features = np.load(RESULT / "acoustic_features.npy", allow_pickle=False)
    sim = np.load(RESULT / "similarity_ALL156.npy", allow_pickle=False)
    if (features.shape != (156, 64) or sim.shape != (156, 156)
            or not np.isfinite(features).all() or not np.isfinite(sim).all()):
        raise AssertionError("Acoustic feature/matrix shape differs")
    standardized = (features - features.mean(axis=0)) / np.where(
        features.std(axis=0) == 0, 1, features.std(axis=0))
    squared = np.sum((standardized[:, None] - standardized[None, :]) ** 2, axis=2)
    positive = squared[np.triu_indices(156, 1)]
    positive = positive[positive > 0]
    bandwidth = float(np.median(positive)) if len(positive) else 1.0
    if not np.allclose(sim, np.exp(-squared / (2 * bandwidth)), atol=1e-12, rtol=0):
        raise AssertionError("Acoustic similarity not reconstructed")
    other = sim.copy(); np.fill_diagonal(other, -np.inf)
    raw = 1 - np.max(other, axis=1)
    novelty = ((raw - raw.min()) / (raw.max() - raw.min())
               if raw.max() > raw.min() else np.zeros(156))
    reference = read(BASE / "reference/hoplite_annotations.csv")
    species_table = {r["ScientificName"] for r in read(BASE / "reference/species.csv")}
    key_to_name = {r["source_recording_key"]: r["filename"] for r in manifest}
    if (len(reference) != 45_971 or {r["recording"] for r in reference} != set(key_to_name)
            or Counter(r["label_type"] for r in reference) !=
            {"positive": 22_668, "negative": 23_303}):
        raise AssertionError("Expert reference source differs")
    by_file, windows = defaultdict(set), defaultdict(set)
    for row in reference:
        if row["label_type"] == "negative":
            continue
        if row["label"] not in species_table:
            raise AssertionError("Unmapped expert label")
        name = key_to_name[row["recording"]]
        begin, end = float(row["start_offset_s"]), float(row["end_offset_s"])
        if not 0 <= begin < end <= float(name_to_row[name]["duration_seconds"]) + 1e-6:
            raise AssertionError("Expert interval outside decoded file")
        by_file[name].add(row["label"])
        for k in range(int(begin // 5), int((end - 1e-9) // 5) + 1):
            windows[name].add((row["label"], k))
    expert = sorted(set().union(*(by_file[n] for n in names)))
    matched = set(expert) & vocabulary
    audit_rows = read(RESULT / "strc_audit.csv")
    if (len(audit_rows) != 1 or int(audit_rows[0]["input_files"]) != 156
            or int(audit_rows[0]["input_bytes"]) != total
            or int(audit_rows[0]["unique_sha256_files"]) != len({r["sha256"] for r in manifest})):
        raise AssertionError("STRC audit differs")
    metrics = read(RESULT / "metrics.csv")
    selections = read(RESULT / "selections.csv.gz")
    per_species = read(RESULT / "per_species.csv.gz")
    crosswalk = read(RESULT / "crosswalk.csv")
    expected_runs = {f"ALL156_{p}_s000_b{q:03d}" for p in FIXED for q in CAPS}
    expected_runs |= {f"ALL156_random_s{seed:03d}_b{q:03d}"
                      for seed in range(100) for q in CAPS}
    if (len(metrics) != len(expected_runs) or {r["run_id"] for r in metrics} != expected_runs
            or len(selections) != len(expected_runs) * 156
            or {r["scientific_name"] for r in crosswalk} != set(expert)):
        raise AssertionError("Incomplete policy grid or crosswalk")
    if any(int(r["birdnet_exact_scientific_match"]) != int(r["scientific_name"] in matched)
           for r in crosswalk):
        raise AssertionError("Model-vocabulary crosswalk differs")
    by_run, species_by_run = defaultdict(list), defaultdict(dict)
    for row in selections:
        by_run[row["run_id"]].append(row)
    for row in per_species:
        if row["scientific_name"] in species_by_run[row["run_id"]]:
            raise AssertionError("Duplicate per-species result")
        species_by_run[row["run_id"]][row["scientific_name"]] = row
    all_file = Counter(s for n in names for s in by_file[n])
    all_window = Counter(s for n in names for s, _ in windows[n])
    site_names = sorted({r["geographic_site"] for r in manifest})
    for metric in metrics:
        run_id, policy = metric["run_id"], metric["policy"]
        seed, percent = int(metric["seed"]), int(metric["budget_percent"])
        cap = total * percent // 100
        choices = by_run[run_id]
        if len(choices) != 156 or {r["filename"] for r in choices} != set(names):
            raise AssertionError(f"Incomplete decisions: {run_id}")
        if any(r["sha256"] != name_to_row[r["filename"]]["sha256"]
               or int(r["file_size_bytes"]) != int(name_to_row[r["filename"]]["file_size_bytes"])
               for r in choices):
            raise AssertionError(f"Decision source identity differs: {run_id}")
        selected = sorted((r for r in choices if r["selected"] == "1"),
                          key=lambda r: int(r["selection_rank"]))
        if ([int(r["selection_rank"]) for r in selected] != list(range(1, len(selected) + 1))
                or any(r["selection_rank"] for r in choices if r["selected"] == "0")):
            raise AssertionError(f"Decision ranks differ: {run_id}")
        chosen_names = [r["filename"] for r in selected]
        if policy == HYBRID:
            expected = scalar_hybrid(names, costs, cap, profiles, sim)
        elif policy == SITE:
            expected = []
            for site in site_names:
                indices = [i for i, row in enumerate(manifest) if row["geographic_site"] == site]
                expected.extend(scalar_hybrid([names[i] for i in indices], [costs[i] for i in indices],
                                              sum(costs[i] for i in indices) * percent // 100,
                                              profiles[indices], sim[np.ix_(indices, indices)]))
        else:
            expected = ordered_policy(policy, seed, names, costs, cap, confidence,
                                      novelty, profiles, sim)
        if chosen_names != expected:
            raise AssertionError(f"Independent policy replay differs: {run_id}")
        used = sum(int(name_to_row[n]["file_size_bytes"]) for n in chosen_names)
        if used > cap:
            raise AssertionError(f"Byte cap exceeded: {run_id}")
        kept_file = Counter(s for n in chosen_names for s in by_file[n])
        kept_window = Counter(s for n in chosen_names for s, _ in windows[n])
        expected_cells = {"budget_bytes": cap, "candidate_files": 156, "candidate_bytes": total,
                          "strc_exact_removed": 0, "selected_files": len(chosen_names),
                          "selected_bytes": used, "unused_budget_bytes": cap - used,
                          "named_species_represented": len(kept_file),
                          "named_species_denominator": len(expert),
                          "exact_vocab_species_represented": sum(s in kept_file for s in matched),
                          "exact_vocab_species_denominator": len(matched),
                          "species_file_presences_retained": sum(kept_file.values()),
                          "species_file_presences_total": sum(all_file.values()),
                          "species_window_presences_retained": sum(kept_window.values()),
                          "species_window_presences_total": sum(all_window.values())}
        if any(int(metric[key]) != value for key, value in expected_cells.items()):
            raise AssertionError(f"Species/byte endpoint differs: {run_id}")
        macro_file = sum(kept_file[s] / all_file[s] for s in expert) / len(expert)
        macro_window = sum(kept_window[s] / all_window[s] for s in expert) / len(expert)
        if (not math.isclose(float(metric["macro_species_file_retention"]), macro_file,
                             rel_tol=0, abs_tol=1e-10)
                or not math.isclose(float(metric["macro_species_window_retention"]), macro_window,
                                    rel_tol=0, abs_tol=1e-10)):
            raise AssertionError(f"Macro endpoint differs: {run_id}")
        saved = species_by_run[run_id]
        if set(saved) != set(expert):
            raise AssertionError(f"Per-species denominator differs: {run_id}")
        for species in expert:
            r = saved[species]
            if (int(r["candidate_files"]) != all_file[species]
                    or int(r["selected_files"]) != kept_file[species]
                    or int(r["candidate_windows"]) != all_window[species]
                    or int(r["selected_windows"]) != kept_window[species]):
                raise AssertionError(f"Per-species endpoint differs: {run_id}/{species}")
    verified = {"status": "passed", "policy_runs": len(metrics),
                "selection_rows": len(selections), "per_species_rows": len(per_species),
                "audio_hashes_verified": 156, "all_policy_replays": len(metrics),
                "metrics_sha256": sha(RESULT / "metrics.csv"),
                "selections_sha256": sha(RESULT / "selections.csv.gz"),
                "verifier_sha256": sha(Path(__file__))}
    (RESULT / "verification.json").write_text(json.dumps(verified, indent=2) + "\n",
                                                encoding="utf-8")
    print(json.dumps(verified, indent=2))


if __name__ == "__main__":
    main()
