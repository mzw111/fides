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
  TensorFlow or those unrelated applications. A separate **clean** venv was
  subsequently built from `research/birdnet_requirements.txt`. Its resolved
  package versions are in `research/birdnet_clean_lock.txt`; `pip check` found
  no broken requirements and BirdNET import passed. The clean one-file smoke
  output is in `results/birdnet_clean_smoke_v1`.
- Official model: BirdNET acoustic 2.4 FP32 TFLite, downloaded by the official
  `birdnet` loader from Zenodo record 15050749 to ignored
  `models/birdnet_cache`. The package source specifies the archive as
  `BirdNET_v2.4_tflite.zip`, 76,822,925 bytes, with a 51,726,412-byte model
  member. The archive download completed and the loader opened the extracted
  `model-fp32.tflite`. Its SHA-256 is
  `55f3e4055b1a13bfa9a2452731d0d34f6a02d6b775a334362665892794165e4c`.
  The package checks the expected extracted model size and label files; our
  score-cache script records SHA-256 of all 28 model/label files it uses.
- A one-file inference smoke run completed on `XC113292.ogg` with 45 saved
  top-five segment rows, source file hash verification and full provenance in
  `results/birdnet_smoke_v1`. This smoke output is not an accuracy estimate.
- The clean venv produced byte-identical `file_scores.csv` (SHA-256
  `74856ad4cf9d43393cc867254fdaecf6641fbbad425f6200b92fd6aa668f6ddd`)
  and `segment_predictions.csv` (SHA-256
  `2d430e106b8a136880b580d40e39f08fddd0bee502c85ed11fb71e1acb611c22`)
  for that same recording. A full 150-file clean rerun then produced
  byte-identical `segment_predictions.csv` (SHA-256
  `613a7de2098272f4724f1d5f34657dce63c9a1a6f2e421741b0ed037a061598a`)
  and `file_scores.csv` (SHA-256
  `416dceeff8faec72133a6de0a06cf283b910616a8c98b26617d497e674b5e259`).
  Reapplying the frozen model policies produced byte-identical 150-file
  selections, metrics, per-species table, combined summary and label cross-tab;
  independent metric reconstruction passed. See
  `results/birdnet_clean_scores_150_v1/` and
  `results/birdnet_clean_budget_150_v1/`. The 225/250 collections were not
  rerun in the clean venv.

## Fixed local commands

Run from the repo root in PowerShell. Set the cache path in the same shell;
the loader uses it across model acquisition and inference.

```powershell
$env:BIRDNET_APP_DATA = (Join-Path (Get-Location) 'models/birdnet_cache')
& .venv-birdnet/Scripts/python.exe research/birdnet_score_cache.py --manifest dataset_manifest.csv --audio-dir dataset/audio --output-dir results/birdnet_scores_150_v1
& .venv-birdnet/Scripts/python.exe research/birdnet_score_cache.py --manifest dataset/reserved_author_disjoint/dataset_manifest.csv --audio-dir dataset/reserved_author_disjoint/audio --output-dir results/birdnet_scores_225_v1
& .venv-birdnet/Scripts/python.exe research/birdnet_score_cache.py --manifest dataset/third_author_disjoint/dataset_manifest.csv --audio-dir dataset/third_author_disjoint/audio --output-dir results/birdnet_scores_250_v1
python research/birdnet_budget_compare.py --manifest dataset_manifest.csv --baseline-dir results/pilot_budget_v1 --score-dir results/birdnet_scores_150_v1 --output-dir results/birdnet_budget_150_v1
python research/birdnet_budget_compare.py --manifest dataset/reserved_author_disjoint/dataset_manifest.csv --baseline-dir results/reserved_budget_v1 --score-dir results/birdnet_scores_225_v1 --output-dir results/birdnet_budget_225_v1
python research/birdnet_budget_compare.py --manifest dataset/third_author_disjoint/dataset_manifest.csv --baseline-dir results/third_budget_v1 --score-dir results/birdnet_scores_250_v1 --output-dir results/birdnet_budget_250_v1
python research/verify_birdnet_budget.py --manifest dataset/third_author_disjoint/dataset_manifest.csv --baseline-dir results/third_budget_v1 --score-dir results/birdnet_scores_250_v1 --results-dir results/birdnet_budget_250_v1
```

Use fresh output directory names for repeats. The scripts reject existing output
directories, verify cached file identity and scores, and record source/protocol
hashes. `research/BIRDNET_PROTOCOL_V1.md` was frozen before these model results.
The 150 and 225 collections have already been inspected in the acoustic pilot:
their model-policy results are exploratory, not an untouched holdout estimate.

References: [official BirdNET Python package](https://github.com/birdnet-team/birdnet),
[official model record](https://zenodo.org/records/15050749).
