# BirdNET execution environment and reproducibility boundary

Prepared 15 November 2026. The original `ENVIRONMENT_REPORT.md` is the Step 1
audit of the global interpreter **before** this execution setup. It remains an
accurate historical observation. The acoustic budget pilots in
`results/pilot_budget_v1` and `results/reserved_budget_v1` did not use BirdNET.

## Local setup now present

- Local Python: CPython 3.11.9 on Windows x64.
- A repo-local ignored `.venv-birdnet` was created with `--system-site-packages`
  so the already validated NumPy/SciPy/soundfile stack could be reused. This is
  an execution environment, **not** a clean independent reproducibility check.
- Installed into that venv: `birdnet==1.4.0`, `ai-edge-litert==2.3.0`,
  `onnxruntime==1.32.0`, `ordered-set==4.1.0`, `protobuf==7.36.2`,
  `backports.strenum==1.2.8`.
- Inherited relevant packages: `numpy==1.26.4`, `scipy==1.14.1`,
  `soundfile==0.13.1`, `librosa==0.11.0`.
- `pip check` on this inherited environment reports unrelated global conflicts:
  missing TensorFlow for old `birdnet-analyzer`, and global MySQL Connector and
  Streamlit constraints on protobuf. The new BirdNET LiteRT path does not use
  TensorFlow or those unrelated applications. A clean venv from
  `research/birdnet_requirements.txt` should be validated before treating the
  setup as portable.
- Official model: BirdNET acoustic 2.4 FP32 TFLite, downloaded by the official
  `birdnet` loader from Zenodo record 15050749 to ignored
  `models/birdnet_cache`. The package source specifies the archive as
  `BirdNET_v2.4_tflite.zip`, 76,822,925 bytes, with a 51,726,412-byte model
  member. The model and label file SHA-256 hashes must be captured after a
  complete download. The package checks the expected extracted model size and
  label files; our score-cache script records SHA-256 of all files it uses.

## Fixed local commands

Run from the repo root in PowerShell. Set the cache path in the same shell;
the loader uses it across model acquisition and inference.

```powershell
$env:BIRDNET_APP_DATA = (Join-Path (Get-Location) 'models/birdnet_cache')
& .venv-birdnet/Scripts/python.exe research/birdnet_score_cache.py --manifest dataset_manifest.csv --audio-dir dataset/audio --output-dir results/birdnet_scores_150_v1
& .venv-birdnet/Scripts/python.exe research/birdnet_score_cache.py --manifest dataset/reserved_author_disjoint/dataset_manifest.csv --audio-dir dataset/reserved_author_disjoint/audio --output-dir results/birdnet_scores_225_v1
python research/birdnet_budget_compare.py --manifest dataset_manifest.csv --baseline-dir results/pilot_budget_v1 --score-dir results/birdnet_scores_150_v1 --output-dir results/birdnet_budget_150_v1
python research/birdnet_budget_compare.py --manifest dataset/reserved_author_disjoint/dataset_manifest.csv --baseline-dir results/reserved_budget_v1 --score-dir results/birdnet_scores_225_v1 --output-dir results/birdnet_budget_225_v1
```

Use fresh output directory names for repeats. The scripts reject existing output
directories, verify cached file identity and scores, and record source/protocol
hashes. `research/BIRDNET_PROTOCOL_V1.md` was frozen before these model results.
The 150 and 225 collections have already been inspected in the acoustic pilot:
their model-policy results are exploratory, not an untouched holdout estimate.

References: [official BirdNET Python package](https://github.com/birdnet-team/birdnet),
[official model record](https://zenodo.org/records/15050749).
