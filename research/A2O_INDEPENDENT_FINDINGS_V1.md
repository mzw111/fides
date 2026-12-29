# A2O independent-source field result: frozen FIDES selection

**Verified 25 November 2026.** The complete [A2O release](https://zenodo.org/records/23108062) was selected as a separate source before its model or FIDES outcomes were examined. The complete-audio protocol, source exceptions, code and policies were committed before inference. The official ZIP, 156 original FLACs and reference joins passed the [source audit](A2O_SOURCE_AUDIT_V1.md). All 981 policy/seed/cap outcomes passed `research/verify_a2o_v1.py`, which rehashed all audio, reconstructed all 153,036 file decisions and checked all 154,017 per-species rows. The exact metric-table SHA-256 is `afcee346c2a2362ed4d940419ecd916ac7850d112383f2d2d834738b59454ca1`.

## Cohort and endpoint

The complete pool has **156 FLACs**, **972,609,810 original compressed bytes**, ten geographic sites, and **157 exact positive expert scientific names**. Audio excluded: **zero**. Exact original-file SHA-256 duplicates within this pool: **zero**, so conservative STRC removes zero additional field bytes. The expert annotations are loaded only after all file choices are written. A species is retained if at least one selected complete file contains a valid positive expert interval for that scientific name. This measures preservation of documented species in selected original files, not automatic BirdNET accuracy, ecological abundance or streaming performance. Exactly **146/157** expert names match the pinned BirdNET label vocabulary by scientific-name string; the primary endpoint still counts all 157.

The 5% cap is `floor(0.05 × 972,609,810) = 48,630,490` bytes. The 10% cap is **97,260,981** bytes. These are ceilings; actual selected bytes vary because files are whole. The nominal 95% or 90% limit on potential upload bytes comes from the cap, not from STRC or a faster network.

## Main comparison at equal within-pool byte caps

| Frozen rule | 5%: species / 157 | 5%: selected bytes | 10%: species / 157 | 10%: selected bytes |
|---|---:|---:|---:|---:|
| Fixed 0.5 predicted + 0.5 acoustic hybrid AFC | 62 | 48,565,874 | **83** | 97,042,930 |
| Predicted-label coverage per byte | **64** | 47,647,207 | 75 | 97,034,769 |
| Acoustic facility per byte | 49 | 48,553,259 | 72 | 96,941,404 |
| Confidence first | 39 | 48,144,778 | 73 | 96,915,618 |
| Confidence per byte | 11 | 47,881,217 | 15 | 97,229,955 |
| Historical fixed 0.65 confidence + 0.35 acoustic SNS per byte | 12 | 47,686,034 | 19 | 96,536,591 |
| Smallest first | 11 | 46,150,994 | 14 | 95,852,302 |
| Artificial filename order | 20 | 48,622,247 | 51 | 97,184,980 |
| Site-proportional hybrid AFC, secondary | 7 | 25,595,123 | 63 | 74,848,691 |
| Random order, 100 fixed seeds | mean 43.56; range 18–72 | cap-respecting by seed | mean 69.49; range 44–95 | cap-respecting by seed |

At **5%**, prediction-only coverage beats the fixed hybrid by 2 species while using 918,667 fewer bytes. At **10%**, the unchanged hybrid beats prediction-only by 8 species while using 8,161 more bytes; both fit the same 97,260,981-byte ceiling. Thus A2O gives a budget-dependent transfer result, not a universal hybrid win. The site-proportional variant sends substantially fewer bytes than the pooled policies at tight caps because ten independent site caps strand capacity; its species count is not an equal-used-byte advantage. The historical confidence/SNS AFC scores are weak on this source.

## Full prespecified cap curve

All values below are expert species retained out of 157. The complete per-policy selected-byte and selected-file values for every cap are in `results/a2o_fusion_v1/all_cap_summary.json`; that file is derived only from an independently verified metric table. The 100-seed random column is descriptive variation of order on this fixed pool, **not** a confidence interval for unseen sites.

| Original-byte cap | Hybrid AFC | Predicted coverage | Acoustic facility | Confidence first | Smallest first | Site AFC | Historical confidence/SNS AFC | Random mean |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00 |
| 1% | 17 | **18** | 5 | 13 | 5 | 2 | 5 | 9.20 |
| 2% | **32** | **32** | 13 | 26 | 8 | 3 | 8 | 19.25 |
| 5% | 62 | **64** | 49 | 39 | 11 | 7 | 12 | 43.56 |
| 10% | **83** | 75 | 72 | 73 | 14 | 63 | 19 | 69.49 |
| 25% | **126** | 121 | 115 | 109 | 43 | 117 | 74 | 106.30 |
| 50% | **142** | 140 | 139 | 135 | 114 | **142** | 125 | 133.56 |
| 75% | 155 | **156** | 151 | 153 | 137 | 152 | 142 | 148.37 |
| 100% | 157 | 157 | 157 | 157 | 157 | 157 | 157 | 157.00 |

## What this changes in the paper

A2O is a **fourth independently released source collection**, yielding five evaluated pools because the two WABAD pools share one release. The fixed hybrid's exploratory High Sierras/CEB gains did not consistently transfer to WABAD new sites; A2O supplies a genuinely separate-source test. It supports the narrower claim that **prediction plus acoustic coverage can help at some caps** (10% and 25% here), while prediction-only is better at others (1%, 5%, 75%). Predicted-label coverage again greatly exceeds smallest-first at tight caps, but random-order maxima can surpass a fixed method on this one pool, and no policy dominates all collections/caps. The contribution is a controlled, reproducible comparison and an honest transfer boundary, not a newly proven optimizer.

## Limits and reproducibility

The source's released audio dates are 2019–2023; A2O is a new *source* relative to earlier FIDES field corpora, but item-level exclusion from BirdNET's training audio is unproven. The release intentionally samples complex spring soundscapes, so its distribution is not representative of every continuous field stream. Expert positive intervals document events; the method has no exhaustive biological rarity labels. The acoustic term reflects resemblance, not ecological novelty. Source point-condition names have a recorded three-point discrepancy and 156 negative-only intervals on one file overrun its decoded duration by 0.158 s; no positive interval is invalid. The full source anomaly ledger is preserved.

The algorithm was run offline on a workstation with the pinned BirdNET 2.4 FP32 LiteRT model, 64-dimensional acoustic summaries and original compressed-byte caps. It did not measure fog hardware, radio delivery, latency, energy, online arrival decisions, or cross-sensor same-event STRC. Unity or a network simulation would test such systems claims; neither can validate the expert-species endpoint above.

Regeneration order: download and audit the exact source (`research/download_a2o_v1.py`, `research/audit_a2o_source_v1.py`); run `research/birdnet_score_cache.py` with the frozen manifest and model cache; run `research/evaluate_a2o_v1.py`; run `research/verify_a2o_v1.py`; then run `research/summarize_a2o_v1.py`. `results/birdnet_scores_a2o_v1/provenance.json` pins the inference inputs and model, and `results/a2o_fusion_v1/provenance.json` records code, source, features and output hashes. Keep all nine caps and negative results when citing this study.
