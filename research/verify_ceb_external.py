"""Independently reconstruct CEB test metrics from valid boxes and saved selections."""
from __future__ import annotations

from collections import Counter, defaultdict
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1048576), b""):
            h.update(block)
    return h.hexdigest()


def same(actual, expected, where):
    if not math.isclose(float(actual), float(expected), rel_tol=0, abs_tol=1e-10):
        raise AssertionError(f"{where}: stored {actual}, reconstructed {expected}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--manifest", type=Path, required=True)
    p.add_argument("--reference-csv", type=Path, required=True)
    p.add_argument("--results-dir", type=Path, required=True)
    p.add_argument("--model-labels", type=Path, required=True)
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    manifest = read(args.manifest)
    source = read(args.reference_csv)
    if len(manifest) != 147 or len(source) != 15064:
        raise AssertionError("Frozen source row counts differ")
    names = {r["filename"] for r in manifest}
    if len(names) != 147 or len({r["source_path"] for r in manifest}) != 147:
        raise AssertionError("Manifest identity mismatch")
    basename = {r["source_path"]: r["filename"] for r in manifest}
    prices = {r["filename"]: int(r["file_size_bytes"]) for r in manifest}
    durations = {r["filename"]: float(r["duration_seconds"]) for r in manifest}
    if {r["filepath"] for r in source} != set(basename):
        raise AssertionError("Source path join mismatch")
    file_species, file_windows = defaultdict(set), defaultdict(set)
    status = Counter()
    for r in source:
        state = r["label_status"]
        status[state] += 1
        name = basename[r["filepath"]]
        begin, end = float(r["start_time"]), float(r["end_time"])
        if not 0 <= begin <= end <= durations[name] + 1e-6:
            raise AssertionError("Annotation time exceeds audio")
        if state == "zero_area_box":
            if begin != end:
                raise AssertionError("Invalid point box")
            continue
        if state != "valid" or begin == end or not r["scientific_name"]:
            raise AssertionError("Unexpected primary annotation")
        species = r["scientific_name"]
        file_species[name].add(species)
        first, last = int(begin // 5), int((end - 1e-9) // 5)
        for k in range(first, max(first, last) + 1):
            file_windows[name].add((species, k))
    if status != {"valid": 15046, "zero_area_box": 18}:
        raise AssertionError("Label status composition changed")
    species = sorted(set().union(*(file_species[n] for n in names)))
    model_names = {line.split("_", 1)[0] for line in args.model_labels.read_text(encoding="utf-8").splitlines()}
    supported = set(species) & model_names
    if len(species) != 58 or len(supported) != 55:
        raise AssertionError("Source/model vocabulary denominator changed")
    total_file = Counter(s for n in names for s in file_species[n])
    total_window = Counter(s for n in names for s, _ in file_windows[n])
    if sum(total_file.values()) != 1018:
        raise AssertionError("Source species-file denominator changed")
    metrics = read(args.results_dir / "metrics.csv")
    selections = read(args.results_dir / "selections.csv")
    per_species = read(args.results_dir / "per_species.csv")
    if len(metrics) != 963 or len(selections) != 963 * 147 or len(per_species) != 963 * 58:
        raise AssertionError("Frozen result row counts differ")
    by_run = defaultdict(list)
    per_run = defaultdict(dict)
    for r in selections:
        by_run[r["run_id"]].append(r)
    for r in per_species:
        key = r["scientific_name"]
        if key in per_run[r["run_id"]]:
            raise AssertionError("Duplicate species result row")
        per_run[r["run_id"]][key] = r
    total_bytes = sum(prices.values())
    run_ids = set()
    for m in metrics:
        run = m["run_id"]
        if run in run_ids:
            raise AssertionError("Duplicate run ID")
        run_ids.add(run)
        records = by_run[run]
        if len(records) != 147 or {r["filename"] for r in records} != names:
            raise AssertionError(f"Incomplete file selections: {run}")
        if any(int(r["file_size_bytes"]) != prices[r["filename"]] or r["selected"] not in ("0", "1") for r in records):
            raise AssertionError(f"Invalid file selection row: {run}")
        chosen = [r["filename"] for r in records if r["selected"] == "1"]
        ranks = sorted(int(r["selection_rank"]) for r in records if r["selected"] == "1")
        if ranks != list(range(1, len(chosen) + 1)):
            raise AssertionError(f"Invalid selection ranks: {run}")
        cap = total_bytes * int(m["budget_percent"]) // 100
        used = sum(prices[n] for n in chosen)
        if cap != int(m["budget_bytes"]) or used > cap:
            raise AssertionError(f"Byte cap mismatch: {run}")
        retained_file = Counter(s for n in chosen for s in file_species[n])
        retained_window = Counter(s for n in chosen for s, _ in file_windows[n])
        values = {"selected_files": len(chosen), "selected_bytes": used,
                  "unused_budget_bytes": cap - used, "candidate_files": 147,
                  "candidate_bytes": total_bytes, "named_species_represented": len(retained_file),
                  "named_species_denominator": 58, "named_species_coverage": len(retained_file) / 58,
                  "exact_vocab_species_represented": sum(s in retained_file for s in supported),
                  "exact_vocab_species_denominator": 55,
                  "exact_vocab_species_coverage": sum(s in retained_file for s in supported) / 55,
                  "species_file_presences_retained": sum(retained_file.values()),
                  "species_file_presences_total": sum(total_file.values()),
                  "species_window_presences_retained": sum(retained_window.values()),
                  "species_window_presences_total": sum(total_window.values()),
                  "macro_species_file_retention": sum(retained_file[s] / total_file[s] for s in species) / 58,
                  "macro_species_window_retention": sum(retained_window[s] / total_window[s] for s in species) / 58}
        for field, expected in values.items():
            same(m[field], expected, f"{run}/{field}")
        if set(per_run[run]) != set(species):
            raise AssertionError(f"Per-species result membership mismatch: {run}")
        for s in species:
            row = per_run[run][s]
            for field, expected in {"birdnet_exact_scientific_match": int(s in supported),
                                    "candidate_files": total_file[s], "selected_files": retained_file[s],
                                    "candidate_windows": total_window[s], "selected_windows": retained_window[s]}.items():
                same(row[field], expected, f"{run}/{s}/{field}")
    provenance = json.loads((args.results_dir / "provenance.json").read_text(encoding="utf-8"))
    if provenance["manifest_sha256"] != sha(args.manifest) or provenance["reference_csv_sha256"] != sha(args.reference_csv):
        raise AssertionError("Source provenance mismatch")
    if args.output:
        if args.output.exists():
            raise FileExistsError(args.output)
        record = {"status": "passed", "runs": len(metrics), "file_selection_rows": len(selections),
                  "per_species_rows": len(per_species), "source_manifest_sha256": sha(args.manifest),
                  "source_reference_sha256": sha(args.reference_csv),
                  "metrics_sha256": sha(args.results_dir / "metrics.csv"),
                  "selections_sha256": sha(args.results_dir / "selections.csv"),
                  "per_species_sha256": sha(args.results_dir / "per_species.csv"),
                  "verifier_sha256": sha(Path(__file__))}
        args.output.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(f"Verified {len(metrics)} CEB runs, {len(selections)} file selections, {len(per_species)} species rows")


if __name__ == "__main__":
    main()
