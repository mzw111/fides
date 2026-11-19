"""Render the frozen CEB species-retention curve from saved metrics only."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results" / "ceb_external_v1"
CAPS = [0, 1, 2, 5, 10, 25, 50, 75, 100]
SERIES = [
    ("predicted_species_coverage_per_byte", "Predicted-label coverage / byte", "#235789"),
    ("confidence_first", "Confidence first", "#c45911"),
    ("smallest_first", "Smallest first", "#6d6d6d"),
    ("fides_inspired_confidence_novelty_per_byte", "FIDES-inspired confidence + novelty / byte", "#8a4f9e"),
]


def main() -> None:
    verification = json.loads((RESULTS / "verification.json").read_text(encoding="utf-8"))
    if verification["status"] != "passed":
        raise ValueError("Saved CEB metric verification has not passed")
    with (RESULTS / "metrics.csv").open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))

    fig, ax = plt.subplots(figsize=(9.2, 5.7), dpi=180)
    for policy, label, color in SERIES:
        matches = [r for r in rows if r["policy"] == policy and int(r["budget_percent"]) in CAPS]
        values = {}
        for r in matches:
            cap = int(r["budget_percent"])
            if cap in values:
                raise ValueError(f"Duplicate deterministic policy row: {policy}, {cap}")
            values[cap] = int(r["named_species_represented"])
        if set(values) != set(CAPS):
            raise ValueError(f"Missing cap for {policy}")
        ax.plot(CAPS, [values[c] for c in CAPS], marker="o", linewidth=2.1, markersize=4.3, label=label, color=color)

    random_mean = {}
    for cap in CAPS:
        values = [int(r["named_species_represented"]) for r in rows if r["policy"] == "random" and int(r["budget_percent"]) == cap]
        if len(values) != 100:
            raise ValueError(f"Expected 100 random seeds at {cap}%")
        random_mean[cap] = sum(values) / len(values)
    ax.plot(CAPS, [random_mean[c] for c in CAPS], marker="o", linewidth=1.8, linestyle="--", markersize=3.6, label="Random mean (100 seeds)", color="#237f68")
    ax.set(xlabel="Maximum upload budget (% of original FLAC bytes)", ylabel="Expert-documented species retained (of 58)", xlim=(0, 100), ylim=(0, 60))
    ax.set_xticks([0, 10, 25, 50, 75, 100])
    ax.grid(alpha=0.24)
    ax.legend(loc="lower right", fontsize=8.2, frameon=True)
    ax.set_title("Central European Birds: species retained under equal byte caps", pad=12)
    fig.text(0.11, 0.01, "147 complete FLACs; 58 valid reference species. Offline selection; source: verified saved metrics.", fontsize=8, color="#555555")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    for suffix in ("png", "svg"):
        fig.savefig(RESULTS / f"ceb_budget_full.{suffix}", bbox_inches="tight")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 42)
    ax.set_xticks([0, 1, 2, 5, 10])
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2, fontsize=8.2, frameon=False)
    ax.set_title("Central European Birds: low-byte species retention", pad=12)
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    for suffix in ("png", "svg"):
        fig.savefig(RESULTS / f"ceb_budget_low.{suffix}", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
