"""Render a paper-ready figure solely from the saved combined summary table."""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt


STYLES = {
    "smallest_first": ("#b85f19", "Smallest first", "-"),
    "random": ("#777777", "Random order (100 seeds)", "--"),
    "acoustic_facility_per_byte": ("#1f77b4", "Acoustic facility / byte", "-"),
    "confidence_first": ("#9467bd", "BirdNET confidence", "-"),
    "confidence_per_byte": ("#d62728", "BirdNET confidence / byte", "-"),
    "predicted_species_coverage_per_byte": ("#2ca02c", "Predicted-label coverage / byte", "-"),
    "fides_inspired_confidence_novelty_per_byte": ("#17becf", "FIDES-inspired confidence + novelty / byte", "-"),
}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--summary", type=Path, required=True)
    p.add_argument("--output-prefix", type=Path, required=True)
    p.add_argument("--title", required=True)
    args = p.parse_args()
    with args.summary.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if not rows:
        raise ValueError("Empty summary")
    fig, axes = plt.subplots(1, 2, figsize=(13, 6.3), sharex=True)
    endpoints = (("species_coverage", "Primary-label coverage"),
                 ("macro_species_recording_retention", "Macro recording retention"))
    for ax, (metric, label) in zip(axes, endpoints):
        for policy, (color, display, linestyle) in STYLES.items():
            group = sorted((r for r in rows if r["policy"] == policy),
                           key=lambda r: int(r["budget_percent"]))
            if len(group) != 9:
                raise ValueError(f"Expected nine caps for {policy}")
            x = [100 * float(r["selected_byte_fraction_mean"]) for r in group]
            y = [100 * float(r[metric + "_mean"]) for r in group]
            ax.plot(x, y, color=color, linestyle=linestyle, marker="o", markersize=3,
                    linewidth=1.7, label=display)
            if policy == "random":
                low = [100 * float(r[metric + "_p025"]) for r in group]
                high = [100 * float(r[metric + "_p975"]) for r in group]
                ax.fill_between(x, low, high, color=color, alpha=0.12, linewidth=0)
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 102)
        ax.set_xticks([0, 25, 50, 75, 100])
        ax.set_yticks([0, 25, 50, 75, 100])
        ax.grid(True, color="#dddddd", linewidth=0.5)
        ax.set_xlabel("Actual transmitted OGG bytes (% of full collection)")
        ax.set_ylabel(label + " (%)")
    fig.suptitle(args.title)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(0.5, 0.055),
               ncol=2, frameon=False, fontsize=9)
    fig.text(0.5, 0.015, "Random shading: 2.5–97.5% across order seeds, not a population confidence interval.",
             ha="center", fontsize=8)
    fig.tight_layout(rect=(0, 0.28, 1, 0.93))
    args.output_prefix.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.output_prefix.with_suffix(".png"), dpi=300, bbox_inches="tight")
    fig.savefig(args.output_prefix.with_suffix(".pdf"), bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
