# CEB expert-labeled soundscapes: verified external selection result

Completed 16 November 2026 under the pre-outcome `research/CEB_EXTERNAL_PROTOCOL_V1.md`. This is a **separate 147-file Central European Birds test-soundscape cohort** and must not be pooled with High Sierras or the 150/225/250 OGG collections.

## Cohort and verification

- All **147 original FLAC files** were present in the frozen manifest and BirdNET output. Original byte total: **493,367,331**.
- The reference CSV has 15,064 rows: **15,046 valid** annotations and **18 zero-area boxes**, which the frozen primary endpoint excludes.
- The valid reference contains **58 named species** and **1,018 species-file presences**. The English BirdNET vocabulary exactly matches 55/58 names; the all-58 result remains primary.
- Pinned BirdNET 2.4 FP32 LiteRT scored all 147 files using the frozen inference settings. Score provenance and model hashes are in `results/birdnet_scores_ceb_v1/provenance.json`.
- The frozen selector and baselines produced **963 policy/seed/cap runs** across nine original-FLAC byte caps. `research/verify_ceb_external.py` independently reconstructed all 963 metrics from **141,561 file-selection rows** and **55,854 per-species rows**. Verification passed; see `results/ceb_external_v1/verification.json`.

## Primary endpoint: named valid species retained

| FLAC byte cap | Predicted-label coverage per byte | Confidence-first | Acoustic facility per byte | FIDES-inspired confidence/novelty per byte | Confidence per byte | Smallest-first | Random mean (100 seeds) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1% | 9/58 | 2/58 | 9/58 | 10/58 | 3/58 | 3/58 | 6.99/58 |
| 2% | 20/58 | 17/58 | 18/58 | 19/58 | 9/58 | 9/58 | 14.01/58 |
| 5% | **29/58** | **31/58** | 23/58 | 22/58 | 14/58 | 11/58 | 22.56/58 |
| 10% | **37/58** | 35/58 | 26/58 | 30/58 | 23/58 | 25/58 | 29.46/58 |
| 25% | 43/58 | 46/58 | 41/58 | 44/58 | 43/58 | 43/58 | 40.40/58 |
| 50% | 47/58 | 51/58 | 47/58 | 53/58 | 53/58 | 52/58 | 48.51/58 |
| 75% | 52/58 | 57/58 | 53/58 | 58/58 | 58/58 | 58/58 | 54.10/58 |

At the **5% cap (24,668,366 bytes)**, predicted-label coverage retained 29 species, exceeding smallest-first (11), acoustic facility (23), FIDES-inspired (22), confidence-per-byte (14), and the random mean (22.56). It trailed confidence-first (31). At **10% (49,336,733 bytes)**, it retained 37 species, above confidence-first (35), smallest-first (25), acoustic facility (26), FIDES-inspired (30), confidence-per-byte (23), and the random mean (29.46). The random means summarize 100 fixed randomized orders on these files; their seed variation is not a confidence interval for new collections.

The predicted-label coverage selector used 7 files / 22,958,763 bytes at 5% and 15 files / 48,301,211 bytes at 10%. Its species-file presences retained were 64/1,018 and 140/1,018, respectively. Smallest-first retained 28/1,018 at 5% and 72/1,018 at 10%. Macro species-file retention was 0.0689 versus 0.0292 at 5%, and 0.1379 versus 0.0859 at 10%.

**Report correction, 19 November 2026.** A direct read of the independently verified `results/ceb_external_v1/metrics.csv` found that the earlier prose table transcribed the confidence-first column incorrectly at 1%, 2%, 25%, 50%, and 75%. The corrected values are 2, 17, 46, 51, and 57 named species, respectively. The saved policy runs, selections, and verifier were not changed. The 5% and 10% confidence-first counts were already correct.

An exact, label-aware maximum-coverage solver gives **43/58 at 5%** and **52/58 at 10%**. This is an evaluation ceiling because it uses the expert labels to choose files; it is not a deployable selector or fair operational baseline. Full oracle provenance is in `results/ceb_oracle_v1/`.

## Interpretation and limits

The evidence is **mixed and budget-dependent**. Predicted-label coverage per byte beats smallest-first at the reported low caps and leads deterministic policies at 10%, but confidence-first is better at 5%. Do not claim universal selector superiority. The exact oracle shows that deployable selectors still leave documented species uncovered at low byte budgets.

This is an offline selection evaluation on one annotated collection. BirdNET training overlap cannot be ruled out. The source uses anonymized paths and coordinates, and the experiment does not validate new-site generalization, STRC, cross-sensor event matching, network delivery/latency/energy, or Unity. The all-58 endpoint is retained without mapping the three non-exact BirdNET scientific names.

## Reproduction

From the repository root, using the pinned `.venv-birdnet-clean` environment after the saved scores exist:

```powershell
python research/evaluate_ceb_external.py --manifest dataset/external_ceb/manifest.csv --audio-dir dataset/external_ceb/audio --reference-csv dataset/external_ceb/reference/test_soundscape.csv --score-dir results/birdnet_scores_ceb_v1 --output-dir results/ceb_external_v1_reproduction
python research/verify_ceb_external.py --manifest dataset/external_ceb/manifest.csv --reference-csv dataset/external_ceb/reference/test_soundscape.csv --results-dir results/ceb_external_v1_reproduction --model-labels models/birdnet_cache/acoustic-models/v2.4/tf/labels/en_us.txt --output results/ceb_external_v1_reproduction/verification.json
```

The evaluator deliberately refuses to overwrite an existing output directory. Use a fresh name for every reproduction.
