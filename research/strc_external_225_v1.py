"""Fixed 150-source nearest-bank calibration; evaluate 225 separate sources."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import scipy
import soundfile as sf

from strc_grouped_150_v1 import SEED, RATE, load_audio, mel_bank, mfcc78, noisy_variant


ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = ROOT / "research/STRC_EXTERNAL_225_PROTOCOL_V1.md"
CALIBRATION = ROOT / "results/strc_grouped_150_v1"
TEST_MANIFEST = ROOT / "dataset/reserved_author_disjoint/dataset_manifest.csv"
TEST_AUDIO = ROOT / "dataset/reserved_author_disjoint/audio"
SOURCE_METADATA = ROOT / "dataset/metadata/train_metadata.csv"


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def verify_inputs() -> tuple[list[dict[str, str]], np.ndarray, float, np.ndarray, list[str]]:
    calibration_provenance = json.loads((CALIBRATION / "provenance.json").read_text(encoding="utf-8"))
    calibration_check = json.loads((CALIBRATION / "verification.json").read_text(encoding="utf-8"))
    if calibration_check["status"] != "passed":
        raise AssertionError("Calibration run not independently verified")
    calibration_file = CALIBRATION / "features.npy"
    if sha(calibration_file) != calibration_provenance["output_sha256"]["features.npy"]:
        raise AssertionError("Calibration features changed")
    calibration = np.load(calibration_file, allow_pickle=False)[:, 0, :]
    if calibration.shape != (150, 78):
        raise AssertionError("Calibration feature shape")
    source_folds = csv_rows(CALIBRATION / "source_folds.csv")
    test_rows = sorted(csv_rows(TEST_MANIFEST), key=lambda r: r["filename"])
    if len(test_rows) != 225 or len({r["filename"] for r in test_rows}) != 225:
        raise AssertionError("Expected 225 unique test sources")
    if {p.name for p in TEST_AUDIO.iterdir() if p.is_file()} != {r["filename"] for r in test_rows}:
        raise AssertionError("Test audio membership mismatch")
    if ({r["xc_recording_id"] for r in test_rows}
            & {r["xc_recording_id"] for r in source_folds}):
        raise AssertionError("XC ID overlap")
    source_metadata = csv_rows(SOURCE_METADATA)
    metadata_by_id: dict[str, list[dict[str, str]]] = {}
    for item in source_metadata:
        metadata_by_id.setdefault(Path(item["filename"]).stem, []).append(item)
    whitespace_author_ids = []
    for row in test_rows:
        path = TEST_AUDIO / row["filename"]
        if (path.stat().st_size != int(row["file_size_bytes"])
                or sha(path) != row["sha256"]
                or row["metadata_match_count"] != "1"
                or row["audio_readable"] != "true"):
            raise AssertionError(f"Audio integrity failure: {row['filename']}")
        joined = metadata_by_id.get(row["xc_recording_id"], [])
        if (len(joined) != 1 or joined[0]["scientific_name"] != row["scientific_name"]
                or joined[0]["author"].strip() != row["author"].strip()):
            raise AssertionError(f"Independent metadata join failure: {row['filename']}")
        if joined[0]["author"] != row["author"]:
            whitespace_author_ids.append(row["xc_recording_id"])
    if len(whitespace_author_ids) != 8:
        raise AssertionError(f"Expected eight disclosed author-whitespace joins, got {len(whitespace_author_ids)}")
    training_manifest = csv_rows(ROOT / "dataset_manifest.csv")
    if {r["author"].strip() for r in test_rows} & {r["author"].strip() for r in training_manifest}:
        raise AssertionError("Author overlap with calibration cohort")
    if (len({r["sha256"] for r in test_rows}) != 225
            or {r["sha256"] for r in test_rows} & {r["sha256"] for r in training_manifest}):
        raise AssertionError("Exact audio hash overlap")
    mean = calibration.mean(axis=0)
    std = calibration.std(axis=0)
    std[std == 0] = 1
    z_train = (calibration - mean) / std
    distances = np.linalg.norm(z_train[:, None] - z_train[None, :], axis=2)
    np.fill_diagonal(distances, np.inf)
    nearest = distances.min(axis=1)
    threshold = float(np.quantile(nearest, 0.01, method="lower"))
    if not np.isfinite(threshold) or threshold <= 0:
        raise AssertionError("Invalid training-only threshold")
    return test_rows, z_train, threshold, np.stack((mean, std)), whitespace_author_ids


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, default=ROOT / "results/strc_external_225_v1")
    args = parser.parse_args()
    if args.output_dir.exists():
        raise FileExistsError(args.output_dir)
    if not PROTOCOL.exists():
        raise FileNotFoundError(PROTOCOL)
    rows, z_train, threshold, scaler, whitespace_author_ids = verify_inputs()
    bank = mel_bank()
    features = np.empty((225, 3, 78), dtype=np.float64)
    for i, row in enumerate(rows):
        audio = load_audio(TEST_AUDIO / row["filename"])
        rng = np.random.default_rng(SEED + int(row["xc_recording_id"][2:]))
        near20 = noisy_variant(audio, 20, rng)
        near10 = noisy_variant(audio, 10, rng, shift_samples=RATE // 4)
        if np.array_equal(audio, near20) or np.array_equal(audio, near10):
            raise AssertionError("Near variant identical")
        features[i, 0] = mfcc78(audio, bank)
        features[i, 1] = mfcc78(near20, bank)
        features[i, 2] = mfcc78(near10, bank)
        if (i + 1) % 25 == 0:
            print(f"processed {i + 1}/225 external sources", flush=True)
    z_test = (features - scaler[0]) / scaler[1]
    names = [r["filename"] for r in rows]
    species = [r["scientific_name"] for r in rows]
    calibration_names = [r["filename"] for r in csv_rows(CALIBRATION / "source_folds.csv")]
    calibration_species = [r["scientific_name"] for r in sorted(
        csv_rows(ROOT / "dataset_manifest.csv"), key=lambda item: item["filename"])]
    if calibration_names != [r["filename"] for r in sorted(
            csv_rows(ROOT / "dataset_manifest.csv"), key=lambda item: item["filename"])]:
        raise AssertionError("Calibration identity order mismatch")
    decisions: list[dict] = []

    def add(task: str, i: int, right: str, transform: str, relation: str,
            same_species: bool, distance: float) -> None:
        decisions.append({"task": task, "query": names[i], "reference": right,
                          "transform": transform, "source_relation": relation,
                          "same_species": same_species, "distance": distance,
                          "threshold": threshold, "predicted_duplicate": distance < threshold})

    for i in range(225):
        for variant, name in enumerate(("exact", "snr20", "snr10_shift025")):
            add("constructed_pair", i, names[i], name, "same_source_constructed", True,
                float(np.linalg.norm(z_test[i, variant] - z_test[i, 0])))
        d_train = np.linalg.norm(z_train - z_test[i, 0], axis=1)
        j_train = int(np.argmin(d_train))
        add("training_bank_open_set", i, calibration_names[j_train],
            "original_vs_nearest_training_original", "different_xc_id_author_proxy",
            species[i] == calibration_species[j_train],
            float(d_train[j_train]))
        d_test = np.linalg.norm(z_test[:, 0] - z_test[i, 0], axis=1)
        d_test[i] = np.inf
        j_test = int(np.argmin(d_test))
        add("test_bank_open_set", i, names[j_test],
            "original_vs_nearest_other_test_original", "different_xc_id_proxy",
            species[i] == species[j_test], float(d_test[j_test]))

    def tally(items: list[dict]) -> dict:
        flagged = sum(bool(r["predicted_duplicate"]) for r in items)
        return {"n": len(items), "flagged": flagged, "rate": flagged / len(items)}

    summary = {"threshold_from_training_nearest_bank": threshold,
               "calibration_sources": 150, "external_test_sources": 225,
               "source_author_whitespace_join_ids": whitespace_author_ids,
               "constructed_positive_recall": {transform: tally([r for r in decisions
                    if r["task"] == "constructed_pair" and r["transform"] == transform])
                    for transform in ("exact", "snr20", "snr10_shift025")},
               "training_bank_distinct_source_flag_rate": tally([r for r in decisions
                    if r["task"] == "training_bank_open_set"]),
               "test_bank_distinct_source_flag_rate": tally([r for r in decisions
                    if r["task"] == "test_bank_open_set"]),
               "test_bank_same_species_distinct_source_flag_rate": tally([r for r in decisions
                    if r["task"] == "test_bank_open_set" and r["same_species"]]),
               "interpretation": "Constructed lineage positives and distinct XC ID proxies; no real paired sensor-event labels."}
    summary["exploratory_proxy_safety_pass"] = (
        summary["training_bank_distinct_source_flag_rate"]["rate"] <= 0.01
        and summary["test_bank_distinct_source_flag_rate"]["rate"] <= 0.01)
    args.output_dir.mkdir(parents=True)
    np.save(args.output_dir / "test_features.npy", features, allow_pickle=False)
    (args.output_dir / "calibration.json").write_text(json.dumps({
        "threshold": threshold, "mean": scaler[0].tolist(), "std": scaler[1].tolist(),
        "threshold_rule": "first percentile of training-original leave-one-out nearest distances; strict less-than"},
        indent=2) + "\n", encoding="utf-8")
    write_csv(args.output_dir / "decisions.csv", decisions,
              ["task", "query", "reference", "transform", "source_relation",
               "same_species", "distance", "threshold", "predicted_duplicate"])
    (args.output_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    provenance = {"experiment_id": "STRC-EXTERNAL-225-v1",
                  "created_utc": datetime.now(timezone.utc).isoformat(),
                  "python": sys.version, "platform": platform.platform(),
                  "numpy": np.__version__, "scipy": scipy.__version__, "soundfile": sf.__version__,
                  "input_sha256": {"protocol": sha(PROTOCOL), "script": sha(Path(__file__)),
                                   "feature_extractor": sha(ROOT / "research/strc_grouped_150_v1.py"),
                                   "train_manifest": sha(ROOT / "dataset_manifest.csv"),
                                   "train_features": sha(CALIBRATION / "features.npy"),
                                   "test_manifest": sha(TEST_MANIFEST), "metadata": sha(SOURCE_METADATA)},
                  "output_sha256": {name: sha(args.output_dir / name) for name in
                                    ("test_features.npy", "calibration.json", "decisions.csv", "summary.json")}}
    (args.output_dir / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
