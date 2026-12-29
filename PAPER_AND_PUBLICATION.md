# FIDES paper and publication direction

**Verified independent-source replication, 25 November 2026; earlier pending notes below are historical.** The complete A2O Australian field archive was protocol-frozen before outcomes and passed source, model, selection and independent result checks. At 5% original bytes, predicted coverage retained 64/157 expert species versus 62/157 for fixed hybrid AFC; at 10%, hybrid retained 83/157 versus predicted coverage 75/157. The older confidence/SNS AFC retained 12/157 and 19/157. This fourth released source strengthens a conditional, budget-dependent paper; it does not prove BirdNET training separation or measured fog performance. The [v5 draft](paper/MANUSCRIPT_DRAFT_V5_FIDES_A2O.md), [full findings](research/A2O_INDEPENDENT_FINDINGS_V1.md), and [architecture/pivot note](paper/FIDES_ARCHITECTURE_PIVOT_AND_TITLE_V1.md) contain the current publication framing.

**Next independent-source replication, 24 November 2026:** The complete A2O Australian field archive is protocol-frozen before outcomes to test the current FIDES policies unchanged outside HSN, CEB and WABAD. It remains pending; the source's 2019–2023 released audio years do not prove BirdNET training separation. The current v4 manuscript remains the verified result base until this study passes. The [architecture and paper-framing note](paper/FIDES_ARCHITECTURE_PIVOT_AND_TITLE_V1.md) gives the working title and explains the original-plan pivot and simulation boundary.

## 24 November 2026 STRC/AFC extension completed

The earlier three-field manuscript remains a verified baseline draft. The [v4 combined manuscript](paper/MANUSCRIPT_DRAFT_V4_FIDES_FUSION.md) adds an audited exact-hash STRC gate and fixed 0.5 semantic/acoustic AFC under matched original-byte caps. The 307-file exploratory replay found **zero incremental STRC bytes** and mixed AFC efficacy: HSN and CEB tight-cap results were promising, but WABAD 2024 acoustic-only selection was stronger. The prospectively fixed, metadata-selected 180-file WABAD three-site cohort also has **zero exact repeats** and independently verified mixed results: at 5% predicted coverage 25/60 versus hybrid 24/60 and site AFC 23/60; at 10% site AFC 34/60 versus predicted coverage 33/60 and hybrid 32/60. The hybrid's exploratory low-cap gain did not generalize as a consistent win. The defendable contribution is a transparent empirical audit of safe redundancy gating and the conditions under which upload selection retains expert species, not a new optimizer or measured fog/network system. Whether this is accepted depends on venue fit, complete related work, author review and presentation; no acceptance is guaranteed.

## Current publication claim after third field result, 20 November 2026

`paper/MANUSCRIPT_DRAFT_V3.md` is the current working paper and `README.md` is the detailed public guide; v1/v2 drafts remain preserved. The third frozen WABAD 2024 field study is fully verified on 60 equal-size original WAVs/33 expert-documented names from two sites. At 5%/10% original WAV bytes, predicted-label coverage retained 12/33 and 16/33; acoustic facility retained 14/33 and 19/33, and confidence-first 11/33 and 18/33. Thus the earlier HSN/CEB low-cap advantage does **not** establish a generally best learned selector. Uniform WABAD file costs make smallest-first a filename-order tie rule; random and per-site baselines show the weakness more fairly. BirdNET's exact scientific-name string matches are 18/33 WABAD versus 21/21 HSN and 55/58 CEB, a possible but unproven explanation for ranking differences. The defendable contribution is a reproducible **conditional performance and failure-mode comparison** of byte-constrained expert-label retention across three separate field cohorts. It is an empirical selection paper, not a novel optimizer or measured fog systems paper. Source-documented 2024 recordings postdate BirdNET acoustic model 2.4's documented June 2023 date, but an item-level training manifest is unavailable. Final citation formatting, venue fit, author/supervisor review and fresh-clone reproduction remain before submission. Do not tune on WABAD now and call it held-out confirmation.

The full nine-cap HSN, CEB and WABAD combined/site summaries and source-to-figure map are generated in `paper/ALL_CAP_RESULTS_V1.md` from independently verified metric tables. No additional metric runs are needed to fill the paper's predeclared cap grid.

19 November 2026 systems-scope note: `FOG-SIM-5-v1` is now a verified minimal deterministic event/queue *model* with synthetic sensors and one declared exact repeat. It may illustrate architecture or serve as a reproducibility supplement, but its stipulated link timing and duplication cannot support a measured systems-conference claim. The HSN/CEB expert-label byte-selection study remains the primary publication evidence. Keep synthetic simulation results out of any empirical deployment claim.

## Complete-pipeline evidence boundary, 19 November 2026

The separately verified integrated 150-file runner establishes an executable **offline stage trace**, not a superior full-FIDES result. Its historical AFC retains 11/14 metadata labels at a 5% original OGG byte cap versus 13/14 for the previously frozen predicted-label coverage selector. Near-STRC is disabled because two source-grouped/split-cohort synthetic-lineage evaluations found low near-variant recall and failed proxy-safety checks. These negative findings should be reported as component limitations or supplement, not hidden or turned into a network/field claim. The strongest current manuscript still centers on HSN and CEB expert-documented species retention under common byte caps. A systems-conference full-pipeline claim would require actual fog runtime and network measurements and independently labeled same-event sensor pairs, none of which this integration supplies.

## Working manuscript, 19 November 2026

`paper/MANUSCRIPT_DRAFT_V1.md` is the first evidence-linked manuscript draft for the two separately verified field collections. Its CEB figures are regenerated from the saved `metrics.csv` and passed `verification.json` by `research/render_ceb_paper_figure.py`. A direct table audit corrected five confidence-first transcription errors in `research/CEB_EXTERNAL_FINDINGS_V1.md`; the verified experiment outputs did not change. Keep the full cap curve and the CEB losses in the main narrative. Submission still requires a target venue, author and supervisor review, citation completion, model-training-overlap investigation, and a reproducibility package. A third collection with known site identities and clearer model-training separation would strengthen generalization but is not a prerequisite for reporting these two fixed-collection observations accurately.

## Updated manuscript direction after field validation, 16 November 2026

The current evidence includes two separate frozen field-soundscape selection evaluations. On 100 expert-annotated High Sierras FLACs, predicted-label coverage retained 12/21 named species at 5% bytes versus 5/21 for smallest-first and 16/21 versus 6/21 at 10%, exceeding the tested deterministic baselines at both caps. On 147 Central European Birds (CEB) test FLACs, it retained 29/58 at 5%, below confidence-first (31/58) but above smallest-first (11/58); at 10% it retained 37/58 versus 35/58 and 25/58, respectively. All 963 runs in each collection were independently reconstructed from saved selections. This is promising but mixed, cap-dependent evidence, not universal superiority. See `research/HSN_EXTERNAL_FINDINGS_V1.md` and `research/CEB_EXTERNAL_FINDINGS_V1.md`.

The paper question can be: **Does selecting complete ecoacoustic recordings for diversity of pretrained model outputs preserve expert-documented bird-species breadth under identical compressed-audio byte caps compared with simple size, confidence, acoustic and random policies?** Present High Sierras and CEB as two distinct external selection evaluations, with their full nine-cap curves and policy trade-offs. Keep the separate 150/225/250 curated OGG cohorts as supporting results with a different file-depth trade-off. Explain the fixed transductive setting, FLAC versus OGG byte costs, source-label denominators, actual bytes, selected files, and random-seed variation. The contribution is a reproducible empirical selection comparison, **not** a new optimizer or complete FIDES deployment.

Publication limits remain material: BirdNET training overlap cannot be ruled out for either field collection. Expert annotations document recognizable calls but do not certify biological absence. CEB paths and coordinates are anonymized, and neither collection supports site-stratified inference from the supplied metadata. Results describe fixed files and budgets; random-order variation is not a confidence interval for new sites. There are no validated STRC, paired cross-sensor, transmission-overhead, latency, energy, Unity or network results. A stronger generalization claim needs another collection with documented model-training separation and suitable site metadata.

## Execution-based manuscript direction, 16 November 2026

The strongest verified result is a **coverage/depth trade-off** in byte-constrained selection of curated bird recordings. A fixed BirdNET-predicted-label coverage policy, chosen before local model outcomes, retained more independent metadata primary labels than smallest-first at several tight original-OGG-byte caps in three distinct collections. In the newly reserved author-disjoint 250-file/25-label collection, at 1% it retained 15 labels with 17 files versus 9 labels with 21 smallest-first files; at 5% it retained 23 labels with 44 files versus 21 labels with 68 files. The policy retained fewer recordings per species. The historical FIDES-inspired confidence/novelty rule did not consistently dominate. See `research/BIRDNET_FINDINGS_V1.md` and the saved full curves, all selected IDs, exact bytes and independent verification records.

The paper can ask: **Under fixed transmission-byte caps, how does diversity-aware selection using pretrained bird-label outputs trade metadata species breadth against within-species recording depth, compared with size-aware, confidence and acoustic baselines?** This is a reproducible offline selection study. The method is a facility-style objective over model predictions, so do not claim a new optimization algorithm or validated complete FIDES architecture. The 250 collection is author-disjoint from the earlier two, but all are curated BirdCLEF/Xeno-canto clips and some may have been seen during BirdNET training. The evidence does not establish classifier generalization, independent field biodiversity retention, duplicate-event detection, or network/energy gains.

At this earlier checkpoint, the proposed next gate was the official expert-annotated BirdCLEF+ 2026 soundscape subset. High Sierras and CEB now supply two separate field-soundscape selection evaluations. An additional collection with clearer training-data separation and site metadata remains valuable for broader inference.

For a submission, show all five collection definitions, frozen protocols and full nine-cap curves. Report the curated cohorts' macro recording-depth trade-off alongside the different High Sierras and CEB field outcomes, including the CEB 5% confidence-first win. A stronger generalization claim requires independently annotated recordings with documented separation from model training and site-aware inference where possible. Do not tune on any inspected collection. A clean venv reproduced the complete 150-file curated scores, selections and metrics byte-for-byte; clean reruns of the other curated collections and citation verification remain before manuscript submission.

## Current research question

Primary hypothesis: under identical transmission-byte budgets and on the same candidate recordings, does a FIDES selection policy preserve more independently labeled biodiversity information than random, size-aware, and BirdNET-confidence-only policies?

The broad FIDES hypothesis remains unverified. A narrower expert-documented species-coverage hypothesis has been tested on two frozen field collections, with mixed outcomes by cap and baseline. “Biodiversity information” here means only the named species present in the source annotations, not ecological-event recall, rarity, or conservation value.

## Candidate contribution

The algorithms used (MFCCs, Euclidean/cosine distance, pretrained BirdNET) are established. Combining them is not sufficient novelty. The potentially defensible contribution is a reproducible evaluation method for redundancy-aware, byte-constrained ecoacoustic selection, with a leakage-safe duplicate benchmark and an independent-label retention-versus-bytes comparison.

The verified performance observations are limited to fixed offline collections. Field results differ by cap and policy, while the curated cohorts show a species-breadth versus recording-depth trade-off. The negative and mixed comparisons are part of the result. Publication framing should remain a transparent selection evaluation unless additional sites, clear model-training separation, and stronger uncertainty analysis support broader claims.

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

No target venue is selected. Versioned research results now include two separately annotated field-soundscape selections, but the manuscript is not complete and cross-region or classifier generalization remains unestablished. Select a venue appropriate to an offline ecoacoustic selection evaluation and verify every literature citation against its original source. Do not reuse unsupported literature performance claims from the phase-one report or slide decks.
