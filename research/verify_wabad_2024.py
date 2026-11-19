"""Independently reconstruct all WABAD 2024 selection metrics from source labels."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
import math
from pathlib import Path


CAPS = (0, 1, 2, 5, 10, 25, 50, 75, 100)
FIXED = {"confidence_first", "confidence_per_byte",
         "predicted_species_coverage_per_byte",
         "fides_inspired_confidence_novelty_per_byte",
         "smallest_first", "fifo_filename_artificial", "acoustic_facility_per_byte"}


def read(path: Path, encoding: str = "utf-8-sig") -> list[dict[str, str]]:
    with path.open(encoding=encoding, newline="") as stream:
        return list(csv.DictReader(stream))


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1048576), b""):
            h.update(block)
    return h.hexdigest()


def same(actual, expected, where: str) -> None:
    if not math.isclose(float(actual), float(expected), rel_tol=0, abs_tol=1e-10):
        raise AssertionError(f"{where}: stored {actual}, reconstructed {expected}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--reference-csv", type=Path, required=True)
    parser.add_argument("--results-dir", type=Path, required=True)
    parser.add_argument("--model-labels", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.output and args.output.exists():
        raise FileExistsError(args.output)
    manifest = read(args.manifest)
    source = [r for r in read(args.reference_csv, "latin1") if r["Site"] in {"DEVA", "PGF"}]
    if len(manifest) != 60 or len(source) != 1243:
        raise AssertionError("Frozen WABAD source counts differ")
    names = {r["filename"] for r in manifest}
    if len(names) != 60 or {r["Recording"] for r in source} != names:
        raise AssertionError("WABAD source/file join differs")
    sites = {r["filename"]: r["site_id"] for r in manifest}
    if Counter(sites.values()) != {"DEVA": 30, "PGF": 30}:
        raise AssertionError("WABAD site membership differs")
    prices = {r["filename"]: int(r["file_size_bytes"]) for r in manifest}
    durations = {r["filename"]: float(r["duration_seconds"]) for r in manifest}
    rates = {r["filename"]: int(r["sample_rate_hz"]) for r in manifest}
    file_species, file_windows = defaultdict(set), defaultdict(set)
    for row in source:
        name, species = row["Recording"], row["Species"]
        start, end = float(row["Begin_Time_(s)"]), float(row["End_Time_(s)"])
        low, high = float(row["Low_Freq_(Hz)"]), float(row["High_Freq_(Hz)"])
        if (row["Site"] != sites[name] or not species.strip()
                or not 0 <= start < end <= durations[name] + 1e-6
                or not 0 <= low < high <= rates[name] / 2 + 1e-6):
            raise AssertionError(f"Invalid source annotation: {name}")
        file_species[name].add(species)
        for k in range(int(start // 5), int((end - 1e-9) // 5) + 1):
            file_windows[name].add((species, k))
    pools = {"ALL60": names,
             "DEVA30": {n for n in names if sites[n] == "DEVA"},
             "PGF30": {n for n in names if sites[n] == "PGF"}}
    if len(set().union(*(file_species[n] for n in names))) != 33:
        raise AssertionError("WABAD primary species denominator differs")
    model_names = {x.split("_", 1)[0] for x in args.model_labels.read_text(encoding="utf-8").splitlines()}
    metrics = read(args.results_dir / "metrics.csv")
    selections = read(args.results_dir / "selections.csv")
    per_species = read(args.results_dir / "per_species.csv")
    crosswalk = read(args.results_dir / "crosswalk.csv")
    if (len(metrics) != 3 * 963 or len(selections) != 963 * 120
            or len({r["run_id"] for r in metrics}) != len(metrics)):
        raise AssertionError("WABAD policy run or selection count differs")
    by_run, species_by_run = defaultdict(list), defaultdict(dict)
    for row in selections:
        by_run[row["run_id"]].append(row)
    for row in per_species:
        run, species = row["run_id"], row["scientific_name"]
        if species in species_by_run[run]:
            raise AssertionError("Duplicate species result row")
        species_by_run[run][species] = row
    expected_runs = set()
    for pool in pools:
        for percent in CAPS:
            for policy in FIXED:
                expected_runs.add(f"{pool}_{policy}_s000_b{percent:03d}")
            for seed in range(100):
                expected_runs.add(f"{pool}_random_s{seed:03d}_b{percent:03d}")
    if {r["run_id"] for r in metrics} != expected_runs:
        raise AssertionError("Frozen pool, cap, policy or random-seed grid incomplete")
    for pool, members in pools.items():
        expected_species = set().union(*(file_species[n] for n in members))
        rows_for_pool = {r["scientific_name"]: r for r in crosswalk if r["pool"] == pool}
        if set(rows_for_pool) != expected_species:
            raise AssertionError(f"Species crosswalk differs: {pool}")
        for species in expected_species:
            same(rows_for_pool[species]["birdnet_exact_scientific_match"],
                 int(species in model_names), f"{pool}/{species}/model_match")
    for metric in metrics:
        run, pool = metric["run_id"], metric["pool"]
        members = pools[pool]
        records = by_run[run]
        if len(records) != len(members) or {r["filename"] for r in records} != members:
            raise AssertionError(f"Incomplete file selection rows: {run}")
        if any(r["pool"] != pool or r["selected"] not in {"0", "1"}
               or int(r["file_size_bytes"]) != prices[r["filename"]] for r in records):
            raise AssertionError(f"Invalid selection row: {run}")
        chosen = [r["filename"] for r in records if r["selected"] == "1"]
        if (sorted(int(r["selection_rank"]) for r in records if r["selected"] == "1")
                != list(range(1, len(chosen) + 1))
                or any(r["selection_rank"] for r in records if r["selected"] == "0")):
            raise AssertionError(f"Invalid selection ranks: {run}")
        cap = sum(prices[n] for n in members) * int(metric["budget_percent"]) // 100
        used = sum(prices[n] for n in chosen)
        if used > cap:
            raise AssertionError(f"Budget exceeded: {run}")
        species = sorted(set().union(*(file_species[n] for n in members)))
        supported = set(species) & model_names
        total_files = Counter(s for n in members for s in file_species[n])
        total_windows = Counter(s for n in members for s, _ in file_windows[n])
        kept_files = Counter(s for n in chosen for s in file_species[n])
        kept_windows = Counter(s for n in chosen for s, _ in file_windows[n])
        values = {"budget_bytes": cap, "selected_files": len(chosen),
                  "selected_bytes": used, "unused_budget_bytes": cap - used,
                  "candidate_files": len(members), "candidate_bytes": sum(prices[n] for n in members),
                  "named_species_represented": len(kept_files),
                  "named_species_denominator": len(species),
                  "named_species_coverage": len(kept_files) / len(species),
                  "exact_vocab_species_represented": sum(s in kept_files for s in supported),
                  "exact_vocab_species_denominator": len(supported),
                  "exact_vocab_species_coverage": (sum(s in kept_files for s in supported)
                                                    / len(supported) if supported else 0),
                  "species_file_presences_retained": sum(kept_files.values()),
                  "species_file_presences_total": sum(total_files.values()),
                  "species_window_presences_retained": sum(kept_windows.values()),
                  "species_window_presences_total": sum(total_windows.values()),
                  "macro_species_file_retention": sum(kept_files[s] / total_files[s]
                                                      for s in species) / len(species),
                  "macro_species_window_retention": sum(kept_windows[s] / total_windows[s]
                                                        for s in species) / len(species)}
        for field, expected in values.items():
            same(metric[field], expected, f"{run}/{field}")
        if set(species_by_run[run]) != set(species):
            raise AssertionError(f"Per-species rows incomplete: {run}")
        for s in species:
            row = species_by_run[run][s]
            for field, expected in {"birdnet_exact_scientific_match": int(s in supported),
                                    "candidate_files": total_files[s], "selected_files": kept_files[s],
                                    "candidate_windows": total_windows[s],
                                    "selected_windows": kept_windows[s]}.items():
                same(row[field], expected, f"{run}/{s}/{field}")
    provenance = json.loads((args.results_dir / "provenance.json").read_text(encoding="utf-8"))
    if (provenance["manifest_sha256"] != sha(args.manifest)
            or provenance["reference_csv_sha256"] != sha(args.reference_csv)):
        raise AssertionError("WABAD source hashes differ from provenance")
    record = {"status": "passed", "runs": len(metrics),
              "file_selection_rows": len(selections), "per_species_rows": len(per_species),
              "source_manifest_sha256": sha(args.manifest),
              "source_reference_sha256": sha(args.reference_csv),
              "metrics_sha256": sha(args.results_dir / "metrics.csv"),
              "selections_sha256": sha(args.results_dir / "selections.csv"),
              "per_species_sha256": sha(args.results_dir / "per_species.csv"),
              "verifier_sha256": sha(Path(__file__))}
    if args.output:
        args.output.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(f"Verified {len(metrics)} WABAD policy runs, {len(selections)} file decisions")


if __name__ == "__main__":
    main()
