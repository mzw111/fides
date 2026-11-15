"""Extract only the frozen author-disjoint cohort; preserve the upstream ZIP."""
import argparse
import csv
import hashlib
import json
import zipfile
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('--archive', type=Path, required=True)
args = parser.parse_args()
root = Path(__file__).resolve().parents[1]
manifest = root / 'research/reserved_evaluation/candidate_metadata.csv'
with manifest.open(encoding='utf-8', newline='') as f:
    rows = list(csv.DictReader(f))
out = root / 'dataset/reserved_author_disjoint/audio'
out.mkdir(parents=True, exist_ok=True)
evidence = []
with zipfile.ZipFile(args.archive) as archive:
    for row in rows:
        entry = 'train_audio/' + row['filename']
        name = Path(row['filename']).name
        target = out / name
        payload = archive.read(entry)  # ZIP CRC is checked while reading.
        if target.exists() and target.read_bytes() != payload:
            raise RuntimeError(f'Refusing to overwrite different existing file: {name}')
        if not target.exists():
            target.write_bytes(payload)
        evidence.append({'filename': name, 'archive_member': entry,
                         'sha256': hashlib.sha256(payload).hexdigest(), 'bytes': len(payload)})
(out.parent / 'archive_extraction.json').write_text(json.dumps({
    'archive_name': args.archive.name, 'archive_bytes': args.archive.stat().st_size,
    'note': 'Per-member CRC verified and SHA256 computed. Whole archive hash not computed.',
    'candidate_manifest_sha256': hashlib.sha256(manifest.read_bytes()).hexdigest(),
    'files': evidence}, indent=2)+'\n', encoding='utf-8')
print(f'Extracted {len(evidence)} reserved audio files; originals untouched.')
