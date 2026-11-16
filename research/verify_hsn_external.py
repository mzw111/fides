"""Independently reconstruct HSN metrics from source annotations and saved selections."""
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
        for chunk in iter(lambda: f.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()


def check(actual, expected, name):
    if not math.isclose(float(actual), float(expected), rel_tol=0, abs_tol=1e-10):
        raise AssertionError(f"{name}: stored={actual}, reconstructed={expected}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--manifest", type=Path, required=True)
    p.add_argument("--reference-dir", type=Path, required=True)
    p.add_argument("--results-dir", type=Path, required=True)
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    source = read(args.reference_dir / "annotations.csv")
    manifest = read(args.manifest)
    if len(manifest) != 100 or len(source) != 10976:
        raise AssertionError("Frozen source denominator changed")
    names = {r["filename"] for r in manifest}
    prices = {r["filename"]: int(r["file_size_bytes"]) for r in manifest}
    if len(names) != 100 or {r["Filename"] for r in source} != names:
        raise AssertionError("Input join mismatch")
    by_file, by_window = defaultdict(set), defaultdict(set)
    for r in source:
        name, species = r["Filename"], r["Species eBird Code"]
        start, end = float(r["Start Time (s)"]), float(r["End Time (s)"])
        if not 0 <= start <= end <= 600:
            raise AssertionError("Invalid annotation interval")
        if species == "????":
            continue
        by_file[name].add(species)
        first = min(119, int(start // 5))
        last = min(119, int((end - 1e-9) // 5)) if end > start else first
        for window in range(first, max(first, last) + 1):
            by_window[name].add((species, window))
    species = sorted({c for values in by_file.values() for c in values})
    if len(species) != 21:
        raise AssertionError("Named-species denominator changed")
    file_total = Counter(c for n in names for c in by_file[n])
    window_total = Counter(c for n in names for c, _ in by_window[n])
    metrics = read(args.results_dir / "metrics.csv")
    selected_rows = read(args.results_dir / "selections.csv")
    species_rows = read(args.results_dir / "per_species.csv")
    if len(metrics) != 963 or len(selected_rows) != 96300 or len(species_rows) != 963 * 21:
        raise AssertionError("Result row counts differ from frozen protocol")
    selected_by_run = defaultdict(list)
    species_by_run = defaultdict(dict)
    for r in selected_rows:
        selected_by_run[r["run_id"]].append(r)
    for r in species_rows:
        if r["species_code"] in species_by_run[r["run_id"]]:
            raise AssertionError("Duplicate per-species row")
        species_by_run[r["run_id"]][r["species_code"]] = r
    total_bytes = sum(prices.values())
    run_ids = set()
    for m in metrics:
        run = m["run_id"]
        if run in run_ids:
            raise AssertionError("Duplicate run")
        run_ids.add(run)
        records = selected_by_run[run]
        if len(records) != 100 or {r["filename"] for r in records} != names:
            raise AssertionError(f"Selection membership mismatch: {run}")
        for r in records:
            if int(r["file_size_bytes"]) != prices[r["filename"]] or r["selected"] not in ("0", "1"):
                raise AssertionError(f"Incorrect selection row: {run}")
        chosen = [r["filename"] for r in records if r["selected"] == "1"]
        rank = sorted(int(r["selection_rank"]) for r in records if r["selected"] == "1")
        if rank != list(range(1, len(chosen) + 1)):
            raise AssertionError(f"Invalid selection ranks: {run}")
        cap = total_bytes * int(m["budget_percent"]) // 100
        used = sum(prices[n] for n in chosen)
        if cap != int(m["budget_bytes"]) or used > cap:
            raise AssertionError(f"Byte cap mismatch: {run}")
        kept_files = Counter(c for n in chosen for c in by_file[n])
        kept_windows = Counter(c for n in chosen for c, _ in by_window[n])
        values = {"selected_files": len(chosen), "selected_bytes": used,
                  "unused_budget_bytes": cap - used, "candidate_files": 100,
                  "candidate_bytes": total_bytes, "named_species_represented": len(kept_files),
                  "named_species_denominator": 21, "named_species_coverage": len(kept_files) / 21,
                  "species_file_presences_retained": sum(kept_files.values()),
                  "species_file_presences_total": sum(file_total.values()),
                  "species_window_presences_retained": sum(kept_windows.values()),
                  "species_window_presences_total": sum(window_total.values()),
                  "macro_species_file_retention": sum(kept_files[c] / file_total[c] for c in species) / 21,
                  "macro_species_window_retention": sum(kept_windows[c] / window_total[c] for c in species) / 21}
        for key, value in values.items():
            check(m[key], value, f"{run}/{key}")
        if set(species_by_run[run]) != set(species):
            raise AssertionError(f"Per-species membership mismatch: {run}")
        for c in species:
            row = species_by_run[run][c]
            for key, value in {"candidate_files": file_total[c], "selected_files": kept_files[c],
                               "candidate_windows": window_total[c], "selected_windows": kept_windows[c]}.items():
                check(row[key], value, f"{run}/{c}/{key}")
    provenance = json.loads((args.results_dir / "provenance.json").read_text(encoding="utf-8"))
    if provenance["manifest_sha256"] != sha(args.manifest) or provenance["annotations_sha256"] != sha(args.reference_dir / "annotations.csv"):
        raise AssertionError("Source provenance mismatch")
    if args.output:
        if args.output.exists():
            raise FileExistsError(args.output)
        evidence = {"status": "passed", "runs": len(metrics), "file_selection_rows": len(selected_rows),
                    "per_species_rows": len(species_rows),
                    "source_manifest_sha256": sha(args.manifest),
                    "source_annotations_sha256": sha(args.reference_dir / "annotations.csv"),
                    "metrics_sha256": sha(args.results_dir / "metrics.csv"),
                    "selections_sha256": sha(args.results_dir / "selections.csv"),
                    "per_species_sha256": sha(args.results_dir / "per_species.csv"),
                    "verifier_sha256": sha(Path(__file__))}
        args.output.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(f"Verified all {len(metrics)} runs, {len(selected_rows)} file selections and {len(species_rows)} per-species rows")


if __name__ == "__main__":
    main()
