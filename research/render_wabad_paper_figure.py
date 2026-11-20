"""Render WABAD field curves from independently verified saved metrics only."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results/wabad2024_external_v1"
POOLS = (("ALL60", "Both sites (33 species)"),
         ("DEVA30", "DEVA (19 species)"),
         ("PGF30", "PGF (26 species)"))
SERIES = (("predicted_species_coverage_per_byte", "Predicted-label coverage", "#235789"),
          ("confidence_first", "Confidence first", "#c45911"),
          ("acoustic_facility_per_byte", "Acoustic facility", "#8a4f9e"),
          ("smallest_first", "Smallest first (filename ties)", "#6d6d6d"))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    verify = json.loads((RESULTS / "verification.json").read_text(encoding="utf-8"))
    if verify["status"] != "passed" or verify["metrics_sha256"] != sha(RESULTS / "metrics.csv"):
        raise ValueError("WABAD saved metrics lack a matching independent verification")
    with (RESULTS / "metrics.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) != 2889:
        raise ValueError("Incomplete WABAD metric grid")
    for suffix, caps in (("low", (0, 1, 2, 5, 10, 25)),
                         ("full", (0, 1, 2, 5, 10, 25, 50, 75, 100))):
        fig, axes = plt.subplots(1, 3, figsize=(13.8, 4.6), dpi=180,
                                 sharey=True, constrained_layout=True)
        for ax, (pool, title) in zip(axes, POOLS):
            for policy, label, color in SERIES:
                match = [r for r in rows if r["pool"] == pool and r["policy"] == policy]
                by_cap = {int(r["budget_percent"]): r for r in match}
                if len(match) != 9 or set(by_cap) != {0, 1, 2, 5, 10, 25, 50, 75, 100}:
                    raise ValueError(f"Missing deterministic WABAD curve: {pool}, {policy}")
                y = [100 * int(by_cap[cap]["named_species_represented"])
                     / int(by_cap[cap]["named_species_denominator"]) for cap in caps]
                ax.plot(caps, y, marker="o", linewidth=1.8, markersize=3.8,
                        color=color, label=label)
            means = []
            for cap in caps:
                random_rows = [r for r in rows if r["pool"] == pool and r["policy"] == "random"
                               and int(r["budget_percent"]) == cap]
                if len(random_rows) != 100:
                    raise ValueError(f"Missing WABAD random seeds: {pool}, {cap}")
                denominator = int(random_rows[0]["named_species_denominator"])
                means.append(100 * sum(int(r["named_species_represented"]) for r in random_rows)
                             / (100 * denominator))
            ax.plot(caps, means, marker="o", linestyle="--", linewidth=1.6,
                    markersize=3.4, color="#237f68", label="Random mean (100 orders)")
            ax.set_title(title)
            ax.set_xticks(caps if suffix == "low" else (0, 10, 25, 50, 75, 100))
            ax.set_xlim(0, 25 if suffix == "low" else 100)
            ax.set_ylim(0, 105)
            ax.grid(alpha=0.22)
            ax.set_xlabel("WAV byte cap (%)")
        axes[0].set_ylabel("Documented species retained (%)")
        handles, labels = axes[0].get_legend_handles_labels()
        fig.legend(handles, labels, loc="outside lower center", ncol=3,
                   fontsize=8.4, frameon=False)
        fig.suptitle("WABAD 2024: equal-cost whole-WAV selection at two sites", fontsize=13)
        for ext in ("png", "svg"):
            fig.savefig(RESULTS / f"wabad_budget_{suffix}.{ext}", bbox_inches="tight")
        plt.close(fig)
    print("Rendered WABAD low- and full-cap field figures from verified metrics")


if __name__ == "__main__":
    main()
