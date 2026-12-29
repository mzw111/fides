"""Plot A2O results and random percentile ranges from reproduce.py output."""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--metrics", type=Path, required=True)
parser.add_argument("--output", type=Path, required=True)
args = parser.parse_args()
with args.metrics.open(encoding="utf-8", newline="") as f:
    rows = [r for r in csv.DictReader(f) if r["pool"] == "a2o"]

policies = ("hybrid", "predicted", "acoustic", "confidence", "smallest", "random_mean")
labels = ("Hybrid", "Predicted", "Acoustic", "Confidence", "Smallest", "Random")
fig, axes = plt.subplots(2, 1, figsize=(3.5, 3.65), sharex=True)
for ax, cap in zip(axes, (5, 10)):
    selected = [next(r for r in rows if r["cap"] == str(cap) and r["policy"] == p)
                for p in policies]
    values = [float(r["species"]) for r in selected]
    ax.barh(range(6), values, color=["#355caa", "#4284b5", "#559b70",
                                    "#d38b42", "#8393a5", "#666666"], height=.62)
    random = selected[-1]
    ax.errorbar(values[-1], 5, xerr=[[values[-1]-float(random["p2_5"])],
                                    [float(random["p97_5"])-values[-1]]],
                fmt="none", ecolor="black", capsize=3, linewidth=1)
    ax.set_yticks(range(6), labels)
    ax.invert_yaxis()
    ax.set_title(f"{cap}% byte cap", loc="left", fontsize=10, fontweight="bold")
    ax.grid(axis="x", alpha=.2)
    ax.set_axisbelow(True)
    ax.tick_params(labelsize=8)
    for i, value in enumerate(values[:-1]):
        ax.text(value+1, i, f"{value:g}", va="center", fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
axes[-1].set_xlabel("Expert species retained (of 157)", fontsize=9)
axes[-1].set_xlim(0, 95)
fig.tight_layout(pad=.7)
fig.savefig(args.output, dpi=300, bbox_inches="tight")
