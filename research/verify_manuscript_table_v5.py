"""Check all ten v5 headline rows against independently verified metric tables."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "paper/MANUSCRIPT_DRAFT_V5_FIDES_A2O.md"
FUSION = ROOT / "results/fides_strc_afc_fusion_v1"
NEW = ROOT / "results/wabad2023_fusion_v1"
A2O = ROOT / "results/a2o_fusion_v1"
BASE = {"HSN": ROOT / "results/hsn_external_v1",
        "CEB": ROOT / "results/ceb_external_v1",
        "WABAD2024": ROOT / "results/wabad2024_external_v1"}
POLICIES = ("fides_hybrid_semantic_acoustic_50_50_per_byte",
            "predicted_species_coverage_per_byte", "acoustic_facility_per_byte",
            "confidence_first", "smallest_first",
            "site_proportional_hybrid_50_50_per_byte")
POOLS = (("High Sierras", "HSN", 21, None), ("CEB", "CEB", 58, None),
         ("WABAD 2024", "WABAD2024", 33, "ALL60"),
         ("WABAD new sites", "WABAD2023", 60, "ALL180"),
         ("A2O", "A2O", 157, "ALL156"))


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def read(directory: Path) -> list[dict[str, str]]:
    check = json.loads((directory / "verification.json").read_text(encoding="utf-8"))
    if check["status"] != "passed" or check["metrics_sha256"] != sha(directory / "metrics.csv"):
        raise AssertionError(f"Unverified metric source: {directory}")
    with (directory / "metrics.csv").open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def value(source: list[dict[str, str]], cohort: str, pool: str | None,
          cap: int, policy: str) -> tuple[int, int]:
    found = [r for r in source if r["policy"] == policy and
             int(r["budget_percent"]) == cap and
             (not r.get("cohort") or r["cohort"] == cohort) and
             (pool is None or r.get("pool") == pool) and
             (not r.get("seed") or r["seed"] == "0")]
    if len(found) != 1:
        raise AssertionError(f"Missing/duplicate metric: {cohort}/{pool}/{cap}/{policy}")
    return int(found[0]["named_species_represented"]), int(found[0]["named_species_denominator"])


def main() -> None:
    fusion, new, a2o = read(FUSION), read(NEW), read(A2O)
    baselines = {name: read(path) for name, path in BASE.items()}
    lines = [line for line in PAPER.read_text(encoding="utf-8").splitlines() if line.startswith("|")]
    checked = 0
    for label, cohort, denominator, pool in POOLS:
        for cap in (5, 10):
            matches = [line for line in lines if line.startswith(f"| {label} {cap}%, of {denominator} |")]
            if len(matches) != 1:
                raise AssertionError(f"Missing manuscript row: {label}/{cap}")
            cells = [cell.strip().replace("**", "") for cell in matches[0].strip("|").split("|")]
            if len(cells) != 7:
                raise AssertionError("Wrong manuscript result table width")
            for cell, policy in zip(cells[1:], POLICIES):
                if cell == "—":
                    if cohort in {"WABAD2023", "A2O"} or policy != POLICIES[-1]:
                        raise AssertionError("Unexpected unavailable policy")
                    continue
                source = (new if cohort == "WABAD2023" else a2o if cohort == "A2O"
                          else fusion if policy == POLICIES[0] else baselines[cohort])
                result, observed_denominator = value(source, cohort, pool, cap, policy)
                if int(cell) != result or observed_denominator != denominator:
                    raise AssertionError(f"Manuscript table differs: {label}/{cap}/{policy}")
                checked += 1
    output = {"status": "passed", "numeric_cells_checked": checked,
              "manuscript_sha256": sha(PAPER),
              "source_metrics_sha256": {"fusion": sha(FUSION / "metrics.csv"),
                                        "WABAD2023": sha(NEW / "metrics.csv"),
                                        "A2O": sha(A2O / "metrics.csv"),
                                        **{name: sha(path / "metrics.csv") for name, path in BASE.items()}},
              "script_sha256": sha(Path(__file__))}
    path = ROOT / "paper/MANUSCRIPT_DRAFT_V5_TABLE_VERIFICATION.json"
    path.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
