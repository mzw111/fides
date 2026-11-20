"""Check every numeric cell in the v2 manuscript's primary result table."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "paper/MANUSCRIPT_DRAFT_V2.md"
POLICIES = ("predicted_species_coverage_per_byte", "smallest_first",
            "confidence_first", "acoustic_facility_per_byte")
COHORTS = {"High Sierras": ("hsn_external_v1", 21, ""),
           "CEB": ("ceb_external_v1", 58, ""),
           "WABAD 2024": ("wabad2024_external_v1", 33, "ALL60")}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    text = PAPER.read_text(encoding="utf-8")
    table = text.split("| Collection and cap |", 1)[1].split("\n\n", 1)[0]
    table_rows = []
    for line in table.splitlines():
        if not line.startswith("|") or line.startswith("|---"):
            continue
        cells = [x.strip() for x in line.strip("|").split("|")]
        if len(cells) == 6:
            table_rows.append(cells)
    if len(table_rows) != 6:
        raise AssertionError(f"Expected six primary table rows; found {len(table_rows)}")
    metric_hashes = {}
    for cohort_label, (folder, denominator, pool) in COHORTS.items():
        path = ROOT / "results" / folder / "metrics.csv"
        verification = json.loads((path.parent / "verification.json").read_text(encoding="utf-8"))
        if verification["status"] != "passed" or verification["metrics_sha256"] != sha(path):
            raise AssertionError(f"Unverified result table: {folder}")
        metric_hashes[folder] = sha(path)
        with path.open(encoding="utf-8-sig", newline="") as stream:
            source = list(csv.DictReader(stream))
        for cap in (5, 10):
            candidates = [r for r in table_rows if r[0].startswith(f"{cohort_label}, {cap}% ")]
            if len(candidates) != 1:
                raise AssertionError(f"Missing/duplicate manuscript row: {cohort_label}, {cap}%")
            cells = candidates[0]
            for cell, policy in zip(cells[1:5], POLICIES):
                matches = [r for r in source if r["policy"] == policy
                           and int(r["budget_percent"]) == cap
                           and (not pool or r["pool"] == pool)]
                if len(matches) != 1:
                    raise AssertionError(f"Missing metric: {folder}/{policy}/{cap}")
                expected = f'{matches[0]["named_species_represented"]}/{denominator}'
                actual = re.sub(r"[\s*]", "", cell)
                if actual != expected:
                    raise AssertionError(f"{folder}/{policy}/{cap}: {actual} != {expected}")
            random = [r for r in source if r["policy"] == "random"
                      and int(r["budget_percent"]) == cap
                      and (not pool or r["pool"] == pool)]
            if len(random) != 100:
                raise AssertionError("Expected 100 random orders")
            expected_random = f'{sum(int(r["named_species_represented"]) for r in random) / 100:.2f}/{denominator}'
            if cells[5] != expected_random:
                raise AssertionError(f"{folder}/random/{cap}: {cells[5]} != {expected_random}")
    record = {"status": "passed", "table_rows_checked": len(table_rows),
              "manuscript_sha256": sha(PAPER), "source_metric_sha256": metric_hashes,
              "verifier_sha256": sha(Path(__file__))}
    path = ROOT / "paper/MANUSCRIPT_DRAFT_V2_TABLE_VERIFICATION.json"
    with path.open("w", encoding="utf-8", newline="") as stream:
        stream.write(json.dumps(record, indent=2) + "\n")
    print("Verified all six manuscript result rows against three saved metric tables")


if __name__ == "__main__":
    main()
