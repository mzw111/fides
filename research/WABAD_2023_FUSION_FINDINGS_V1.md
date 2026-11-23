# Prospective WABAD three-site STRC/AFC follow-up

**Verified, fixed-policy new-site evaluation, 23 November 2026.** DUNAS, GLEN and SCHF were selected from WABAD v4 site metadata before this cohort's BirdNET scores or expert species-retention outcomes. The exact-hash gate, 0.5 semantic/acoustic hybrid AFC, site-proportional secondary AFC, baselines, nine byte caps and 100 random seeds were committed before the outcome. The source and decoded-duration correction are documented in [`WABAD_2023_SITES_SOURCE_AUDIT_V1.md`](WABAD_2023_SITES_SOURCE_AUDIT_V1.md) and the [frozen protocol](FIDES_STRC_AFC_FUSION_PROTOCOL_V1.md). The 18 GLEN boxes beyond nominal 60 seconds are inside their actual decoded files and remain in the reference; only two zero-area boxes are excluded. No audio file is excluded.

The independent verifier `results/wabad2023_fusion_v1/verification.json` passed: **3,897** policy/seed/cap runs, **351,540** candidate-decision rows, **125,928** per-species rows, 180 original WAV hashes rechecked, and 45 scalar replays of pooled/site hybrid decisions. The metrics table SHA-256 is `e187cc533fb1a791a89da328b9cb5df2e69bdfaa4a4a2a8152b460b18d8fa172`. All 180 SHA-256 digests are unique, so exact-copy STRC removes **0 files and 0 bytes**. The source pool totals **921,814,236 original WAV bytes**; 3,353 valid expert boxes document **60 named bird species** across all files. All 60 names match strings in BirdNET's pinned vocabulary, which does not establish correct classification or absence from model training.

## Primary combined 180-file pool

Numbers below are expert-documented species retained out of **60**; the 100-seed random column is the mean on this fixed pool, not a confidence interval for new sites. Every policy sees the same candidate WAVs and `floor(percent × 921,814,236 / 100)` original-byte cap. `Hybrid` is the frozen pooled 0.5/0.5 semantic/acoustic AFC; `site AFC` uses the same hybrid within each site at that site's proportional cap and is secondary. `Old AFC` is the fixed historical confidence/SNS heuristic replay, not a validated optimum.

| Byte cap | Hybrid | Site AFC | Predicted coverage | Acoustic facility | Confidence first | Smallest first | Old AFC | Random mean |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00 |
| 1% | 6 | 0 | 6 | 6 | 7 | 6 | 4 | 3.70 |
| 2% | 11 | 9 | 9 | 9 | 11 | 6 | 8 | 8.44 |
| 5% | 24 | 23 | **25** | 19 | 21 | 11 | 14 | 17.32 |
| 10% | 32 | **34** | 33 | 27 | 27 | 15 | 20 | 25.78 |
| 25% | 47 | 46 | **49** | 41 | 39 | 24 | 35 | 38.35 |
| 50% | 56 | **57** | 55 | 49 | 49 | 47 | 50 | 48.81 |
| 75% | 58 | **59** | **59** | 57 | 57 | 54 | 56 | 55.26 |
| 100% | 60 | 60 | 60 | 60 | 60 | 60 | 60 | 60.00 |

Actual selected bytes differ within the same cap. At **5%**, the cap is 46,090,711 bytes: pooled hybrid uploaded **44,162,828** bytes for 24 species, predicted coverage **46,080,666** for 25, site AFC **46,082,832** for 23, acoustic facility **46,086,592** for 19, and smallest-first **46,032,562** for 11. At **10%**, the cap is 92,181,423 bytes: pooled hybrid uploaded **92,160,210** for 32, predicted coverage **92,168,332** for 33, site AFC **88,401,790** for 34, and smallest-first **92,109,654** for 15. At **50%**, pooled hybrid retained 56 species at 459,000,484 bytes, site AFC 57 at 460,903,484, and predicted coverage 55 at 457,079,982. The cap creates the nominal 95% or 90% possible upload reduction; the scientific comparison is species retained **within** it.

The new-site result **does not confirm** that the pooled hybrid is better than predicted coverage: it loses by one species at 5% and 10%, and by two at 25%; it leads by one at 50%. The secondary site allocation leads at 10% and 50% but loses at 5% and 25%. At 1% it uploads **nothing**, because each site's separate cap is too small for a whole WAV even though the pooled cap can fit files. These losses are part of the result, not tuning targets. The older confidence/SNS AFC heuristic is substantially weaker than predicted coverage at 5% and 10% on this pool.

## Fixed site views

The same source cohort contains 25 DUNAS, 24 GLEN and 20 SCHF expert species, with overlaps across sites (so the counts do **not** sum to 60). Each view uses its own original-byte denominator and the same frozen policies. Site-specific differences explain why one pooled winner cannot be assumed universal.

| Site and cap | Hybrid AFC | Predicted coverage | Acoustic facility | Confidence first | Smallest first |
|---|---:|---:|---:|---:|---:|
| DUNAS 5%, of 25 | 10 | 9 | 8 | 9 | 10 |
| DUNAS 10%, of 25 | 14 | 14 | 12 | 13 | 10 |
| GLEN 5%, of 24 | 9 | 7 | 4 | 8 | 6 |
| GLEN 10%, of 24 | 12 | 12 | 6 | 10 | 8 |
| SCHF 5%, of 20 | 7 | 7 | 6 | 6 | 7 |
| SCHF 10%, of 20 | 10 | 10 | 10 | 9 | 7 |

The site views are sensitivity analyses of **one WABAD collection**, not three independent confirmations. The combined site-allocation policy does not equal the sum of site species counts because species overlap across sites.

## What this means for the paper

The strongest replicated evidence remains **file selection under matched original-byte caps**: predicted-label coverage substantially exceeds smallest-first and the older AFC heuristic in this new pool, while the fixed hybrid and site allocation offer budget/site-dependent changes. The hybrid's exploratory High Sierras/CEB gains did not transfer as a consistent win over predicted coverage to the prospective WABAD sites. The safe STRC stage is implemented but has no measured original-field redundancy saving on this or the prior three field pools. A paper may present the original FIDES architecture as motivation and the verified STRC/AFC audit as the tested subset; it must not claim complete fog deployment, real cross-sensor event deduplication, biological SNS novelty, network speed, energy or 50-node simulation outcomes.

This is a prospective **site** follow-up within WABAD, not a new independent dataset or an item-level classifier-training holdout. Site metadata says 2023, but one DUNAS filename is dated 2022; BirdNET's training item list is unavailable. The recordings, expert references and BirdNET vocabulary are not interchangeable measurements. The 20-row nominal-duration source ledger was superseded before inference by the decoded-duration geometry audit, as recorded in the protocol and versioned files. No weight, allocation or selection rule was changed after viewing these species outcomes.

## Reproduction

From a clone with the source reference CSVs and pinned model environment, run `python research/download_wabad_2023_sites_v1.py`, `python research/extract_wabad_2023_sites_v1.py`, and `python research/audit_wabad_2023_decoded_geometry_v2.py`. Check regenerated manifest and geometry hashes against the committed records. Then run the pinned `.venv-birdnet-clean` Python with `BIRDNET_APP_DATA=models/birdnet_cache` on `research/birdnet_score_cache.py --manifest dataset/external_wabad2023_v1/manifest.csv --audio-dir dataset/external_wabad2023_v1/audio --output-dir <new score directory>`. The committed `results/birdnet_scores_wabad2023_v1/` has all 180 file/segment predictions and model/input hashes. Run `python research/evaluate_wabad_2023_fusion_v1.py --output-dir <new result directory>` against the committed score cache, then `python research/verify_wabad_2023_fusion_v1.py` for the default committed result directory. The complete decisions and per-species tables are deterministic gzip-compressed CSVs; no random run is omitted. Raw source ZIP/WAV bytes are kept outside Git under the WABAD license.
