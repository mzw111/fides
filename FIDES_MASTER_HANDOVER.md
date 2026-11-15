# FIDES master project handover

Prepared 15 November 2026 from the supplied handover text, simulation plan, notebooks, data archives, metadata, BirdNET Analyzer checkout, reports, slide decks, and prior audit notes. This file is the persistent entry point for future Codex sessions.

## Project identity and purpose

FIDES means Fog-Integrated Framework for Intelligent Data Reduction in EcoSwarm Intelligence. It is a UE23CS320A capstone (Project PW26_PKA_01), guided by Dr. Prafullata Kiran Auradkar. Team: Shubham Kumar, Mohammad Zaid Wadood, Sagar Singh, and Shaurya Pratap Rana.

The motivating concept is fog-side selection of ecoacoustic recordings before cloud upload. The intended architecture is Edge → Fog → Cloud. The research problem is how to reduce transmitted bytes while retaining independently labeled biodiversity information. The original broad plan included STRC, pretrained BirdNET, SNS, AFC, a 50-sensor forest model, and network metrics. These are not all implemented or validated.

## First read and evidence rules

Read this file and AGENTS.md first. Then use ARCHITECTURE.md, FILE_INVENTORY.md, DATASET_AUDIT.md, RESULTS_AUDIT.md, CURRENT_STATUS.md, EXPERIMENTS.md, DECISIONS_AND_HISTORY.md, FIDES_SIMULATION_PLAN.md, and PAPER_AND_PUBLICATION.md as the current project record.

The pasted handover is available as an attachment, not as an original root file. A separate attachment contains an unrelated SeaTunnel/MySQL issue and is not FIDES context. The simulation plan was copied into this project root. The public GitHub project contains copies of the six supplied notebooks, the 150-file study subset and metadata, plus the latest presentation and Phase 1 report; the much larger BirdCLEF archive and prototype audio with unresolved redistribution terms are not bundled. The supplied capstone originals remain unchanged.

Never accept slide numbers as results without mapping them to the code, input subset, and saved outputs. Preserve original files, distinguish the datasets below, and do not claim proposed simulation components are implemented. Mark metrics explicitly as verified, unverified, invalidated as an estimate, or unreproduced.

## Five distinct data contexts

| Context | Supplied evidence | What it supports |
|---|---|---|
| 150-file local subset | dataset/ has 150 OGG/Vorbis mono 32 kHz files; all join to train_metadata.csv; 14 species, 38 authors, one missing coordinate; all are present in birdclef-2023.zip and dataset.zip. | Curated, labeled recording-level study. No verified duplicate-event or sensor-pair labels. Best current candidate for a species-label retention experiment because it has 14 classes. |
| 196-file saved runner | Its 196 input names appear in the 100File notebook output and all 196 are present in birdclef-2023.zip and train_metadata.csv. Metadata has only 3 species: Motacilla flava 142, Haliaeetus vocifer 48, Threskiornis aethiopicus 6. | Recoverable historical workload; saved output reports 196 real inputs, 19 constructed exact copies, 49 constructed near copies, 264 total. Poor class diversity for biodiversity-retention claims. |
| 161-example slide benchmark | Slides claim 61 real + 25 exact + 75 near = 161 and threshold 5.1376 / P=.921 / R=.920 / F1=.920. No exact subset/manifest/result table was found. | Historical claim only. Not reproducible or valid as reported from current artifacts. |
| 50-file embedding study | Notebook specifies 50 XC IDs, 5 groups of 10, BirdNET embeddings, all pairwise scores. 49/50 IDs occur in the BirdCLEF archive/metadata; one does not. Group membership corresponds to species for the 49 metadata-matched records. | Same-species pair experiment, not event-duplicate ground truth. Saved threshold metrics are in-sample and invalid as generalization. |
| 8-file prototype folder | finale_capstone_dataset/ and its ZIP contain 8 files; the two wattled-jacana M4A files are byte-identical. | Verifies one exact constructed duplicate only. It is not the historical six-file demo as described in the handover. |

The full BirdCLEF 2023 archive has 16,945 ZIP entries. It contains the 150-file subset and all 196 saved-run IDs, so do not ask the user to re-upload those files. The exact 61-file operational subset and 161-example lineage still cannot be identified from the supplied files.

## Architecture in evidence

- Edge capture/segmentation: proposed architecture only; no capture device/deployment evidence.
- STRC: prototype uses pooled MFCC, delta, delta-delta statistics and Euclidean distance to a sequential reference bank. No verified cross-sensor ground truth. Current CV protocols leak.
- BirdNET: pretrained classifier is called in notebooks; historical inference outputs exist. Confidence thresholds are heuristics, not calibrated ecological value. BirdNET is not trained by the FIDES team.
- SNS: leave-one-out acoustic distance and Isolation Forest scores exist in saved output/code. No independent OOD or novelty labels; not biological rarity.
- AFC: static value-per-byte greedy selection code exists. It does not adapt to network state and has no independent ecological-utility validation.
- Cloud storage/receiver: conceptual only in supplied evidence.
- Unity: latest deck embeds an editor screenshot showing forest terrain, camera/light, PlayerCapsule, PlayerFollowCamera, and a bird prefab. No sensor IDs/components, fog node, actual link, event playback, or metric connection is evidenced. The white lines are not verified network links. No Unity project source was found.
- Network simulation: no NS-3 files or measured network experiment found. The simulation plan proposes a Python experiment engine and Unity as a visualization layer.

## Verified audit findings

- The 150-file folder metadata-joins exactly to train_metadata.csv and has 14 labels; species counts range from 1 to 21.
- Every 196-run input name is present in the BirdCLEF ZIP and metadata; those inputs represent only 3 labels and are skewed 142/48/6.
- The current-named FINAL runner’s calibration and real STRC cells are unexecuted; its feature cell has saved output for 264 vectors from an earlier state. Current source with 196 inputs would request up to 25 exact and 75 near copies, which conflicts with the 264-output state (196+19+49).
- The older 100File notebook saved output for global threshold 2.4947 and 5-fold stratified P=.900/R=.646/F1=.717, but global scaling and a shared sequential reference pool leak across folds; it does not group source siblings.
- That 100File run’s saved real pass reports 196 unique, 0 removed; its AFC output reports 158/196 files and 135,341,880 bytes under a 135,847,730-byte cap. This is a saved historical output, not a clean rerun or ecological-retention result.
- The exact 50-file embedding notebook uses same-species groups as positive pair labels; threshold .539259 was selected and evaluated on the same 1,225 pairs. Saved P=.9793/R=.6311/F1=.7676 is not duplicate-detection generalization.
- The final_ppt_1st deck’s 61→56, 161/F1=.920, 41/14/1, and 43/56 numbers have no matching supplied run artifacts.
- A historical 50-file runner reports CV F1=.609 after stratified splitting of sequential distances, with global scaling and synthetic siblings not grouped. Invalid as independent generalization.

See RESULTS_AUDIT.md for every claim and status.

## Research direction

Primary hypothesis: under identical byte limits and a common candidate set, can redundancy-aware selection preserve more known biodiversity information than random, BirdNET-confidence-only, and size-aware selection?

The hypothesis is untested. The best near-term dataset is the 150-file, 14-species local subset, and the endpoint should be called taxonomic-label coverage/retention unless stronger event labels are established. STRC requires a separate leakage-safe synthetic benchmark with source-grouped variants. Do not conflate species-label retention with rare-event detection or field ecology.

## Next work sequence

1. Use the supplied archive/data; freeze a hash-based manifest and recover the exact 196 list only if needed for historical reproduction.
2. Build a versioned audit runner, not edits to original notebooks. Evaluate exact copies and declared perturbations with source-grouped outer folds, train-only scaling and reference banks, and train-only threshold selection.
3. Run BirdNET on a fixed 150-file set with an explicitly identified model/configuration and join independent species labels.
4. Compare full transmission, random over multiple seeds, size-aware, confidence-only, STRC+confidence, and full FIDES only if SNS is independently validated. Sweep common byte caps and report selected bytes separately from file counts.
5. Generate figures only from saved run tables. If the taxonomic-retention comparison is inconclusive, report that and narrow the paper.
6. If coursework requires a systems simulation, implement the minimum deterministic Python event/byte model from FIDES_SIMULATION_PLAN.md first; Unity playback comes after logs and metrics work. Do not claim 50-node/network results without a validated model.

No notebooks, data, or Unity project files were modified during context transfer. The permanent context files in this root are now the session handover.
