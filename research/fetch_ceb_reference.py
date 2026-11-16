"""Fetch and checksum official CEB v1.1 test-soundscape reference files."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import requests


RECORD = "https://zenodo.org/records/21821133/files/"
REFERENCE_MD5 = {
    "schema.json": "0ad197cf958d368dba94b555a8e02cf8",
    "scientific_name_counts.json": "9df90add9df31d5a6745329024d36a62",
    "test_soundscape.csv": "f572155ae41714e17b218e95d97b1ce9",
    "voc_types.json": "8acf24a00eecca15abc563a48e69b3bb",
}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output-dir", type=Path, required=True)
    args = p.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    evidence = []
    with requests.Session() as session:
        for name, expected in REFERENCE_MD5.items():
            dest = args.output_dir / name
            if dest.exists():
                data = dest.read_bytes()
            else:
                resp = session.get(RECORD + name + "?download=1", timeout=120)
                resp.raise_for_status()
                data = resp.content
            md5 = hashlib.md5(data).hexdigest()
            if md5 != expected:
                raise IOError(f"Official MD5 mismatch for {name}: {md5}")
            if not dest.exists():
                dest.write_bytes(data)
            evidence.append({"name": name, "bytes": len(data), "md5": md5,
                             "sha256": hashlib.sha256(data).hexdigest(),
                             "url": RECORD + name + "?download=1"})
            print(f"{name}: {len(data)} bytes, MD5 {md5}")
    (args.output_dir / "download_checksums.json").write_text(
        json.dumps({"source": "https://zenodo.org/records/21821133", "files": evidence}, indent=2) + "\n",
        encoding="utf-8")


if __name__ == "__main__":
    main()
