#!/usr/bin/env python
"""Regenerate the FIDES local audio manifest and validation report.

Reads source files only. Writes dataset_manifest.csv and
DATASET_VALIDATION_REPORT.md to the selected output directory.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import statistics
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import soundfile as sf


FIELDS = [
    "filename", "xc_recording_id", "sha256", "file_size_bytes", "duration_seconds",
    "sample_rate_hz", "channels", "latitude", "longitude", "scientific_name", "common_name", "author",
    "license", "source_url", "metadata_match_count", "audio_readable", "validation_error",
]


def hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def norm(value: str | None) -> str:
    return (value or "").strip()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audio-dir", type=Path, required=True, help="Folder containing the supplied audio files")
    parser.add_argument("--metadata-csv", type=Path, required=True, help="BirdCLEF train_metadata.csv")
    parser.add_argument("--output-dir", type=Path, default=Path.cwd(), help="Directory for generated outputs")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    audio_dir = args.audio_dir.resolve()
    metadata_path = args.metadata_csv.resolve()
    output_dir = args.output_dir.resolve()
    audio_path_label = args.audio_dir.as_posix()
    metadata_path_label = args.metadata_csv.as_posix()
    output_dir.mkdir(parents=True, exist_ok=True)

    with metadata_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        metadata_rows = list(reader)
        metadata_fields = reader.fieldnames or []

    required_metadata_fields = {"filename", "latitude", "longitude", "scientific_name", "common_name", "author", "license", "url"}
    missing_columns = sorted(required_metadata_fields - set(metadata_fields))
    metadata_by_basename: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in metadata_rows:
        name = Path(norm(row.get("filename"))).name.lower()
        if name:
            metadata_by_basename[name].append(row)

    audio_files = sorted((p for p in audio_dir.iterdir() if p.is_file()), key=lambda p: p.name.lower())
    audio_files = [p for p in audio_files if p.suffix.lower() in {".ogg", ".oga", ".wav", ".mp3", ".m4a", ".flac", ".aac"}]
    rows: list[dict[str, object]] = []
    hash_to_names: dict[str, list[str]] = defaultdict(list)
    id_to_names: dict[str, list[str]] = defaultdict(list)
    scientific_counts: Counter[str] = Counter()
    common_by_scientific: dict[str, set[str]] = defaultdict(set)
    license_counts: Counter[str] = Counter()
    missing_value_counts: Counter[str] = Counter()
    decode_errors: list[tuple[str, str]] = []
    join_counts: Counter[int] = Counter()

    for path in audio_files:
        match = re.search(r"(XC\d+)", path.stem, flags=re.IGNORECASE)
        xc_id = match.group(1).upper() if match else ""
        candidates = metadata_by_basename.get(path.name.lower(), [])
        if not candidates and xc_id:
            candidates = [r for key, group in metadata_by_basename.items() if xc_id.lower() in key for r in group]
        metadata = candidates[0] if len(candidates) == 1 else {}
        row: dict[str, object] = {field: "" for field in FIELDS}
        row.update({"filename": path.name, "xc_recording_id": xc_id, "metadata_match_count": len(candidates)})
        row["file_size_bytes"] = path.stat().st_size
        try:
            row["sha256"] = hash_file(path)
            info = sf.info(str(path))
            # Iterate through the entire recording so codec/read errors after the header are detected.
            frame_count = 0
            with sf.SoundFile(str(path), mode="r") as audio:
                while True:
                    block = audio.read(262_144, dtype="float32", always_2d=True)
                    if len(block) == 0:
                        break
                    frame_count += len(block)
            if frame_count != info.frames:
                raise RuntimeError(f"decoded frame count {frame_count} differs from header frame count {info.frames}")
            row["duration_seconds"] = f"{frame_count / info.samplerate:.9f}" if info.samplerate else ""
            row["sample_rate_hz"] = info.samplerate
            row["channels"] = info.channels
            row["audio_readable"] = "true"
        except Exception as exc:  # preserve failed files as manifest rows
            message = f"{type(exc).__name__}: {exc}"
            row["validation_error"] = message
            row["audio_readable"] = "false"
            decode_errors.append((path.name, message))
        if len(candidates) == 1:
            join_counts[1] += 1
            for key, output in (("latitude", "latitude"), ("longitude", "longitude"),
                                ("scientific_name", "scientific_name"), ("common_name", "common_name"),
                                ("author", "author"), ("license", "license"), ("url", "source_url")):
                value = norm(metadata.get(key))
                row[output] = value
                if not value:
                    missing_value_counts[output] += 1
            scientific = norm(metadata.get("scientific_name"))
            common = norm(metadata.get("common_name"))
            license_value = norm(metadata.get("license"))
            if scientific:
                scientific_counts[scientific] += 1
                if common:
                    common_by_scientific[scientific].add(common)
            if license_value:
                license_counts[license_value] += 1
        else:
            join_counts[len(candidates)] += 1
            row["validation_error"] = (str(row["validation_error"]) + "; " if row["validation_error"] else "") + (
                "metadata row not found" if not candidates else f"ambiguous metadata join: {len(candidates)} rows"
            )
        if row["sha256"]:
            hash_to_names[str(row["sha256"])].append(path.name)
        if xc_id:
            id_to_names[xc_id].append(path.name)
        rows.append(row)

    manifest_path = output_dir / "dataset_manifest.csv"
    with manifest_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    manifest_sha256 = hash_file(manifest_path)

    duplicate_hashes = {h: names for h, names in hash_to_names.items() if len(names) > 1}
    duplicate_ids = {i: names for i, names in id_to_names.items() if len(names) > 1}
    common_name_inconsistency = {s: sorted(names) for s, names in common_by_scientific.items() if len(names) > 1}
    missing_coordinates = [
        f"{row['filename']} ({row['xc_recording_id']}): {','.join(k for k in ('latitude', 'longitude') if row[k] == '')}"
        for row in rows if row["latitude"] == "" or row["longitude"] == ""
    ]
    audio_ok = sum(row["audio_readable"] == "true" for row in rows)
    ids_missing = sum(not row["xc_recording_id"] for row in rows)
    metadata_joined = sum(row["metadata_match_count"] == 1 for row in rows)
    durations = [float(row["duration_seconds"]) for row in rows if row["duration_seconds"] != ""]
    file_sizes = [int(row["file_size_bytes"]) for row in rows if row["file_size_bytes"] != ""]
    sample_rates = Counter(str(row["sample_rate_hz"]) for row in rows if row["sample_rate_hz"] != "")
    channel_counts = Counter(str(row["channels"]) for row in rows if row["channels"] != "")
    report_lines = [
        "# FIDES dataset validation report", "",
        f"Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}",
        f"Audio directory: `{audio_path_label}`", f"Metadata file: `{metadata_path_label}`", "",
        f"Manifest SHA-256: `{manifest_sha256}`", "",
        "## Denominator and file handling", "",
        f"- Audio files found with supported audio extensions: **{len(audio_files)}**.",
        f"- Manifest rows: **{len(rows)}** (one per included audio file).",
        f"- Excluded audio files: **0**; failed or ambiguous records remain in the manifest.",
        f"- Fully decoded/readable: **{audio_ok}/{len(rows)}**.",
        f"- Unique XC IDs extracted: **{len(id_to_names)}**; files without an XC ID: **{ids_missing}**.",
        f"- Unique audio filenames: **{len({str(row['filename']).lower() for row in rows})}/{len(rows)}**.",
        f"- Unique metadata joins: **{metadata_joined}/{len(rows)}**.",
        f"- Duration seconds (min / median / max / total): **{min(durations):.6f} / {statistics.median(durations):.6f} / {max(durations):.6f} / {sum(durations):.6f}**.",
        f"- File bytes (min / median / max / total): **{min(file_sizes)} / {statistics.median(file_sizes):.1f} / {max(file_sizes)} / {sum(file_sizes)}**.",
        f"- Sample-rate counts (Hz): `{dict(sample_rates)}`; channel counts: `{dict(channel_counts)}`.",
        "",
        "## Integrity, IDs, and metadata", "",
        f"- Duplicate SHA-256 groups: **{len(duplicate_hashes)}**.",
        f"- Duplicate XC ID groups: **{len(duplicate_ids)}**.",
        f"- Required metadata columns missing from CSV: `{', '.join(missing_columns) if missing_columns else 'none'}`.",
        f"- Missing values among uniquely joined rows: `{dict(missing_value_counts)}`.",
        "- Latitude/longitude are retained verbatim from metadata; blanks remain blank and are counted above.",
        f"- Records with missing coordinates: `{missing_coordinates}`.",
        f"- License values/counts: `{dict(license_counts)}`.",
        f"- Scientific-name label counts: `{dict(sorted(scientific_counts.items()))}`.",
        f"- Scientific names with multiple common-name strings: `{common_name_inconsistency}`.",
        "",
        "## Failures and warnings", "",
        f"- Metadata join-count distribution: `{dict(join_counts)}` (key is number of matching metadata rows).",
        f"- Audio decode errors: `{decode_errors}`.",
        f"- Duplicate hash details: `{duplicate_hashes}`.",
        f"- Duplicate XC ID details: `{duplicate_ids}`.",
        "",
        "## Reproduction", "",
        "Run from the project root with the validated environment:", "",
        "```powershell",
        f"python validate_dataset.py --audio-dir \"{audio_path_label}\" --metadata-csv \"{metadata_path_label}\" --output-dir .",
        "```", "",
        "The script reads source audio and CSV only. It writes this report and `dataset_manifest.csv`; it does not modify source files.",
    ]
    report_path = output_dir / "DATASET_VALIDATION_REPORT.md"
    report_path.write_text("\n".join(report_lines) + "\n", encoding="utf-8")
    print(f"Manifest: {manifest_path}")
    print(f"Report: {report_path}")
    print(f"Files={len(rows)} readable={audio_ok} uniquely_joined={metadata_joined} duplicate_hash_groups={len(duplicate_hashes)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
