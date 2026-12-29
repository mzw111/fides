"""Export the five main policies at 5% and 10% from verified saved runs.

This is a presentation extract, not a new experiment. Original metric tables are
read only; every value is copied from exactly one previously verified run.
"""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "panel_review_2026-11-25"
POLICIES = (
    "fides_hybrid_semantic_acoustic_50_50_per_byte",
    "predicted_species_coverage_per_byte",
    "acoustic_facility_per_byte",
    "confidence_first",
    "smallest_first",
)
POOLS = (
    ("High Sierras", "HSN", "results/hsn_external_v1", "ALL", 100, 1419134791, 21),
    ("CEB test", "CEB", "results/ceb_external_v1", "ALL", 147, 493367331, 58),
    ("WABAD 2024", "WABAD2024", "results/wabad2024_external_v1", "ALL60", 60, 317546280, 33),
    ("WABAD new sites", None, "results/wabad2023_fusion_v1", "ALL180", 180, 921814236, 60),
    ("A2O Australia", None, "results/a2o_fusion_v1", "ALL156", 156, 972609810, 157),
)
FUSION = "results/fides_strc_afc_fusion_v1"
FIELDS = (
    "pool", "source_collection", "budget_percent", "policy", "candidate_files",
    "candidate_bytes", "budget_bytes", "selected_files", "selected_bytes",
    "expert_species_retained", "expert_species_total", "metrics_file", "run_id",
)


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def load_verified(folder: str) -> tuple[list[dict[str, str]], str]:
    source = ROOT / folder
    status = json.loads((source / "verification.json").read_text(encoding="utf-8"))
    if status.get("status") != "passed":
        raise ValueError(f"Unverified source: {folder}")
    with (source / "metrics.csv").open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream)), digest(source / "metrics.csv")


def main() -> None:
    folders = {p[2] for p in POOLS} | {FUSION}
    tables = {folder: load_verified(folder) for folder in sorted(folders)}
    rows = []
    collections = {
        "High Sierras": "High Sierras", "CEB test": "Central European Birds",
        "WABAD 2024": "WABAD", "WABAD new sites": "WABAD",
        "A2O Australia": "Australian Acoustic Observatory",
    }
    for name, cohort, normal_folder, pool_code, count, byte_count, species in POOLS:
        for cap in (5, 10):
            for policy in POLICIES:
                folder = FUSION if cohort and policy == POLICIES[0] else normal_folder
                matches = [
                    row for row in tables[folder][0]
                    if row["policy"] == policy
                    and int(row["budget_percent"]) == cap
                    and (row.get("pool", "") == ("ALL" if folder == FUSION and cohort != "WABAD2024" else pool_code)
                         if "pool" in row else True)
                    and (row.get("cohort") == cohort if folder == FUSION else True)
                    and (row.get("seed", "0") in ("", "0"))
                ]
                if len(matches) != 1:
                    raise ValueError(f"Expected one row: {name}, {cap}%, {policy}; got {len(matches)}")
                original = matches[0]
                if (int(original["candidate_files"]), int(original["candidate_bytes"]),
                    int(original["named_species_denominator"])) != (count, byte_count, species):
                    raise ValueError(f"Denominator mismatch: {name}, {cap}%, {policy}")
                if int(original["selected_bytes"]) > int(original["budget_bytes"]):
                    raise ValueError(f"Byte cap exceeded: {name}, {cap}%, {policy}")
                rows.append({
                    "pool": name, "source_collection": collections[name],
                    "budget_percent": cap, "policy": policy,
                    "candidate_files": count, "candidate_bytes": byte_count,
                    "budget_bytes": original["budget_bytes"],
                    "selected_files": original["selected_files"],
                    "selected_bytes": original["selected_bytes"],
                    "expert_species_retained": original["named_species_represented"],
                    "expert_species_total": species, "metrics_file": f"{folder}/metrics.csv",
                    "run_id": original["run_id"],
                })
    if len(rows) != 50:
        raise ValueError(f"Expected 50 rows; got {len(rows)}")
    OUT.mkdir(parents=True, exist_ok=True)
    target = OUT / "PANEL_RESULTS_5_AND_10_PERCENT.csv"
    with target.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    provenance = {
        "status": "passed", "description": "Read-only extract from independently verified saved metric tables",
        "rows": len(rows), "output_sha256": digest(target),
        "source_metrics_sha256": {f"{folder}/metrics.csv": tables[folder][1] for folder in sorted(folders)},
        "script_sha256": digest(Path(__file__)),
    }
    with (OUT / "provenance.json").open("w", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(provenance, indent=2) + "\n")
    print(target)
    print(f"rows={len(rows)} sha256={provenance['output_sha256']}")


if __name__ == "__main__":
    main()
