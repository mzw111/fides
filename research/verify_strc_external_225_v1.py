"""Independent reconstruction of the 225-source external STRC follow-up."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def close(a: float, b: float) -> bool:
    return bool(np.isclose(a, b, rtol=1e-11, atol=1e-10))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--results-dir", type=Path, default=ROOT / "results/strc_external_225_v1")
    args = parser.parse_args()
    output = args.results_dir / "verification.json"
    if output.exists():
        raise FileExistsError(output)
    provenance = json.loads((args.results_dir / "provenance.json").read_text(encoding="utf-8"))
    files = {"protocol": ROOT / "research/STRC_EXTERNAL_225_PROTOCOL_V1.md",
             "script": ROOT / "research/strc_external_225_v1.py",
             "feature_extractor": ROOT / "research/strc_grouped_150_v1.py",
             "train_manifest": ROOT / "dataset_manifest.csv",
             "train_features": ROOT / "results/strc_grouped_150_v1/features.npy",
             "test_manifest": ROOT / "dataset/reserved_author_disjoint/dataset_manifest.csv",
             "metadata": ROOT / "dataset/metadata/train_metadata.csv"}
    for key, path in files.items():
        if sha(path) != provenance["input_sha256"][key]:
            raise AssertionError(f"Input hash mismatch: {key}")
    for name, expected in provenance["output_sha256"].items():
        if sha(args.results_dir / name) != expected:
            raise AssertionError(f"Output hash mismatch: {name}")
    train = np.load(files["train_features"], allow_pickle=False)[:, 0, :]
    test = np.load(args.results_dir / "test_features.npy", allow_pickle=False)
    manifest = sorted(read_csv(files["test_manifest"]), key=lambda r: r["filename"])
    train_manifest = sorted(read_csv(files["train_manifest"]), key=lambda r: r["filename"])
    if (train.shape != (150, 78) or test.shape != (225, 3, 78)
            or len(manifest) != 225 or not np.isfinite(test).all()):
        raise AssertionError("Feature and manifest dimensions")
    for item in manifest:
        audio = ROOT / "dataset/reserved_author_disjoint/audio" / item["filename"]
        if audio.stat().st_size != int(item["file_size_bytes"]) or sha(audio) != item["sha256"]:
            raise AssertionError(f"Original hash mismatch: {item['filename']}")
    mean = train.mean(axis=0)
    std = train.std(axis=0)
    std[std == 0] = 1
    z_train = (train - mean) / std
    z_test = (test - mean) / std
    distances = np.linalg.norm(z_train[:, None] - z_train[None, :], axis=2)
    np.fill_diagonal(distances, np.inf)
    nearest_train = distances.min(axis=1)
    threshold = float(np.quantile(nearest_train, 0.01, method="lower"))
    saved_calibration = json.loads((args.results_dir / "calibration.json").read_text(encoding="utf-8"))
    if (not close(saved_calibration["threshold"], threshold)
            or not np.allclose(saved_calibration["mean"], mean, rtol=1e-11, atol=1e-10)
            or not np.allclose(saved_calibration["std"], std, rtol=1e-11, atol=1e-10)):
        raise AssertionError("Train-only calibration mismatch")
    decisions = read_csv(args.results_dir / "decisions.csv")
    if len(decisions) != 225 * 5:
        raise AssertionError("Decision count")
    cursor = 0
    counts = {key: [0, 0] for key in (
        "exact", "snr20", "snr10_shift025", "training_bank_open_set",
        "test_bank_open_set", "test_bank_same_species")}

    def check(task: str, query: str, reference: str, transform: str,
              relation: str, same_species: bool, distance: float, bucket: str) -> None:
        nonlocal cursor
        if cursor >= len(decisions):
            raise AssertionError("Missing decision")
        row = decisions[cursor]
        fixed = {"task": task, "query": query, "reference": reference,
                 "transform": transform, "source_relation": relation,
                 "same_species": str(same_species),
                 "predicted_duplicate": str(distance < threshold)}
        if any(row[key] != val for key, val in fixed.items()):
            raise AssertionError(f"Decision identity/flag mismatch at row {cursor}")
        if not close(float(row["distance"]), distance) or not close(float(row["threshold"]), threshold):
            raise AssertionError(f"Distance mismatch at row {cursor}")
        counts[bucket][0] += 1
        counts[bucket][1] += int(distance < threshold)
        if task == "test_bank_open_set" and same_species:
            counts["test_bank_same_species"][0] += 1
            counts["test_bank_same_species"][1] += int(distance < threshold)
        cursor += 1

    for i, item in enumerate(manifest):
        name = item["filename"]
        for variant, kind in enumerate(("exact", "snr20", "snr10_shift025")):
            check("constructed_pair", name, name, kind, "same_source_constructed", True,
                  float(np.linalg.norm(z_test[i, variant] - z_test[i, 0])), kind)
        d_train = np.linalg.norm(z_train - z_test[i, 0], axis=1)
        j = int(np.argmin(d_train))
        check("training_bank_open_set", name, train_manifest[j]["filename"],
              "original_vs_nearest_training_original", "different_xc_id_author_proxy",
              item["scientific_name"] == train_manifest[j]["scientific_name"],
              float(d_train[j]), "training_bank_open_set")
        d_test = np.linalg.norm(z_test[:, 0] - z_test[i, 0], axis=1)
        d_test[i] = np.inf
        j = int(np.argmin(d_test))
        check("test_bank_open_set", name, manifest[j]["filename"],
              "original_vs_nearest_other_test_original", "different_xc_id_proxy",
              item["scientific_name"] == manifest[j]["scientific_name"],
              float(d_test[j]), "test_bank_open_set")
    if cursor != len(decisions):
        raise AssertionError("Extra decisions")
    summary = json.loads((args.results_dir / "summary.json").read_text(encoding="utf-8"))
    mapping = {"exact": summary["constructed_positive_recall"]["exact"],
               "snr20": summary["constructed_positive_recall"]["snr20"],
               "snr10_shift025": summary["constructed_positive_recall"]["snr10_shift025"],
               "training_bank_open_set": summary["training_bank_distinct_source_flag_rate"],
               "test_bank_open_set": summary["test_bank_distinct_source_flag_rate"],
               "test_bank_same_species": summary["test_bank_same_species_distinct_source_flag_rate"]}
    for key, metric in mapping.items():
        n, flagged = counts[key]
        if (n != metric["n"] or flagged != metric["flagged"]
                or not close(flagged / n, metric["rate"])):
            raise AssertionError(f"Summary mismatch: {key}")
    expected_pass = (counts["training_bank_open_set"][1] / 225 <= 0.01
                     and counts["test_bank_open_set"][1] / 225 <= 0.01)
    if expected_pass != summary["exploratory_proxy_safety_pass"]:
        raise AssertionError("Safety decision mismatch")
    report = {"status": "passed", "experiment_id": provenance["experiment_id"],
              "test_originals_rehashed": len(manifest),
              "decisions_reconstructed": len(decisions),
              "threshold_recomputed_from_training_only": threshold,
              "safety_pass_recomputed": expected_pass,
              "verifier_sha256": sha(Path(__file__))}
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
