"""Render field-soundscape paper figures solely from frozen, saved metric rows."""
from __future__ import annotations

from collections import defaultdict
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


BUDGETS = (0, 1, 2, 5, 10, 25, 50, 75, 100)
STYLES = {
    "predicted_species_coverage_per_byte": ("Predicted label coverage/byte", "#0868ac", 2.7),
    "smallest_first": ("Smallest first", "#d95f02", 2.3),
    "fides_inspired_confidence_novelty_per_byte": ("FIDES-inspired score/byte", "#7b3294", 1.7),
    "acoustic_facility_per_byte": ("Acoustic facility/byte", "#1b9e77", 1.7),
    "confidence_per_byte": ("Confidence/byte", "#7570b3", 1.4),
    "confidence_first": ("Confidence first", "#b15928", 1.2),
    "fifo_filename_artificial": ("Filename order", "#777777", 1.2),
}


def plot(rows, budgets, out, title, collection_label, species_denominator):
    by = defaultdict(list)
    for r in rows:
        by[(r["policy"], int(r["budget_percent"]))].append(r)
    metrics = (("named_species_coverage", f"Named expert species retained / {species_denominator}"),
               ("macro_species_file_retention", "Macro per-species file retention"))
    fig = plt.figure(figsize=(11.5, 5.2))
    grid = fig.add_gridspec(2, 2, height_ratios=[4, 1.15], hspace=.34, wspace=.18)
    axes = [fig.add_subplot(grid[0, 0]), fig.add_subplot(grid[0, 1])]
    legend_ax = fig.add_subplot(grid[1, :])
    legend_ax.axis("off")
    x = np.array(budgets)
    xpos = x if max(budgets) <= 10 else np.log1p(x)
    for ax, (field, ylabel) in zip(axes, metrics):
        random = [by[("random", b)] for b in budgets]
        if any(len(rr) != 100 for rr in random):
            raise ValueError("Expected 100 random seeds at every cap")
        arr = np.array([[float(r[field]) for r in rr] for rr in random])
        ax.fill_between(xpos, np.quantile(arr, .025, axis=1), np.quantile(arr, .975, axis=1),
                        color="#999999", alpha=.16, linewidth=0)
        ax.plot(xpos, arr.mean(axis=1), color="#555555", linewidth=1.8, linestyle="--", label="Random mean (100 seeds)")
        for policy, (label, color, width) in STYLES.items():
            selected = [by[(policy, b)] for b in budgets]
            if any(len(rr) != 1 for rr in selected):
                raise ValueError(f"Expected one run of {policy} per cap")
            ax.plot(xpos, [float(rr[0][field]) for rr in selected], marker="o", markersize=3,
                    linewidth=width, color=color, label=label)
        ax.set_ylabel(ylabel)
        ax.set_xlabel("Original FLAC byte cap (%)" + ("" if max(budgets) <= 10 else "; log(1 + cap) spacing"))
        ax.set_xticks(xpos, labels=budgets)
        ax.set_ylim(-.025, 1.025)
        ax.grid(axis="y", alpha=.2)
    handles, labels = axes[0].get_legend_handles_labels()
    legend_ax.legend(handles, labels, loc="upper center", ncol=4, fontsize=8,
                     frameon=False, bbox_to_anchor=(.5, 1.0))
    fig.suptitle(title, fontsize=12)
    legend_ax.text(.5, .05,
                   f"Fixed {collection_label} soundscape collection; random band is seed variability, not population uncertainty.",
                   transform=legend_ax.transAxes, ha="center", va="bottom", fontsize=8)
    fig.subplots_adjust(left=.08, right=.98, top=.86, bottom=.08)
    fig.savefig(out.with_suffix(".svg"), bbox_inches="tight")
    fig.savefig(out.with_suffix(".png"), dpi=220, bbox_inches="tight")
    plt.close(fig)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--metrics", type=Path, required=True)
    p.add_argument("--output-dir", type=Path, required=True)
    p.add_argument("--prefix", default="hsn")
    p.add_argument("--collection-label", default="100-file HSN")
    p.add_argument("--species-denominator", type=int, default=21)
    args = p.parse_args()
    with args.metrics.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 963 or {int(r["budget_percent"]) for r in rows} != set(BUDGETS):
        raise ValueError("Metrics do not match the frozen HSN protocol")
    if args.species_denominator <= 0:
        raise ValueError("Positive species denominator required")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    plot(rows, BUDGETS, args.output_dir / f"{args.prefix}_budget_full",
         "Expert bird-species breadth and file depth under identical FLAC byte caps",
         args.collection_label, args.species_denominator)
    plot(rows, BUDGETS[:5], args.output_dir / f"{args.prefix}_budget_low",
         "Tight byte caps: expert bird-species breadth and file depth",
         args.collection_label, args.species_denominator)


if __name__ == "__main__":
    main()
