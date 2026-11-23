"""Fetch the three metadata-frozen WABAD 2023 site archives with source MD5 checks."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path

from download_wabad_sites_v4 import BASE, CHUNK, WORKERS, fetch_range, hashes, source_size


ROOT = Path(__file__).resolve().parents[1]
ARCHIVES = {
    "DUNAS": "db16072a71d728eff577da0217a3b831",
    "GLEN": "73062328cc6aedf298af59b76a4df52c",
    "SCHF": "599caadfeecb9673672d11d7a0445ff8",
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path,
                        default=ROOT / "dataset/external_wabad2023_v1/archives")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    records = []
    for site, expected_md5 in ARCHIVES.items():
        target = args.output_dir / f"{site}.zip"
        url = f"{BASE}{site}.zip?download=1"
        if not target.exists():
            part = target.with_suffix(".zip.part")
            size = source_size(url)
            existing = part.stat().st_size if part.exists() else 0
            if existing > size or (existing % CHUNK and existing != size):
                raise ValueError(f"Unaligned partial archive: {part}")
            ranges = [(start, min(start + CHUNK, size) - 1)
                      for start in range(existing, size, CHUNK)]
            print(f"{site}: resuming {existing}/{size} bytes", flush=True)
            with part.open("ab") as stream, ThreadPoolExecutor(max_workers=WORKERS) as workers:
                for first in range(0, len(ranges), WORKERS):
                    batch = ranges[first:first + WORKERS]
                    futures = [workers.submit(fetch_range, url, start, end) for start, end in batch]
                    for (start, _), future in zip(batch, futures):
                        block = future.result()
                        if stream.tell() != start:
                            raise AssertionError("Archive range order changed")
                        stream.write(block)
                        stream.flush()
                    print(f"{site}: {stream.tell()}/{size} bytes", flush=True)
            part.replace(target)
        md5, sha = hashes(target)
        if md5 != expected_md5:
            raise ValueError(f"Published MD5 mismatch for {site}: {md5}")
        records.append({"site": site, "source_url": url, "published_md5": expected_md5,
                        "bytes": target.stat().st_size, "sha256": sha})
        print(f"verified official {site}: {target.stat().st_size} bytes", flush=True)
    payload = {"record_url": "https://zenodo.org/records/20513304", "version": "v4",
               "candidate_rule": "2023 and exactly 60 annotated minutes", "archives": records}
    (args.output_dir / "archive_checksums.json").write_bytes(
        (json.dumps(payload, indent=2) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
