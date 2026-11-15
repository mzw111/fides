"""Range-extract and validate all frozen HSN FLACs, retaining source bytes."""
from __future__ import annotations

from collections import Counter, defaultdict
import argparse
import csv
import hashlib
import json
from pathlib import Path
import zlib
import zipfile

import requests
import soundfile as sf

from fetch_hsn_reference import ARCHIVE, RangeReader


def digest(path: Path):
    h = hashlib.sha256()
    crc = 0
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
            crc = zlib.crc32(block, crc)
    return h.hexdigest(), f"{crc:08x}"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--reference-dir", type=Path, required=True)
    p.add_argument("--audio-dir", type=Path, required=True)
    p.add_argument("--manifest", type=Path, required=True)
    args = p.parse_args()
    if args.manifest.exists():
        raise FileExistsError(args.manifest)
    index = json.loads((args.reference_dir / "archive_index.json").read_text(encoding="utf-8"))
    expected = {e["filename"]: e for e in index["entries"]}
    if len(expected) != 100 or len(index["entries"]) != 100:
        raise ValueError("Frozen cohort must contain 100 unique entries")
    with (args.reference_dir / "annotations.csv").open(encoding="utf-8-sig", newline="") as f:
        annotations = list(csv.DictReader(f))
    with (args.reference_dir / "species.csv").open(encoding="utf-8-sig", newline="") as f:
        species = {r["Species eBird Code"]: r for r in csv.DictReader(f)}
    by_file = defaultdict(list)
    for row in annotations:
        by_file[row["Filename"]].append(row)
        if row["Species eBird Code"] not in species:
            raise ValueError("Unknown annotation species code")
    if set(by_file) != set(expected):
        raise ValueError("Annotation-to-audio membership mismatch")
    args.audio_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    with requests.Session() as session, zipfile.ZipFile(RangeReader(session, ARCHIVE)) as zf:
        if set(zf.namelist()) != set(expected):
            raise ValueError("ZIP central directory differs from frozen index")
        for number, name in enumerate(sorted(expected), start=1):
            if Path(name).name != name or not name.lower().endswith(".flac"):
                raise ValueError("Unsafe or non-FLAC filename")
            entry = expected[name]
            info = zf.getinfo(name)
            if info.file_size != entry["uncompressed_bytes"] or f"{info.CRC:08x}" != entry["crc32"]:
                raise ValueError(f"Archive entry changed: {name}")
            target = args.audio_dir / name
            if not target.exists():
                temp = target.with_suffix(".flac.part")
                try:
                    with zf.open(info) as source, temp.open("wb") as dest:
                        while block := source.read(1024 * 1024):
                            dest.write(block)
                    temp.replace(target)
                finally:
                    if temp.exists():
                        temp.unlink()
            if target.stat().st_size != info.file_size:
                raise ValueError(f"Incorrect extracted size: {name}")
            sha, crc = digest(target)
            if crc != entry["crc32"]:
                raise ValueError(f"CRC mismatch: {name}")
            audio = sf.info(str(target))
            if audio.frames <= 0 or audio.samplerate <= 0 or audio.channels <= 0:
                raise ValueError(f"Invalid audio header: {name}")
            # Decode the entire source, not just the header.
            with sf.SoundFile(str(target)) as f:
                while len(f.read(32000, dtype="float32", always_2d=True)):
                    pass
                if f.tell() != audio.frames:
                    raise ValueError(f"Incomplete decode: {name}")
            codes = sorted({r["Species eBird Code"] for r in by_file[name] if r["Species eBird Code"] != "????"})
            rows.append({"filename": name, "file_size_bytes": target.stat().st_size,
                         "sha256": sha, "source_zip_crc32": crc,
                         "duration_seconds": format(audio.duration, ".6f"),
                         "sample_rate_hz": audio.samplerate, "channels": audio.channels,
                         "frames": audio.frames, "annotation_rows": len(by_file[name]),
                         "unidentified_annotation_rows": sum(r["Species eBird Code"] == "????" for r in by_file[name]),
                         "named_species_codes": ";".join(codes),
                         "named_species_scientific": ";".join(species[c]["Scientific Name"] for c in codes),
                         "source_url": "https://zenodo.org/records/7525805",
                         "source_license": "CC BY 4.0"})
            print(f"{number}/100 {name} {target.stat().st_size} bytes {len(codes)} named species", flush=True)
    if len(rows) != 100 or len({r["sha256"] for r in rows}) != 100:
        raise ValueError("Missing files or duplicate source audio")
    if set(p.name for p in args.audio_dir.iterdir() if p.is_file()) != set(expected):
        raise ValueError("Unexpected audio directory contents")
    with args.manifest.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Validated 100/100 files; {sum(int(r['file_size_bytes']) for r in rows)} original FLAC bytes", flush=True)


if __name__ == "__main__":
    main()
