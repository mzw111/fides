"""Validate and extract all DEVA/PGF WAV members before BirdNET outcomes."""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import soundfile as sf


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "dataset/external_wabad_v4"
SITES = ("DEVA", "PGF")


def hash_file(path: Path) -> tuple[str, str]:
    md5, sha = hashlib.md5(), hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            md5.update(block)
            sha.update(block)
    return md5.hexdigest(), sha.hexdigest()


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="latin1") as stream:
        return list(csv.DictReader(stream))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=SOURCE)
    args = parser.parse_args()
    root = args.root
    if (root / "audio").exists():
        raise FileExistsError("Refusing to overwrite extracted WABAD audio")
    archive_checks = json.loads((root / "archives/archive_checksums.json").read_text(encoding="utf-8"))
    checks = {x["site"]: x for x in archive_checks["archives"]}
    if set(checks) != set(SITES):
        raise AssertionError("Archive-site set mismatch")
    for site in SITES:
        path = root / "archives" / f"{site}.zip"
        md5, sha = hash_file(path)
        if (md5 != checks[site]["published_md5"] or sha != checks[site]["sha256"]
                or path.stat().st_size != checks[site]["bytes"]):
            raise AssertionError(f"Archive hash/size mismatch: {site}")
    meta = read_csv(root / "reference/Metadata.csv")
    if len(meta) != 72:
        raise AssertionError("WABAD v4 metadata site count differs")
    sites = {r["Site ID"]: r for r in meta if r["Site ID"] in SITES}
    if set(sites) != set(SITES) or any(r["Recording date"] != "2024" for r in sites.values()):
        raise AssertionError("The two frozen 2024 sites changed")
    all_annotations = read_csv(root / "reference/Pooled annotations.csv")
    annotations: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in all_annotations:
        if row["Site"] in SITES:
            annotations[row["Recording"]].append(row)
    if len(annotations) != 60 or Counter(name.split("_")[0] for name in annotations) != Counter({"DEVA": 30, "PGF": 30}):
        raise AssertionError("Frozen 30+30 reference recording membership changed")
    if sum(map(len, annotations.values())) != 1243:
        raise AssertionError("Frozen reference row count changed")
    if len({r["Species"] for group in annotations.values() for r in group}) != 33:
        raise AssertionError("Pre-inference source species denominator changed")
    for group in annotations.values():
        for row in group:
            start, end = float(row["Begin_Time_(s)"]), float(row["End_Time_(s)"])
            low, high = float(row["Low_Freq_(Hz)"]), float(row["High_Freq_(Hz)"])
            if not row["Species"].strip() or not 0 <= start < end or not 0 <= low < high:
                raise AssertionError("Invalid source annotation field")

    members = {}
    non_audio_members = []
    for site in SITES:
        with zipfile.ZipFile(root / "archives" / f"{site}.zip") as archive:
            for item in archive.infolist():
                if item.is_dir():
                    continue
                if item.filename.lower().endswith(".wav"):
                    name = Path(item.filename).name
                    if name in members:
                        raise AssertionError(f"Duplicate flattened WAV name: {name}")
                    members[name] = (site, item.filename, item.file_size, item.CRC)
                else:
                    non_audio_members.append((site, item.filename))
    if set(members) != set(annotations):
        missing = sorted(set(annotations) - set(members))
        extra = sorted(set(members) - set(annotations))
        raise AssertionError(f"Audio/reference membership mismatch: missing={missing[:5]} extra={extra[:5]}")
    if any(members[name][0] != name.split("_")[0] for name in members):
        raise AssertionError("Archive site and audio basename disagree")

    audio_dir = root / "audio"
    audio_dir.mkdir(parents=True)
    manifest = []
    for site in SITES:
        with zipfile.ZipFile(root / "archives" / f"{site}.zip") as archive:
            for name in sorted(n for n in annotations if members[n][0] == site):
                member_site, member_path, member_bytes, crc = members[name]
                target = audio_dir / name
                if target.exists():
                    raise FileExistsError(target)
                sha = hashlib.sha256()
                written = 0
                with archive.open(member_path) as source, target.open("xb") as sink:
                    for block in iter(lambda: source.read(4 * 1024 * 1024), b""):
                        sink.write(block)
                        sha.update(block)
                        written += len(block)
                if written != member_bytes or target.stat().st_size != member_bytes:
                    raise AssertionError(f"Extracted member size mismatch: {name}")
                with sf.SoundFile(target) as audio:
                    rate, channels, frames = audio.samplerate, audio.channels, audio.frames
                    observed = 0
                    for chunk in audio.blocks(blocksize=65536, dtype="float32", always_2d=True):
                        if not np.isfinite(chunk).all():
                            raise AssertionError(f"Nonfinite decoded audio: {name}")
                        observed += len(chunk)
                if observed != frames or frames <= 0:
                    raise AssertionError(f"Incomplete audio decode: {name}")
                duration = frames / rate
                for label in annotations[name]:
                    if (float(label["End_Time_(s)"]) > duration + 1e-6
                            or float(label["High_Freq_(Hz)"]) > rate / 2 + 1e-6):
                        raise AssertionError(f"Annotation outside decoded audio/Nyquist: {name}")
                manifest.append({"filename": name, "recording_id": Path(name).stem,
                                 "xc_recording_id": "", "site_id": site,
                                 "source_archive_member": member_path,
                                 "archive_sha256": checks[site]["sha256"],
                                 "source_zip_crc32": f"{crc:08x}",
                                 "file_size_bytes": member_bytes, "sha256": sha.hexdigest(),
                                 "duration_seconds": f"{duration:.9f}",
                                 "sample_rate_hz": rate, "channels": channels, "frames": frames,
                                 "annotation_rows": len(annotations[name]),
                                 "annotated_species_count": len({r["Species"] for r in annotations[name]}),
                                 "source_url": "https://zenodo.org/records/20513304",
                                 "source_license": "CC BY-NC 4.0", "full_decode_passed": True})
                if len(manifest) % 10 == 0:
                    print(f"validated {len(manifest)}/60 WABAD WAVs", flush=True)
    if len(manifest) != 60 or len({r["sha256"] for r in manifest}) != 60:
        raise AssertionError("Missing audio or duplicate member hash")
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=list(manifest[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(sorted(manifest, key=lambda r: r["filename"]))
    manifest_bytes = buffer.getvalue().encode("utf-8")
    manifest_path = root / "manifest.csv"
    if manifest_path.exists():
        if manifest_path.read_bytes() != manifest_bytes:
            raise AssertionError("Extracted WAVs differ from committed WABAD manifest")
    else:
        manifest_path.write_bytes(manifest_bytes)
    report = {"collection": "WABAD v4 DEVA+PGF 2024", "included_files": len(manifest),
              "excluded_files": 0, "sites": dict(Counter(r["site_id"] for r in manifest)),
              "original_wav_bytes": sum(r["file_size_bytes"] for r in manifest),
              "reference_annotation_rows": sum(len(x) for x in annotations.values()),
              "reference_species": len({r["Species"] for group in annotations.values() for r in group}),
              "zero_area_or_empty_species": 0, "annotation_outside_audio_or_nyquist": 0,
              "non_audio_archive_members": non_audio_members,
              "reference_metadata_sha256": hash_file(root / "reference/Metadata.csv")[1],
              "reference_annotations_sha256": hash_file(root / "reference/Pooled annotations.csv")[1],
              "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest()}
    audit_bytes = (json.dumps(report, indent=2) + "\n").encode("utf-8")
    audit_path = root / "source_audit.json"
    if audit_path.exists():
        if audit_path.read_bytes() != audit_bytes:
            raise AssertionError("Extracted WAV audit differs from committed WABAD source audit")
    else:
        audit_path.write_bytes(audit_bytes)
    print(json.dumps({k: report[k] for k in ("included_files", "sites", "original_wav_bytes",
                                            "reference_annotation_rows", "reference_species")}, indent=2))


if __name__ == "__main__":
    main()
