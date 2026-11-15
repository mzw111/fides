# Frozen external validation protocol: High Sierras soundscapes v1

Frozen 16 November 2026 **before any BirdNET scores or selection outcomes on this collection**. This protocol supplements, and does not replace, the three curated BirdCLEF 2023 cohorts. The full source is [Zenodo record 7525805](https://zenodo.org/records/7525805), version 1, CC BY 4.0 (record API metadata). Source files `annotations.csv`, `species.csv`, and `description.pdf` match their record's MD5 digests. The archive has 100 individually indexed FLAC entries; the archive has not been downloaded as a whole.

## Fixed cohort and denominator

- Use **all 100 original, complete, source-described ten-minute FLAC files**, with no outcome-based exclusions. The full-audio audit found 18 slightly short files (596.005344–597.002687 seconds); all others are 600 seconds and no annotation extends beyond its actual file. A complete original FLAC is one indivisible transmission item; cost is its actual FLAC byte size. This is a distinct cost basis from the OGG cohorts.
- Fail the primary experiment if any source file cannot be range-extracted, ZIP-CRC-verified, SHA256-hashed, completely decoded, joined to annotations, or scored by BirdNET. Report failures; do not silently change the 100-file denominator.
- The source CSV has 10,976 annotation rows over all 100 filenames. It includes 680 `????` unidentified calls, excluded from named-bird species coverage and counted separately. `species.csv` has 21 named species plus `????`.
- There are 63 annotation rows whose start equals end after source rounding. They still establish **file-level expert presence**. They cannot establish duration. For any secondary five-second-window count, assign a point event to `floor(start_s/5)` (clamped to the last window); for positive-duration boxes, count every intersected 5-second window. Preserve a separate count of point events.
- The source describes the recordings as annotated by experts who boxed each recognizable call, ignoring too-faint or unidentified calls. Thus the endpoint is retention of **documented recognizable bird species**, not complete biological ground truth or absence certification.

## Frozen model, policies and budgets

- Use the existing pinned official BirdNET 2.4 FP32 LiteRT runtime (`birdnet==1.4.0`) and exact inference settings in `research/BIRDNET_PROTOCOL_V1.md`: no geographic filtering, confidence threshold 0, top 5 labels per nonoverlapping 3-second segment, sigmoid sensitivity 1.0. Extract BirdNET scientific names to file profiles by maximum segment confidence per name.
- Reuse the existing pure selection functions without tuning weights. The key hypothesis policy is greedy **model-predicted species coverage gain per byte**, based solely on BirdNET outputs, never reference labels. Include confidence-first, confidence/byte, and the already fixed 0.65-confidence/0.35-acoustic-novelty-per-byte FIDES-inspired reconstruction. This reconstruction is **not** the historical 196-file runner.
- Include fixed 64D log-mel acoustic facility/byte, smallest-first, alphabetical order, and 100 fixed random seeds from the prior acoustic protocol. If a baseline cannot be applied without altering its rule, document the reason before outcome inspection.
- Same integer byte caps for every policy: 0, 1, 2, 5, 10, 25, 50, 75, and 100% of the sum of the 100 original FLAC byte sizes, using floor division. Report actual selected bytes, items and slack.

## Reference mapping and outcomes

- Match BirdNET scientific labels to `species.csv` scientific names with an explicit reviewed crosswalk. Report unmapped named source species, BirdNET labels outside the source's 21-species vocabulary, and synonym handling. Do not silently treat a name mismatch as absence.
- **Primary:** named expert species retained in at least one selected complete FLAC, divided by all named expert species documented among the 100 files. Compare each fixed cap against smallest-first and random. Show count and fraction, not just a favorable budget.
- **Secondary:** number of reference species-file presences and species-window presences retained; macro per-species file and window retention; selected-file count; full byte use. A selected complete file retains all its reference annotations. Window metrics are diagnostic and must carry the point-event convention.
- Save one selection row for every file/policy/budget/seed, all file hashes, raw score hashes and full provenance. Reconstruct every metric from saved selections and source annotations independently. Do not tune on this collection or remove a losing result.

## Scientific limits and stop rules

This field collection differs materially from curated focal clips and has multi-species expert labels, but its recordings have appeared in earlier BirdCLEF/Kaggle test material; overlap with BirdNET training cannot be ruled out. It is therefore an external **selection evaluation**, not proof of classifier generalization or deployment performance. No sensor network, STRC codec, network transmission, latency or energy claim follows from this experiment.

Stop and report if complete audio/reference coverage fails, source licensing changes, mapping is too ambiguous for named-bird coverage, or the fixed selector loses to size-aware baselines. A loss remains a valid result.
