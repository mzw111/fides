"""Freeze an author-disjoint evaluation candidate list; no audio or labels invented."""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

root = Path(__file__).resolve().parents[1]
pilot_path = root / 'dataset_manifest.csv'
metadata_path = root / 'dataset/metadata/train_metadata.csv'
with pilot_path.open(encoding='utf-8', newline='') as f:
    pilot = list(csv.DictReader(f))
with metadata_path.open(encoding='utf-8', newline='') as f:
    reader = csv.DictReader(f)
    fields = reader.fieldnames
    metadata = list(reader)
authors = {r['author'].strip().casefold() for r in pilot}
species = {r['scientific_name'] for r in pilot}
ids = {r['filename'] for r in pilot}
reserved = sorted((r for r in metadata if r['author'].strip()
                   and r['author'].strip().casefold() not in authors
                   and r['scientific_name'] in species
                   and Path(r['filename']).name not in ids), key=lambda r: r['filename'])
out = root / 'research/reserved_evaluation'
out.mkdir(parents=True, exist_ok=True)
with (out / 'candidate_metadata.csv').open('w', encoding='utf-8', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=fields, lineterminator='\n')
    writer.writeheader()
    writer.writerows(reserved)
record = {
    'status': 'reserved; audio decoding and archive membership not yet validated; no policy results inspected',
    'rule': 'all metadata rows with nonempty normalized author absent from pilot, overlapping primary scientific name, and new basename',
    'count': len(reserved), 'species_counts': dict(sorted(Counter(r['scientific_name'] for r in reserved).items())),
    'pilot_manifest_sha256': hashlib.sha256(pilot_path.read_bytes()).hexdigest(),
    'metadata_sha256': hashlib.sha256(metadata_path.read_bytes()).hexdigest(),
    'candidate_csv_sha256': hashlib.sha256((out / 'candidate_metadata.csv').read_bytes()).hexdigest(),
    'limitation': 'Author string disjointness is a proxy, not verified person/event/site independence. Only a subset of pilot species has eligible recordings. This is a candidate evaluation collection, not a representative biodiversity sample.'
}
(out / 'reservation.json').write_text(json.dumps(record, indent=2)+'\n', encoding='utf-8')
print(json.dumps(record, indent=2))
