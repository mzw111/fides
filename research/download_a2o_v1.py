"""Download the protocol-frozen complete A2O archive with published MD5 check."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
import time

import requests


ROOT = Path(__file__).resolve().parents[1]
URL = "https://zenodo.org/records/23108062/files/doohan_a2o.zip?download=1"
EXPECTED_SIZE = 973_349_954
EXPECTED_MD5 = "1a62d2683b72c7dc7922ece818840b29"
CHUNK = 8 * 1024 * 1024
WORKERS = 8


def fetch(start: int, end: int) -> bytes:
    for attempt in range(4):
        try:
            response = requests.get(URL, headers={"Range": f"bytes={start}-{end}"}, timeout=180)
            response.raise_for_status()
            span = response.headers.get("Content-Range", "")
            if (response.status_code != 206 or span != f"bytes {start}-{end}/{EXPECTED_SIZE}"
                    or len(response.content) != end - start + 1):
                raise RuntimeError(f"Invalid source range at {start}-{end}: {span}")
            return response.content
        except (requests.RequestException, RuntimeError):
            if attempt == 3:
                raise
            time.sleep(2 ** attempt)
    raise AssertionError("unreachable")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path,
                        default=ROOT / "dataset/external_a2o_v1/archive")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    target = args.output_dir / "doohan_a2o.zip"
    partial = args.output_dir / "doohan_a2o.zip.part"
    probe = requests.get(URL, headers={"Range": "bytes=0-0"}, timeout=60)
    probe.raise_for_status()
    if (probe.status_code != 206 or len(probe.content) != 1
            or probe.headers.get("Content-Range") != f"bytes 0-0/{EXPECTED_SIZE}"):
        raise RuntimeError("Published archive size or byte-range support changed")
    if not target.exists():
        current = partial.stat().st_size if partial.exists() else 0
        if current > EXPECTED_SIZE or (current % CHUNK and current != EXPECTED_SIZE):
            raise RuntimeError("Partial archive is not aligned; preserve and inspect it")
        spans = [(start, min(start + CHUNK, EXPECTED_SIZE) - 1)
                 for start in range(current, EXPECTED_SIZE, CHUNK)]
        print(f"A2O: resuming {current}/{EXPECTED_SIZE} bytes", flush=True)
        with partial.open("ab") as stream, ThreadPoolExecutor(max_workers=WORKERS) as workers:
            for offset in range(0, len(spans), WORKERS):
                batch = spans[offset:offset + WORKERS]
                blocks = list(workers.map(lambda pair: fetch(*pair), batch))
                for (start, _), block in zip(batch, blocks):
                    if stream.tell() != start:
                        raise AssertionError("Archive write order changed")
                    stream.write(block)
                stream.flush()
                print(f"A2O: {stream.tell()}/{EXPECTED_SIZE} bytes", flush=True)
        partial.replace(target)
    md5 = hashlib.md5()
    sha = hashlib.sha256()
    with target.open("rb") as stream:
        for block in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            md5.update(block)
            sha.update(block)
    if target.stat().st_size != EXPECTED_SIZE or md5.hexdigest() != EXPECTED_MD5:
        raise RuntimeError("A2O archive size or published MD5 mismatch; preserve source bytes")
    record = {"source_url": URL, "source_record": "https://zenodo.org/records/23108062",
              "size_bytes": target.stat().st_size, "published_md5": EXPECTED_MD5,
              "observed_md5": md5.hexdigest(), "sha256": sha.hexdigest()}
    (args.output_dir / "archive_checksums.json").write_text(
        json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(record, indent=2), flush=True)


if __name__ == "__main__":
    main()
