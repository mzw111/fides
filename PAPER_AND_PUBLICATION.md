# FIDES paper and publication direction

## Execution-based manuscript direction, 16 November 2026

The strongest verified result is a **coverage/depth trade-off** in byte-constrained selection of curated bird recordings. A fixed BirdNET-predicted-label coverage policy, chosen before local model outcomes, retained more independent metadata primary labels than smallest-first at several tight original-OGG-byte caps in three distinct collections. In the newly reserved author-disjoint 250-file/25-label collection, at 1% it retained 15 labels with 17 files versus 9 labels with 21 smallest-first files; at 5% it retained 23 labels with 44 files versus 21 labels with 68 files. The policy retained fewer recordings per species. The historical FIDES-inspired confidence/novelty rule did not consistently dominate. See `research/BIRDNET_FINDINGS_V1.md` and the saved full curves, all selected IDs, exact bytes and independent verification records.

The paper can ask: **Under fixed transmission-byte caps, how does diversity-aware selection using pretrained bird-label outputs trade metadata species breadth against within-species recording depth, compared with size-aware, confidence and acoustic baselines?** This is a reproducible offline selection study. The method is a facility-style objective over model predictions, so do not claim a new optimization algorithm or validated complete FIDES architecture. The 250 collection is author-disjoint from the earlier two, but all are curated BirdCLEF/Xeno-canto clips and some may have been seen during BirdNET training. The evidence does not establish classifier generalization, independent field biodiversity retention, duplicate-event detection, or network/energy gains.

The most promising next validity gate is the official expert-annotated BirdCLEF+ 2026 soundscape subset. Access, label-completeness checks, a frozen bird-only endpoint and stop conditions are specified in `research/EXTERNAL_VALIDATION_PLAN.md`. No such external result exists yet.

For a submission, make the three collection definitions, frozen protocols and full nine-cap curves central; report the negative macro recording retention result alongside label coverage. A stronger external claim requires independently annotated sensor/soundscape recordings that were not in model training, a frozen evaluation protocol, and event-level measures. Do not tune the existing policies on the now inspected three collections. A clean venv reproduced the complete 150-file scores, selections and metrics byte-for-byte; clean reruns of the other two collections and citation verification remain before manuscript submission.

## Current research question

Primary hypothesis: under identical transmission-byte budgets and on the same candidate recordings, does a FIDES selection policy preserve more independently labeled biodiversity information than random, size-aware, and BirdNET-confidence-only policies?

The broad FIDES hypothesis remains unverified. A narrower primary-label coverage hypothesis has now been tested under the frozen execution study above. “Biodiversity information” here means only metadata primary-label coverage, not ecological-event recall, rarity, or conservation value.

## Candidate contribution

The algorithms used (MFCCs, Euclidean/cosine distance, pretrained BirdNET) are established. Combining them is not sufficient novelty. The potentially defensible contribution is a reproducible evaluation method for redundancy-aware, byte-constrained ecoacoustic selection, with a leakage-safe duplicate benchmark and an independent-label retention-versus-bytes comparison.

The verified performance observation is limited to metadata primary-label breadth on fixed curated cohorts; the depth trade-off and negative historical-heuristic comparison are equally important. Publication framing should remain a transparent selection evaluation unless external field data and stronger uncertainty analysis support broader claims.

## Data and methods candidate

The bullets below record the audit-era candidate design. The executed comparison used the frozen nine caps, original OGG bytes and policies in `research/BIRDNET_PROTOCOL_V1.md`; prefer its exact run records for methods text.

- Primary data candidate: the supplied 150-file OGG subset joined to train_metadata.csv. It contains 14 species (one represented once), 38 authors, and mixed CC BY-NC-SA 3.0/4.0 licenses. It is curated Xeno-Canto/BirdCLEF metadata audio, not continuous forest sensor audio.
- Use independent metadata species labels as label truth. Preserve missing coordinate and license fields; do not infer sensor identity or event pairing from IDs/species/location.
- Run a separate controlled STRC benchmark. For each source, generate declared exact copies and a limited set of transformations; persist lineage. Use outer source-grouped folds. Fit standardization, reference banks, and thresholds within training data only. Report exact and near duplicate performance separately.
- Run BirdNET with a pinned model/config across all candidate audio. Do not use BirdNET confidence as the ecological ground truth.
- Sweep equal byte caps, preferably 10–80% plus full transmission. Define file byte representation before analysis (original OGG bytes or an explicitly generated canonical audio encoding) and use it consistently.
- Baselines: full transmission, random over multiple seeds, size-aware/smallest-first, BirdNET confidence-only, STRC + confidence. Include SNS/full FIDES only if independent novelty validation and a clear policy are available.
- Report actual bytes and file counts separately; include species-label coverage, per-species recording retention, false removal on validated duplicates, random-seed variability, and uncertainty where supportable.

## Main figures and tables

1. Dataset composition, source, license, species counts, and duration distribution.
2. STRC distance distributions with source-grouped out-of-fold predictions and exact/near confusion matrices.
3. Transmitted bytes vs independent species-label coverage for each policy, with random variability.
4. STRC ablation (on/off) on a common candidate set.
5. A method and limitation table separating implemented/reproduced, implemented/unvalidated, proposed, and future components.

Do not create a figure from values typed into a slide. Generate each from saved experiment outputs.

## Limitations that must remain explicit

- Curated source clips do not represent continuous rainforest soundscapes or real sensor capture conditions.
- No verified cross-sensor paired recordings or physical sensor deployment.
- Synthetic perturbations evaluate specified transformations only.
- 196-file saved run covers only three species and is class-skewed; it is not the preferred biodiversity-coverage dataset.
- One species in the 150-file subset has one clip; results will be sensitive to this small sample.
- BirdNET confidence is not ecological importance, and acoustic novelty is not biological rarity.
- No validated network, latency, reliability, energy, or large-scale simulation results are supplied.
- Historical slide metrics have unresolved provenance and leakage issues.

## Venue and manuscript status

No target venue is selected. Versioned research results and figures now exist, but the manuscript is not complete and external field validity is not established. Select a venue appropriate to a curated-data systems evaluation, reproduce in a clean environment, and verify every literature citation against the original source. Do not reuse unsupported literature performance claims from the phase-one report or slide decks.
