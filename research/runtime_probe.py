"""Bounded audio runtime diagnosis; no inference, training, or package changes."""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib.metadata as md
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time


PROBES = {
    "lazy_audio_import": "import librosa; print('librosa imported', flush=True); from librosa.core import audio; print('audio imported', flush=True)",
    "lazy_feature_import": "import librosa; print('librosa imported', flush=True); from librosa.feature import spectral; print('spectral imported', flush=True)",
    "numba_import": "import numba; print(numba.__version__, flush=True)",
    "soundfile_decode": "import soundfile as sf; y,sr=sf.read(AUDIO,dtype='float32'); print({'samples':len(y),'sr':sr}, flush=True)",
    "mfcc": "import soundfile as sf; import librosa; y,sr=sf.read(AUDIO,dtype='float32'); print('decoded',len(y),sr,flush=True); x=librosa.feature.mfcc(y=y,sr=sr,n_mfcc=13); print({'shape':x.shape,'finite':bool(__import__('numpy').isfinite(x).all())},flush=True)",
    "load": "import librosa; print('librosa imported',flush=True); y,sr=librosa.load(AUDIO,sr=22050,mono=True); print({'samples':len(y),'sr':sr},flush=True)",
}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--audio', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--timeout', type=float, default=25)
    p.add_argument('--probes', nargs='+', choices=PROBES, default=list(PROBES))
    p.add_argument('--disable-jit', action='store_true')
    p.add_argument('--local-cache', action='store_true')
    args = p.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env.update(OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1')
    if args.disable_jit:
        env['NUMBA_DISABLE_JIT'] = '1'
    if args.local_cache:
        env['NUMBA_CACHE_DIR'] = str(args.output.resolve() / 'numba_cache')
    record = {
        'timestamp_utc': dt.datetime.now(dt.timezone.utc).isoformat(),
        'command': sys.argv, 'python': sys.executable, 'platform': platform.platform(),
        'python_version': sys.version, 'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'audio': str(args.audio.resolve()), 'audio_sha256': hashlib.sha256(args.audio.read_bytes()).hexdigest(),
        'audio_bytes': args.audio.stat().st_size,
        'environment_overrides': {k: env[k] for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMBA_DISABLE_JIT','NUMBA_CACHE_DIR'] if k in env},
        'versions': {}, 'probes': [], 'seed': None, 'purpose': 'bounded compatibility smoke checks, not a research experiment',
    }
    for name in ['numpy','scipy','librosa','soundfile','numba','llvmlite','scikit-learn','birdnet_analyzer','tensorflow','keras','resampy','soxr']:
        try:
            record['versions'][name] = md.version(name)
        except md.PackageNotFoundError:
            record['versions'][name] = None
    for name in args.probes:
        code = ('import faulthandler; faulthandler.enable(); faulthandler.dump_traceback_later(8, repeat=True)\n'
                f'AUDIO={str(args.audio.resolve())!r}\n' + PROBES[name])
        started = time.perf_counter()
        cmd = [sys.executable, '-u', '-c', code]
        try:
            result = subprocess.run(cmd, env=env, capture_output=True, timeout=args.timeout, text=True)
            data = dict(name=name,status='passed' if result.returncode == 0 else 'failed',returncode=result.returncode,stdout=result.stdout,stderr=result.stderr)
        except subprocess.TimeoutExpired as exc:
            as_text = lambda value: value.decode(errors='replace') if isinstance(value, bytes) else (value or '')
            data = dict(name=name,status='timeout',returncode=None,stdout=as_text(exc.stdout),stderr=as_text(exc.stderr))
        data['elapsed_seconds'] = time.perf_counter()-started
        data['command'] = cmd
        record['probes'].append(data)
        (args.output / f'{name}.log').write_text(data['stdout']+'\nSTDERR:\n'+data['stderr'], encoding='utf-8')
        print(name, data['status'], round(data['elapsed_seconds'],2), flush=True)
        (args.output / 'probe.json').write_text(json.dumps(record, indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
