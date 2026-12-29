"""Validate and extract the complete, protocol-frozen A2O field archive."""

from __future__ import annotations

from collections import Counter, defaultdict
import csv
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

import soundfile as sf


ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "dataset/external_a2o_v1"
ARCHIVE = BASE / "archive/doohan_a2o.zip"
SOURCE_ROOT = "doohan_a2o_zenodo/"
EXPECTED_MD5 = "1a62d2683b72c7dc7922ece818840b29"
REFERENCE_FILES = (
    "hoplite_annotations.csv", "hoplite_deployments_metadata.csv",
    "hoplite_metadata_description.csv", "hoplite_recordings_metadata.csv",
    "metadata_description.csv", "recording_locations.txt", "species.csv",
)


def digest(path: Path, name: str = "sha256") -> str:
    h = hashlib.new(name)
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def rows(data: bytes, delimiter: str = ",") -> list[dict[str, str]]:
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig")), delimiter=delimiter))


def checked_write(path: Path, data: bytes) -> None:
    if path.exists():
        if path.read_bytes() != data:
            raise RuntimeError(f"Existing source artifact differs: {path}")
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def main() -> None:
    if not ARCHIVE.is_file() or ARCHIVE.stat().st_size != 973_349_954:
        raise RuntimeError("Complete A2O ZIP absent or size differs")
    zip_md5, zip_sha = digest(ARCHIVE, "md5"), digest(ARCHIVE)
    if zip_md5 != EXPECTED_MD5:
        raise RuntimeError(f"Official A2O ZIP MD5 differs: {zip_md5}")
    with ZipFile(ARCHIVE) as source:
        members = source.infolist()
        names = [m.filename for m in members]
        if len(names) != 202 or len(set(names)) != len(names):
            raise RuntimeError("ZIP member count or uniqueness differs")
        if any(PurePosixPath(n).is_absolute() or ".." in PurePosixPath(n).parts for n in names):
            raise RuntimeError("Unsafe ZIP member path")
        flacs = sorted((m for m in members if m.filename.lower().endswith(".flac")),
                       key=lambda m: m.filename)
        if len(flacs) != 156 or len({PurePosixPath(m.filename).name for m in flacs}) != 156:
            raise RuntimeError("Frozen 156-FLAC inventory or basename uniqueness differs")
        if source.testzip() is not None:
            raise RuntimeError("ZIP CRC failed")
        docs = {name: source.read(SOURCE_ROOT + name) for name in REFERENCE_FILES}
        reference_dir = BASE / "reference"
        for name, data in docs.items():
            checked_write(reference_dir / name, data)
        annotations = rows(docs["hoplite_annotations.csv"])
        recordings = rows(docs["hoplite_recordings_metadata.csv"])
        deployments = rows(docs["hoplite_deployments_metadata.csv"])
        locations = rows(docs["recording_locations.txt"], "\t")
        species = rows(docs["species.csv"])
        expected_keys = {m.filename.removeprefix(SOURCE_ROOT) for m in flacs}
        if (len(annotations) != 45_971 or len(recordings) != 156
                or {r["recording"] for r in recordings} != expected_keys
                or {r["recording"] for r in annotations} != expected_keys):
            raise RuntimeError("Annotation/recording membership or provisional row count differs")
        if len({r["recording"] for r in recordings}) != 156:
            raise RuntimeError("Duplicate recording metadata ID")
        if Counter(r["year"] for r in recordings) != {
                "2019": 9, "2020": 62, "2021": 45, "2022": 29, "2023": 11}:
            raise RuntimeError("Source recording-year distribution differs")
        recording_metadata = {r["recording"]: r for r in recordings}
        if any(r["recording"].rsplit("/", 1)[-1][:4] != r["year"] for r in recordings):
            raise RuntimeError("Recording filename year conflicts with source metadata")
        types = Counter(r["label_type"] for r in annotations)
        if types != {"positive": 22_668, "negative": 23_303}:
            raise RuntimeError(f"Positive/negative source counts changed: {types}")
        scientific = {r["ScientificName"] for r in species}
        positive_names = {r["label"] for r in annotations if r["label_type"] == "positive"}
        if not positive_names or positive_names - scientific or any(not x for x in positive_names):
            raise RuntimeError("Unmapped or empty positive scientific name")
        if len(locations) != 40 or len({r["A2O_Point_ID"] for r in locations}) != 40:
            raise RuntimeError("Location-point rows differ")
        point_location = {}
        for row in locations:
            key = "site_" + row["A2O_Point_ID"].split("-")[-1].zfill(4)
            if key in point_location:
                raise RuntimeError(f"Ambiguous numeric point suffix: {key}")
            point_location[key] = row
        deployment = {r["deployment"]: r for r in deployments}
        point_name_disagreements = []
        for key, row in point_location.items():
            if key not in deployment or not deployment[key]["site_name"].startswith(row["Site_Name"] + " "):
                raise RuntimeError(f"Geographic site crosswalk conflict: {key}")
            expected_point = row["Site_Name"] + " " + row["Point_name"]
            if deployment[key]["site_name"] != expected_point:
                point_name_disagreements.append(key)
        if sorted(point_name_disagreements) != ["site_0422", "site_0423", "site_0424"]:
            raise RuntimeError(f"Point-name anomaly differs: {point_name_disagreements}")
        refs = defaultdict(list)
        for row in annotations:
            refs[row["recording"]].append(row)
        manifest = []
        audio_dir = BASE / "audio"
        audio_dir.mkdir(parents=True, exist_ok=True)
        for member in flacs:
            key = member.filename.removeprefix(SOURCE_ROOT)
            point = key.split("/", 1)[0]
            if point not in point_location:
                raise RuntimeError(f"Unmapped A2O point: {point}")
            name = PurePosixPath(member.filename).name
            target = audio_dir / name
            source_sha = hashlib.sha256()
            with source.open(member) as original:
                if target.exists():
                    for block in iter(lambda: original.read(4 * 1024 * 1024), b""):
                        source_sha.update(block)
                else:
                    with target.open("wb") as output:
                        for block in iter(lambda: original.read(4 * 1024 * 1024), b""):
                            source_sha.update(block)
                            output.write(block)
            if target.stat().st_size != member.file_size:
                raise RuntimeError(f"Extracted FLAC size differs: {name}")
            file_sha = digest(target)
            if file_sha != source_sha.hexdigest():
                raise RuntimeError(f"Extracted FLAC differs from validated ZIP member: {name}")
            with sf.SoundFile(target) as audio:
                frames = sum(len(block) for block in audio.blocks(blocksize=65536,
                                                                 dtype="float32", always_2d=True))
                if frames != audio.frames or audio.samplerate <= 0 or audio.channels <= 0:
                    raise RuntimeError(f"Full FLAC decode failed: {name}")
                duration = audio.frames / audio.samplerate
                rate, channels = audio.samplerate, audio.channels
            manifest.append({"filename": name, "source_recording_key": key,
                             "source_member": member.filename,
                             "recording_id": Path(name).stem, "xc_recording_id": "",
                             "recording_year": recording_metadata[key]["year"],
                             "recording_date": recording_metadata[key]["date"],
                             "recording_time": recording_metadata[key]["time"],
                             "deployment_id": point,
                             "geographic_site": point_location[point]["Site_Name"],
                             "file_size_bytes": target.stat().st_size,
                             "sha256": file_sha, "duration_seconds": f"{duration:.9f}",
                             "sample_rate_hz": rate, "channels": channels,
                             "source_url": "https://zenodo.org/records/23108062",
                             "license": "CC BY 4.0"})
            if len(manifest) % 12 == 0:
                print(f"Validated {len(manifest)}/156 A2O FLACs", flush=True)
    manifest.sort(key=lambda r: r["filename"])
    prior_hashes = set()
    for rel in ("dataset/external_hsn/manifest.csv", "dataset/external_ceb/manifest.csv",
                "dataset/external_wabad_v4/manifest.csv", "dataset/external_wabad2023_v1/manifest.csv"):
        path = ROOT / rel
        if path.exists():
            with path.open(encoding="utf-8-sig", newline="") as stream:
                prior_hashes.update(r["sha256"] for r in csv.DictReader(stream))
    if {r["sha256"] for r in manifest} & prior_hashes:
        raise RuntimeError("Exact audio overlaps a prior field cohort")
    decoded = {r["source_recording_key"]: r for r in manifest}
    invalid = []
    for index, row in enumerate(annotations, 1):
        source_row = decoded[row["recording"]]
        start, end = float(row["start_offset_s"]), float(row["end_offset_s"])
        if not (0 <= start < end <= float(source_row["duration_seconds"]) + 1e-6):
            invalid.append({"source_row_number": index + 1, "recording": row["recording"],
                            "label_type": row["label_type"], "start_offset_s": row["start_offset_s"],
                            "end_offset_s": row["end_offset_s"], "decoded_duration_seconds":
                            source_row["duration_seconds"]})
    if invalid:
        # Preserve every raw anomaly before accepting the frozen negative-only exception.
        text = io.StringIO(newline="")
        writer = csv.DictWriter(text, fieldnames=list(invalid[0]), lineterminator="\n")
        writer.writeheader(); writer.writerows(invalid)
        checked_write(BASE / "invalid_annotation_geometry.csv", text.getvalue().encode("utf-8"))
    anomaly = "site_0259/20201014T000000+1000_Bowra-Dry-B_450387.flac"
    if (len(invalid) != 156 or any(r["recording"] != anomaly
                                   or r["label_type"] != "negative"
                                   or r["start_offset_s"] != "0.0"
                                   or r["end_offset_s"] != "260.0"
                                   or abs(float(r["decoded_duration_seconds"]) -
                                          259.842267574) > 1e-9 for r in invalid)):
        raise RuntimeError("Source interval anomaly differs from pre-inference amendment")
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=list(manifest[0]), lineterminator="\n")
    writer.writeheader(); writer.writerows(manifest)
    checked_write(BASE / "manifest.csv", output.getvalue().encode("utf-8"))
    audit = {"status": "source_validated_before_inference", "source_record":
             "https://zenodo.org/records/23108062", "published_zip_md5": EXPECTED_MD5,
             "observed_zip_md5": zip_md5, "zip_sha256": zip_sha,
             "manifest_sha256": digest(BASE / "manifest.csv"), "audio_files": len(manifest),
             "original_flac_bytes": sum(int(r["file_size_bytes"]) for r in manifest),
             "unique_audio_sha256": len({r["sha256"] for r in manifest}),
             "geographic_sites": dict(Counter(r["geographic_site"] for r in manifest)),
             "recording_years": dict(Counter(r["recording_year"] for r in manifest)),
             "nonempty_deployment_points": len({r["deployment_id"] for r in manifest}),
             "reference_rows": len(annotations), "positive_rows": types["positive"],
             "negative_rows": types["negative"], "positive_scientific_names": len(positive_names),
             "invalid_time_intervals": len(invalid), "invalid_positive_intervals": 0,
             "invalid_negative_intervals": len(invalid),
             "invalid_geometry_ledger_sha256": digest(BASE / "invalid_annotation_geometry.csv"),
             "point_name_disagreements": point_name_disagreements,
             "reference_sha256": {name: digest(BASE / "reference" / name) for name in REFERENCE_FILES}}
    checked_write(BASE / "source_audit.json", (json.dumps(audit, indent=2) + "\n").encode())
    print(json.dumps({k: audit[k] for k in ("status", "audio_files", "original_flac_bytes",
                                           "positive_rows", "positive_scientific_names")}, indent=2))


if __name__ == "__main__":
    main()
