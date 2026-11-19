"""Independent table reconstruction for STRC-GROUPED-150-v1 saved features."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
FILES = ("features.npy", "source_folds.csv", "folds.csv", "decisions.csv", "summary.json")


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def near(a: float, b: float) -> bool:
    return bool(np.isclose(a, b, rtol=1e-11, atol=1e-10))


def check_decision(saved: dict[str, str], fold: int, task: str, left: str,
                   right: str, transform: str, relation: str, same_species: bool,
                   distance: float, threshold: float) -> None:
    fixed = {"fold": str(fold), "task": task, "left": left, "right": right,
             "transform": transform, "source_relation": relation,
             "same_species": str(same_species),
             "predicted_duplicate": str(distance < threshold)}
    for key, value in fixed.items():
        if saved[key] != value:
            raise AssertionError(f"Decision mismatch {key}: {saved[key]} != {value}")
    if not near(float(saved["distance"]), distance) or not near(float(saved["threshold"]), threshold):
        raise AssertionError("Decision distance/threshold mismatch")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--results-dir", type=Path, default=ROOT / "results/strc_grouped_150_v1")
    parser.add_argument("--manifest", type=Path, default=ROOT / "dataset_manifest.csv")
    parser.add_argument("--audio-dir", type=Path, default=ROOT / "dataset/audio")
    args = parser.parse_args()
    output = args.results_dir / "verification.json"
    if output.exists():
        raise FileExistsError(output)
    manifest = sorted(rows(args.manifest), key=lambda r: r["filename"])
    if len(manifest) != 150 or len({r["filename"] for r in manifest}) != 150:
        raise AssertionError("Manifest count/uniqueness")
    provenance = json.loads((args.results_dir / "provenance.json").read_text(encoding="utf-8"))
    if digest(args.manifest) != provenance["manifest_sha256"]:
        raise AssertionError("Manifest hash mismatch")
    for name in FILES:
        if digest(args.results_dir / name) != provenance["output_sha256"][name]:
            raise AssertionError(f"Saved output hash mismatch: {name}")
    if digest(ROOT / "research/STRC_GROUPED_150_PROTOCOL_V1.md") != provenance["protocol_sha256"]:
        raise AssertionError("Protocol hash mismatch")
    for item in manifest:
        audio = args.audio_dir / item["filename"]
        if audio.stat().st_size != int(item["file_size_bytes"]) or digest(audio) != item["sha256"]:
            raise AssertionError(f"Source hash/size mismatch: {item['filename']}")
    source_folds = rows(args.results_dir / "source_folds.csv")
    if [(r["filename"], r["xc_recording_id"], r["sha256"])
            for r in manifest] != [(r["filename"], r["xc_recording_id"], r["source_sha256"])
                                for r in source_folds]:
        raise AssertionError("Fold source identities differ")
    folds = np.array([int(r["fold"]) for r in source_folds], dtype=int)
    if Counter(folds) != Counter({k: 30 for k in range(5)}):
        raise AssertionError("Fold assignment sizes")
    features = np.load(args.results_dir / "features.npy", allow_pickle=False)
    if features.shape != (150, 3, 78) or not np.isfinite(features).all():
        raise AssertionError("Feature shape/finite check")
    decision_rows = rows(args.results_dir / "decisions.csv")
    fold_rows = rows(args.results_dir / "folds.csv")
    if len(fold_rows) != 5:
        raise AssertionError("Fold summary count")
    names = [r["filename"] for r in manifest]
    species = [r["scientific_name"] for r in manifest]
    cursor = 0
    for fold in range(5):
        train = np.flatnonzero(folds != fold)
        test = np.flatnonzero(folds == fold)
        mean = features[train, 0].mean(axis=0)
        scale = features[train, 0].std(axis=0)
        scale[scale == 0] = 1
        z = (features - mean) / scale
        training = z[train, 0]
        pairwise = np.linalg.norm(training[:, None] - training[None, :], axis=2)
        negatives = pairwise[np.triu_indices(120, 1)]
        threshold = float(np.quantile(negatives, 0.01, method="lower"))
        f = fold_rows[fold]
        if (f["fold"] != str(fold) or int(f["train_sources"]) != 120
                or int(f["test_sources"]) != 30
                or int(f["training_proxy_negative_pairs"]) != len(negatives)
                or not near(float(f["threshold"]), threshold)
                or not near(float(f["training_proxy_flag_rate"]), float(np.mean(negatives < threshold)))):
            raise AssertionError(f"Fold calibration mismatch: {fold}")

        def check(task: str, i: int, j: int, transform: str, relation: str,
                  same: bool, distance: float) -> None:
            nonlocal cursor
            if cursor >= len(decision_rows):
                raise AssertionError("Missing decision row")
            check_decision(decision_rows[cursor], fold, task, names[i], names[j],
                           transform, relation, same, distance, threshold)
            cursor += 1

        for i in test:
            for variant, name in enumerate(("exact", "snr20", "snr10_shift025")):
                check("heldout_pair", i, i, name, "same_source_constructed", True,
                      float(np.linalg.norm(z[i, variant] - z[i, 0])))
        for position, i in enumerate(test):
            for j in test[position + 1:]:
                check("heldout_pair", i, j, "original_vs_original",
                      "different_xc_id_proxy", species[i] == species[j],
                      float(np.linalg.norm(z[i, 0] - z[j, 0])))
        for i in test:
            distances = np.linalg.norm(training - z[i, 0], axis=1)
            nearest_pos = int(np.argmin(distances))
            j = int(train[nearest_pos])
            check("train_only_bank_open_set", i, j,
                  "original_vs_nearest_training_original", "different_xc_id_proxy",
                  species[i] == species[j], float(distances[nearest_pos]))
    if cursor != len(decision_rows):
        raise AssertionError("Extra decision rows")

    summary = json.loads((args.results_dir / "summary.json").read_text(encoding="utf-8"))
    for group, transform, task, same in (
            ("constructed_positive_recall", "exact", "heldout_pair", None),
            ("constructed_positive_recall", "snr20", "heldout_pair", None),
            ("constructed_positive_recall", "snr10_shift025", "heldout_pair", None),
            ("distinct_xc_id_proxy_flag_rate", None, "heldout_pair", None),
            ("same_species_distinct_xc_id_proxy_flag_rate", None, "heldout_pair", True),
            ("different_species_distinct_xc_id_proxy_flag_rate", None, "heldout_pair", False),
            ("train_only_bank_open_set_flag_rate", None, "train_only_bank_open_set", None)):
        selected = [r for r in decision_rows if r["task"] == task and (
            r["transform"] == transform if transform else
            r["source_relation"] == "different_xc_id_proxy") and (
            same is None or r["same_species"] == str(same))]
        expected = summary[group][transform] if group == "constructed_positive_recall" else summary[group]
        flagged = sum(r["predicted_duplicate"] == "True" for r in selected)
        if (len(selected) != expected["n"] or flagged != expected["flagged"]
                or not near(flagged / len(selected), expected["rate"])):
            raise AssertionError(f"Summary mismatch: {group} {transform}")
    verified = {"status": "passed", "experiment_id": provenance["experiment_id"],
                "source_files_rehashed": len(manifest), "folds_reconstructed": 5,
                "decision_rows_reconstructed": len(decision_rows),
                "source_manifest_sha256": provenance["manifest_sha256"],
                "features_sha256": provenance["output_sha256"]["features.npy"],
                "decisions_sha256": provenance["output_sha256"]["decisions.csv"],
                "verifier_sha256": digest(Path(__file__))}
    output.write_text(json.dumps(verified, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(verified, indent=2))


if __name__ == "__main__":
    main()
