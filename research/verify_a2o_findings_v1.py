"""Cross-check A2O findings tables against the verified all-cap summary."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "research/A2O_INDEPENDENT_FINDINGS_V1.md"
RESULT = ROOT / "results/a2o_fusion_v1"
POLICIES = (
    "fides_hybrid_semantic_acoustic_50_50_per_byte",
    "predicted_species_coverage_per_byte",
    "acoustic_facility_per_byte",
    "confidence_first",
    "smallest_first",
    "site_proportional_hybrid_50_50_per_byte",
    "fides_inspired_confidence_novelty_per_byte",
)
MAIN = (
    POLICIES[0], POLICIES[1], POLICIES[2], POLICIES[3],
    "confidence_per_byte", POLICIES[6], POLICIES[4],
    "fifo_filename_artificial", POLICIES[5],
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cells(line: str) -> list[str]:
    return [x.strip().replace("**", "") for x in line.strip().strip("|").split("|")]


def main() -> None:
    check = json.loads((RESULT / "verification.json").read_text(encoding="utf-8"))
    summary = json.loads((RESULT / "all_cap_summary.json").read_text(encoding="utf-8"))
    if (check["status"] != "passed" or check["metrics_sha256"] != sha(RESULT / "metrics.csv")
            or summary["metrics_sha256"] != check["metrics_sha256"]):
        raise AssertionError("A2O source result is unverified")
    text = REPORT.read_text(encoding="utf-8")
    lines = text.splitlines()
    checked = 0
    by_cap = {int(r["budget_percent"]): r for r in summary["caps"]}
    full = [line for line in lines if line.startswith("| ") and
            line.split("|")[1].strip().endswith("%")]
    if len(full) != 9:
        raise AssertionError("Findings must show all nine caps exactly once")
    for line in full:
        row = cells(line)
        cap = int(row[0].removesuffix("%"))
        if len(row) != 9 or cap not in by_cap:
            raise AssertionError(f"Malformed full-cap row: {line}")
        for value, policy in zip(row[1:8], POLICIES):
            expected = by_cap[cap]["fixed"][policy]["named_species_represented"]
            if int(value) != expected:
                raise AssertionError(f"Species value differs: {cap}/{policy}")
            checked += 1
        if abs(float(row[8]) - by_cap[cap]["random_100_seeds"]["species_mean"]) > 0.005:
            raise AssertionError(f"Random mean differs: {cap}")
        checked += 1
    main = [line for line in lines if line.startswith("| ") and len(cells(line)) == 5 and
            ("Fixed 0.5 predicted" in line or "Predicted-label coverage per byte" in line or
             "Acoustic facility per byte" in line or "Confidence first" in line or
             "Confidence per byte" in line or "Historical fixed 0.65" in line or
             "Smallest first" in line or "Artificial filename order" in line or
             "Site-proportional hybrid AFC, secondary" in line)]
    if len(main) != 9:
        raise AssertionError("Findings main comparison is incomplete")
    for line, policy in zip(main, MAIN):
        row = cells(line)
        if len(row) != 5:
            raise AssertionError("Wrong main comparison width")
        for cap, species_pos, bytes_pos in ((5, 1, 2), (10, 3, 4)):
            fixed = by_cap[cap]["fixed"][policy]
            if (int(row[species_pos]) != fixed["named_species_represented"] or
                    int(row[bytes_pos].replace(",", "")) != fixed["selected_bytes"]):
                raise AssertionError(f"Main result differs: {cap}/{policy}")
            checked += 2
    record = {"status": "passed", "numeric_cells_checked": checked,
              "findings_sha256": sha(REPORT), "metrics_sha256": sha(RESULT / "metrics.csv"),
              "script_sha256": sha(Path(__file__))}
    path = RESULT / "findings_verification.json"
    path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(record, indent=2))


if __name__ == "__main__":
    main()
