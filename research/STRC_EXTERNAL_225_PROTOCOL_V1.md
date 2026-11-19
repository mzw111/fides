# STRC-EXTERNAL-225-v1: conservative threshold tested on a separate cohort

Frozen 19 November 2026 **after** the `STRC-GROUPED-150-v1` result showed poor nearest-bank behavior, but **before** extracting STRC features or inspecting STRC outcomes for the reserved 225-OGG cohort. This is a prospective follow-up design, not a rerun of the prior protocol. The 225 recordings are author- and XC-ID-disjoint from the 150 calibration sources, but are still curated Xeno-Canto clips, not real paired sensors.

## Inputs and fixed rule

- Calibration: the 150 original MFCC78 vectors saved in `results/strc_grouped_150_v1/features.npy`, index zero per source, with source order from `source_folds.csv`. Fit per-feature mean and standard deviation on **these 150 originals only**.
- For each calibration original, compute its nearest Euclidean distance to one of the other 149 originals. Set the duplicate threshold to the first percentile of these 150 nearest distances, with a strict `<` decision. This calibrates a source's multiple-comparison nearest-bank behavior, unlike the prior all-pair threshold. No 225 feature enters scaler or threshold fitting.
- Test: all 225 original files in `dataset/reserved_author_disjoint/dataset_manifest.csv`, fully hashed and joined to `dataset/metadata/train_metadata.csv`. Apply the **same** complete-file 78D MFCC extraction and the same deterministic 20 dB and 10 dB-plus-0.25 s transformations as `STRC_GROUPED_150_PROTOCOL_V1.md`, using the source-ID seeded NumPy generator. Do not alter the transform specification or threshold after observing results.
- Pre-outcome metadata join audit found eight source author cells with trailing spaces absent in the validated manifest; XC IDs and scientific names join exactly. Compare authors after trimming only surrounding whitespace, record the eight affected IDs, and apply the same trimming when checking author disjointness. Keep both original files untouched. No feature or STRC result had been computed when this formatting issue was found.

## Test endpoints

1. Same-source original/variant distance and duplicate recall, separately for exact, 20 dB, and 10 dB-plus-shift variants. These are constructed lineage positives.
2. Each 225 original's nearest distance to the fixed **150-original training bank**. Every query has a different XC ID and author from the bank. Report the flag count as an open-set distinct-source proxy, not a verified different-event error.
3. Each 225 original's nearest *other* original among the 225. Report flagged count and same-metadata-species subset as distinct-source proxy checks; this test set is not used to fit the threshold.
4. Hash-exact matching as a limited baseline. Report all source hashes and output decisions.

Pass criteria for an **exploratory** safe near-duplicate candidate: at most 1% distinct-source proxy flags against the 150 bank and among the 225 test originals, with separately reported near recall. Passing these proxy checks still does not validate real cross-sensor event deduplication. Failing either blocks near-STRC deletion in the integrated pipeline. No source-origin label is claimed to be an ecological-event label.

Save the frozen inputs, hashes, threshold, features, per-query decisions, summary, environment and code provenance. Independently reconstruct decisions and metrics. A poor outcome remains a result. This experiment does not rerun BirdNET or selection, and cannot establish transmitted-byte or ecological-retention improvement.
