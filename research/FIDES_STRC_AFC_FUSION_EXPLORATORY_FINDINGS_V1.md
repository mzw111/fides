# STRC–AFC fusion: exploratory field replay

**Status:** verified computation on previously inspected collections; **not** independent validation of the new policy. Frozen design: [`FIDES_STRC_AFC_FUSION_PROTOCOL_V1.md`](FIDES_STRC_AFC_FUSION_PROTOCOL_V1.md). The pinned BirdNET score caches, original manifests, acoustic similarity matrices, expert references, complete selections and independent reconstruction are retained in `results/fides_strc_afc_fusion_v1/`. The verifier reports `passed`, 45 hybrid runs, 3,303 selection rows, 1,413 per-species rows and 307 audio hashes checked. Metric-table SHA-256: `10b1f1b1e47384e3d4e7539e0b1844e1c51893c29099e1b33a9d30ef47262e34`.

## Original slide direction and the tested replacement

The original presentation described STRC → BirdNET → SNS → AFC and claimed a 161-example STRC test and 43 uploads out of 56 unique recordings. Those historical numbers remain unreproduced; the slide's `0.65 × confidence + 0.35 × SNS` was an unvalidated heuristic, not an established optimum. The original 150-file integrated offline trace reproduced that older heuristic but did not establish a gain against all baselines. Two grouped near-STRC follow-ups failed their safety and recall gates. The present replay therefore uses **only exact SHA-256 copies** for automatic STRC, and a new **fixed, label-blind** AFC objective that gives equal normalized weight to predicted BirdNET label coverage and unlabeled acoustic representativeness. Both objectives are existing types of selection criteria; the mixture is a project heuristic, not novel mathematics.

All field comparisons use the same original-file candidates and the same cap, `floor(percent × original bytes / 100)`, within each collection. Species counts are independent expert annotations evaluated after selections are fixed. Collections are never pooled because HSN/CEB use FLAC and WABAD uses WAV, with different species denominators.

## What the source audit found

| Original field collection | Files | Exact SHA-256 repeats | Incremental STRC bytes removed |
|---|---:|---:|---:|
| High Sierras | 100 | 0 | 0 |
| Central European Birds test | 147 | 0 | 0 |
| WABAD 2024 DEVA+PGF | 60 | 0 | 0 |

Thus none of the large upload savings below can be attributed to STRC on these original files. Exact hashing is a safe architecture gate, but has no measured redundancy benefit here. No validated cross-sensor same-event pairing exists.

## Expert species retained at matched byte caps

Every entry is **number of documented species**, with the collection-specific all-file denominator shown in the heading. `Hybrid` is the fixed half-semantic, half-acoustic AFC. Other policies and their results come from the already independently verified baseline runs; they were not retuned for this replay.

| Collection and cap | Hybrid | Predicted coverage | Acoustic coverage | Confidence first | Smallest first |
|---|---:|---:|---:|---:|---:|
| High Sierras, 5% (of 21) | **16** | 12 | 8 | 8 | 5 |
| High Sierras, 10% (of 21) | **17** | 16 | 12 | 11 | 6 |
| Central European Birds, 5% (of 58) | **31** | 29 | 23 | **31** | 11 |
| Central European Birds, 10% (of 58) | **38** | 37 | 26 | 35 | 25 |
| WABAD 2024, 5% (of 33) | 11 | 12 | **14** | 11 | 6 |
| WABAD 2024, 10% (of 33) | 16 | 16 | **19** | 18 | 13 |

At 25%, hybrid retained 19/21 on High Sierras, 45/58 on CEB and 25/33 on WABAD. CEB confidence first retained 46/58 and WABAD confidence first 28/33 at that cap. Full nine-cap curves, all file choices and exact selected bytes are in the saved CSVs. The 2024 WABAD pool's equal-size WAVs make some actual byte totals exactly equal; HSN and CEB files have varying compressed sizes and methods can leave different unused byte fractions.

The pattern is **mixed**. Hybrid is promising on High Sierras and CEB at tight caps, but loses to the acoustic policy on the 2024 WABAD pooled site comparison. Because these three datasets had already been inspected before the new hybrid was designed, this is an exploratory signal only. A separately frozen 180-file WABAD 2023 cohort (DUNAS, GLEN, SCHF) is the prospective check. Its results must be reported regardless of direction and with no weight adjustment.

## Reproduction and limits

Run `python research/fides_strc_afc_fusion_v1.py --output-dir <new empty directory>` from the repository root after restoring the original field audio and existing score caches; then run `python research/verify_fides_strc_afc_fusion_v1.py` against the default result directory. The latter independently rehashes originals, replays every hybrid choice with a scalar implementation, and reconstructs each reference endpoint. The first evaluation attempt stopped at a CEB model-vocabulary crosswalk check *after* decisions were saved; its partial directory is retained locally as `results/fides_strc_afc_fusion_v1_failed_reference_gate` and is not an outcome source. The check was corrected by reading the verified CEB crosswalk only in the expert-evaluation phase. The final run and verifier passed.

This is an offline, retrospective selection study. It does not measure fog compute time, energy, latency, delivery, ecological event duplication or biological novelty. The documented species denominator is an annotation endpoint, not an estimate of all species present. BirdNET training overlap with these recordings is unestablished. A complete FIDES systems claim would require additional field and hardware evidence.
