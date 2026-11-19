# STRC-GROUPED-150-v1: verified synthetic-lineage result

Completed 19 November 2026 under `STRC_GROUPED_150_PROTOCOL_V1.md`, written before feature extraction or outcomes. All 150 local OGG sources matched the validated manifest and independent metadata labels. The benchmark used five source-grouped folds, training-original-only scaling and thresholds, complete-file 78D MFCC statistics, and deterministic constructed exact/noise/shift variants. No source variant crossed folds. `results/strc_grouped_150_v1/verification.json` independently reconstructed all **2,775** saved decisions and rehashed all **150** original audio files; status `passed`.

| Endpoint | Flagged / total | Rate |
|---|---:|---:|
| Exact in-memory source copies | 150 / 150 | 100% |
| Same-source 20 dB SNR gain/noise variants | 75 / 150 | 50% |
| Same-source 10 dB SNR gain/noise plus 0.25 s shift | 33 / 150 | 22% |
| Distinct XC-ID original pairs flagged (proxy negatives) | 30 / 2,175 | 1.38% |
| Same-species, distinct XC-ID pairs flagged | 10 / 158 | 6.33% |
| Different-species, distinct XC-ID pairs flagged | 20 / 2,017 | 0.99% |
| Held-out originals flagged against training-only original bank | 50 / 150 | 33.33% |

The threshold was the first percentile of training distinct-source pair distances with a strict less-than decision (fold thresholds 4.7838–5.1636). It was **not** calibrated for the nearest of 120 bank entries. The high train-bank flag rate is consistent with a multiple-comparison effect; that explanation is an inference, not an isolated causal test. The transformation recall also falls sharply as corruption increases. An automatic near-duplicate deletion stage using this rule is therefore **not validated**. Keep it out of the integrated operational pipeline. Exact raw-byte SHA-256 matching remains a safe, narrow identity check for byte-identical copies; it cannot catch changed audio.

These positives are constructed from each file and are valid same-source lineage labels. Distinct XC IDs establish different recording origins but do not prove different real ecological events or sensors. Thus the proxy false-positive rates are not measured cross-sensor event error rates. The result does not verify the historical 161-example slide benchmark or claim real duplicate detection. No BirdNET, SNS, AFC, byte selection or network result was produced by this STRC experiment.

Reproduce from the repository root with the pinned clean Python environment and a **new output directory**:

```powershell
& .venv-birdnet-clean\Scripts\python.exe research\strc_grouped_150_v1.py --manifest dataset_manifest.csv --audio-dir dataset\audio --output-dir results\strc_grouped_150_v1_reproduction
& .venv-birdnet-clean\Scripts\python.exe research\verify_strc_grouped_150_v1.py --results-dir results\strc_grouped_150_v1_reproduction --manifest dataset_manifest.csv --audio-dir dataset\audio
```

The output directory contains the source folds, features, fold thresholds, per-pair decisions, summary, environment/input/code hashes, and independent verification record. A future threshold calibrated to nearest-bank behavior must be treated as a **new design after seeing this result** and tested on a separate reserved cohort before any held-out performance claim.
