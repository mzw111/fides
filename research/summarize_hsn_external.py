"""Aggregate fixed field policy runs; retain all random seeds in raw metrics.csv."""
from __future__ import annotations

from collections import defaultdict
import argparse
import csv
from pathlib import Path

import numpy as np


FIELDS = ("selected_files", "selected_bytes", "unused_budget_bytes",
          "named_species_represented", "named_species_coverage",
          "species_file_presences_retained", "species_window_presences_retained",
          "macro_species_file_retention", "macro_species_window_retention")
OPTIONAL_FIELDS = ("exact_vocab_species_represented", "exact_vocab_species_coverage")
BUDGETS = (0, 1, 2, 5, 10, 25, 50, 75, 100)
POLICIES = ("predicted_species_coverage_per_byte", "smallest_first",
            "confidence_first", "confidence_per_byte",
            "fides_inspired_confidence_novelty_per_byte",
            "acoustic_facility_per_byte", "fifo_filename_artificial", "random")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--metrics", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    with args.metrics.open(encoding="utf-8-sig", newline="") as f:
        source = list(csv.DictReader(f))
    if len(source) != 963:
        raise ValueError("Expected 963 frozen field-policy runs")
    active_fields = FIELDS + tuple(field for field in OPTIONAL_FIELDS if field in source[0])
    groups = defaultdict(list)
    for r in source:
        groups[(int(r["budget_percent"]), r["policy"])].append(r)
    output = []
    for cap in BUDGETS:
        for policy in POLICIES:
            group = groups[(cap, policy)]
            if len(group) != (100 if policy == "random" else 1):
                raise ValueError(f"Incomplete policy/cap cell: {policy} {cap}")
            if len({r["budget_bytes"] for r in group}) != 1:
                raise ValueError("Different byte caps within a cell")
            row = {"budget_percent": cap, "budget_bytes": group[0]["budget_bytes"],
                   "policy": policy, "runs": len(group)}
            for field in active_fields:
                values = np.array([float(r[field]) for r in group])
                row[field + "_mean"] = float(values.mean())
                row[field + "_p025"] = float(np.quantile(values, .025))
                row[field + "_p975"] = float(np.quantile(values, .975))
            output.append(row)
    with args.output.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(output[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(output)
    print(f"Wrote {len(output)} policy/cap cells from all {len(source)} saved runs")


if __name__ == "__main__":
    main()
