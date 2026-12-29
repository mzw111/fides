"""Render fixed-policy retention curves from five verified pools, four sources."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["svg.hashsalt"] = "fides-five-field-v1"
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "paper/figures"
CAPS = (0, 1, 2, 5, 10, 25, 50, 75, 100)
FUSION = ROOT / "results/fides_strc_afc_fusion_v1"
FOLLOWUP = ROOT / "results/wabad2023_fusion_v1"
A2O = ROOT / "results/a2o_fusion_v1"
PANELS = (
    ("High Sierras", "100 FLAC · 21 species", "HSN", ROOT / "results/hsn_external_v1", None),
    ("CEB test", "147 FLAC · 58 species", "CEB", ROOT / "results/ceb_external_v1", None),
    ("WABAD 2024", "60 WAV · 33 species", "WABAD2024", ROOT / "results/wabad2024_external_v1", "ALL60"),
    ("WABAD new sites", "180 WAV · 60 species", "WABAD2023", FOLLOWUP, "ALL180"),
    ("A2O independent source", "156 FLAC · 157 species", "A2O", A2O, "ALL156"),
)
POLICIES = (
    ("fides_hybrid_semantic_acoustic_50_50_per_byte", "Fixed hybrid AFC", "#16366e", "o", "-"),
    ("predicted_species_coverage_per_byte", "Predicted coverage", "#087f69", "s", "-"),
    ("acoustic_facility_per_byte", "Acoustic facility", "#b66117", "^", "-"),
    ("confidence_first", "Confidence first", "#814ca3", "D", "-"),
    ("smallest_first", "Smallest first", "#777777", "x", "-"),
)
SITE = ("site_proportional_hybrid_50_50_per_byte", "Site proportional AFC", "#b72f5e", "v", "--")


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def table(directory: Path) -> list[dict[str, str]]:
    check = json.loads((directory / "verification.json").read_text(encoding="utf-8"))
    if check["status"] != "passed" or check["metrics_sha256"] != sha(directory / "metrics.csv"):
        raise RuntimeError(f"Unverified source table: {directory}")
    with (directory / "metrics.csv").open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def curve(rows: list[dict[str, str]], policy: str, pool: str | None = None,
          cohort: str | None = None) -> list[float]:
    selected = [r for r in rows if r["policy"] == policy and
                (pool is None or r.get("pool") == pool) and
                (cohort is None or r.get("cohort") == cohort) and
                (not r.get("seed") or r["seed"] == "0")]
    selected.sort(key=lambda r: int(r["budget_percent"]))
    if [int(r["budget_percent"]) for r in selected] != list(CAPS):
        raise RuntimeError(f"Incomplete cap curve: {policy}/{pool}/{cohort}")
    return [int(r["named_species_represented"]) / int(r["named_species_denominator"])
            for r in selected]


def main() -> None:
    old_fusion, new, a2o = table(FUSION), table(FOLLOWUP), table(A2O)
    fig, axes = plt.subplots(2, 3, figsize=(15.2, 8.2), sharey=True, layout="constrained")
    panels = axes.flat
    inputs = {"exploratory_fusion_metrics_sha256": sha(FUSION / "metrics.csv"),
              "new_site_metrics_sha256": sha(FOLLOWUP / "metrics.csv"),
              "a2o_metrics_sha256": sha(A2O / "metrics.csv")}
    for ax, (name, count, cohort, baseline_dir, pool) in zip(panels, PANELS):
        baseline = new if cohort == "WABAD2023" else a2o if cohort == "A2O" else table(baseline_dir)
        inputs[cohort + "_baseline_sha256"] = sha(baseline_dir / "metrics.csv")
        extra = (SITE,) if cohort in {"WABAD2023", "A2O"} else ()
        for policy, label, color, marker, line in (*POLICIES, *extra):
            source = (new if cohort == "WABAD2023" else a2o if cohort == "A2O"
                      else old_fusion if policy.startswith("fides_hybrid_") else baseline)
            y = curve(source, policy, pool=pool if cohort.startswith("WABAD") or cohort == "A2O" else None,
                      cohort=cohort if source is old_fusion else None)
            ax.plot(range(len(CAPS)), y, label=label, color=color, marker=marker,
                    linewidth=1.6, markersize=4, linestyle=line)
        ax.set_title(f"{name}\n{count}", fontsize=10.5)
        ax.set_xticks(range(len(CAPS)), [str(c) for c in CAPS], fontsize=8)
        ax.set_xlabel("Original-byte cap (%)")
        ax.grid(axis="y", alpha=0.2)
        ax.set_ylim(0, 1.03)
    axes[1, 2].axis("off")
    axes[0, 0].set_ylabel("Documented species retained (fraction)")
    axes[1, 0].set_ylabel("Documented species retained (fraction)")
    handles, labels = axes[1, 1].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncol=3, fontsize=8)
    fig.suptitle("FIDES upload selection at matched within-pool original-byte caps", fontsize=12)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    png = OUTPUT / "fides_five_field_curves_v1.png"
    svg = OUTPUT / "fides_five_field_curves_v1.svg"
    fig.savefig(png, dpi=190)
    fig.savefig(svg, metadata={"Date": "2026-11-25"})
    plt.close(fig)
    record = {"status": "derived_from_independently_verified_tables", "sources": inputs,
              "script_sha256": sha(Path(__file__)), "png_sha256": sha(png),
              "svg_sha256": sha(svg),
              "interpretation": "Five pools from four source collections; WABAD new sites remain within WABAD."}
    (OUTPUT / "fides_five_field_curves_v1_provenance.json").write_text(
        json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(record, indent=2))


if __name__ == "__main__":
    main()
