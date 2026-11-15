# Reproduce the executed budget experiments

The later BirdNET stage is documented with exact model, environment, manifests and commands in `research/BIRDNET_RUNTIME.md` and `research/BIRDNET_PROTOCOL_V1.md`. Its saved 150, 225 and 250 file score caches and model-policy comparisons are under `results/birdnet_scores_*_v1/` and `results/birdnet_budget_*_v1/`. Run `research/verify_birdnet_budget.py` against each model result directory to independently reconstruct every metric from selected IDs. The third collection's reservation/extraction rule and documented 30 × 10 feasibility failure are in `research/THIRD_COHORT_PROTOCOL_V2.md` and `research/THIRD_COHORT_ATTEMPT.md`; its acoustic baseline is `results/third_budget_v1/` with an exact command in its `REPRODUCE.md`.

The generated `REPORT.md` in `reserved_budget_v1` contains a pilot-default command. Use the exact reserved command below. That report is preserved as an executed artifact; this note corrects its instruction without changing the saved result tables or executed-source hash.

Use Python 3.11 and the versions in `research/requirements.txt`. From the repository root:

```powershell
python -m pip install -r research/requirements.txt
python -m unittest discover -s tests -p test_selection_benchmark.py -v
python research/selection_benchmark.py --output-dir results/pilot_budget_v1_reproduction
```

The reserved collection also requires the separately supplied `birdclef-2023.zip`, which was intentionally omitted from GitHub due to size. The frozen `research/reserved_evaluation/candidate_metadata.csv` identifies the exact 225 source IDs. After placing the archive on your own machine, extract and validate the reserved cohort:

```powershell
python research/extract_reserved_audio.py --archive path/to/birdclef-2023.zip
python validate_dataset.py --audio-dir dataset/reserved_author_disjoint/audio --metadata-csv dataset/metadata/train_metadata.csv --output-dir dataset/reserved_author_disjoint
python research/selection_benchmark.py --manifest dataset/reserved_author_disjoint/dataset_manifest.csv --audio-dir dataset/reserved_author_disjoint/audio --output-dir results/reserved_budget_v1_reproduction --experiment-id RESERVED-BUDGET-225-v1
```

The original commands, source hashes, package versions, seeds, selection tables and figures are in each run directory. Use a new output directory for reproduction to preserve the executed runs. `results/runtime_probe/RUNTIME_DIAGNOSIS.md` gives the optional `NUMBA_CACHE_DIR` workaround for librosa; the selection benchmark uses SciPy and soundfile directly.
