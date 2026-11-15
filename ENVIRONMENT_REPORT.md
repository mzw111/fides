# FIDES environment validation report

**Historical Step 1 snapshot.** This report describes the global interpreter before research execution. A later repo-local `birdnet==1.4.0`/LiteRT environment and official BirdNET 2.4 FP32 model now run successfully; see `research/BIRDNET_RUNTIME.md` and the verified score caches. The original snapshot below is retained for provenance.

Audit date: 2026-11-15. No packages were installed, upgraded, or removed. No BirdNET inference or research experiment was run.

## Observed runtime

| Component | Observed version/status | Validation |
|---|---|---|
| Operating system | Windows 10 x64, build 26200 | Python reports Windows 10 platform. |
| Python | CPython 3.11.9, 64-bit | The interpreter was invoked directly; `py -0p` reports no registered installations. |
| pip | 25.3 | Present in this interpreter. |
| NumPy | 1.26.4 | Import succeeds. |
| SciPy | 1.14.1 | Import succeeds alongside NumPy. |
| librosa | 0.11.0 | Import succeeds. A real-file `librosa.load` and a direct-file MFCC smoke call did not finish within the observation window and were interrupted. Thus runtime compatibility is not fully established despite successful imports. `soundfile` decoded the same test file successfully. |
| scikit-learn | 1.7.1 | Import succeeds; `StandardScaler` smoke operation succeeds. |
| pandas | 2.2.2 | Installed. Dataset validation used Python's CSV reader. |
| soundfile | 0.13.1 | Import succeeds; all 150 OGG files were fully decoded during validation. |
| Numba | 0.65.0 | Installed; feature-call delay may involve first-call compilation, but that cause was not established. |
| BirdNET Analyzer | 2.4.0 | Installed as `birdnet_analyzer`; matching capstone checkout declares 2.4.0. |
| TensorFlow | Not installed | Required by the installed BirdNET Analyzer package metadata (`tensorflow>=2.20`). BirdNET inference cannot run in the observed interpreter. |
| PyTorch | 2.11.0+cpu | Import succeeds; CPU build only. `torch.cuda.is_available()` is false and `torch.version.cuda` is `None`. |
| FFmpeg / ffprobe | Not found on PATH | Not needed to validate/read the supplied OGG files through soundfile. The historical notebook conversion path uses FFmpeg, so that path cannot be reproduced as-is in this environment. |
| CUDA | Unavailable in observed PyTorch runtime | Native Windows TensorFlow GPU is not supported for TensorFlow releases after 2.10; use CPU or a separately validated WSL2/Linux CUDA environment if acceleration is needed. |

Package presence was read from installed distribution metadata. Import checks were run only for the relevant audio/ML stack. The full unrelated global package set was not frozen into this project because it is not a project-specific environment.

## BirdNET local reproducibility assessment

**Not runnable reproducibly in the current interpreter.** BirdNET Analyzer 2.4.0 is installed, but TensorFlow is absent. No model weight files were found in the installed analyzer package, and no BirdNET model files were found in the checked KaggleHub cache locations. Model acquisition and checksum pinning have therefore not been verified. The package itself declares `tensorflow>=2.20`; its dependency is not satisfied here.

The minimum next environment change is an isolated Python 3.11 x64 environment with a pinned BirdNET Analyzer 2.4.0 and a compatible Windows CPU TensorFlow release at or above 2.20, followed by a controlled import/model-load check. Keep the existing global interpreter untouched. Pin the exact model artifact/release and SHA-256 after acquisition. Add a pinned FFmpeg binary only if the original notebook conversion path is retained; it is not required for this manifest workflow. No installation is authorized or performed in this validation step.

The official TensorFlow install guide lists Windows x64 Python 3.11 wheels and states that native-Windows GPU support ended after TensorFlow 2.10; newer Windows use is CPU-only or via WSL2 for GPU ([TensorFlow pip installation](https://www.tensorflow.org/install/pip)). The minimum TensorFlow version above comes from the installed BirdNET Analyzer 2.4.0 package metadata and its supplied source checkout.

## Compatibility result

- NumPy, SciPy, scikit-learn, soundfile, and PyTorch imports pass in this interpreter.
- librosa 0.11.0 imports with NumPy 1.26.4 and SciPy 1.14.1. However, representative `librosa.load` / MFCC calls did not complete in the observation window; this is recorded as **inconclusive**, not passed. The direct soundfile decode for `XC157013.ogg` succeeded (66,038 samples at 32,000 Hz).
- BirdNET Analyzer inference is **blocked** by missing TensorFlow and unverified model weights.
- FFmpeg-based notebook preprocessing is **not available on PATH**.

## Regeneration environment

`environment.yml` describes the minimal pinned Python environment for regenerating the audio manifest and report with `validate_dataset.py`. It intentionally does not install BirdNET or TensorFlow. Follow the command in `DATASET_VALIDATION_REPORT.md` and pass the existing audio/metadata paths. A BirdNET execution environment should be created separately after approval and after validating the exact TensorFlow/model combination.
