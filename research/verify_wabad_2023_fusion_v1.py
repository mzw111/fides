"""Independent source/endpoint audit and scalar replay of prospective hybrid choices."""

from __future__ import annotations

from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path

import numpy as np

from verify_fides_strc_afc_fusion_v1 import recompute


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "dataset/external_wabad2023_v1"
SCORES = ROOT / "results/birdnet_scores_wabad2023_v1"
RESULT = ROOT / "results/wabad2023_fusion_v1"
REFERENCE = ROOT / "dataset/external_wabad_v4/reference/Pooled annotations.csv"
POLICY = "fides_hybrid_semantic_acoustic_50_50_per_byte"
SITE_POLICY = "site_proportional_hybrid_50_50_per_byte"
CAPS = (0, 1, 2, 5, 10, 25, 50, 75, 100)
SITES = ("DUNAS", "GLEN", "SCHF")
FIXED = ("confidence_first", "confidence_per_byte", "predicted_species_coverage_per_byte",
         "fides_inspired_confidence_novelty_per_byte", "smallest_first",
         "fifo_filename_artificial", "acoustic_facility_per_byte", POLICY)


def read(path: Path, encoding: str = "utf-8-sig"):
    opener = gzip.open if path.suffix == ".gz" else Path.open
    with opener(path, mode="rt", encoding=encoding, newline="") as stream:
        return list(csv.DictReader(stream))


def sha(path: Path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def same(actual, expected, where):
    if not math.isclose(float(actual), float(expected), rel_tol=0, abs_tol=1e-10):
        raise AssertionError(f"{where}: {actual} vs {expected}")


def main():
    manifest = sorted(read(SOURCE / "manifest.csv"), key=lambda r: r["filename"])
    if len(manifest) != 180 or Counter(r["site_id"] for r in manifest) != {s: 60 for s in SITES}:
        raise AssertionError("Wrong frozen cohort")
    names = [r["filename"] for r in manifest]
    assert len(names) == len(set(names))
    prices = {r["filename"]: int(r["file_size_bytes"]) for r in manifest}
    sites = {r["filename"]: r["site_id"] for r in manifest}
    for row in manifest:
        audio = SOURCE / "audio" / row["filename"]
        if audio.stat().st_size != prices[row["filename"]] or sha(audio) != row["sha256"]:
            raise AssertionError(f"Audio identity failed: {audio}")
    provenance = json.loads((RESULT / "provenance.json").read_text())
    if (provenance["protocol_sha256"] != sha(ROOT / "research/FIDES_STRC_AFC_FUSION_PROTOCOL_V1.md") or
            provenance["manifest_sha256"] != sha(SOURCE / "manifest.csv") or
            provenance["reference_csv_sha256"] != sha(REFERENCE)):
        raise AssertionError("Input/protocol identity differs")
    for file, expected in provenance["output_sha256"].items():
        if sha(RESULT / file) != expected:
            raise AssertionError(f"Result changed: {file}")
    label_path = ROOT / "models/birdnet_cache/acoustic-models/v2.4/tf/labels/en_us.txt"
    if provenance["model_label_sha256"] != sha(label_path):
        raise AssertionError("Pinned model label vocabulary changed")
    model_names = {line.split("_", 1)[0] for line in label_path.read_text(encoding="utf-8").splitlines()}
    scores_provenance = json.loads((SCORES / "provenance.json").read_text())
    if (scores_provenance["manifest_sha256"] != sha(SOURCE / "manifest.csv") or
            scores_provenance["processed_files"] != 180 or
            scores_provenance["segment_csv_sha256"] != sha(SCORES / "segment_predictions.csv")):
        raise AssertionError("BirdNET cache changed")
    prediction = defaultdict(dict)
    for row in read(SCORES / "segment_predictions.csv"):
        name = Path(row["input"]).name
        if name not in prices:
            raise AssertionError(f"Unexpected score source {name}")
        label, score = row["species_name"], float(row["confidence"])
        if not label or not 0 <= score <= 1:
            raise AssertionError("Invalid model score")
        prediction[name][label] = max(prediction[name].get(label, 0), score)
    if set(prediction) != set(names):
        raise AssertionError("Missing scored file")
    labels = sorted(set().union(*(prediction[n] for n in names)))

    annotation = [r for r in read(REFERENCE, "latin1") if r["Site"] in SITES]
    if Counter(r["Site"] for r in annotation) != {"DUNAS": 1718, "GLEN": 753, "SCHF": 884}:
        raise AssertionError("Reference row count changed")
    by_file, windows = defaultdict(set), defaultdict(set)
    excluded = Counter()
    for row in annotation:
        name, species = row["Recording"], row["Species"]
        if name not in prices or sites[name] != row["Site"] or not species.strip():
            raise AssertionError("Reference join/species invalid")
        start, end = float(row["Begin_Time_(s)"]), float(row["End_Time_(s)"])
        low, high = float(row["Low_Freq_(Hz)"]), float(row["High_Freq_(Hz)"])
        source = next(r for r in manifest if r["filename"] == name)
        if not 0 <= start < end:
            excluded[(sites[name], "zero_or_negative_time_width")] += 1
            continue
        if end > 60 + 1e-6:
            excluded[(sites[name], "end_beyond_nominal_60s")] += 1
            continue
        if not 0 <= low < high:
            excluded[(sites[name], "zero_or_negative_frequency_width")] += 1
            continue
        if (end > float(source["duration_seconds"]) + 1e-6 or
                high > int(source["sample_rate_hz"]) / 2 + 1e-6):
            raise AssertionError("Valid annotation outside decoded WAV")
        by_file[name].add(species)
        for k in range(int(start // 5), int((end - 1e-9) // 5) + 1):
            windows[name].add((species, k))
    if excluded != Counter({("DUNAS", "zero_or_negative_frequency_width"): 1,
                            ("SCHF", "zero_or_negative_time_width"): 1,
                            ("GLEN", "end_beyond_nominal_60s"): 18}):
        raise AssertionError("Frozen source anomaly handling differs")
    digest_groups = defaultdict(list)
    for row in manifest:
        digest_groups[row["sha256"]].append(row["filename"])
    for group in digest_groups.values():
        if len(group) > 1 and any(by_file[n] != by_file[group[0]] or
                                  windows[n] != windows[group[0]] for n in group[1:]):
            raise AssertionError("Identical audio has inconsistent expert labels")
    pools = {"ALL180": names}
    pools.update({s + "60": [n for n in names if sites[n] == s] for s in SITES})
    audits = {r["pool"]: r for r in read(RESULT / "strc_audit.csv")}
    metrics = read(RESULT / "metrics.csv")
    selections = read(RESULT / "selections.csv.gz")
    per_species = read(RESULT / "per_species.csv.gz")
    crosswalk = read(RESULT / "crosswalk.csv")
    if len(audits) != 4 or len(metrics) != 4 * 9 * 108 + 9 or len({r["run_id"] for r in metrics}) != len(metrics):
        raise AssertionError("Incomplete policy grid")
    by_run, species_by_run = defaultdict(list), defaultdict(dict)
    for row in selections:
        by_run[row["run_id"]].append(row)
    for row in per_species:
        if row["scientific_name"] in species_by_run[row["run_id"]]:
            raise AssertionError("Repeated per-species row")
        species_by_run[row["run_id"]][row["scientific_name"]] = row
    expected_runs = {f"{pool}_{policy}_s000_b{cap:03d}"
                     for pool in pools for cap in CAPS for policy in FIXED}
    expected_runs |= {f"{pool}_random_s{seed:03d}_b{cap:03d}"
                      for pool in pools for cap in CAPS for seed in range(100)}
    expected_runs |= {f"ALL180_{SITE_POLICY}_s000_b{cap:03d}" for cap in CAPS}
    if {r["run_id"] for r in metrics} != expected_runs:
        raise AssertionError("Wrong run grid")
    vocabulary = {r["scientific_name"] for r in crosswalk if r["birdnet_exact_scientific_match"] == "1"}
    for pool, members in pools.items():
        digests = [next(r["sha256"] for r in manifest if r["filename"] == n) for n in members]
        keep, seen = [], set()
        for i, value in enumerate(digests):
            if value not in seen:
                keep.append(i)
                seen.add(value)
        audit = audits[pool]
        assert int(audit["input_files"]) == len(members)
        assert int(audit["input_bytes"]) == sum(prices[n] for n in members)
        assert int(audit["exact_removed_files"]) == len(members) - len(keep)
        assert int(audit["exact_removed_bytes"]) == sum(prices[n] for n in members) - sum(prices[members[i]] for i in keep)
        species = set().union(*(by_file[n] for n in members))
        cross = {r["scientific_name"]: r for r in crosswalk if r["pool"] == pool}
        if set(cross) != species:
            raise AssertionError("Crosswalk species differ")
        if any(int(cross[s]["birdnet_exact_scientific_match"]) != int(s in model_names) for s in species):
            raise AssertionError("Crosswalk model-vocabulary status differs")
        sim = np.load(RESULT / f"similarity_{pool}.npy", allow_pickle=False)
        if sim.shape != (len(members), len(members)) or not np.isfinite(sim).all():
            raise AssertionError("Invalid acoustic matrix")
        unique_names = [members[i] for i in keep]
        unique_sim = sim[np.ix_(keep, keep)]
        profile = np.array([[prediction[n].get(label, 0) for label in labels] for n in unique_names])
        for cap_percent in CAPS:
            run_id = f"{pool}_{POLICY}_s000_b{cap_percent:03d}"
            expected = recompute(unique_names, [prices[n] for n in unique_names],
                                 sum(prices[n] for n in members) * cap_percent // 100,
                                 profile, unique_sim)
            saved = sorted((r for r in by_run[run_id] if r["selected"] == "1"),
                           key=lambda r: int(r["selection_rank"]))
            if [r["filename"] for r in saved] != expected:
                raise AssertionError(f"Hybrid scalar replay differs: {run_id}")
            if pool == "ALL180":
                site_expected = []
                for site in SITES:
                    site_names = [n for n in unique_names if sites[n] == site]
                    site_positions = [unique_names.index(n) for n in site_names]
                    site_original_cap = sum(prices[n] for n in members if sites[n] == site) * cap_percent // 100
                    site_expected.extend(recompute(
                        site_names, [prices[n] for n in site_names], site_original_cap,
                        profile[site_positions], unique_sim[np.ix_(site_positions, site_positions)]))
                site_run = f"ALL180_{SITE_POLICY}_s000_b{cap_percent:03d}"
                saved_site = sorted((r for r in by_run[site_run] if r["selected"] == "1"),
                                    key=lambda r: int(r["selection_rank"]))
                if [r["filename"] for r in saved_site] != site_expected:
                    raise AssertionError(f"Site-stratified scalar replay differs: {site_run}")
    for metric in metrics:
        run_id, pool = metric["run_id"], metric["pool"]
        members = pools[pool]
        selection = by_run[run_id]
        if len(selection) != len(members) or {r["filename"] for r in selection} != set(members):
            raise AssertionError(f"Selection table incomplete: {run_id}")
        if any(r["sha256"] != next(m["sha256"] for m in manifest if m["filename"] == r["filename"])
               or int(r["file_size_bytes"]) != prices[r["filename"]] for r in selection):
            raise AssertionError(f"Selection source identity differs: {run_id}")
        chosen = [r["filename"] for r in selection if r["selected"] == "1"]
        if any(r["selected"] == "1" and r["strc_survivor"] != "1" for r in selection):
            raise AssertionError(f"Selector chose non-surviving exact duplicate: {run_id}")
        ranks = sorted(int(r["selection_rank"]) for r in selection if r["selected"] == "1")
        if ranks != list(range(1, len(chosen) + 1)) or any(r["selection_rank"] for r in selection if r["selected"] == "0"):
            raise AssertionError(f"Bad choice ranking: {run_id}")
        cap = sum(prices[n] for n in members) * int(metric["budget_percent"]) // 100
        used = sum(prices[n] for n in chosen)
        if used > cap:
            raise AssertionError(f"Byte cap exceeded: {run_id}")
        species = set().union(*(by_file[n] for n in members))
        retained_file = Counter(s for n in chosen for s in by_file[n])
        all_file = Counter(s for n in members for s in by_file[n])
        retained_window = Counter(s for n in chosen for s, _ in windows[n])
        all_window = Counter(s for n in members for s, _ in windows[n])
        checks = {"budget_bytes": cap, "candidate_files": len(members),
                  "candidate_bytes": sum(prices[n] for n in members),
                  "strc_exact_removed": int(audits[pool]["exact_removed_files"]),
                  "selected_files": len(chosen), "selected_bytes": used,
                  "unused_budget_bytes": cap - used,
                  "named_species_represented": len(retained_file),
                  "named_species_denominator": len(species),
                  "exact_vocab_species_represented": sum(s in retained_file for s in species & vocabulary),
                  "exact_vocab_species_denominator": len(species & vocabulary),
                  "species_file_presences_retained": sum(retained_file.values()),
                  "species_file_presences_total": sum(all_file.values()),
                  "species_window_presences_retained": sum(retained_window.values()),
                  "species_window_presences_total": sum(all_window.values())}
        if any(int(metric[key]) != value for key, value in checks.items()):
            raise AssertionError(f"Endpoint differs: {run_id}")
        same(metric["macro_species_file_retention"],
             sum(retained_file[s] / all_file[s] for s in species) / len(species), run_id)
        same(metric["macro_species_window_retention"],
             sum(retained_window[s] / all_window[s] for s in species) / len(species), run_id)
        saved = species_by_run[run_id]
        if set(saved) != species:
            raise AssertionError(f"Per-species denominator differs: {run_id}")
        for s in species:
            row = saved[s]
            if (int(row["candidate_files"]) != all_file[s] or
                    int(row["selected_files"]) != retained_file[s] or
                    int(row["candidate_windows"]) != all_window[s] or
                    int(row["selected_windows"]) != retained_window[s]):
                raise AssertionError(f"Per-species endpoint differs: {run_id}/{s}")
    output = {"status": "passed", "policy_runs": len(metrics),
              "selection_rows": len(selections), "per_species_rows": len(per_species),
              "audio_hashes_verified": len(manifest), "hybrid_scalar_replays": 5 * len(CAPS),
              "metrics_sha256": sha(RESULT / "metrics.csv"),
              "selections_sha256": sha(RESULT / "selections.csv.gz"),
              "verifier_sha256": sha(Path(__file__))}
    (RESULT / "verification.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
