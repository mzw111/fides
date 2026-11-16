"""Download the official CEB test-only audio archive with published MD5 check."""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

import requests


URL = "https://zenodo.org/records/21821133/files/test_soundscape.tar.gz?download=1"
PUBLISHED_MD5 = "82596a26bafe944c70d8789bf7456ead"


def hashes(path):
    md5, sha = hashlib.md5(), hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(4 * 1024 * 1024), b""):
            md5.update(chunk)
            sha.update(chunk)
    return md5.hexdigest(), sha.hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if not args.output.exists():
        temp = args.output.with_suffix(args.output.suffix + ".part")
        if temp.exists():
            raise FileExistsError(f"Incomplete prior download: {temp}")
        with requests.get(URL, timeout=120, stream=True) as r:
            r.raise_for_status()
            with temp.open("wb") as f:
                for chunk in r.iter_content(chunk_size=4 * 1024 * 1024):
                    if chunk:
                        f.write(chunk)
        temp.replace(args.output)
    md5, sha = hashes(args.output)
    if md5 != PUBLISHED_MD5:
        raise IOError(f"Official archive MD5 mismatch: {md5}")
    print(f"Official test archive: {args.output.stat().st_size} bytes, MD5 {md5}, SHA256 {sha}")


if __name__ == "__main__":
    main()
