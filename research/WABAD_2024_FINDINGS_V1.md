# WABAD 2024 two-site field evaluation: verified mixed result

Completed 19 November 2026 under the [pre-outcome protocol](WABAD_2024_PROTOCOL_V1.md) and [source audit](WABAD_2024_SOURCE_AUDIT.md). This is a **third, separate** expert-annotated field collection: all 60 original 2024 DEVA/PGF WAVs from [WABAD v4](https://zenodo.org/records/20513304), totaling **317,546,280 original WAV bytes**, with **33 distinct expert-documented species** across the two sites. Each WAV is exactly **5,292,438 bytes**, 60 seconds, mono, 44.1 kHz. Zero files were excluded.

The pinned BirdNET acoustic model 2.4 FP32 LiteRT scored all 60 files (`birdnet==1.4.0`; model SHA-256 `55f3e4055b1a13bfa9a2452731d0d34f6a02d6b775a334362665892794165e4c`). The exact same nine byte caps and frozen policies as the HSN/CEB evaluations produced **963 runs for the combined 60-file pool, 963 for DEVA, and 963 for PGF**. The independent verifier reconstructed **2,889 metric runs and 115,560 file-selection rows**, checked source and result hashes, and passed (`results/wabad2024_external_v1/verification.json`). Expert labels were loaded only after all policy choices existed.

## Primary combined-pool endpoint

Values are expert-documented species retained **of 33**, under original WAV byte caps. At each cap all policies select the same number of files because every WAV cost is identical. The 0% and 1% caps fit no file; the 100% cap uploads all 60 and retains 33/33.

| WAV byte cap | Selected whole files | Predicted-label coverage / byte | Confidence first | Acoustic facility / byte | Historical AFC | Smallest first | Random mean, 100 seeds |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 2% | 1 | 4 | 5 | **7** | 6 | 4 | 4.78 |
| 5% | 3 | 12 | 11 | **14** | 11 | 6 | 10.88 |
| 10% | 6 | 16 | 18 | **19** | 16 | 13 | 16.57 |
| 25% | 15 | 26 | **28** | 26 | 26 | 18 | 24.19 |
| 50% | 30 | **30** | **30** | 29 | **30** | 19 | 29.23 |
| 75% | 45 | **33** | 32 | **33** | **33** | 29 | 31.62 |

The table's random means are descriptive outcomes from fixed random orders on these 60 files, **not** confidence intervals for new sites. At 5%, 38/100 random orders matched or exceeded the coverage policy's 12 species; at 10%, 64/100 matched or exceeded its 16. Thus this third cohort does **not** reproduce a clear predicted-label-coverage advantage over random ordering, confidence-first, or the acoustic baseline at 5–10%. The acoustic baseline leads at both caps. The prediction-based rule beats the deterministic smallest-first count, but that comparison needs the tie warning below.

At the combined 5% cap **15,877,314 bytes** are uploaded (three files); at 10% **31,754,628 bytes** (six files). There is no byte-use advantage between policies within this cohort. Full policy rows, selected filenames, per-species file/window counts and original-byte totals are saved in `results/wabad2024_external_v1/`.

The [low-cap figure](../results/wabad2024_external_v1/wabad_budget_low.png) and [full-cap figure](../results/wabad2024_external_v1/wabad_budget_full.png) show the combined and separate site curves as percentages of their **own** documented-species denominators. The PNG and SVG files were generated only from the verified `metrics.csv` by `research/render_wabad_paper_figure.py` using Python with matplotlib 3.9.2; no values were typed into the figures.

## Secondary site analyses

Site species denominators are **19 DEVA** and **26 PGF**; they are never added to obtain the combined denominator because species overlap. Site-specific caps use each 30-file WAV byte total.

| Site and cap | Coverage | Confidence first | Acoustic facility | Smallest first | Random mean |
|---|---:|---:|---:|---:|---:|
| DEVA, 5% (1 WAV) | 4/19 | 6/19 | **7/19** | 4/19 | 5.08/19 |
| DEVA, 10% (3 WAVs) | 9/19 | 10/19 | **13/19** | 6/19 | 9.71/19 |
| DEVA, 25% (7 WAVs) | 14/19 | **16/19** | **16/19** | 15/19 | 13.77/19 |
| DEVA, 50% (15 WAVs) | 15/19 | **19/19** | 18/19 | 18/19 | 17.36/19 |
| PGF, 5% (1 WAV) | 5/26 | 5/26 | 4/26 | 5/26 | 4.53/26 |
| PGF, 10% (3 WAVs) | 11/26 | 11/26 | 9/26 | 9/26 | 10.11/26 |
| PGF, 25% (7 WAVs) | 17/26 | **18/26** | 16/26 | 16/26 | 15.61/26 |
| PGF, 50% (15 WAVs) | **24/26** | **24/26** | 22/26 | 21/26 | 20.59/26 |

The two sites disagree in policy ranking. On DEVA, coverage falls below confidence and acoustic selection at 5–10% and below even smallest-first at 50%; on PGF it is tied with confidence at 5–10% and with confidence at 50%. These are two predeclared sites in one region, not a statistical sample of world habitats.

## Interpretation and limitations

All WAV costs are identical, so **smallest-first is exactly filename order under its declared tie rule**. Filenames group by site: at the combined 50% cap it selects all 30 DEVA files and zero PGF files, retaining only 19/33 combined species. The separate artificial filename-order policy has the same selections. Random-order variation and site-specific analyses are more informative comparators here. The deterministic size baseline is retained because it was predeclared, but its poor pooled result must not be used as the sole evidence of method superiority.

The pinned BirdNET scientific-name list matches **18/33** expert names exactly (14/19 DEVA; 12/26 PGF), compared with 21/21 HSN and 55/58 CEB exact-name matches. This is an *exact string* sensitivity check, not an adjudicated taxonomy crosswalk or proof that the model lacks the underlying taxa. At 5% combined bytes, acoustic facility retains 14 documented names but only 6 of the 18 exact-name matches; predicted-label coverage retains 12 total and 8 exact matches. This may help explain different proxy behavior, but the study does not establish causality. Source annotations are positive boxes and do not certify absence of all unboxed species.

BirdNET's [official model documentation](https://github.com/birdnet-team/birdnet/blob/main/docs/models.rst) dates acoustic model 2.4 to **June 2023**, while official WABAD metadata records these sites in **2024**. This is stronger temporal separation than the older cohorts, but no public item-level model-training manifest proves zero overlap. Both sites are in New Caledonia. No STRC, biological SNS, fog hardware, network transmission, energy, or Unity performance follows from these offline selection outcomes.

## Reproduction

From the repository root in the pinned environment, after regenerating and validating the source archives/audio as described in the source audit, use new output directory names:

```powershell
$env:BIRDNET_APP_DATA=(Resolve-Path models\birdnet_cache).Path
& .venv-birdnet-clean\Scripts\python.exe research\birdnet_score_cache.py --manifest dataset\external_wabad_v4\manifest.csv --audio-dir dataset\external_wabad_v4\audio --output-dir results\birdnet_scores_wabad2024_reproduction
& .venv-birdnet-clean\Scripts\python.exe research\evaluate_wabad_2024.py --manifest dataset\external_wabad_v4\manifest.csv --audio-dir dataset\external_wabad_v4\audio --reference-csv 'dataset\external_wabad_v4\reference\Pooled annotations.csv' --score-dir results\birdnet_scores_wabad2024_reproduction --output-dir results\wabad2024_external_reproduction
& .venv-birdnet-clean\Scripts\python.exe research\verify_wabad_2024.py --manifest dataset\external_wabad_v4\manifest.csv --reference-csv 'dataset\external_wabad_v4\reference\Pooled annotations.csv' --results-dir results\wabad2024_external_reproduction --model-labels models\birdnet_cache\acoustic-models\v2.4\tf\labels\en_us.txt --output results\wabad2024_external_reproduction\verification.json
```

`results/birdnet_scores_wabad2024_v1/provenance.json` and `results/wabad2024_external_v1/provenance.json` record input, code, model, configuration and output hashes. The 60 original WAVs remain outside Git; official archive identifiers and per-file hashes allow regeneration.
