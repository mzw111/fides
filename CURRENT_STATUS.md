# FIDES current status

Simulation update, 19 November 2026: a minimum deterministic Python five-sensor **synthetic** event/queue model now consumes real audio-derived sizes and saved BirdNET/SNS results. One constructed exact repeat shows that SHA-256 STRC saves 190,268 modeled cloud-upload bytes at full budget while keeping the same 20 source recordings and nine metadata species. All 30 policy runs, 630 decisions and 363 timeline rows passed independent reconstruction. Link rate, propagation, arrival times, sensor IDs and no-loss assumption are stipulated, so no real fog compute, latency, delivery, energy, 50-sensor or Unity result is established. See `research/FOG_SIM_5_FINDINGS_V1.md`.

External STRC follow-up, 19 November 2026: `STRC-EXTERNAL-225-v1` calibrated a more conservative nearest-bank threshold using only the earlier 150 original features, then tested all 225 author/ID/hash-disjoint recordings under the frozen transforms. Independent reconstruction passed all 1,125 decisions. The threshold retained low near-variant recall (41/225 at 20 dB; 9/225 at 10 dB plus shift) and failed its predeclared proxy-safety check (5/225 distinct-XC-ID originals flagged against the within-test bank, over the 1% cap). Keep near-STRC disabled. Eight raw metadata author strings had trailing whitespace; the join discrepancy is recorded without changing originals. See `research/STRC_EXTERNAL_225_FINDINGS_V1.md`.

Integrated pipeline update, 19 November 2026: `FIDES-INTEGRATED-150-v1` now gives an executable, independently verified offline trace of exact-hash STRC → cached pinned BirdNET → acoustic SNS → fixed weighted byte-aware AFC on the original 150-file cohort. It retained 11/14 metadata species at 5% original OGG bytes and 13/14 at 10%, exactly matching the previous verified heuristic; the coverage policy retained 13/14 and 14/14, respectively. Near-STRC remains disabled due its failed benchmark. No real sensors, online fog runtime, delivery or network metrics were added. See `research/FIDES_INTEGRATED_150_FINDINGS_V1.md` and `results/fides_integrated_150_v1/verification.json`.

STRC execution update, 19 November 2026: the prospectively specified `STRC-GROUPED-150-v1` synthetic-lineage benchmark ran on all 150 validated OGG sources and was independently verified (150 source hashes, five grouped folds, 2,775 saved decisions). The 78D MFCC/Euclidean detector flagged 150/150 exact copies but only 75/150 20 dB noise variants and 33/150 10 dB plus shift variants. It also flagged 50/150 held-out originals against a training-only reference bank of different XC IDs; these are distinct-source proxies, not independently known different ecological events. **Do not use this near-duplicate threshold as a destructive STRC gate.** See `research/STRC_GROUPED_150_FINDINGS_V1.md` and `results/strc_grouped_150_v1/verification.json`. The historical 161-example claim remains unreproduced.

Manuscript update, 19 November 2026: `paper/MANUSCRIPT_DRAFT_V1.md` now frames the two independently verified field collections as an offline byte-constrained selection study, including the CEB confidence-first wins and the limits of the evidence. `research/render_ceb_paper_figure.py` regenerates CEB full-curve and low-cap figures directly from the verified saved metrics. During draft fact-checking, five confidence-first entries in the earlier CEB findings prose table were found to be transcription errors and corrected against `metrics.csv`; the experimental outputs were not changed. The draft is **not submission-ready**: venue, authorship, complete literature review, training-overlap audit, artifact packaging, and final manuscript review remain open.

Review notebook update, 16 November 2026: `notebooks/FIDES_REVIEW_RESULTS_2026-11-16.ipynb` now presents an executed, regenerable view of saved results for mentor review. It reads and checks the 150-file similarity and policy tables plus the independent verification status of the two field evaluations. The notebook does not create a new experiment or establish the 161-item historical STRC claims; `research/build_fides_review_notebook.py` rebuilds it.

Review update, 16 November 2026: `research/SNS_AFC_REVIEW_RESULTS_V1.md` and `results/sns_150_descriptive_v1/` now expose the saved 150-file acoustic novelty scores, with source matrix hash and full per-file joins. The normalized median is 0.2591; this is a descriptive score, not validated biological novelty. The report also shows that the historical confidence-plus-novelty-per-byte policy has mixed verified selection outcomes and explains the separate synthetic AFC arithmetic. The old 161-item STRC cohort remains unrecovered.

Latest execution update, 16 November 2026: the frozen **second external field-soundscape selection study** on the 147-file Central European Birds test set is complete. BirdNET 2.4 FP32 LiteRT scored all 147 original FLACs. The frozen policy evaluator produced 963 policy/seed/cap runs; the independent verifier passed all 141,561 saved file selections and 55,854 per-species rows. At the 5% original-FLAC byte cap, predicted-label coverage retained 29/58 valid expert-labeled species (confidence-first 31/58, smallest-first 11/58, random mean 22.56/58). At 10%, it retained 37/58 (confidence-first 35/58, smallest-first 25/58, random mean 29.46/58). This is mixed and budget-dependent; do not claim it wins at every cap. The label-aware ceiling is 43/58 at 5% and 52/58 at 10%, and is not deployable. See `research/CEB_EXTERNAL_FINDINGS_V1.md`, frozen protocol, and `results/ceb_external_v1/verification.json`. CEB is separate from High Sierras and all OGG cohorts; possible BirdNET training overlap remains. No complete FIDES, STRC, live network, or new-site generalization claim is established.

Latest execution update, 16 November 2026: a **frozen external field-soundscape selection study is complete**. All 100 original High Sierras FLAC files were CRC-checked, SHA-256-hashed, fully decoded, and joined to expert annotations; zero excluded. Pinned BirdNET 2.4 scored all 100; metrics for 963 policy/seed/cap runs were independently reconstructed from 96,300 saved selections, with 20,223 per-species rows checked. At 5% original FLAC bytes, predicted-label coverage retained 12/21 documented bird species versus 5/21 for smallest-first; at 10%, 16/21 versus 6/21. It also retained more species-file and species-window presences at these caps. Full curves and scientific limits: `research/HSN_EXTERNAL_FINDINGS_V1.md`, `results/hsn_external_v1/`. This is one field collection with possible BirdNET training overlap, not complete FIDES, STRC, network, classifier-generalization or deployment validation. This latest update supersedes the earlier statement below that field evidence was unavailable.

Execution update, 16 November 2026: the official BirdNET 2.4 FP32 model now runs locally through pinned `birdnet==1.4.0`/LiteRT. All 150, 225 and 250 candidate recordings were hashed, scored and evaluated under the frozen original-OGG-byte protocol. A newly reserved 250-file/25-species collection has 250 globally distinct author strings with zero author or XC-ID overlap against the earlier two collections. The predicted-label coverage policy retains more metadata primary labels than smallest-first at several low byte caps in all three collections, including 23/25 versus 21/25 at 5% in the new collection. It retains fewer recordings within each species. Exact tables, figures, model hashes, independent reconstruction records and limitations are in `research/BIRDNET_FINDINGS_V1.md` and `results/birdnet_budget_*_v1/`. A fresh clean venv passed dependency checks and reproduced the entire 150-file BirdNET scores, selections and metrics byte-for-byte. No complete FIDES, STRC, network, field-sensor or classifier-generalization claim is established. This update supersedes the earlier execution status below where it says model acquisition remained outstanding; the Step 1 historical environment report is retained as a pre-install audit.

Execution update, 15 November 2026: a new fixed acoustic byte-budget pilot has run on the 150-recording collection and a separate 225-recording author-disjoint collection. Results are mixed against smallest-first; no overall FIDES superiority established. See research/FINDINGS_V1.md and results/{pilot_budget_v1,reserved_budget_v1}/. Runtime load/MFCC checks now pass with a workspace Numba cache; TensorFlow/model acquisition remains outstanding. The historical audit below is retained as its original evidence context.

Audit date: 2026-11-15. Status is based on supplied notebook source, saved outputs, metadata, and presentation text. Historical slides are not treated as verified implementation evidence.

## Step 1: dataset/environment validation

- Completed for `dataset/`: 150/150 OGG files fully decoded, SHA-256 hashed, uniquely joined to metadata, and represented in `dataset_manifest.csv`; zero excluded and zero duplicate hashes/IDs. Species, author, license, and source URL are complete. See DATASET_VALIDATION_REPORT.md.
- Manifest regeneration is scripted in `validate_dataset.py`; a repeated run produced a byte-identical CSV (SHA-256 `9e62918614dff868ee3705110626a033357565bfc1869bcb73e4b60b94cb7831`). The one metadata row with missing latitude/longitude remains blank in the manifest.
- Environment inspection found BirdNET Analyzer 2.4.0 but no TensorFlow or local BirdNET model weights; no BirdNET run is possible in this interpreter. FFmpeg is not on PATH. Key numerical/audio package imports pass, but librosa file-load/MFCC calls did not finish during the smoke check, so feature-call compatibility remains inconclusive. No environment changes were made. Details are in ENVIRONMENT_REPORT.md and environment.yml.

## Actual pipeline reconstructed

The executed 100File runner implements this stream:

1. Read an audio folder named my_audio_files and convert inputs to mono 22,050 Hz WAV using ffmpeg.
2. Build a manifest of real files and synthetic exact/near copies. The saved run says 196 real + 19 exact + 49 near = 264 total.
3. Extract 13 MFCCs, deltas, and delta-deltas; pool mean and standard deviation into 78 values; z-score using statistics calculated over the full manifest.
4. Compute each file's nearest distance to a growing, sequential reference pool. In the 100File notebook, split those already-computed distances with shuffled StratifiedKFold, select a threshold in each training fold, and report mean fold metrics. The global F1 threshold is then used for a sequential real-file pass.
5. Run pretrained BirdNET on each STRC-passed file, use its highest-confidence detection, and assign hard-coded transmit/hold/discard labels.
6. Compute leave-one-out acoustic novelty and an Isolation Forest comparison. No independent novelty ground-truth metrics are saved.
7. Rank by (0.65 × BirdNET confidence + 0.35 × normalized acoustic novelty) per byte and greedily add files while they fit an offline byte budget. This is not a controller responding to a changing network state.

The separate 50-recording experiment uses BirdNET 2.4 analyzer embeddings, averages frame/segment embeddings to 1,024 dimensions, and scores all 1,225 recording pairs with 0.75 cosine similarity + 0.25 BirdNET species agreement. It defines positive pairs as belonging to the same manually assigned group, selects the threshold on all 1,225 pairs, and later uses group labels to constrain representative removal. Metadata maps 49/50 IDs and shows the groups are species groupings. This is not an independent test of duplicate detection.

## Implemented in supplied notebooks

- MFCC/delta/delta-delta extraction and sequential nearest-reference comparisons.
- Construction of exact copies and synthetic perturbations for a controlled benchmark.
- BirdNET inference and confidence-based decision rules in saved Colab outputs.
- Acoustic novelty scores and value-per-byte ranking code.
- Byte-budget sweeps and random/confidence/SNS/FIFO comparisons in the 196-file run.
- BirdNET embedding pair scoring and manual-group representative selection in the separate 50-file experiment.

## Partially implemented or not independently validated

- STRC threshold evaluation: code exists, but the 100-file CV has preprocessing and reference-pool leakage; the current-named FINAL notebook has unexecuted calibration and STRC cells. Its GroupKFold does not repair the precomputed distances or global feature scaling.
- Real-workload STRC behavior: the saved 196-file run reports 196 unique and zero removed. Its inputs are recoverable from the BirdCLEF ZIP, but the set is distinct from the local 150-file subset and represents only three species (142/48/6).
- BirdNET species and confidence output: saved predictions exist, but confidence cutoffs are heuristic and no independent species-accuracy evaluation is attached to the 56-file deck claim.
- SNS: scores are computed, but no validated open-set or ecological novelty target is supplied. Its leave-one-out scores are collection-relative.
- AFC: greedy byte-constrained ranking is implemented, but its value proxy is built from BirdNET confidence and unvalidated novelty; there is no independent ecological-retention endpoint or dynamic capacity response.

## Proposed or unsupported by current evidence

- Physical cross-sensor deduplication, because sensor IDs and paired same-event captures are absent.
- A validated 50-node deployment, network simulation, latency, packet loss, delivery reliability, or energy study.
- A Unity implementation: the deck embeds an Editor screenshot of terrain, camera/light, a PlayerCapsule, PlayerFollowCamera, and one bird prefab. No Unity project, scene, scripts, sensors, fog node, or verified network links were found.
- Biological rarity inference from acoustic novelty or BirdNET confidence.
- The 61→56, 41/14/1, 43/56, and 161-example / F1=0.920 results as reproducible current results. They appear in the presentation, but the exact 61-file selection, constructed-example lineage, per-file outputs, and execution records are absent. The underlying general BirdCLEF archive is present but does not identify the historical subset.

## Working conclusion

The supplied evidence supports a prototype pipeline and historical experiments, not a currently validated FIDES performance claim. The best near-term candidate is a reproducible byte-budgeted selection evaluation on the 150-file, 14-species subset against independent metadata labels, with the outcome described as taxonomic-label coverage/retention. This becomes a research contribution only if it beats matched baselines under a leakage-safe protocol. There is no verified claim yet that the current STRC improves redundancy removal or ecological-event retention.
