"""Frozen source-grouped synthetic STRC benchmark; see adjacent protocol."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import platform
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import scipy
from scipy import fft, signal
import soundfile as sf


ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = Path(__file__).with_name("STRC_GROUPED_150_PROTOCOL_V1.md")
SEED = 20261119
RATE = 16000
N_FFT = 512
HOP = 160
CAPS = ("exact", "snr20", "snr10_shift025")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def mel_bank() -> np.ndarray:
    mel = np.linspace(2595 * np.log10(1 + 50 / 700),
                      2595 * np.log10(1 + 7600 / 700), 28)
    hz = 700 * (10 ** (mel / 2595) - 1)
    freqs = np.fft.rfftfreq(N_FFT, 1 / RATE)
    bank = np.empty((26, len(freqs)), dtype=np.float64)
    for k, (left, center, right) in enumerate(zip(hz, hz[1:], hz[2:])):
        bank[k] = np.maximum(0, np.minimum((freqs - left) / (center - left),
                                          (right - freqs) / (right - center)))
    totals = bank.sum(axis=1)
    if np.any(totals <= 0):
        raise ValueError("Empty mel filter")
    return bank / totals[:, None]


def mfcc78(samples: np.ndarray, bank: np.ndarray) -> np.ndarray:
    if samples.ndim != 1 or len(samples) < N_FFT or not np.isfinite(samples).all():
        raise ValueError("Invalid mono samples")
    _, _, spectrum = signal.stft(samples, fs=RATE, window="hann", nperseg=N_FFT,
                                 noverlap=N_FFT - HOP, nfft=N_FFT,
                                 boundary=None, padded=False)
    power = np.abs(spectrum).astype(np.float64) ** 2
    log_mel = np.log(np.maximum(bank @ power, 1e-10))
    cepstra = fft.dct(log_mel, type=2, axis=0, norm="ortho")[:13]
    delta = np.gradient(cepstra, axis=1)
    delta2 = np.gradient(delta, axis=1)
    stack = np.concatenate((cepstra, delta, delta2), axis=0)
    feature = np.r_[stack.mean(axis=1), stack.std(axis=1)]
    if feature.shape != (78,) or not np.isfinite(feature).all():
        raise ValueError("Nonfinite MFCC feature")
    return feature


def load_audio(path: Path) -> np.ndarray:
    samples, sample_rate = sf.read(path, dtype="float32", always_2d=True)
    mono = samples.mean(axis=1, dtype=np.float64)
    if len(mono) == 0 or not np.isfinite(mono).all():
        raise ValueError(f"Unreadable samples: {path}")
    if sample_rate != RATE:
        divisor = math.gcd(sample_rate, RATE)
        mono = signal.resample_poly(mono, RATE // divisor, sample_rate // divisor)
    return np.asarray(mono, dtype=np.float32)


def noisy_variant(clean: np.ndarray, snr_db: float, rng: np.random.Generator,
                  shift_samples: int = 0) -> np.ndarray:
    clean = 0.8 * clean.astype(np.float64)
    clean_rms = np.sqrt(np.mean(clean ** 2))
    if clean_rms <= 0:
        raise ValueError("Silent source cannot receive a defined SNR")
    noise = rng.standard_normal(len(clean))
    noise /= np.sqrt(np.mean(noise ** 2))
    variant = clean + noise * (clean_rms / 10 ** (snr_db / 20))
    if shift_samples:
        variant = np.r_[np.zeros(shift_samples), variant[:-shift_samples]]
    return np.asarray(variant, dtype=np.float32)


def read_manifest(path: Path, audio_dir: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as stream:
        rows = sorted(csv.DictReader(stream), key=lambda row: row["filename"])
    if len(rows) != 150 or len({r["filename"] for r in rows}) != 150:
        raise ValueError("Expected unique validated 150-file local manifest")
    actual = {p.name for p in audio_dir.iterdir() if p.is_file()}
    if actual != {r["filename"] for r in rows}:
        raise ValueError("Audio directory differs from manifest")
    with (ROOT / "dataset/metadata/train_metadata.csv").open(newline="", encoding="utf-8-sig") as stream:
        metadata = list(csv.DictReader(stream))
    metadata_by_id: dict[str, list[dict[str, str]]] = {}
    for item in metadata:
        metadata_by_id.setdefault(Path(item["filename"]).stem, []).append(item)
    for row in rows:
        path = audio_dir / row["filename"]
        if (path.stat().st_size != int(row["file_size_bytes"])
                or sha256(path) != row["sha256"]
                or row["metadata_match_count"] != "1"
                or row["audio_readable"] != "true"
                or not row["scientific_name"]):
            raise ValueError(f"Manifest validation failed: {row['filename']}")
        matches = metadata_by_id.get(row["xc_recording_id"], [])
        if len(matches) != 1 or matches[0]["scientific_name"] != row["scientific_name"]:
            raise ValueError(f"Independent label join failed: {row['filename']}")
    return rows


def grouped_folds(n: int) -> np.ndarray:
    indices = np.random.default_rng(SEED).permutation(n)
    folds = np.empty(n, dtype=np.int64)
    for rank, idx in enumerate(indices):
        folds[idx] = rank % 5
    if sorted(Counter(folds).values()) != [30] * 5:
        raise AssertionError("Fold size mismatch")
    return folds


def evaluate(rows: list[dict[str, str]], features: np.ndarray,
             folds: np.ndarray) -> tuple[list[dict], list[dict]]:
    names = [r["filename"] for r in rows]
    species = [r["scientific_name"] for r in rows]
    results: list[dict] = []
    fold_rows: list[dict] = []
    originals = features[:, 0, :]
    for fold in range(5):
        train = np.flatnonzero(folds != fold)
        test = np.flatnonzero(folds == fold)
        if len(train) != 120 or len(test) != 30 or set(train) & set(test):
            raise AssertionError("Source group leakage")
        mean = originals[train].mean(axis=0)
        std = originals[train].std(axis=0)
        std[std == 0] = 1
        z = (features - mean) / std
        train_z = z[train, 0, :]
        train_dist = np.sqrt(np.sum((train_z[:, None, :] - train_z[None, :, :]) ** 2, axis=2))
        train_neg = train_dist[np.triu_indices(len(train), 1)]
        threshold = float(np.quantile(train_neg, 0.01, method="lower"))
        if not np.isfinite(threshold) or threshold <= 0:
            raise ValueError("Invalid training-only threshold")

        for i in test:
            for variant_index, variant in enumerate(CAPS):
                dist = float(np.linalg.norm(z[i, variant_index] - z[i, 0]))
                results.append({"fold": fold, "task": "heldout_pair", "left": names[i],
                                "right": names[i], "transform": variant,
                                "source_relation": "same_source_constructed",
                                "same_species": True, "distance": dist,
                                "threshold": threshold, "predicted_duplicate": dist < threshold})
        for position, i in enumerate(test):
            for j in test[position + 1:]:
                dist = float(np.linalg.norm(z[i, 0] - z[j, 0]))
                results.append({"fold": fold, "task": "heldout_pair", "left": names[i],
                                "right": names[j], "transform": "original_vs_original",
                                "source_relation": "different_xc_id_proxy",
                                "same_species": species[i] == species[j],
                                "distance": dist, "threshold": threshold,
                                "predicted_duplicate": dist < threshold})
        for i in test:
            distances = np.sqrt(np.sum((train_z - z[i, 0]) ** 2, axis=1))
            nearest_position = int(np.argmin(distances))
            nearest = int(train[nearest_position])
            distance = float(distances[nearest_position])
            results.append({"fold": fold, "task": "train_only_bank_open_set",
                            "left": names[i], "right": names[nearest],
                            "transform": "original_vs_nearest_training_original",
                            "source_relation": "different_xc_id_proxy",
                            "same_species": species[i] == species[nearest],
                            "distance": distance, "threshold": threshold,
                            "predicted_duplicate": distance < threshold})
        fold_rows.append({"fold": fold, "train_sources": len(train),
                          "test_sources": len(test), "threshold": threshold,
                          "training_proxy_negative_pairs": len(train_neg),
                          "training_proxy_flag_rate": float(np.mean(train_neg < threshold))})
    if len(results) != 5 * (30 * 3 + 30 * 29 // 2 + 30):
        raise AssertionError("Unexpected evaluation row count")
    return results, fold_rows


def summarize(results: list[dict]) -> dict:
    def count(items):
        return {"n": len(items), "flagged": sum(bool(r["predicted_duplicate"]) for r in items),
                "rate": sum(bool(r["predicted_duplicate"]) for r in items) / len(items)
                if items else None}
    pair = [r for r in results if r["task"] == "heldout_pair"]
    positives = {kind: count([r for r in pair if r["transform"] == kind])
                 for kind in CAPS}
    negatives = [r for r in pair if r["source_relation"] == "different_xc_id_proxy"]
    open_set = [r for r in results if r["task"] == "train_only_bank_open_set"]
    return {"constructed_positive_recall": positives,
            "distinct_xc_id_proxy_flag_rate": count(negatives),
            "same_species_distinct_xc_id_proxy_flag_rate":
                count([r for r in negatives if r["same_species"]]),
            "different_species_distinct_xc_id_proxy_flag_rate":
                count([r for r in negatives if not r["same_species"]]),
            "train_only_bank_open_set_flag_rate": count(open_set),
            "exact_raw_byte_hash_baseline": {"exact_constructed_recall": 1.0,
                                             "nonidentical_constructed_recall": 0.0,
                                             "distinct_original_hash_false_flags": 0},
            "interpretation": "Synthetic transformation and distinct-file-origin proxy only; no real same-event sensor labels."}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, default=ROOT / "dataset_manifest.csv")
    parser.add_argument("--audio-dir", type=Path, default=ROOT / "dataset/audio")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "results/strc_grouped_150_v1")
    args = parser.parse_args()
    if args.output_dir.exists():
        raise FileExistsError(f"Refusing to overwrite {args.output_dir}")
    rows = read_manifest(args.manifest, args.audio_dir)
    if not PROTOCOL.exists():
        raise FileNotFoundError(PROTOCOL)
    bank = mel_bank()
    features = np.empty((len(rows), 3, 78), dtype=np.float64)
    for i, row in enumerate(rows):
        audio = load_audio(args.audio_dir / row["filename"])
        rng = np.random.default_rng(SEED + int(row["xc_recording_id"][2:]))
        near20 = noisy_variant(audio, 20, rng)
        near10 = noisy_variant(audio, 10, rng, shift_samples=RATE // 4)
        if np.array_equal(audio, near20) or np.array_equal(audio, near10):
            raise AssertionError(f"Near variant identical to source: {row['filename']}")
        features[i, 0] = mfcc78(audio, bank)
        features[i, 1] = mfcc78(near20, bank)
        features[i, 2] = mfcc78(near10, bank)
        if (i + 1) % 25 == 0:
            print(f"processed {i + 1}/{len(rows)} sources", flush=True)
    folds = grouped_folds(len(rows))
    decisions, fold_rows = evaluate(rows, features, folds)
    summary = summarize(decisions)
    args.output_dir.mkdir(parents=True)
    np.save(args.output_dir / "features.npy", features, allow_pickle=False)
    write_csv(args.output_dir / "source_folds.csv",
              [{"filename": r["filename"], "xc_recording_id": r["xc_recording_id"],
                "source_sha256": r["sha256"], "fold": int(folds[i])}
               for i, r in enumerate(rows)],
              ["filename", "xc_recording_id", "source_sha256", "fold"])
    write_csv(args.output_dir / "folds.csv", fold_rows,
              ["fold", "train_sources", "test_sources", "threshold",
               "training_proxy_negative_pairs", "training_proxy_flag_rate"])
    fields = ["fold", "task", "left", "right", "transform", "source_relation",
              "same_species", "distance", "threshold", "predicted_duplicate"]
    write_csv(args.output_dir / "decisions.csv", decisions, fields)
    (args.output_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    provenance = {"experiment_id": "STRC-GROUPED-150-v1",
                  "created_utc": datetime.now(timezone.utc).isoformat(),
                  "manifest_sha256": sha256(args.manifest), "protocol_sha256": sha256(PROTOCOL),
                  "script_sha256": sha256(Path(__file__)), "python": sys.version,
                  "platform": platform.platform(), "numpy": np.__version__,
                  "scipy": scipy.__version__, "soundfile": sf.__version__,
                  "source_count": len(rows), "source_seed": SEED,
                  "output_sha256": {name: sha256(args.output_dir / name)
                                    for name in ("features.npy", "source_folds.csv",
                                                 "folds.csv", "decisions.csv", "summary.json")}}
    (args.output_dir / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
