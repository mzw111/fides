"""Check the published nine-cap and site tables against verified saved metrics."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RESULT = ROOT / "results/wabad2023_fusion_v1"
REPORT = ROOT / "research/WABAD_2023_FUSION_FINDINGS_V1.md"
POLICIES = (
    "fides_hybrid_semantic_acoustic_50_50_per_byte",
    "site_proportional_hybrid_50_50_per_byte",
    "predicted_species_coverage_per_byte", "acoustic_facility_per_byte",
    "confidence_first", "smallest_first",
    "fides_inspired_confidence_novelty_per_byte",
)


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def main():
    verification = json.loads((RESULT / "verification.json").read_text())
    if verification["status"] != "passed" or verification["metrics_sha256"] != sha(RESULT / "metrics.csv"):
        raise AssertionError("Source metric table not independently verified")
    with (RESULT / "metrics.csv").open(newline="", encoding="utf-8-sig") as stream:
        metrics = list(csv.DictReader(stream))
    lookup = {(r["pool"], int(r["budget_percent"]), r["policy"], int(r["seed"])): r
              for r in metrics}
    text = REPORT.read_text(encoding="utf-8")
    lines = [line for line in text.splitlines() if line.startswith("|")]
    checked = 0
    for cap in (0, 1, 2, 5, 10, 25, 50, 75, 100):
        matches = [line for line in lines if line.startswith(f"| {cap}% |")]
        if len(matches) != 1:
            raise AssertionError(f"Missing combined cap table row: {cap}")
        cells = [c.strip().replace("**", "") for c in matches[0].strip("|").split("|")]
        if len(cells) != 9:
            raise AssertionError("Wrong combined table columns")
        for cell, policy in zip(cells[1:8], POLICIES):
            actual = int(lookup[("ALL180", cap, policy, 0)]["named_species_represented"])
            if int(cell) != actual:
                raise AssertionError(f"Combined table mismatch: {cap}/{policy}: {cell} != {actual}")
            checked += 1
        random_values = [int(lookup[("ALL180", cap, "random", seed)]["named_species_represented"])
                         for seed in range(100)]
        if abs(float(cells[8]) - sum(random_values) / 100) > 0.0051:
            raise AssertionError(f"Random mean mismatch: {cap}")
        checked += 1
    site_policies = (POLICIES[0], POLICIES[2], POLICIES[3], POLICIES[4], POLICIES[5])
    for site in ("DUNAS", "GLEN", "SCHF"):
        for cap in (5, 10):
            matches = [line for line in lines if line.startswith(f"| {site} {cap}%, of ")]
            if len(matches) != 1:
                raise AssertionError(f"Missing site table row: {site}/{cap}")
            cells = [c.strip() for c in matches[0].strip("|").split("|")]
            if len(cells) != 6:
                raise AssertionError("Wrong site table columns")
            for cell, policy in zip(cells[1:], site_policies):
                row = lookup[(site + "60", cap, policy, 0)]
                if (int(cell) != int(row["named_species_represented"]) or
                        f"of {row['named_species_denominator']}" not in cells[0]):
                    raise AssertionError(f"Site table mismatch: {site}/{cap}/{policy}")
                checked += 1
    anchors = [
        (5, POLICIES[0], 44_162_828), (5, POLICIES[1], 46_082_832),
        (5, POLICIES[2], 46_080_666), (5, POLICIES[3], 46_086_592),
        (5, POLICIES[5], 46_032_562),
        (10, POLICIES[0], 92_160_210), (10, POLICIES[1], 88_401_790),
        (10, POLICIES[2], 92_168_332), (10, POLICIES[5], 92_109_654),
        (50, POLICIES[0], 459_000_484), (50, POLICIES[1], 460_903_484),
        (50, POLICIES[2], 457_079_982),
    ]
    for cap, policy, amount in anchors:
        if int(lookup[("ALL180", cap, policy, 0)]["selected_bytes"]) != amount or f"{amount:,}" not in text:
            raise AssertionError(f"Selected-byte prose anchor differs: {cap}/{policy}")
        checked += 1
    output = {"status": "passed", "table_and_byte_cells_checked": checked,
              "metrics_sha256": sha(RESULT / "metrics.csv"), "report_sha256": sha(REPORT),
              "script_sha256": sha(Path(__file__))}
    path = ROOT / "research/WABAD_2023_FINDINGS_TABLE_VERIFICATION.json"
    path.write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
