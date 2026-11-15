# FIDES paper and publication direction

## Current research question

Primary hypothesis: under identical transmission-byte budgets and on the same candidate recordings, does a FIDES selection policy preserve more independently labeled biodiversity information than random, size-aware, and BirdNET-confidence-only policies?

This is a hypothesis, not a result. The phrase “biodiversity information” needs an operational definition before results are interpreted. With the available curated clips, the immediate measurable endpoint is species-label coverage/retention, not ecological-event recall, rarity, or conservation value.

## Candidate contribution

The algorithms used (MFCCs, Euclidean/cosine distance, pretrained BirdNET) are established. Combining them is not sufficient novelty. The potentially defensible contribution is a reproducible evaluation method for redundancy-aware, byte-constrained ecoacoustic selection, with a leakage-safe duplicate benchmark and an independent-label retention-versus-bytes comparison.

At present no performance contribution is established. If a baseline comparison is not favorable or is statistically inconclusive, report the negative result and frame the paper as a transparent pipeline evaluation/reproducibility case study rather than a superiority claim.

## Data and methods candidate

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

No target venue is selected and no paper-ready results are verified. First complete the experiment and freeze a reproducibility package. Then select a venue appropriate to a small curated-data systems evaluation and verify every literature citation against the original source. Do not reuse unsupported literature performance claims from the phase-one report or slide decks.
