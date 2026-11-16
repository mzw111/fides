"""Extract and fully validate the frozen 147-file CEB test-only FLAC cohort."""
from __future__ import annotations

from collections import Counter, defaultdict
import argparse
import csv
import hashlib
from pathlib import Path, PurePosixPath
import shutil
import tarfile

import soundfile as sf


ARCHIVE_MD5 = "82596a26bafe944c70d8789bf7456ead"


def hash_file(path):
    md5, sha = hashlib.md5(), hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1048576), b""):
            md5.update(block)
            sha.update(block)
    return md5.hexdigest(), sha.hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive", type=Path, required=True)
    p.add_argument("--reference-csv", type=Path, required=True)
    p.add_argument("--audio-dir", type=Path, required=True)
    p.add_argument("--manifest", type=Path, required=True)
    args = p.parse_args()
    if args.manifest.exists():
        raise FileExistsError(args.manifest)
    actual_md5, archive_sha = hash_file(args.archive)
    if actual_md5 != ARCHIVE_MD5:
        raise ValueError("Official CEB test archive MD5 mismatch")
    with args.reference_csv.open(encoding="utf-8-sig", newline="") as f:
        reference = list(csv.DictReader(f))
    if len(reference) != 15064:
        raise ValueError("Expected 15,064 official test annotation rows")
    by_file = defaultdict(list)
    for r in reference:
        by_file[r["filepath"]].append(r)
    if len(by_file) != 147:
        raise ValueError("Expected 147 unique test filepaths")
    args.audio_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    with tarfile.open(args.archive, mode="r:gz") as tar:
        members = tar.getmembers()
        files = [m for m in members if m.isfile()]
        if len(files) != 147 or len(members) != 147 or {m.name for m in files} != set(by_file):
            raise ValueError("TAR member / reference-path join mismatch")
        basenames = [PurePosixPath(m.name).name for m in files]
        if len(set(basenames)) != 147:
            raise ValueError("Duplicate flattened FLAC basenames")
        for number, member in enumerate(files, start=1):
            path = PurePosixPath(member.name)
            if path.is_absolute() or ".." in path.parts or path.suffix.lower() != ".flac":
                raise ValueError(f"Unsafe archive member: {member.name}")
            target = args.audio_dir / path.name
            if not target.exists():
                temp = target.with_suffix(".flac.part")
                if temp.exists():
                    temp.unlink()
                source = tar.extractfile(member)
                if source is None:
                    raise IOError(f"Could not read TAR member {member.name}")
                with source, temp.open("wb") as out:
                    shutil.copyfileobj(source, out, length=1048576)
                temp.replace(target)
            if target.stat().st_size != member.size:
                raise ValueError(f"Member size mismatch: {member.name}")
            _, sha = hash_file(target)
            audio = sf.info(str(target))
            if audio.frames <= 0 or audio.samplerate <= 0 or audio.channels <= 0:
                raise ValueError(f"Invalid audio header: {member.name}")
            with sf.SoundFile(str(target)) as stream:
                while len(stream.read(32000, dtype="float32", always_2d=True)):
                    pass
                if stream.tell() != audio.frames:
                    raise ValueError(f"Incomplete decode: {member.name}")
            ann = by_file[member.name]
            valid = [r for r in ann if r["label_status"] == "valid"]
            zero = [r for r in ann if r["label_status"] == "zero_area_box"]
            if len(valid) + len(zero) != len(ann) or not valid:
                raise ValueError(f"Unexpected annotation status: {member.name}")
            species = sorted({r["scientific_name"] for r in valid})
            time_overshoot = max(max(float(r["end_time"]) - audio.duration, 0) for r in ann)
            rows.append({"filename": path.name, "source_path": member.name,
                         "file_size_bytes": member.size, "sha256": sha,
                         "duration_seconds": format(audio.duration, ".6f"),
                         "sample_rate_hz": audio.samplerate, "channels": audio.channels,
                         "frames": audio.frames, "annotation_rows": len(ann),
                         "valid_annotation_rows": len(valid), "zero_area_annotation_rows": len(zero),
                         "valid_scientific_names": ";".join(species),
                         "max_annotation_time_overshoot_seconds": format(time_overshoot, ".6f"),
                         "source_archive_sha256": archive_sha,
                         "source_url": "https://zenodo.org/records/21821133",
                         "source_license": "CC-BY 4.0", "xc_recording_id": ""})
            print(f"{number}/147 {member.name} {member.size} bytes {len(species)} valid species", flush=True)
    if len(rows) != 147 or len({r["filename"] for r in rows}) != 147:
        raise ValueError("Incomplete source cohort")
    if {p.name for p in args.audio_dir.iterdir() if p.is_file()} != {r["filename"] for r in rows}:
        raise ValueError("Unexpected local audio directory membership")
    with args.manifest.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(sorted(rows, key=lambda r: r["filename"]))
    print(f"Validated 147/147 files; {sum(r['file_size_bytes'] for r in rows)} original FLAC bytes; "
          f"max annotation overshoot {max(float(r['max_annotation_time_overshoot_seconds']) for r in rows):.6f} s",
          flush=True)


if __name__ == "__main__":
    main()
