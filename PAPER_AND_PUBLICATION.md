# FIDES paper and publication direction

## Updated manuscript direction after field validation, 16 November 2026

The strongest current observation is the frozen **model-output diversity per byte** selector's preservation of **expert-documented species breadth on one field-soundscape collection**, supported by separate curated-clip studies. On all 100 expert-annotated High Sierras FLACs, it retained 12/21 named bird species at a 5% original-byte cap versus 5/21 for smallest-first and 16/21 versus 6/21 at 10%. It exceeded the tested acoustic, confidence and FIDES-inspired deterministic rules at both caps. It also retained more macro per-species file depth and documented species-window presences at these caps. Metrics for all 963 fixed runs were independently reconstructed from saved selections; see `research/HSN_EXTERNAL_FINDINGS_V1.md`, `results/hsn_external_v1/summary.csv`, and both saved figures. This supersedes the older statement below that no external field result exists.

The paper question can now be: **Does selecting complete ecoacoustic recordings for diversity of pretrained model outputs preserve more expert-documented bird species under identical compressed-audio byte caps than simple size, confidence, acoustic and random policies?** Present the 100-file High Sierras experiment as one external field-soundscape validation, and the separate 150/225/250 curated OGG cohorts as exploratory supporting evidence with a different file-depth trade-off. Explain the fixed transductive selection setting, original FLAC versus OGG cost bases, source label coverage, full nine-cap curves, actual bytes, file counts, and random-seed bands. The contribution is a reproducible empirical selection comparison, **not** a new optimizer or complete FIDES deployment.

Publication limits remain material: the High Sierras files appeared in earlier BirdCLEF/Kaggle testing, so BirdNET training overlap cannot be ruled out; expert boxes cover recognizable calls, not certified biological absences. Six named species occur in one file each. One region and 100 files do not establish generalization across habitats. There are no validated STRC, paired cross-sensor, transmission-overhead, latency, energy, Unity or 50-node network results. Avoid a formal significance claim from the 100 random-order seeds, which describe fixed-collection variability. The next scientific strengthening step is a second independently annotated field collection with documented model-training separation if available; manuscript writing can proceed now without waiting for a full sensor network.

## Execution-based manuscript direction, 16 November 2026

The strongest verified result is a **coverage/depth trade-off** in byte-constrained selection of curated bird recordings. A fixed BirdNET-predicted-label coverage policy, chosen before local model outcomes, retained more independent metadata primary labels than smallest-first at several tight original-OGG-byte caps in three distinct collections. In the newly reserved author-disjoint 250-file/25-label collection, at 1% it retained 15 labels with 17 files versus 9 labels with 21 smallest-first files; at 5% it retained 23 labels with 44 files versus 21 labels with 68 files. The policy retained fewer recordings per species. The historical FIDES-inspired confidence/novelty rule did not consistently dominate. See `research/BIRDNET_FINDINGS_V1.md` and the saved full curves, all selected IDs, exact bytes and independent verification records.

The paper can ask: **Under fixed transmission-byte caps, how does diversity-aware selection using pretrained bird-label outputs trade metadata species breadth against within-species recording depth, compared with size-aware, confidence and acoustic baselines?** This is a reproducible offline selection study. The method is a facility-style objective over model predictions, so do not claim a new optimization algorithm or validated complete FIDES architecture. The 250 collection is author-disjoint from the earlier two, but all are curated BirdCLEF/Xeno-canto clips and some may have been seen during BirdNET training. The evidence does not establish classifier generalization, independent field biodiversity retention, duplicate-event detection, or network/energy gains.

At this earlier checkpoint, the proposed next gate was the official expert-annotated BirdCLEF+ 2026 soundscape subset. The later High Sierras external result above now supplies one field-soundscape test; a second independently annotated collection remains valuable for breadth of inference.

For a submission, show all four collection definitions, frozen protocols and full nine-cap curves. Report the curated cohorts' negative macro recording retention result alongside the contrasting High Sierras field result. A stronger generalization claim requires independently annotated recordings with documented separation from model training and event-level measures. Do not tune on any of the now inspected collections. A clean venv reproduced the complete 150-file curated scores, selections and metrics byte-for-byte; clean reruns of the other curated collections and citation verification remain before manuscript submission.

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

No target venue is selected. Versioned research results and figures now include one expert-annotated field collection, but the manuscript is not complete and cross-region or classifier generalization remains unestablished. Select a venue appropriate to an offline ecoacoustic selection evaluation and verify every literature citation against its original source. Do not reuse unsupported literature performance claims from the phase-one report or slide decks.
