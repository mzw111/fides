"""Run pinned official BirdNET 2.4 LiteRT inference and cache file-level scores.

Requires birdnet==1.4.0 in an isolated environment and the official model in
BIRDNET_APP_DATA. Does not use metadata labels in model inference.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.metadata as md
import json
import os
from pathlib import Path
import sys

import birdnet


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument('--manifest', type=Path, required=True)
    p.add_argument('--audio-dir', type=Path, required=True)
    p.add_argument('--output-dir', type=Path, required=True)
    p.add_argument('--max-files', type=int, default=None, help='Smoke check only; omit for full cohort')
    args = p.parse_args()
    if md.version('birdnet') != '1.4.0':
        raise RuntimeError('This protocol requires birdnet==1.4.0')
    with args.manifest.open(encoding='utf-8-sig', newline='') as stream:
        rows = list(csv.DictReader(stream))
    if not rows or len({r['filename'] for r in rows}) != len(rows):
        raise RuntimeError('Manifest must be nonempty with unique filenames')
    if {p.name for p in args.audio_dir.iterdir() if p.is_file()} != {r['filename'] for r in rows}:
        raise RuntimeError('Audio directory membership differs from manifest')
    paths = []
    for row in rows:
        path = args.audio_dir / row['filename']
        if not path.is_file() or path.stat().st_size != int(row['file_size_bytes']) or digest(path) != row['sha256']:
            raise RuntimeError(f'Audio identity check failed: {row["filename"]}')
        paths.append(path)
    if args.max_files is not None:
        if args.max_files < 1:
            raise ValueError('--max-files must be positive')
        paths = paths[:args.max_files]
    if args.output_dir.exists():
        raise FileExistsError(f'Use a new output directory: {args.output_dir}')
    args.output_dir.mkdir(parents=True, exist_ok=False)
    model = birdnet.load('acoustic', '2.4', 'tf', library='litert')
    result = model.predict(paths, top_k=5, n_producers=1, n_workers=1,
                           batch_size=1, overlap_duration_s=0,
                           default_confidence_threshold=0.0,
                           apply_sigmoid=True, sigmoid_sensitivity=1.0,
                           show_stats='minimal')
    if result.get_unprocessed_files():
        raise RuntimeError(f'BirdNET could not process: {sorted(map(str, result.get_unprocessed_files()))}')
    segments_path = args.output_dir / 'segment_predictions.csv'
    result.to_csv(segments_path, silent=True)
    by_file: dict[str, list[tuple[float, str]]] = {path.name: [] for path in paths}
    with segments_path.open(encoding='utf-8-sig', newline='') as stream:
        for hit in csv.DictReader(stream):
            name = Path(hit['input']).name
            if name not in by_file:
                raise RuntimeError(f'Unexpected prediction input: {name}')
            by_file[name].append((float(hit['confidence']), hit['species_name']))
    missing = [name for name, hits in by_file.items() if not hits]
    if missing:
        raise RuntimeError(f'No BirdNET segment rows for {len(missing)} files: {missing[:10]}')
    scores_path = args.output_dir / 'file_scores.csv'
    with scores_path.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=['filename', 'xc_recording_id', 'input_sha256',
                           'max_confidence', 'top_predicted_species', 'segment_detection_rows'], lineterminator='\n')
        writer.writeheader()
        source = {r['filename']: r for r in rows}
        for name in sorted(by_file):
            hits = sorted(by_file[name], key=lambda item: (-item[0], item[1]))
            row = source[name]
            writer.writerow(dict(filename=name, xc_recording_id=row['xc_recording_id'],
                       input_sha256=row['sha256'], max_confidence=hits[0][0] if hits else '',
                       top_predicted_species=hits[0][1] if hits else '', segment_detection_rows=len(hits)))
    model_files = []
    cache = Path(os.environ.get('BIRDNET_APP_DATA', ''))
    if cache.is_dir():
        for item in sorted(cache.rglob('*')):
            if item.is_file() and item.suffix in {'.tflite', '.txt'}:
                model_files.append({'relative_path': str(item.relative_to(cache)), 'bytes': item.stat().st_size,
                                    'sha256': digest(item)})
    if not any(item['relative_path'].endswith('.tflite') for item in model_files):
        raise RuntimeError('Model file missing from pinned cache provenance')
    provenance = {'birdnet_package': md.version('birdnet'), 'ai_edge_litert': md.version('ai-edge-litert'),
        'python': sys.version, 'backend': 'LiteRT', 'model_version': '2.4', 'model_precision': 'fp32',
        'model_source': 'official BirdNET model loader; Zenodo record 15050749',
        'script_sha256': digest(Path(__file__)),
        'protocol_sha256': digest(Path(__file__).with_name('BIRDNET_PROTOCOL_V1.md')),
        'manifest_sha256': digest(args.manifest), 'manifest_rows': len(rows), 'processed_files': len(paths),
        'segment_csv_sha256': digest(segments_path), 'file_scores_csv_sha256': digest(scores_path),
        'inference_kwargs': {'top_k': 5, 'n_producers': 1, 'n_workers': 1,
                             'batch_size': 1, 'overlap_duration_s': 0,
                             'default_confidence_threshold': 0.0, 'apply_sigmoid': True,
                             'sigmoid_sensitivity': 1.0}, 'model_cache_files': model_files}
    (args.output_dir / 'provenance.json').write_text(json.dumps(provenance, indent=2)+'\n', encoding='utf-8')
    print(f'Wrote {len(paths)} file scores to {scores_path}')


if __name__ == '__main__':
    main()
