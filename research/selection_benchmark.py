"""FIDES PILOT-BUDGET-150-v1: exploratory, transductive, label-blind selection.

Original OGG bytes are the budget unit. Labels enter evaluation only; this is
neither a held-out classifier nor the complete FIDES/BirdNET/STRC pipeline.
"""
from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import importlib.metadata
import json
import math
import os
from pathlib import Path
import platform
import subprocess
import sys
import time
from datetime import datetime, timezone

import numpy as np
from scipy import signal
import soundfile as sf

BUDGET_PERCENTAGES = (0, 1, 2, 5, 10, 25, 50, 75, 100)
FEATURE_CONFIG = {
    "sample_rate_hz": 16000, "mono": "arithmetic channel mean",
    "resampling": "scipy.signal.resample_poly with default Kaiser beta=5 window",
    "n_fft": 512, "hop_samples": 160, "window": "periodic Hann",
    "stft_boundary": None, "stft_padded": False, "mel_bands": 32,
    "mel_scale": "HTK: 2595*log10(1+Hz/700)", "fmin_hz": 50,
    "fmax_hz": 7600, "mel_normalization": "each triangle sums to one",
    "power_floor": 1e-10, "log": "natural", "pooling": "population mean/std over frames",
    "scaling": "fixed transductive corpus mean/std, population ddof=0; zero std -> 1",
    "similarity": "exp(-squared_euclidean/(2*median_positive_pair_squared_distance))",
    "facility_objective": "mean over corpus of maximum similarity to selected recording",
    "selection": "greedy marginal facility objective / original OGG bytes; skip nonfitting files",
    "tie_break": "descending score, then ascending filename; no label access",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def write_csv(path, rows, fields=None):
    rows = list(rows)
    fields = fields or list(rows[0])
    with Path(path).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def verified_inputs(root: Path, manifest=None, audio_dir=None, metadata_csv=None):
    """Verify every manifest hash/size before decoding or evaluating any file."""
    manifest = manifest or root / "dataset_manifest.csv"
    audio_dir = audio_dir or root / "dataset/audio"
    metadata_csv = metadata_csv or root / "dataset/metadata/train_metadata.csv"
    with manifest.open(encoding="utf-8-sig", newline="") as stream:
        rows = sorted(csv.DictReader(stream), key=lambda row: row["filename"])
    if not rows or len({row["filename"] for row in rows}) != len(rows):
        raise ValueError("Require a nonempty unique-recording manifest")
    actual = {p.name for p in audio_dir.iterdir() if p.is_file()}
    if actual != {row["filename"] for row in rows}:
        raise ValueError("Audio directory membership differs from the manifest")
    for row in rows:
        name = row["filename"]
        if Path(name).name != name:
            raise ValueError("Manifest filename must be a basename")
        path = audio_dir / name
        if path.stat().st_size != int(row["file_size_bytes"]) or sha256(path) != row["sha256"]:
            raise ValueError(f"Integrity mismatch: {name}")
        if row["metadata_match_count"] != "1" or row["audio_readable"] != "true":
            raise ValueError(f"Invalid manifest record: {name}")
        if not row["scientific_name"]:
            raise ValueError(f"Missing independent label: {name}")
    # Reconcile labels against the supplied metadata, rather than treating a
    # generated manifest label as independent evidence by itself.
    with metadata_csv.open(encoding="utf-8-sig", newline="") as stream:
        metadata = list(csv.DictReader(stream))
    lookup = collections.defaultdict(list)
    for row in metadata:
        lookup[Path(row["filename"]).stem].append(row)
    for row in rows:
        matches = lookup[row["xc_recording_id"]]
        if len(matches) != 1 or matches[0]["scientific_name"] != row["scientific_name"]:
            raise ValueError(f"Independent metadata-label mismatch: {row['filename']}")
    return rows


def mel_filterbank():
    config = FEATURE_CONFIG
    hz_to_mel = lambda hz: 2595 * np.log10(1 + np.asarray(hz) / 700)
    mel_points = np.linspace(hz_to_mel(config["fmin_hz"]), hz_to_mel(config["fmax_hz"]), 34)
    hz_points = 700 * (10 ** (mel_points / 2595) - 1)
    frequencies = np.fft.rfftfreq(config["n_fft"], 1 / config["sample_rate_hz"])
    bank = np.empty((32, len(frequencies)), dtype=np.float64)
    for band, (left, center, right) in enumerate(zip(hz_points, hz_points[1:], hz_points[2:])):
        bank[band] = np.maximum(0, np.minimum((frequencies-left)/(center-left),
                                             (right-frequencies)/(right-center)))
    bank /= bank.sum(axis=1, keepdims=True)
    return bank


def audio_features(path: Path, bank=None):
    """64 pooled features, without labels, species, names, or BirdNET scores."""
    samples, rate = sf.read(path, dtype="float32", always_2d=True)
    samples = samples.mean(axis=1)
    if not np.isfinite(samples).all() or not len(samples):
        raise ValueError(f"Invalid decoded audio: {path.name}")
    target = FEATURE_CONFIG["sample_rate_hz"]
    if rate != target:
        divisor = math.gcd(rate, target)
        samples = signal.resample_poly(samples, target // divisor, rate // divisor)
    if len(samples) < 512:
        samples = np.pad(samples, (0, 512 - len(samples)))
    _, _, spectrum = signal.stft(samples, fs=target, window="hann", nperseg=512,
                                 noverlap=512-160, nfft=512, boundary=None, padded=False)
    power = (np.abs(spectrum).astype(np.float64)) ** 2
    mel = (mel_filterbank() if bank is None else bank) @ power
    log_mel = np.log(np.maximum(mel, FEATURE_CONFIG["power_floor"]))
    return np.r_[log_mel.mean(axis=1), log_mel.std(axis=1)]


def corpus_similarity(features):
    """Explicit transductive preprocessing: fit on the fixed unlabeled corpus."""
    features = np.asarray(features, dtype=np.float64)
    if features.ndim != 2 or not np.isfinite(features).all():
        raise ValueError("Features must be a finite matrix")
    mean = features.mean(axis=0)
    scale = features.std(axis=0)
    scale[scale == 0] = 1
    standardized = (features - mean) / scale
    differences = standardized[:, None, :] - standardized[None, :, :]
    squared = np.sum(differences ** 2, axis=2)
    positive = squared[np.triu_indices(len(features), 1)]
    positive = positive[positive > 0]
    bandwidth_squared = float(np.median(positive)) if len(positive) else 1.0
    similarity = np.exp(-squared / (2 * bandwidth_squared))
    return similarity, {"mean": mean.tolist(), "std": scale.tolist(),
                        "rbf_bandwidth_squared": bandwidth_squared}


def select_indices(names, costs, budget_bytes, policy, similarity=None, seed=0):
    """Pure label-blind policy boundary; labels cannot be passed to this API."""
    names = list(names)
    costs = np.asarray(costs, dtype=np.int64)
    if len(names) != len(costs) or len(set(names)) != len(names) or np.any(costs <= 0):
        raise ValueError("Require unique names and positive byte costs")
    if budget_bytes < 0:
        raise ValueError("Negative byte budget")
    if policy not in {"random", "smallest_first", "fifo_filename_artificial", "acoustic_facility_per_byte"}:
        raise ValueError(f"Unknown policy: {policy}")
    n = len(names)
    canonical = sorted(range(n), key=lambda i: names[i])
    if policy == "random":
        order = list(np.random.default_rng(seed).permutation(canonical))
    elif policy == "smallest_first":
        order = sorted(canonical, key=lambda i: (int(costs[i]), names[i]))
    elif policy == "fifo_filename_artificial":
        order = canonical
    else:
        similarity = np.asarray(similarity, dtype=float)
        if similarity.shape != (n, n) or not np.isfinite(similarity).all():
            raise ValueError("Require finite n-by-n acoustic similarity matrix")
        if np.min(similarity) < 0 or np.max(similarity) > 1:
            raise ValueError("Acoustic similarity must be bounded [0,1]")
        chosen, remaining = [], set(canonical)
        covered = np.zeros(n)
        remaining_bytes = int(budget_bytes)
        while remaining:
            feasible = sorted((i for i in remaining if costs[i] <= remaining_bytes),
                              key=lambda i: names[i])
            if not feasible:
                break
            gains = np.maximum(similarity[:, feasible] - covered[:, None], 0).sum(axis=0)
            scores = gains / costs[feasible]
            # np.argmax chooses first, so exact score ties follow sorted names.
            selected = feasible[int(np.argmax(scores))]
            chosen.append(selected)
            remaining.remove(selected)
            remaining_bytes -= int(costs[selected])
            covered = np.maximum(covered, similarity[:, selected])
        return chosen
    chosen, remaining_bytes = [], int(budget_bytes)
    for index in order:
        if costs[index] <= remaining_bytes:
            chosen.append(int(index))
            remaining_bytes -= int(costs[index])
    return chosen


def evaluate_selection(chosen, costs, labels, similarity):
    counts = collections.Counter(labels)
    kept = collections.Counter(labels[i] for i in chosen)
    n = len(labels)
    if len(chosen) != len(set(chosen)):
        raise ValueError("Repeated selected recording")
    coverage = float(np.max(similarity[:, chosen], axis=1).mean()) if chosen else 0.0
    return {"selected_files": len(chosen), "selected_bytes": sum(int(costs[i]) for i in chosen),
            "species_represented": len(kept), "species_denominator": len(counts),
            "species_coverage": len(kept)/len(counts),
            "macro_species_recording_retention": float(np.mean([kept[label]/count for label,count in counts.items()])),
            "micro_recording_retention": len(chosen)/n, "acoustic_facility_objective": coverage}


def make_figure(output, recordings, species, total_bytes):
    """Render solely from saved summary.csv; SVG avoids optional plotting imports."""
    with (output / "summary.csv").open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    colors = {"random": "#666666", "smallest_first": "#be6418",
              "fifo_filename_artificial": "#368848", "acoustic_facility_per_byte": "#2464b4"}
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="640" viewBox="0 0 1100 640">',
           '<rect width="1100" height="640" fill="white"/>',
           '<g font-family="Arial,sans-serif" font-size="13" fill="#222">',
           f'<text x="40" y="28" font-size="20">{recordings}-recording fixed-policy study: actual OGG bytes vs metadata-label retention</text>',
           f'<text x="40" y="51">{species} species; no BirdNET, STRC, sensor/event labels, or held-out generalization claim</text>']
    for panel, (metric, title) in enumerate([("species_coverage", f"Species-label coverage / {species}"),
                     ("macro_species_recording_retention", "Macro per-species recording retention")]):
        x0, y0, width, height = 70+panel*535, 400, 450, 285
        svg.append(f'<text x="{x0}" y="92" font-size="16">{title}</text>')
        for tick in (0, 25, 50, 75, 100):
            x, y = x0+width*tick/100, y0-height*tick/100
            svg.extend([f'<path d="M{x0},{y}H{x0+width}" stroke="#eeeeee"/>',
                        f'<text x="{x0-35}" y="{y+5}">{tick}%</text>',
                        f'<text x="{x-12}" y="{y0+23}">{tick}%</text>'])
        svg.extend([f'<path d="M{x0},{y0-height}V{y0}H{x0+width}" fill="none" stroke="#333"/>',
                    f'<text x="{x0+50}" y="{y0+48}">Selected bytes / {total_bytes:,} original OGG bytes</text>'])
        for policy, color in colors.items():
            data = sorted([r for r in rows if r["policy"] == policy], key=lambda r: int(r["budget_percent"]))
            xy = lambda row, field: f'{x0+width*float(row["selected_byte_fraction_mean"]):.3f},{y0-height*float(row[field]):.3f}'
            if policy == "random":
                points = [xy(r,metric+"_p025") for r in data]+[xy(r,metric+"_p975") for r in reversed(data)]
                svg.append(f'<polygon points="{" ".join(points)}" fill="{color}" opacity="0.15"/>')
            points = " ".join(xy(r, metric+"_mean") for r in data)
            svg.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2"/>')
    for i,(policy,color) in enumerate(colors.items()):
        svg.append(f'<path d="M50,{500+i*25}h26" stroke="{color}" stroke-width="3"/>')
        svg.append(f'<text x="85" y="{505+i*25}">{policy}</text>')
    svg.append('<text x="590" y="505">Random: mean and 2.5–97.5 percentile seed envelope (100 seeds).</text>')
    svg.append('<text x="590" y="530">Envelope describes ordering variability, not population uncertainty.</text>')
    svg.append('<text x="590" y="555">Caps: 0, 1, 2, 5, 10, 25, 50, 75, 100% of original bytes.</text>')
    svg.append('</g></svg>')
    (output / "retention_vs_bytes.svg").write_text("\n".join(svg), encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output-dir", type=Path, default=Path("results/pilot_budget_v1"))
    parser.add_argument("--manifest", type=Path, default=Path("dataset_manifest.csv"))
    parser.add_argument("--audio-dir", type=Path, default=Path("dataset/audio"))
    parser.add_argument("--metadata-csv", type=Path, default=Path("dataset/metadata/train_metadata.csv"))
    parser.add_argument("--experiment-id", default="PILOT-BUDGET-150-v1")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    output = args.output_dir if args.output_dir.is_absolute() else root / args.output_dir
    # An existing run must never be silently overwritten or normalized.
    if output.exists():
        raise FileExistsError(f"Use a new output directory: {output}")
    started = time.perf_counter()
    timestamp = datetime.now(timezone.utc).isoformat()
    manifest = args.manifest if args.manifest.is_absolute() else root / args.manifest
    audio_dir = args.audio_dir if args.audio_dir.is_absolute() else root / args.audio_dir
    metadata_csv = args.metadata_csv if args.metadata_csv.is_absolute() else root / args.metadata_csv
    rows = verified_inputs(root, manifest, audio_dir, metadata_csv)
    n = len(rows)
    species_n = len({row["scientific_name"] for row in rows})
    print(f"Verified all {n} original audio hashes, sizes, membership, and metadata labels", flush=True)
    output.mkdir(parents=True, exist_ok=False)
    write_csv(output / "input_manifest.csv", rows)
    names = [r["filename"] for r in rows]
    costs = np.array([int(r["file_size_bytes"]) for r in rows], dtype=np.int64)
    labels = [r["scientific_name"] for r in rows]
    total_bytes = int(costs.sum())
    features, bank = [], mel_filterbank()
    for index, row in enumerate(rows):
        features.append(audio_features(audio_dir / row["filename"], bank))
        if (index+1) % 10 == 0:
            print(f"Extracted {index+1}/{n} feature vectors ({time.perf_counter()-started:.1f}s)", flush=True)
    features = np.stack(features)
    np.save(output / "features.npy", features, allow_pickle=False)
    write_csv(output / "feature_index.csv", ({"row":i, "filename":name} for i,name in enumerate(names)))
    similarity, fitted = corpus_similarity(features)
    np.save(output / "similarity.npy", similarity, allow_pickle=False)
    (output / "fitted_transductive_preprocessing.json").write_text(json.dumps(fitted, indent=2)+"\n", encoding="utf-8")
    metrics, species_metrics, frozen_plans = [], [], []
    policies = ("random", "smallest_first", "fifo_filename_artificial", "acoustic_facility_per_byte")
    selection_fields = ["run_id", "policy", "budget_percent", "budget_bytes", "seed", "filename", "file_size_bytes", "selected", "selection_rank"]
    checks = {"all_input_audio_hashes_verified": True, "all_metadata_labels_reconciled": True,
              "all_byte_caps": True, "zero_budget": True, "full_budget": True,
              "deterministic_repetition": True, "label_permutation_invariance": True,
              "permutation_seed": 20261115, "repeated_policy_runs": 0}
    shuffled_labels = list(np.random.default_rng(20261115).permutation(labels))
    # Freeze every selection before evaluating any species-retention endpoint.
    for percentage in BUDGET_PERCENTAGES:
        cap = total_bytes * percentage // 100
        for policy in policies:
            for seed in range(100) if policy == "random" else [0]:
                chosen = select_indices(names, costs, cap, policy, similarity, seed)
                frozen_plans.append((percentage, cap, policy, seed, chosen))
    with (output / "selections.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=selection_fields)
        writer.writeheader()
        for percentage, cap, policy, seed, chosen in frozen_plans:
                    repeated = select_indices(names, costs, cap, policy, similarity, seed)
                    assert chosen == repeated, "Nondeterministic policy"
                    # Evaluation with permuted labels is independent of policy state;
                    # reselect after it, guarding against future accidental coupling.
                    evaluate_selection(chosen, costs, shuffled_labels, similarity)
                    assert chosen == select_indices(names, costs, cap, policy, similarity, seed)
                    checks["repeated_policy_runs"] += 1
                    values = evaluate_selection(chosen, costs, labels, similarity)
                    assert values["selected_bytes"] <= cap, "Byte cap exceeded"
                    assert percentage != 0 or chosen == [], "Nonempty zero budget"
                    assert percentage != 100 or len(chosen) == n, "Incomplete full budget"
                    run_id = f"{policy}_b{percentage:03d}_s{seed:03d}"
                    common = {"run_id": run_id, "policy": policy, "budget_percent": percentage,
                              "budget_bytes": cap, "seed": seed}
                    metrics.append({**common, **values, "candidate_files":n, "candidate_bytes":total_bytes,
                                    "selected_byte_fraction": values["selected_bytes"]/total_bytes})
                    ranks = {i:rank+1 for rank,i in enumerate(chosen)}
                    for i, name in enumerate(names):
                        writer.writerow({**common, "filename": name, "file_size_bytes":int(costs[i]),
                                         "selected":int(i in ranks), "selection_rank":ranks.get(i, "")})
                    counts, retained = collections.Counter(labels), collections.Counter(labels[i] for i in chosen)
                    for label in sorted(counts):
                        species_metrics.append({**common, "scientific_name":label,
                            "candidate_recordings":counts[label], "selected_recordings":retained[label],
                            "recording_retention":retained[label]/counts[label]})
    write_csv(output / "metrics.csv", metrics)
    write_csv(output / "per_species_retention.csv", species_metrics)
    summary = []
    for percentage in BUDGET_PERCENTAGES:
        for policy in policies:
            group = [row for row in metrics if row["budget_percent"] == percentage and row["policy"] == policy]
            record = {"policy":policy, "budget_percent":percentage, "budget_bytes":group[0]["budget_bytes"], "runs":len(group)}
            for field in ("selected_files", "selected_bytes", "selected_byte_fraction", "species_represented",
                          "species_coverage", "macro_species_recording_retention", "micro_recording_retention", "acoustic_facility_objective"):
                array = np.array([r[field] for r in group])
                record.update({field+"_mean":float(array.mean()), field+"_std":float(array.std()),
                               field+"_p025":float(np.quantile(array,.025)), field+"_p975":float(np.quantile(array,.975)),
                               field+"_min":float(array.min()), field+"_max":float(array.max())})
            summary.append(record)
    write_csv(output / "summary.csv", summary)
    # Equal-file-count diagnostic: uniformly select k recordings, where k is
    # each deterministic policy's frozen count. This is intentionally NOT a
    # byte-capped comparison, and its bytes may exceed the matched policy cap.
    diagnostic, diagnostic_summary = [], []
    for percentage, cap, policy, seed, chosen in frozen_plans:
        if policy == "random":
            continue
        group = []
        for diagnostic_seed in range(100):
            sampled = list(np.random.default_rng(diagnostic_seed).permutation(n)[:len(chosen)])
            values = evaluate_selection(sampled, costs, labels, similarity)
            record = {"matched_policy":policy, "budget_percent_context_only":percentage,
                      "context_byte_cap_not_enforced":cap, "matched_file_count":len(chosen),
                      "seed":diagnostic_seed, **values,
                      "selected_filenames_json":json.dumps([names[i] for i in sampled])}
            diagnostic.append(record)
            group.append(record)
        item = {"matched_policy":policy, "budget_percent_context_only":percentage,
                "matched_file_count":len(chosen), "runs":100}
        for field in ("selected_bytes", "species_coverage", "macro_species_recording_retention"):
            array = np.array([r[field] for r in group])
            item.update({field+"_mean":float(array.mean()), field+"_p025":float(np.quantile(array,.025)),
                         field+"_p975":float(np.quantile(array,.975))})
        diagnostic_summary.append(item)
    write_csv(output / "equal_file_count_metrics.csv", diagnostic)
    write_csv(output / "equal_file_count_summary.csv", diagnostic_summary)
    make_figure(output, n, species_n, total_bytes)
    try:
        git_commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
        git_status = subprocess.check_output(["git", "status", "--porcelain"], cwd=root, text=True)
    except (OSError, subprocess.CalledProcessError):
        git_commit, git_status = None, "unavailable"
    config = {"experiment_id":args.experiment_id, "status":"verified from supplied artifacts by fresh execution",
              "started_utc":timestamp, "command_argv":sys.argv, "cwd":str(Path.cwd()),
              "python_executable":sys.executable, "python_version":sys.version,
              "platform":platform.platform(), "processor":platform.processor(),
              "packages":{pkg:importlib.metadata.version(pkg) for pkg in ("numpy", "scipy", "soundfile")},
              "libsndfile_version":sf.__libsndfile_version__,
              "thread_environment":{key:os.environ.get(key) for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")},
              "git_head":git_commit, "git_status_porcelain":git_status,
              "script_sha256":sha256(Path(__file__)), "test_sha256":sha256(root/"tests/test_selection_benchmark.py"),
              "input_manifest_path":str(manifest), "audio_dir":str(audio_dir), "metadata_path":str(metadata_csv),
              "input_manifest_sha256":sha256(manifest),
              "metadata_sha256":sha256(metadata_csv),
              "protocol_sha256":sha256(root/"research/PROTOCOL_V1.md"),
              "candidate_recordings":n, "metadata_species":species_n, "candidate_bytes":total_bytes,
              "budget_unit":"original compressed OGG file bytes, whole-file indivisible selection",
              "budget_percentages":BUDGET_PERCENTAGES, "budget_rounding":"floor(total_bytes*percentage/100)",
              "policies":policies, "random_seeds":list(range(100)), "features":FEATURE_CONFIG,
              "training_and_evaluation":"No learned predictive model, no tuning or split; fixed transductive descriptive corpus pilot. Corpus preprocessing sees unlabeled candidate acoustics, labels used only in post-selection evaluation.",
              "confidence_only":"not run: no verified complete BirdNET outputs/model in environment",
              "full_transmission":f"all {n} at 100% cap; every policy must equal this full reference",
              "equal_count_diagnostic":"100 uniform without-replacement random subsets, seeds 0-99, matched count of each deterministic policy/cap; NO BYTE CAP, report separately",
              "fifo":"artificial lexicographic filename order; no measured arrival times",
              "runtime_seconds":time.perf_counter()-started,
              "limitations":["No held-out/generalization evidence", "No sensor or same-event pairing",
                  "No STRC/BirdNET/full-FIDES inference", "No confidence-only comparison",
                  "No network/latency/energy measurement", "No biological rarity or ecological-value claim",
                  "Random seed percentiles measure policy-order variability only", "Curated fixed cohort, not a random population sample"]}
    (output / "run_config.json").write_text(json.dumps(config, indent=2)+"\n", encoding="utf-8")
    (output / "validation_checks.json").write_text(json.dumps(checks, indent=2)+"\n", encoding="utf-8")
    by_key = {(r["policy"], r["budget_percent"]):r for r in summary}
    lines = [f"# {args.experiment_id}", "", "Status: verified from supplied artifacts by fresh execution; fixed-policy transductive corpus result.", "",
             f"{n} original OGG recordings, {species_n} independent metadata primary species labels, {total_bytes:,} bytes. All audio hashes and byte counts verified before use; metadata labels independently reconciled. These labels do not annotate every species audible in a recording. No originals modified.", "",
             "Fixed features: mono 16 kHz resample_poly, Hann STFT 512/160 samples, 32 HTK mel bands 50–7600 Hz, natural log power floor 1e-10, frame mean/population std (64 dimensions). Corpus z-score and RBF median positive squared-distance similarity. Acoustic policy greedily maximizes marginal facility coverage per original byte, with filename ties. Labels never enter features, scaling, similarity, selection, or parameter choice.", "",
             "This is an explicitly transductive descriptive pilot: the fixed candidate corpus determines scaling and RBF bandwidth. It is not the proposed source-grouped predictive evaluation, a held-out estimate, or a complete FIDES result. No synthetic variants are generated. Independent metadata labels enter evaluation only.", "",
             "All policies share the same candidate recordings and floor-rounded byte caps. Smallest-first is the size-aware baseline; random uses seeds 0–99 and skip-if-nonfitting packing. FIFO uses artificial lexicographic filenames because arrival times are unavailable. Full transmission is the 100% reference; all policies select all files there. Confidence-only is unrun because complete pinned BirdNET scores are unavailable.", "",
             f"| Cap | Acoustic species /{species_n} | Smallest species /{species_n} | Random species mean [2.5–97.5%] | Acoustic macro retention | Smallest macro retention | Random macro mean |", "|---|---:|---:|---:|---:|---:|---:|"]
    for percentage in BUDGET_PERCENTAGES:
        a,s,r = [by_key[(p,percentage)] for p in ("acoustic_facility_per_byte", "smallest_first", "random")]
        lines.append(f"| {percentage}% | {a['species_represented_mean']:.0f} | {s['species_represented_mean']:.0f} | {r['species_represented_mean']:.2f} [{r['species_represented_p025']:.2f}, {r['species_represented_p975']:.2f}] | {a['macro_species_recording_retention_mean']:.4f} | {s['macro_species_recording_retention_mean']:.4f} | {r['macro_species_recording_retention_mean']:.4f} |")
    lines.extend(["", f"Species coverage = represented metadata labels / {species_n}. Macro recording retention = mean over the {species_n} species of (selected recordings in species / candidate recordings in species). Micro retention = selected recordings / {n}. Acoustic coverage is the policy objective and is reported separately; it is not taxonomic ground truth. Exact selected bytes, files and per-species counts are saved. Percentile bands describe the 100 random orderings, not population uncertainty or statistical significance.", "",
                  "Equal-file-count diagnostic: equal_file_count_metrics.csv and equal_file_count_summary.csv contain 100 uniform random subsets at each deterministic policy's selected recording count, including selected IDs and actual bytes. These comparisons deliberately ignore byte caps to separate recording-count effects; do not treat their points as equal-bandwidth comparisons.", "",
                  "Every one of 927 policy/budget/seed runs passes cap, zero/full, deterministic repetition, and fixed-seed label-permutation independence checks. See validation_checks.json and separately saved unittest execution. No superiority, ecological rarity, cross-sensor deduplication, network, energy, delivery, or scaling claim follows from this pilot. The historical 196/161/50/8-file studies are not used.", "",
                  "Reproduce in a fresh output directory from repo root:", "", "```powershell", f'& "{sys.executable}" research/selection_benchmark.py --output-dir results/pilot_budget_v1_reproduction', "```", "",
                  "The exact source hash, input manifest/audio hashes, environment, seed list, fixed feature/policy configuration, fitted preprocessing, and command are recorded in run_config.json, input_manifest.csv and companion files. retention_vs_bytes.svg is generated only from saved summary.csv."])
    (output / "REPORT.md").write_text("\n".join(lines)+"\n", encoding="utf-8")
    write_csv(output / "artifact_hashes.csv", ({"path":p.relative_to(output).as_posix(), "bytes":p.stat().st_size,
               "sha256":sha256(p)} for p in sorted(output.iterdir()) if p.is_file()))
    print(f"Completed 927 runs in {time.perf_counter()-started:.1f}s; output: {output}", flush=True)


if __name__ == "__main__":
    main()
