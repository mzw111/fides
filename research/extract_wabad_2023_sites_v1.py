"""Validate the prospectively frozen WABAD 2023 WAV cohort without using labels.

Annotation fields are checked for join and geometric validity. Species identities
and outcomes are reserved for the evaluation after policy selections are saved.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import soundfile as sf

from extract_wabad_2024 import hash_file, read_csv


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "dataset/external_wabad_v4/reference"
TARGET = ROOT / "dataset/external_wabad2023_v1"
SITES = ("DUNAS", "GLEN", "SCHF")
ROWS = {"DUNAS": 1718, "GLEN": 753, "SCHF": 884}


def main() -> None:
    checks_path = TARGET / "archives/archive_checksums.json"
    checks = {row["site"]: row for row in json.loads(checks_path.read_text())["archives"]}
    if set(checks) != set(SITES):
        raise AssertionError("Archive set differs from frozen three-site protocol")
    for site in SITES:
        path = TARGET / "archives" / f"{site}.zip"
        md5, sha = hash_file(path)
        if (md5 != checks[site]["published_md5"] or sha != checks[site]["sha256"]
                or path.stat().st_size != checks[site]["bytes"]):
            raise AssertionError(f"Archive integrity failed: {site}")
    metadata = {r["Site ID"]: r for r in read_csv(SOURCE / "Metadata.csv") if r["Site ID"] in SITES}
    if (set(metadata) != set(SITES) or any(r["Recording date"] != "2023" or
            r["Minutes Annotated"] != "60" for r in metadata.values())):
        raise AssertionError("Frozen metadata cohort changed")
    reference = defaultdict(list)
    for row in read_csv(SOURCE / "Pooled annotations.csv"):
        if row["Site"] in SITES:
            reference[row["Recording"]].append(row)
    counts = Counter(name.split("_")[0] for name in reference)
    if counts != Counter({site: 60 for site in SITES}):
        raise AssertionError(f"Expected 60 referenced WAVs per site, got {counts}")
    if {site: sum(map(len, (rows for name, rows in reference.items() if name.startswith(site + "_"))))
            for site in SITES} != ROWS:
        raise AssertionError("Frozen source annotation row counts changed")
    anomalies = []
    valid_reference = defaultdict(list)
    for name, rows in reference.items():
        for row_number, row in enumerate(rows, 1):
            start, end = float(row["Begin_Time_(s)"]), float(row["End_Time_(s)"])
            low, high = float(row["Low_Freq_(Hz)"]), float(row["High_Freq_(Hz)"])
            if row["Recording"] != name or row["Site"] != name.split("_")[0] or not row["Species"].strip():
                raise AssertionError(f"Invalid reference annotation join/empty species: {name}")
            if not 0 <= start < end:
                category = "zero_or_negative_time_width"
            elif end > 60 + 1e-6:
                category = "end_beyond_nominal_60s"
            elif not 0 <= low < high:
                category = "zero_or_negative_frequency_width"
            else:
                valid_reference[name].append(row)
                continue
            anomalies.append({"site": row["Site"], "recording": name,
                              "row_within_recording": row_number, "category": category,
                              "start_seconds": row["Begin_Time_(s)"],
                              "end_seconds": row["End_Time_(s)"],
                              "low_hz": row["Low_Freq_(Hz)"], "high_hz": row["High_Freq_(Hz)"]})
    if Counter((x["site"], x["category"]) for x in anomalies) != Counter({
            ("DUNAS", "zero_or_negative_frequency_width"): 1,
            ("SCHF", "zero_or_negative_time_width"): 1,
            ("GLEN", "end_beyond_nominal_60s"): 18}):
        raise AssertionError("Pre-inference frozen anomaly categories changed")
    members = {}
    non_audio = []
    for site in SITES:
        with zipfile.ZipFile(TARGET / "archives" / f"{site}.zip") as archive:
            for info in archive.infolist():
                if info.is_dir():
                    continue
                if not info.filename.lower().endswith(".wav"):
                    non_audio.append({"site": site, "member": info.filename})
                    continue
                name = Path(info.filename).name
                if name in members or not name.startswith(site + "_"):
                    raise AssertionError(f"Unexpected or repeated WAV: {name}")
                members[name] = (site, info.filename, info.file_size, info.CRC)
    if set(members) != set(reference):
        raise AssertionError(f"Audio/reference mismatch: missing={sorted(set(reference)-set(members))[:5]}, extra={sorted(set(members)-set(reference))[:5]}")

    audio_dir = TARGET / "audio"
    if audio_dir.exists() and any(audio_dir.iterdir()):
        raise FileExistsError("Refusing to overwrite extracted audio")
    audio_dir.mkdir(parents=True, exist_ok=True)
    manifest = []
    for site in SITES:
        with zipfile.ZipFile(TARGET / "archives" / f"{site}.zip") as archive:
            for name in sorted(n for n in reference if members[n][0] == site):
                _, member, size, crc = members[name]
                target = audio_dir / name
                digest = hashlib.sha256()
                written = 0
                with archive.open(member) as source, target.open("xb") as sink:
                    for block in iter(lambda: source.read(4 * 1024 * 1024), b""):
                        sink.write(block)
                        digest.update(block)
                        written += len(block)
                if written != size or target.stat().st_size != size:
                    raise AssertionError(f"Member size mismatch: {name}")
                with sf.SoundFile(target) as audio:
                    rate, channels, frames = audio.samplerate, audio.channels, audio.frames
                    observed = 0
                    for block in audio.blocks(blocksize=65536, dtype="float32", always_2d=True):
                        if not np.isfinite(block).all():
                            raise AssertionError(f"Nonfinite decoded samples: {name}")
                        observed += len(block)
                if observed != frames or frames <= 0:
                    raise AssertionError(f"Incomplete decode: {name}")
                for row in valid_reference[name]:
                    if (float(row["End_Time_(s)"]) > frames / rate + 1e-6 or
                            float(row["High_Freq_(Hz)"]) > rate / 2 + 1e-6):
                        raise AssertionError(f"Annotation outside file: {name}")
                manifest.append({"filename": name, "recording_id": Path(name).stem,
                                 "xc_recording_id": "", "site_id": site,
                                 "source_archive_member": member, "archive_sha256": checks[site]["sha256"],
                                 "source_zip_crc32": f"{crc:08x}", "file_size_bytes": size,
                                 "sha256": digest.hexdigest(), "duration_seconds": f"{frames/rate:.9f}",
                                 "sample_rate_hz": rate, "channels": channels, "frames": frames,
                                 "annotation_rows": len(reference[name]),
                                 "valid_annotation_rows": len(valid_reference[name]),
                                 "excluded_invalid_annotation_rows": len(reference[name]) - len(valid_reference[name]),
                                 "source_url": "https://zenodo.org/records/20513304",
                                 "source_license": "CC BY-NC 4.0", "full_decode_passed": True})
                if len(manifest) % 10 == 0:
                    print(f"Validated {len(manifest)}/180 WAVs", flush=True)
    if len(manifest) != 180:
        raise AssertionError("Incomplete three-site extraction")
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=list(manifest[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(sorted(manifest, key=lambda x: x["filename"]))
    manifest_bytes = buffer.getvalue().encode()
    manifest_path = TARGET / "manifest.csv"
    if manifest_path.exists() and manifest_path.read_bytes() != manifest_bytes:
        raise AssertionError("Manifest changed")
    manifest_path.write_bytes(manifest_bytes)
    audit = {"collection": "WABAD v4, 2023 DUNAS+GLEN+SCHF", "included_files": 180,
             "excluded_files": 0, "sites": dict(Counter(r["site_id"] for r in manifest)),
             "original_wav_bytes": sum(r["file_size_bytes"] for r in manifest),
             "reference_annotation_rows": dict(ROWS),
             "valid_reference_annotation_rows": sum(map(len, valid_reference.values())),
             "excluded_invalid_annotation_rows": dict(Counter(x["category"] for x in anomalies)),
             "non_audio_archive_members": non_audio,
             "reference_metadata_sha256": hash_file(SOURCE / "Metadata.csv")[1],
             "reference_annotations_sha256": hash_file(SOURCE / "Pooled annotations.csv")[1],
             "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
             "label_policy": "Species outcomes deliberately not computed before selection"}
    audit_path = TARGET / "source_audit.json"
    audit_bytes = (json.dumps(audit, indent=2) + "\n").encode()
    if audit_path.exists() and audit_path.read_bytes() != audit_bytes:
        raise AssertionError("Source audit changed")
    audit_path.write_bytes(audit_bytes)
    anomalies_path = TARGET / "invalid_annotation_geometry.csv"
    anomaly_buffer = io.StringIO(newline="")
    anomaly_writer = csv.DictWriter(anomaly_buffer, fieldnames=list(anomalies[0]), lineterminator="\n")
    anomaly_writer.writeheader()
    anomaly_writer.writerows(anomalies)
    anomaly_bytes = anomaly_buffer.getvalue().encode()
    if anomalies_path.exists() and anomalies_path.read_bytes() != anomaly_bytes:
        raise AssertionError("Anomaly audit changed")
    anomalies_path.write_bytes(anomaly_bytes)
    print(json.dumps(audit, indent=2))


if __name__ == "__main__":
    main()
