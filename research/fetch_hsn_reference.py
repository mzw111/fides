"""Fetch official High Sierras reference metadata and inspect its ZIP by HTTP ranges.

The archive is never downloaded wholesale. Audio extraction, if requested later,
requires an explicit frozen filename list and writes only those original FLACs.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
from pathlib import Path
import zipfile

import requests


RECORD = "https://zenodo.org/records/7525805/files/"
ARCHIVE = RECORD + "soundscape_data.zip?download=1"
METADATA_MD5 = {
    "annotations.csv": "0f300f5536784cc34f51f9f42e80756e",
    "species.csv": "7b534749a91070a9180e7d32be7f3ea9",
    "description.pdf": "4bb248f747fe43a4578052fc7853deaf",
}


class RangeReader(io.RawIOBase):
    def __init__(self, session: requests.Session, url: str):
        self.session, self.url, self.pos = session, url, 0
        r = session.head(url, timeout=30, allow_redirects=True)
        r.raise_for_status()
        self.length = int(r.headers["Content-Length"])

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, offset, whence=io.SEEK_SET):
        new = offset if whence == io.SEEK_SET else self.pos + offset if whence == io.SEEK_CUR else self.length + offset
        if new < 0:
            raise ValueError("negative seek")
        self.pos = new
        return new

    def read(self, size=-1):
        if size is None or size < 0:
            size = self.length - self.pos
        size = min(size, self.length - self.pos)
        if size <= 0:
            return b""
        start, end = self.pos, self.pos + size - 1
        r = self.session.get(self.url, headers={"Range": f"bytes={start}-{end}"}, timeout=120)
        r.raise_for_status()
        expected = f"bytes {start}-{end}/{self.length}"
        if r.status_code != 206 or r.headers.get("Content-Range") != expected or len(r.content) != size:
            raise IOError(f"Invalid range response at {start}-{end}: {r.status_code} {r.headers.get('Content-Range')}")
        self.pos += size
        return r.content


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output-dir", type=Path, required=True)
    args = p.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    with requests.Session() as session:
        for name, expected_md5 in METADATA_MD5.items():
            dest = args.output_dir / name
            if dest.exists():
                data = dest.read_bytes()
            else:
                r = session.get(RECORD + name + "?download=1", timeout=60)
                r.raise_for_status()
                data = r.content
            actual = hashlib.md5(data).hexdigest()
            if actual != expected_md5:
                raise IOError(f"Official MD5 mismatch for {name}: {actual}")
            if not dest.exists():
                dest.write_bytes(data)
            print(f"{name}: {len(data)} bytes, MD5 {actual}, SHA256 {hashlib.sha256(data).hexdigest()}")
        with zipfile.ZipFile(RangeReader(session, ARCHIVE)) as zf:
            entries = [{"filename": x.filename, "compressed_bytes": x.compress_size,
                        "uncompressed_bytes": x.file_size, "crc32": f"{x.CRC:08x}",
                        "header_offset": x.header_offset} for x in zf.infolist()]
        result = {"record": "https://zenodo.org/records/7525805", "archive_url": ARCHIVE,
                  "archive_bytes": 1417361859, "archive_md5_reported": "b7796e5e28d1f6b1a8bb16f0ba294c9d",
                  "entries": entries}
        (args.output_dir / "archive_index.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(f"Indexed {len(entries)} ZIP entries without downloading the archive")


if __name__ == "__main__":
    main()
