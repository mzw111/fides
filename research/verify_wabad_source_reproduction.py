"""Re-extract WABAD source audio in a temporary root and compare committed audits."""

from __future__ import annotations

import os
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "dataset/external_wabad_v4"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def link_or_copy(original: Path, target: Path) -> None:
    if not original.is_file():
        raise FileNotFoundError(original)
    try:
        os.link(original, target)
    except OSError:
        shutil.copy2(original, target)


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="wabad_source_repro_", dir=ROOT) as temporary:
        target = Path(temporary).resolve()
        if target.parent != ROOT.resolve():
            raise AssertionError("Temporary reproduction path escaped the repository")
        (target / "archives").mkdir()
        (target / "reference").mkdir()
        for name in ("DEVA.zip", "PGF.zip", "archive_checksums.json"):
            link_or_copy(SOURCE / "archives" / name, target / "archives" / name)
        for name in ("Metadata.csv", "Pooled annotations.csv"):
            link_or_copy(SOURCE / "reference" / name, target / "reference" / name)
        for name in ("manifest.csv", "source_audit.json"):
            link_or_copy(SOURCE / name, target / name)
        command = [sys.executable, str(ROOT / "research/extract_wabad_2024.py"),
                   "--root", str(target)]
        result = subprocess.run(command, cwd=ROOT, capture_output=True,
                                text=True, check=True)
        if (len(list((target / "audio").glob("*.wav"))) != 60
                or (target / "manifest.csv").read_bytes() != (SOURCE / "manifest.csv").read_bytes()
                or (target / "source_audit.json").read_bytes() != (SOURCE / "source_audit.json").read_bytes()):
            raise AssertionError("Regenerated WABAD source files differ from committed audit")
        print(result.stdout.strip())
        print("Passed: 60 WAVs fully decoded; regenerated manifest and audit match committed bytes")
    record = {"status": "passed", "regenerated_wav_count": 60,
              "source_archive_sha256": {site: sha(SOURCE / "archives" / f"{site}.zip")
                                        for site in ("DEVA", "PGF")},
              "manifest_sha256": sha(SOURCE / "manifest.csv"),
              "source_audit_sha256": sha(SOURCE / "source_audit.json"),
              "extractor_sha256": sha(ROOT / "research/extract_wabad_2024.py"),
              "verifier_sha256": sha(Path(__file__)), "python": sys.version}
    output = SOURCE / "source_reproduction_verification.json"
    content = (json.dumps(record, indent=2) + "\n").encode("utf-8")
    if output.exists():
        if output.read_bytes() != content:
            raise FileExistsError(f"Existing source reproduction record differs: {output}")
    else:
        output.write_bytes(content)


if __name__ == "__main__":
    main()
