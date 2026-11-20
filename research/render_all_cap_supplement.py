"""Generate a compact all-cap field-results supplement from verified metrics."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CAPS = (0, 1, 2, 5, 10, 25, 50, 75, 100)
POOLS = (
    ("High Sierras", "hsn_external_v1", "", "FLAC", 100, 21),
    ("Central European Birds", "ceb_external_v1", "", "FLAC", 147, 58),
    ("WABAD 2024, both sites", "wabad2024_external_v1", "ALL60", "WAV", 60, 33),
    ("WABAD 2024, DEVA", "wabad2024_external_v1", "DEVA30", "WAV", 30, 19),
    ("WABAD 2024, PGF", "wabad2024_external_v1", "PGF30", "WAV", 30, 26),
)
POLICIES = (
    ("predicted_species_coverage_per_byte", "Coverage"),
    ("confidence_first", "Confidence"),
    ("confidence_per_byte", "Conf./byte"),
    ("fides_inspired_confidence_novelty_per_byte", "AFC"),
    ("acoustic_facility_per_byte", "Acoustic"),
    ("smallest_first", "Smallest"),
    ("fifo_filename_artificial", "Filename"),
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    sources = {}
    for _, folder, _, _, _, _ in POOLS:
        if folder in sources:
            continue
        result_dir = ROOT / "results" / folder
        metrics_path = result_dir / "metrics.csv"
        verification = json.loads((result_dir / "verification.json").read_text(encoding="utf-8"))
        if verification["status"] != "passed" or verification["metrics_sha256"] != sha(metrics_path):
            raise AssertionError(f"Unverified field metrics: {folder}")
        with metrics_path.open(encoding="utf-8-sig", newline="") as stream:
            sources[folder] = (list(csv.DictReader(stream)), sha(metrics_path))
    lines = ["# FIDES field selection: all prespecified byte caps",
             "", "Generated directly from independently verified saved `metrics.csv` tables by "
             "`research/render_all_cap_supplement.py`. No value in these tables was copied from slides. "
             "Each pool has its own file, original-byte and expert-species denominator. "
             "The WABAD site rows are secondary and must not be added to the combined row.", "",
             "Each policy cell is the number of distinct expert-documented species retained. "
             "The random column is the mean of 100 fixed random orders on the same candidate files; "
             "it is not a population confidence interval. Exact selected bytes and file IDs for **every** "
             "policy, seed and cap remain in that pool's saved `metrics.csv` and `selections.csv`.", ""]
    for title, folder, pool, encoding, count, denominator in POOLS:
        source, _ = sources[folder]
        subset = [r for r in source if not pool or r["pool"] == pool]
        lookup = {(r["policy"], int(r["budget_percent"]), int(r["seed"])): r
                  for r in subset}
        if len(subset) != 963 or len(lookup) != 963:
            raise AssertionError(f"Incomplete policy grid: {title}")
        total = int(lookup["confidence_first", 100, 0]["candidate_bytes"])
        lines.extend([f"## {title}", "",
                      f"{count} complete original {encoding} files; {total:,} original {encoding} bytes; "
                      f"{denominator} expert-documented species.", "",
                      "| Cap % | Cap bytes | Coverage | Coverage files | Coverage actual bytes | "
                      "Confidence | Conf./byte | AFC | Acoustic | Smallest | Filename | Random mean |",
                      "|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"])
        for cap in CAPS:
            values = [lookup[policy, cap, 0] for policy, _ in POLICIES]
            if (any(int(v["named_species_denominator"]) != denominator for v in values)
                    or any(int(v["budget_bytes"]) != total * cap // 100 for v in values)):
                raise AssertionError(f"Denominator or byte cap differs: {title}/{cap}")
            random = [lookup["random", cap, seed] for seed in range(100)]
            random_mean = sum(int(r["named_species_represented"]) for r in random) / 100
            coverage = values[0]
            numbers = [str(int(v["named_species_represented"])) for v in values]
            lines.append("| " + " | ".join((str(cap), f"{total * cap // 100:,}", numbers[0],
                                             coverage["selected_files"],
                                             f'{int(coverage["selected_bytes"]):,}',
                                             *numbers[1:], f"{random_mean:.2f}")) + " |")
        lines.append("")
    lines.extend(["## Interpretation and source-to-figure map", "",
                  "- High Sierras: `results/hsn_external_v1/metrics.csv` → "
                  "`research/render_hsn_figures.py` → `results/hsn_external_v1/hsn_budget_low.png`.",
                  "- CEB: `results/ceb_external_v1/metrics.csv` → "
                  "`research/render_ceb_paper_figure.py` → `results/ceb_external_v1/ceb_budget_low.png`.",
                  "- WABAD combined and separate sites: `results/wabad2024_external_v1/metrics.csv` → "
                  "`research/render_wabad_paper_figure.py` → "
                  "`results/wabad2024_external_v1/wabad_budget_low.png`.",
                  "", "All source figures have full-cap counterparts in their result folders. "
                  "The 0–100% cap is a ceiling, not always actual byte utilization. "
                  "WABAD WAVs have identical costs; its smallest-first ordering resolves ties by site-prefixed filename. "
                  "The three source collections use different audio encodings and expert reference schemes, "
                  "so do not pool their byte or species denominators.", "",
                  "## Verified metric hashes", ""])
    for folder, (_, digest) in sources.items():
        lines.append(f"- `{folder}/metrics.csv`: SHA-256 `{digest}`; corresponding `verification.json` passed.")
    output = ROOT / "paper/ALL_CAP_RESULTS_V1.md"
    with output.open("w", encoding="utf-8", newline="") as stream:
        stream.write("\n".join(lines) + "\n")
    print("Wrote five verified nine-cap field-result tables to", output)


if __name__ == "__main__":
    main()
