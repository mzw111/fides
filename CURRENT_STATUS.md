# FIDES current status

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
