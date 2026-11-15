# Runtime diagnosis, 15 November 2026

**Verified from bounded local execution:** the existing Python audio feature stack works when Numba's cache is directed into a writable workspace directory. BirdNET inference remains unrun because TensorFlow and model weights are absent. No packages were changed, no inference was performed, and original audio/notebooks were unchanged.

## Exact probe scope and evidence

One recording only: `dataset/audio/XC157013.ogg`, 19,560 bytes, SHA-256 `3d294bedceccdf92d97576022629771912a724af23430b802b3c45584dc85d63`. This is a runtime smoke check, not a dataset experiment or an accuracy/retention result. Seed is not applicable. Code version, invocation, package versions, elapsed times, output, errors, input hash, environment overrides, and script SHA-256 are saved in `baseline/probe.json` and `local_cache/probe.json`; individual `.log` files retain faulthandler stack dumps. The very first probe-driver invocation failed in its exception serialization (`str` versus `bytes`); that driver bug was corrected before the saved baseline and local-cache runs.

| Operation | Baseline | Workspace cache |
|---|---|---|
| librosa lazy audio import | Timeout at 18 s | Passed, 9.12 s |
| librosa lazy feature import | Timeout at 18 s | Passed, 21.83 s |
| soundfile full decode | Passed, 0.50 s, 66,038 samples at 32 kHz | Not repeated |
| librosa MFCC on full soundfile-decoded recording | Not attempted | Passed, 5.95 s, shape 13 x 129, all finite |
| librosa.load with default soxr resampling to 22,050 Hz | Not attempted | Passed, 4.54 s, 45,505 samples |

Baseline dumps at both 8 and 16 seconds locate the blocking operation at `tempfile._mkstemp_inner` through Numba's `caching.ensure_cache_path`, `InTreeCacheLocator.from_function`, and `librosa/core/notation.py:1014`. Numba was trying to ensure a writable in-tree cache during lazy import. The underlying OS reason for this temporary-file delay was not independently established. A restricted global cache write is consistent with the observed environment; package incompatibility was not demonstrated.

Setting `NUMBA_CACHE_DIR` before importing Numba/librosa eliminated that blocked path. First imports then compiled gufuncs; the 8-second faulthandler dumps in **passed** local-cache logs reflect ongoing compilation, not process timeouts. Exit status zero and saved final output establish completion.

Reusable PowerShell invocation from the repository root:

```powershell
$env:NUMBA_CACHE_DIR = Join-Path (Get-Location) 'results/runtime_cache/numba'
$env:OMP_NUM_THREADS = '1'
$env:OPENBLAS_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
& 'C:\Users\mzwad\AppData\Local\Programs\Python\Python311\python.exe' research/runtime_probe.py --audio dataset/audio/XC157013.ogg --output results/runtime_probe/recheck --local-cache --probes mfcc load --timeout 45
```

`--local-cache` chooses `<output>/numba_cache` for probe subprocesses. Production scripts should similarly set the environment variable **before** audio imports. Generated cache contents are disposable, platform-specific runtime artifacts, not research evidence.

## Observed versions

CPython 3.11.9 x64; NumPy 1.26.4; SciPy 1.14.1; librosa 0.11.0; soundfile 0.13.1; Numba 0.65.0; llvmlite 0.47.0; scikit-learn 1.7.1; resampy 0.4.3; soxr 1.0.0; BirdNET Analyzer 2.4.0; Keras 3.14.0. TensorFlow is absent. These are observed versions, not a complete independently validated environment lock.

## BirdNET source and acquisition requirements

**Verified by installed source/metadata inspection:** Analyzer 2.4.0 declares `tensorflow>=2.20`, `librosa>=0.11`, resampy, tqdm, pandas, matplotlib, and kagglehub. Its `model.py` imports both Keras and TensorFlow unconditionally; using a `.tflite` model does not remove that import requirement. `tflite_runtime` alone is therefore insufficient for this unmodified Analyzer package.

The configured classifier is BirdNET GLOBAL 6K **V2.4 FP32**, basename `BirdNET_GLOBAL_6K_V2.4_Model_FP32.tflite`; English labels basename `BirdNET_GLOBAL_6K_V2.4_Labels.txt`. Default input is mono 48,000 Hz, 3-second windows (144,000 samples), no overlap, minimum 1 second then padding, zero-noise padding, sigmoid sensitivity 1, batch 1, TFLite threads 1. Its normal audio loader explicitly uses `res_type='kaiser_fast'`; the soxr probe above does not establish that exact inference preprocessing path. Metadata filtering, label filtering, thresholds, recording aggregation, and preprocessing must be pinned explicitly in any future run.

For controlled model loading, put externally acquired model artifacts under a workspace path such as `models/birdnet/V2.4/`, then set `cfg.MODEL_PATH`, `cfg.BIRDNET_MODEL_PATH`, `cfg.LABELS_FILE`, `cfg.BIRDNET_LABELS_FILE`, `cfg.SAMPLE_RATE=48000`, `cfg.SIG_LENGTH=3.0`, and `cfg.USE_PERCH=False` explicitly before the low-level model loader. With no location filtering, the metadata model is unnecessary; if location/week filtering is enabled it additionally needs `BirdNET_GLOBAL_6K_V2.4_MData_Model_V2_FP16.tflite`. Whether direct low-level loading succeeds remains **unverified** until TensorFlow and weights are installed.

`utils.ensure_model_exists()` points at `https://tuc.cloud/index.php/s/886x39f5N3sdsAM/download/V2.4.zip`. It validates a long list of SavedModel, TFJS, FP16, FP32 and INT8 assets, downloads the entire ZIP to package-local `checkpoints`, extracts it, and removes the ZIP. This is not a minimal model acquisition path and does not pin an archive/model hash. No request/download was performed and archive size is unknown. Public labels/model weights must be acquired through a controlled download retaining URL, timestamp, archive SHA-256, individual model SHA-256 and label SHA-256 before inference.

No `.tflite`, `.pb`, or checkpoint files were returned by an `rg --files` search of the supplied `C:/Users/mzwad/OneDrive/Desktop/capstone` tree. It contains the Analyzer source and translated label files. Installed package `checkpoints` and checked user cache paths (`.cache/kagglehub`, `.cache/birdnet`, `AppData/Local/kagglehub`) were absent. This is a bounded search of these paths, not a whole-machine assertion.

Inspected installed-source SHA-256 values:

- `config.py`: `4de69bf0f40010d9c2fc6636e2c7243965560f2c5d381ec79873d0243c8f8e8c`
- `model.py`: `7da210729c523dc2d64a0e9b7ee683b328595325b03649235c2d0c3e57709164`
- `utils.py`: `82a79c207e36c06bae15e9495e037159fa125f29660670694f8f44d8fe8290be`

## Next environment action

Proceed with MFCC/static policy baselines using the existing verified stack and workspace Numba cache. For BirdNET, create a separate workspace Python 3.11 environment and resolve **pinned** `birdnet_analyzer==2.4.0`, a CPU `tensorflow==2.20.0` candidate satisfying its declared lower bound, and `numpy==1.26.4` plus the verified audio versions. Save pip's resolution report and freeze all transitive dependencies; do an isolated TensorFlow import and 48 kHz kaiser-fast audio smoke check before model acquisition. TensorFlow 2.20.0 is a proposed pin, not an installed/tested compatibility result. A complete install lock cannot honestly be claimed from the present evidence. No global package updates are needed for the verified baseline path.
