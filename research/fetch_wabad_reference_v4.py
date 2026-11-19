"""Fetch only the official WABAD v4 reference metadata before choosing audio sites."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import requests


ROOT = Path(__file__).resolve().parents[1]
BASE = "https://zenodo.org/records/20513304/files/"
FILES = (
    ("Metadata.csv", "e2b7d4f52a955ee5d6e2c6b7e8444ee6"),
    ("Pooled annotations.csv", "b9e5d87885ee87b10fd93bee70fab534"),
    ("README.txt", "7cdf4a681704e07f33437c858466c977"),
)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path,
                        default=ROOT / "dataset/external_wabad_v4/reference")
    args = parser.parse_args()
    if args.output_dir.exists():
        raise FileExistsError(args.output_dir)
    args.output_dir.mkdir(parents=True)
    records = []
    for filename, expected_md5 in FILES:
        url = BASE + requests.utils.requote_uri(filename) + "?download=1"
        path = args.output_dir / filename
        md5 = hashlib.md5()
        sha = hashlib.sha256()
        byte_count = 0
        with requests.get(url, timeout=120, stream=True) as response:
            response.raise_for_status()
            with path.open("xb") as stream:
                for chunk in response.iter_content(1024 * 1024):
                    if chunk:
                        stream.write(chunk)
                        byte_count += len(chunk)
                        md5.update(chunk)
                        sha.update(chunk)
        if md5.hexdigest() != expected_md5:
            raise ValueError(f"Official MD5 mismatch: {filename}")
        records.append({"filename": filename, "source_url": url,
                        "bytes": byte_count, "official_md5": expected_md5,
                        "local_sha256": sha.hexdigest()})
        print(f"verified {filename}: {byte_count} bytes", flush=True)
    (args.output_dir / "download_checksums.json").write_text(
        json.dumps({"record_url": "https://zenodo.org/records/20513304",
                    "version": "v4", "files": records}, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
