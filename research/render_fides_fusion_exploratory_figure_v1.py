"""Render full-cap exploratory STRC/AFC curves from verified saved metric tables."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
FUSION = ROOT / "results/fides_strc_afc_fusion_v1"
PANELS = (
    ("HSN", "High Sierras (21 species)", ROOT / "results/hsn_external_v1"),
    ("CEB", "Central European Birds (58)", ROOT / "results/ceb_external_v1"),
    ("WABAD2024", "WABAD 2024 (33)", ROOT / "results/wabad2024_external_v1"),
)
CAPS = (0, 1, 2, 5, 10, 25, 50, 75, 100)
POLICIES = (
    ("fides_hybrid_semantic_acoustic_50_50_per_byte", "Fixed hybrid AFC", "#162d68", "o"),
    ("predicted_species_coverage_per_byte", "Predicted-label coverage", "#117a65", "s"),
    ("acoustic_facility_per_byte", "Acoustic facility", "#b56418", "^"),
    ("confidence_first", "Confidence first", "#8544a6", "D"),
    ("smallest_first", "Smallest first", "#777777", "x"),
)


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def read(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def main() -> None:
    check = json.loads((FUSION / "verification.json").read_text())
    if check["status"] != "passed" or check["metrics_sha256"] != sha(FUSION / "metrics.csv"):
        raise RuntimeError("Fusion metrics have not passed the independent verifier")
    fusion = read(FUSION / "metrics.csv")
    figure, axes = plt.subplots(1, 3, figsize=(13.2, 4.4), sharey=True, layout="constrained")
    inputs = {"fusion_metrics_sha256": sha(FUSION / "metrics.csv")}
    for ax, (cohort, title, base) in zip(axes, PANELS):
        prior_check = json.loads((base / "verification.json").read_text())
        if prior_check["status"] != "passed" or prior_check["metrics_sha256"] != sha(base / "metrics.csv"):
            raise RuntimeError(f"Baseline results not independently verified: {cohort}")
        inputs[cohort + "_baseline_metrics_sha256"] = sha(base / "metrics.csv")
        prior = read(base / "metrics.csv")
        for policy, label, color, marker in POLICIES:
            source = fusion if policy.startswith("fides_hybrid_") else prior
            points = [r for r in source if r["policy"] == policy and
                      (not r.get("pool") or r["pool"] in {"ALL", "ALL60"}) and
                      (not r.get("cohort") or r["cohort"] == cohort) and
                      (not r.get("seed") or r["seed"] == "0")]
            ordered = sorted(points, key=lambda r: int(r["budget_percent"]))
            if [int(r["budget_percent"]) for r in ordered] != list(CAPS):
                raise RuntimeError(f"Missing cap for {cohort}/{policy}")
            values = [int(r["named_species_represented"]) / int(r["named_species_denominator"])
                      for r in ordered]
            ax.plot(range(len(CAPS)), values, label=label, color=color, marker=marker,
                    linewidth=1.7, markersize=4)
        ax.set_title(title, fontsize=10.5)
        ax.set_xticks(range(len(CAPS)), [str(x) for x in CAPS], fontsize=8)
        ax.set_xlabel("Original-byte cap (%)")
        ax.set_ylim(0, 1.04)
        ax.grid(axis="y", alpha=0.22)
    axes[0].set_ylabel("Expert-documented species retained (fraction)")
    handles, labels = axes[0].get_legend_handles_labels()
    figure.legend(handles, labels, loc="outside lower center", ncol=3, fontsize=8)
    figure.suptitle("Exploratory fixed-policy replay on previously inspected field collections", fontsize=12)
    png = FUSION / "fusion_species_curves.png"
    svg = FUSION / "fusion_species_curves.svg"
    figure.savefig(png, dpi=190)
    figure.savefig(svg)
    plt.close(figure)
    record = {"status": "derived_figure_only", "source_tables": inputs,
              "script_sha256": sha(Path(__file__)), "png_sha256": sha(png), "svg_sha256": sha(svg),
              "note": "Categorical x positions display nine caps; each pool uses its own original-byte denominator."}
    (FUSION / "fusion_figure_provenance.json").write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps(record, indent=2))


if __name__ == "__main__":
    main()
