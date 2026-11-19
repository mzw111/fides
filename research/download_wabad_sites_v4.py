"""Download the two predeclared 2024 WABAD v4 site archives with source MD5 checks."""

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
BASE = "https://zenodo.org/records/20513304/files/"
ARCHIVES = {"DEVA": "0551f4f5de89ae26edfef7cdc2108cd0",
            "PGF": "a0c8d5666c61d55bae0392c10b5b5f33"}
CHUNK = 1024 * 1024
WORKERS = 16


def hashes(path: Path) -> tuple[str, str]:
    md5 = hashlib.md5()
    sha = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            md5.update(block)
            sha.update(block)
    return md5.hexdigest(), sha.hexdigest()


def source_size(url: str) -> int:
    response = requests.get(url, headers={"Range": "bytes=0-0"}, timeout=120)
    response.raise_for_status()
    match = re.fullmatch(r"bytes 0-0/(\d+)", response.headers.get("Content-Range", ""))
    if response.status_code != 206 or not match or len(response.content) != 1:
        raise RuntimeError("Official archive endpoint did not honor byte ranges")
    return int(match.group(1))


def fetch_range(url: str, start: int, end: int) -> bytes:
    expected = f"bytes {start}-{end}/"
    for attempt in range(3):
        try:
            response = requests.get(url, headers={"Range": f"bytes={start}-{end}"}, timeout=120)
            response.raise_for_status()
            if (response.status_code != 206
                    or not response.headers.get("Content-Range", "").startswith(expected)
                    or len(response.content) != end - start + 1):
                raise RuntimeError(f"Invalid range response at {start}-{end}")
            return response.content
        except (requests.RequestException, RuntimeError):
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)
    raise AssertionError("unreachable")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path,
                        default=ROOT / "dataset/external_wabad_v4/archives")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    records = []
    for site, expected_md5 in ARCHIVES.items():
        path = args.output_dir / f"{site}.zip"
        if not path.exists():
            part = path.with_suffix(".zip.part")
            url = f"{BASE}{site}.zip?download=1"
            print(f"Checking official {site} archive size", flush=True)
            total = source_size(url)
            existing = part.stat().st_size if part.exists() else 0
            if existing > total or (existing % CHUNK and existing != total):
                raise ValueError(f"Partial download is not chunk-aligned: {part} ({existing})")
            ranges = [(start, min(start + CHUNK, total) - 1)
                      for start in range(existing, total, CHUNK)]
            print(f"Resuming {site} at {existing}/{total} bytes", flush=True)
            with part.open("ab") as stream, ThreadPoolExecutor(max_workers=WORKERS) as workers:
                for batch_start in range(0, len(ranges), WORKERS):
                    batch = ranges[batch_start:batch_start + WORKERS]
                    futures = [workers.submit(fetch_range, url, start, end) for start, end in batch]
                    for (start, end), future in zip(batch, futures):
                        block = future.result()
                        if stream.tell() != start:
                            raise AssertionError("Out-of-order archive write")
                        stream.write(block)
                        stream.flush()
                        print(f"{site}: {stream.tell()}/{total} bytes", flush=True)
            part.replace(path)
        actual_md5, actual_sha = hashes(path)
        if actual_md5 != expected_md5:
            raise ValueError(f"Official MD5 mismatch for {site}: {actual_md5}")
        records.append({"site": site, "source_url": f"{BASE}{site}.zip?download=1",
                        "bytes": path.stat().st_size, "published_md5": expected_md5,
                        "sha256": actual_sha})
        print(f"verified {site}: {path.stat().st_size} bytes", flush=True)
    (args.output_dir / "archive_checksums.json").write_text(
        json.dumps({"record_url": "https://zenodo.org/records/20513304",
                    "version": "v4", "archives": records}, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
