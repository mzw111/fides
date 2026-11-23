"""Resolve preliminary 60-second box flags against actual decoded WAV bounds.

Does not inspect or emit source species identities or policy/model outcomes.
"""

from __future__ import annotations

from collections import Counter
import csv
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "dataset/external_wabad_v4/reference/Pooled annotations.csv"
TARGET = ROOT / "dataset/external_wabad2023_v1"
SITES = {"DUNAS", "GLEN", "SCHF"}


def sha(path: Path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def main():
    with (TARGET / "manifest.csv").open(encoding="utf-8-sig", newline="") as stream:
        manifest = {r["filename"]: r for r in csv.DictReader(stream)}
    if len(manifest) != 180:
        raise AssertionError("Frozen 180-file manifest changed")
    with SOURCE.open(encoding="latin1", newline="") as stream:
        source = [r for r in csv.DictReader(stream) if r["Site"] in SITES]
    if len(source) != 3355:
        raise AssertionError("Frozen source row count changed")
    counts = Counter()
    exceptions = []
    for row_number, row in enumerate(source, 1):
        name = row["Recording"]
        if name not in manifest or manifest[name]["site_id"] != row["Site"]:
            raise AssertionError("Reference file/site join failed")
        start, end = float(row["Begin_Time_(s)"]), float(row["End_Time_(s)"])
        low, high = float(row["Low_Freq_(Hz)"]), float(row["High_Freq_(Hz)"])
        duration = float(manifest[name]["duration_seconds"])
        nyquist = int(manifest[name]["sample_rate_hz"]) / 2
        if not 0 <= start < end:
            category = "excluded_zero_or_negative_time_width"
        elif not 0 <= low < high:
            category = "excluded_zero_or_negative_frequency_width"
        elif end > duration + 1e-6 or high > nyquist + 1e-6:
            category = "stop_outside_decoded_audio_or_nyquist"
        elif end > 60 + 1e-6:
            category = "valid_beyond_nominal_60_within_decoded_audio"
        else:
            category = "valid_inside_nominal_60"
        counts[(row["Site"], category)] += 1
        if category != "valid_inside_nominal_60":
            exceptions.append({"site": row["Site"], "recording": name,
                               "filtered_source_row": row_number, "category": category,
                               "start_seconds": row["Begin_Time_(s)"],
                               "end_seconds": row["End_Time_(s)"],
                               "decoded_duration_seconds": manifest[name]["duration_seconds"],
                               "low_hz": row["Low_Freq_(Hz)"], "high_hz": row["High_Freq_(Hz)"],
                               "decoded_nyquist_hz": nyquist})
    expected = {
        ("DUNAS", "valid_inside_nominal_60"): 1717,
        ("DUNAS", "excluded_zero_or_negative_frequency_width"): 1,
        ("GLEN", "valid_inside_nominal_60"): 735,
        ("GLEN", "valid_beyond_nominal_60_within_decoded_audio"): 18,
        ("SCHF", "valid_inside_nominal_60"): 883,
        ("SCHF", "excluded_zero_or_negative_time_width"): 1,
    }
    if counts != Counter(expected) or len(exceptions) != 20:
        raise AssertionError(f"Decoded-duration categories differ: {counts}")
    ledger_path = TARGET / "reference_geometry_decoded_duration_v2.csv"
    with ledger_path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(exceptions[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(exceptions)
    report = {"status": "pre_model_outcome_decoded_geometry_correction",
              "reference_csv_sha256": sha(SOURCE),
              "source_manifest_sha256": sha(TARGET / "manifest.csv"),
              "ledger_sha256": sha(ledger_path),
              "source_rows": len(source), "primary_valid_boxes": 3353,
              "primary_excluded_zero_area_boxes": 2,
              "valid_beyond_nominal_60_inside_decoded_wav": 18,
              "audio_files_retained": 180,
              "per_site_category_counts": [
                  {"site": site, "category": category, "rows": count}
                  for (site, category), count in sorted(counts.items())],
              "note": "Original 20-row nominal-60 ledger is preserved; 18 entries are valid in decoded audio."}
    path = TARGET / "reference_geometry_decoded_duration_v2.json"
    path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
