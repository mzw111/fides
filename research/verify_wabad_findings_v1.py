"""Check typed WABAD findings tables against the verified metric CSV."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
FINDINGS = ROOT / "research/WABAD_2024_FINDINGS_V1.md"
RESULTS = ROOT / "results/wabad2024_external_v1"
PRIMARY_POLICIES = ("predicted_species_coverage_per_byte", "confidence_first",
                    "acoustic_facility_per_byte",
                    "fides_inspired_confidence_novelty_per_byte", "smallest_first")
SITE_POLICIES = ("predicted_species_coverage_per_byte", "confidence_first",
                 "acoustic_facility_per_byte", "smallest_first")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def table_rows(section: str) -> list[list[str]]:
    return [[cell.strip().replace("*", "") for cell in line.strip("|").split("|")]
            for line in section.splitlines() if line.startswith("| ") and not line.startswith("|---")]


def main() -> None:
    verification = json.loads((RESULTS / "verification.json").read_text(encoding="utf-8"))
    metrics_path = RESULTS / "metrics.csv"
    if verification["status"] != "passed" or verification["metrics_sha256"] != sha(metrics_path):
        raise AssertionError("WABAD saved metrics are not independently verified")
    with metrics_path.open(encoding="utf-8", newline="") as stream:
        metrics = list(csv.DictReader(stream))
    lookup = {(r["pool"], r["policy"], int(r["budget_percent"]), int(r["seed"])): r
              for r in metrics}
    text = FINDINGS.read_text(encoding="utf-8")
    primary = table_rows(text.split("## Primary combined-pool endpoint", 1)[1]
                         .split("## Secondary site analyses", 1)[0])[1:]
    if [int(row[0].rstrip("%")) for row in primary] != [2, 5, 10, 25, 50, 75]:
        raise AssertionError("WABAD primary findings caps differ")
    for row in primary:
        cap = int(row[0].rstrip("%"))
        if len(row) != 8:
            raise AssertionError("WABAD primary findings column count differs")
        for policy, value in zip(PRIMARY_POLICIES, row[2:7]):
            metric = lookup["ALL60", policy, cap, 0]
            if int(value) != int(metric["named_species_represented"]):
                raise AssertionError(f"WABAD primary result mismatch: {policy}/{cap}")
            if int(row[1]) != int(metric["selected_files"]):
                raise AssertionError(f"WABAD selected-file mismatch: {policy}/{cap}")
        random = [lookup["ALL60", "random", cap, seed] for seed in range(100)]
        expected = f'{sum(int(r["named_species_represented"]) for r in random) / 100:.2f}'
        if row[7] != expected:
            raise AssertionError(f"WABAD random mean mismatch: {cap}")
    site = table_rows(text.split("## Secondary site analyses", 1)[1]
                      .split("## Interpretation and limitations", 1)[0])[1:]
    if len(site) != 8:
        raise AssertionError("Expected eight WABAD site findings rows")
    for row in site:
        match = re.fullmatch(r"(DEVA|PGF), (5|10|25|50)% \((\d+) WAVs?\)", row[0])
        if not match or len(row) != 6:
            raise AssertionError(f"Invalid WABAD site row: {row[0]}")
        pool, cap, selected = f"{match.group(1)}30", int(match.group(2)), int(match.group(3))
        for policy, value in zip(SITE_POLICIES, row[1:5]):
            metric = lookup[pool, policy, cap, 0]
            expected = f'{metric["named_species_represented"]}/{metric["named_species_denominator"]}'
            if value != expected or selected != int(metric["selected_files"]):
                raise AssertionError(f"WABAD site result mismatch: {pool}/{policy}/{cap}")
        random = [lookup[pool, "random", cap, seed] for seed in range(100)]
        expected = (f'{sum(int(r["named_species_represented"]) for r in random) / 100:.2f}'
                    f'/{random[0]["named_species_denominator"]}')
        if row[5] != expected:
            raise AssertionError(f"WABAD site random mean mismatch: {pool}/{cap}")
    record = {"status": "passed", "primary_rows_checked": len(primary),
              "site_rows_checked": len(site), "findings_sha256": sha(FINDINGS),
              "metrics_sha256": sha(metrics_path), "verifier_sha256": sha(Path(__file__))}
    output = ROOT / "research/WABAD_2024_FINDINGS_TABLE_VERIFICATION.json"
    with output.open("w", encoding="utf-8", newline="") as stream:
        stream.write(json.dumps(record, indent=2) + "\n")
    print("Verified six primary and eight site WABAD findings rows")


if __name__ == "__main__":
    main()
