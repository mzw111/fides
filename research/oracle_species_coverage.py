"""Exact label-aware maximum species coverage ceiling at fixed file-byte caps.

This uses expert labels in optimization and is an evaluation ceiling only.
It must never be presented as a deployable or label-blind policy.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.metadata as md
import json
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import lil_matrix

from selection_benchmark import BUDGET_PERCENTAGES


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write(path, records):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(records[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(records)


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1048576), b""):
            h.update(block)
    return h.hexdigest()


def reference_labels(source, manifest, source_format):
    by_name = {r["filename"]: set() for r in manifest}
    if source_format == "ceb":
        path_to_name = {r["source_path"]: r["filename"] for r in manifest}
        if len(path_to_name) != len(manifest) or len(source) != 15064:
            raise ValueError("CEB reference denominator changed")
        for r in source:
            if r["filepath"] not in path_to_name:
                raise ValueError("Unjoined CEB reference row")
            if r["label_status"] == "valid":
                by_name[path_to_name[r["filepath"]]].add(r["scientific_name"])
            elif r["label_status"] != "zero_area_box":
                raise ValueError("Unexpected CEB label status")
        expected = 58
    else:
        if len(source) != 10976:
            raise ValueError("HSN reference denominator changed")
        for r in source:
            if r["Filename"] not in by_name:
                raise ValueError("Unjoined HSN reference row")
            if r["Species eBird Code"] != "????":
                by_name[r["Filename"]].add(r["Species eBird Code"])
        expected = 21
    species = sorted(set().union(*by_name.values()))
    if len(species) != expected or any(not by_name[name] for name in by_name):
        raise ValueError("Reference species coverage changed")
    return by_name, species


def solve(names, costs, label_sets, species, cap):
    n, m = len(names), len(species)
    matrix = lil_matrix((m + 1, n + m), dtype=float)
    matrix[0, :n] = costs
    for j, label in enumerate(species):
        matrix[j + 1, n + j] = 1
        for i, name in enumerate(names):
            if label in label_sets[name]:
                matrix[j + 1, i] = -1
    lower = np.full(m + 1, -np.inf)
    upper = np.r_[float(cap), np.zeros(m)]
    objective = np.r_[np.zeros(n), -np.ones(m)]
    result = milp(objective, integrality=np.ones(n + m),
                  bounds=Bounds(np.zeros(n + m), np.ones(n + m)),
                  constraints=LinearConstraint(matrix.tocsr(), lower, upper),
                  options={"mip_rel_gap": 0.0, "time_limit": 120.0})
    if result.status != 0 or result.x is None or float(result.mip_gap) != 0:
        raise RuntimeError(f"Oracle not proven optimal: status={result.status}, message={result.message}")
    chosen = [i for i in range(n) if result.x[i] > .5]
    used = sum(int(costs[i]) for i in chosen)
    covered = set().union(*(label_sets[names[i]] for i in chosen)) if chosen else set()
    if used > cap or len(covered) != round(-float(result.fun)):
        raise AssertionError("Oracle solution bytes or label count inconsistent")
    return chosen, used, len(covered), float(result.mip_dual_bound), float(result.mip_gap)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--manifest", type=Path, required=True)
    p.add_argument("--reference-csv", type=Path, required=True)
    p.add_argument("--source-format", choices=("ceb", "hsn"), required=True)
    p.add_argument("--output-dir", type=Path, required=True)
    args = p.parse_args()
    if args.output_dir.exists():
        raise FileExistsError(args.output_dir)
    manifest = sorted(read(args.manifest), key=lambda r: r["filename"])
    names = [r["filename"] for r in manifest]
    if len(names) != (147 if args.source_format == "ceb" else 100) or len(set(names)) != len(names):
        raise ValueError("Unexpected manifest denominator")
    costs = np.array([int(r["file_size_bytes"]) for r in manifest], dtype=np.int64)
    if np.any(costs <= 0):
        raise ValueError("Nonpositive file-byte cost")
    source = read(args.reference_csv)
    label_sets, species = reference_labels(source, manifest, args.source_format)
    total = int(costs.sum())
    rows, selections = [], []
    for percent in BUDGET_PERCENTAGES:
        cap = total * percent // 100
        if percent == 0:
            chosen, used, covered, dual, gap = [], 0, 0, 0.0, 0.0
            proof = "trivial_empty"
        elif percent == 100:
            chosen, used, covered, dual, gap = list(range(len(names))), total, len(species), -float(len(species)), 0.0
            proof = "trivial_all_species"
        else:
            chosen, used, covered, dual, gap = solve(names, costs, label_sets, species, cap)
            proof = "scipy_milp_optimal"
        rows.append({"budget_percent": percent, "budget_bytes": cap,
                     "oracle_named_species_represented": covered,
                     "named_species_denominator": len(species), "selected_files": len(chosen),
                     "selected_bytes": used, "proof": proof, "solver_dual_bound": dual,
                     "solver_mip_gap": gap})
        selected = set(chosen)
        selections.extend({"budget_percent": percent, "filename": name,
                           "file_size_bytes": int(costs[i]), "selected": int(i in selected)}
                          for i, name in enumerate(names))
        print(f"{percent}%: optimal expert species {covered}/{len(species)}", flush=True)
    args.output_dir.mkdir(parents=True, exist_ok=False)
    write(args.output_dir / "oracle.csv", rows)
    write(args.output_dir / "oracle_selections.csv", selections)
    protocol = Path(__file__).with_name("CEB_EXTERNAL_PROTOCOL_V1.md") if args.source_format == "ceb" else Path(__file__).with_name("HSN_EXTERNAL_PROTOCOL_V1.md")
    provenance = {"purpose": "label-aware evaluation ceiling; not an operational policy",
                  "source_format": args.source_format, "files": len(names), "species": len(species),
                  "script_sha256": sha(Path(__file__)), "protocol_sha256": sha(protocol),
                  "manifest_sha256": sha(args.manifest), "reference_csv_sha256": sha(args.reference_csv),
                  "scipy": md.version("scipy"), "candidate_bytes": total,
                  "oracle_csv_sha256": sha(args.output_dir / "oracle.csv"),
                  "oracle_selections_sha256": sha(args.output_dir / "oracle_selections.csv")}
    (args.output_dir / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
