# FIDES master project handover

**Verified independent-source result, 25 November 2026; earlier A2O notes below are historical checkpoints.** The complete A2O Australian release is now the fifth verified field pool from four released source collections. All 156 FLACs and 71,130 pinned BirdNET predictions passed membership/hash checks; frozen selection produced 981 runs and all 153,036 decisions plus 154,017 per-species rows passed independent replay. With 157 expert scientific names and 972,609,810 original FLAC bytes, predicted coverage/hybrid retained **64/62** at 5% and **75/83** at 10%. Exact STRC removed zero original files. This supports a budget-dependent, conditional AFC paper, not a universal hybrid claim or measured fog network. See `research/A2O_INDEPENDENT_FINDINGS_V1.md`, the v5 manuscript, and `paper/FIDES_ARCHITECTURE_PIVOT_AND_TITLE_V1.md`.

**A2O source update, 24 November 2026:** The new independent-source cohort passed official MD5/CRC, 156/156 FLAC hash/full-decode/metadata joins, and exact-hash nonoverlap with prior field cohorts. It contains 972,609,810 original FLAC bytes and 22,668 valid positive expert intervals for 157 exact scientific names. The negative-only terminal-rounding anomaly was documented and committed before BirdNET inference, which is now active. No A2O policy result is yet verified. See `research/A2O_SOURCE_AUDIT_V1.md` and the frozen `research/A2O_INDEPENDENT_FIELD_PROTOCOL_V1.md`.

## Independent-source test underway, 24 November 2026

The next fixed-policy replication uses the complete released Australian Acoustic Observatory (A2O) source archive, a separate dataset from HSN, CEB and WABAD. `research/A2O_INDEPENDENT_FIELD_PROTOCOL_V1.md` was committed and pushed before A2O model or species-retention outcomes. The source archive directory provisionally contains 156 FLAC soundscapes; the official ZIP MD5, full decode, positive expert-label joins, pinned BirdNET scoring and independent selection verifier must pass before this becomes a result. The released A2O recording metadata are mostly from 2019–2022, so independent source does not imply proven absence from BirdNET training. `paper/FIDES_ARCHITECTURE_PIVOT_AND_TITLE_V1.md` states the fog-side architecture, reason for the paper pivot, application scope and why no Unity/network performance claim is made. The verified WABAD/HSN/CEB results below remain unchanged.

## STRC/AFC fusion checkpoint, 24 November 2026

The original deck's STRC→BirdNET→SNS→AFC design has been revisited without adopting its unreproduced 161-example/43-upload headline metrics. A pre-outcome protocol fixes exact SHA-256 STRC only and a normalized 0.5 predicted-label coverage + 0.5 acoustic facility AFC objective under the same original-byte cap as established baselines. On the three **previously inspected** field collections, the independently verified replay found zero identical source files among 307 and mixed hybrid efficacy: at 5% bytes HSN 16/21, CEB 31/58 and WABAD 2024 11/33 expert species. The WABAD acoustic rule retained 14/33, so the hybrid is not universally stronger. The prospectively fixed WABAD DUNAS/GLEN/SCHF follow-up completed on 180 source-validated WAVs (921,814,236 original bytes, zero exact repeats). A preliminary 20-box nominal-duration flag was corrected before model outcomes: 18 GLEN boxes are valid inside longer decoded WAVs, leaving only two zero-area exclusions and 3,353 valid primary boxes documenting 60 species. All 180 were scored with pinned BirdNET. The independently verified 3,897 policy runs found predicted coverage/hybrid/site AFC/smallest retained **25/24/23/11 of 60** at 5% and **33/32/34/15** at 10%. Thus the hybrid's exploratory low-cap advantage did not carry over consistently; site allocation helps at some caps but uploads no file at 1%. Read `research/FIDES_STRC_AFC_FUSION_PROTOCOL_V1.md`, `research/FIDES_STRC_AFC_FUSION_EXPLORATORY_FINDINGS_V1.md`, `research/WABAD_2023_FUSION_FINDINGS_V1.md` and `paper/MANUSCRIPT_DRAFT_V4_FIDES_FUSION.md` before citing this direction. The earlier three-dataset manuscript remains preserved as v3.

## Latest field and paper checkpoint, 20 November 2026

**Paper handover update, 20 November 2026:** `paper/MANUSCRIPT_DRAFT_V3.md` was the latest venue-neutral draft at this checkpoint and `README.md` explained the research history, implemented pipeline, datasets, all three field outcomes, reproducibility and limited-time priorities. Its six main result rows passed `research/verify_manuscript_table_v3.py` against the three independently verified saved metric tables. V1 and V2 drafts remain as historical snapshots. Venue, authorship, complete final citation formatting and fresh-clone review were still open; no new experimental outcome was created by that documentation update.

The frozen WABAD-2024-60-v1 protocol has now completed on **all 60 original 2024 DEVA/PGF WAVs** (317,546,280 original bytes; 33 combined expert-documented species). Both official ZIP MD5s, every WAV SHA-256/full decode and all annotation joins passed; zero files were excluded. The same pinned BirdNET 2.4 model and unchanged policies yielded 2,889 combined/site runs, independently verified. At 5% bytes, predicted-label coverage retained **12/33**, confidence-first **11/33**, acoustic facility **14/33**; at 10%, **16/33**, **18/33**, **19/33**, respectively. Every WAV costs 5,292,438 bytes, so smallest-first collapses to filename order and groups sites. Only 18/33 expert names match BirdNET labels exactly. This third field result is mixed/negative for predicted-label coverage versus simple baselines and must be reported with HSN/CEB. See `research/WABAD_2024_FINDINGS_V1.md`, `results/wabad2024_external_v1/verification.json`, and the current `paper/MANUSCRIPT_DRAFT_V2.md`. The complete offline 150-file stage trace and five-sensor deterministic model remain separate from field-selection evidence; actual fog deployment, ecological same-event duplication, biological SNS novelty and network/energy measurements remain unverified.

19 November 2026 simulation note: `FOG-SIM-5-v1` now provides a verified deterministic **synthetic** five-sensor Python event/queue model from real audio-derived file sizes and saved BirdNET/SNS scores. A constructed exact repeat accounts for 190,268 fewer modeled cloud bytes with no loss of unique recording sources or metadata species at full budget. Sensor IDs, arrival times and link parameters are stipulated; there is still no measured fog hardware, real network, Unity, 50-sensor or cross-sensor event result. See `research/FOG_SIM_5_FINDINGS_V1.md`.

## Integrated and STRC follow-up, 19 November 2026

The 150-file curated OGG path now has an independently verified offline exact-hash STRC → pinned cached BirdNET → acoustic SNS → fixed AFC runner (`research/FIDES_INTEGRATED_150_FINDINGS_V1.md`). It is a reproduction of the earlier inspected AFC heuristic, retaining 11/14 metadata labels at 5% bytes; the predicted-label coverage rule retains 13/14 and smallest-first 12/14. Exact hashes remove 0/150. Near-duplicate STRC is disabled after two frozen synthetic-lineage studies: the grouped 150-source test found poor near recall and 50/150 training-bank proxy flags; a conservatively calibrated follow-up on separate 225 author/ID/hash-disjoint sources still failed its declared safety check (5/225 within-test-bank distinct-ID flags and 18.22%/4.00% near-variant recall). These are not real cross-sensor event labels. The field HSN/CEB selection paper remains the strongest defensible publication path; no live fog/network or full historical 161-item claim has been validated.

## Latest verified update, 16 November 2026

A second, separate field-soundscape comparison is complete on all 147 Central European Birds test FLACs. The frozen BirdNET 2.4 policy experiment and independent verifier passed all 963 runs, 141,561 file-selection rows, and 55,854 per-species rows. At 5% bytes, predicted-label coverage retained 29/58 expert-labeled species versus 11/58 smallest-first, while confidence-first retained 31/58. At 10%, it retained 37/58 versus 25/58 smallest-first and 35/58 confidence-first. This is a mixed, budget-dependent result. The label-aware ceiling is 43/58 and 52/58, but uses ground-truth labels and is not deployable. See `research/CEB_EXTERNAL_FINDINGS_V1.md` and `results/ceb_external_v1/verification.json`. Keep it separate from the 100-file High Sierras study and the 150/225/250 OGG studies. Possible BirdNET training overlap remains; this does not establish network deployment, STRC, or new-site generalization.

## Current execution checkpoint, 16 November 2026

**Later field-validation update:** A frozen, external selection experiment is now complete on all 100 original FLAC soundscapes from the expert-annotated [High Sierras Zenodo collection](https://zenodo.org/records/7525805). The 100 files total 1,419,134,791 original FLAC bytes; all passed ZIP CRC, SHA-256, full decode and annotation joins. The source has 21 named expert bird species. The same pinned BirdNET 2.4 model-output diversity selector retained 12/21 at a 5% FLAC byte cap versus 5/21 for smallest-first, and 16/21 versus 6/21 at 10%. At these caps it also retained more documented species-file and species-window presences, unlike the within-species depth trade-off in curated clips. Metrics for all 963 fixed policy/seed/cap runs were independently reconstructed from 96,300 saved file-selection rows; those rows passed membership, rank and byte-cap checks. Read `research/HSN_EXTERNAL_FINDINGS_V1.md`, the frozen protocol and `results/hsn_external_v1/verification.json` for the full nine-cap curve and limits. This collection has appeared in prior BirdCLEF/Kaggle testing, so BirdNET training overlap is possible; the result is **one external field selection evaluation**, not proof of classifier generalization or a deployed FIDES system. The older checkpoint and historical handover below remain as provenance.

The context-transfer and Step 1 audits below are preserved as historical baseline. Subsequent local research executed frozen, original-OGG-byte selection protocols on three **separate** collections: 150/14 labels, 225/8 labels and a newly reserved 250/25-label collection with 250 globally unique authors absent from the earlier two. The official BirdNET acoustic 2.4 FP32 model now runs locally through `birdnet==1.4.0`/LiteRT; its extracted model SHA-256 is `55f3e4055b1a13bfa9a2452731d0d34f6a02d6b775a334362665892794165e4c`. All 625 audio files were hashed, fully decoded and scored. The four frozen BirdNET selection policies and the existing acoustic/random/size-aware baselines were compared at nine common byte caps within each collection, with independent reconstruction of all model-policy metrics. See `research/BIRDNET_FINDINGS_V1.md`, `research/BIRDNET_PROTOCOL_V1.md` and `results/birdnet_budget_*_v1/` before planning new experiments.

The narrow verified observation is that **predicted-label coverage per byte** retains more metadata primary species labels than smallest-first at several low caps in all three collections; in the new 250-file collection it retains 23/25 versus 21/25 at 5%, but has lower macro per-species recording retention. The original FIDES-inspired confidence/novelty score does not consistently dominate. This is a fixed curated-collection result, not complete FIDES validation, classifier generalization, field ecology, STRC, or network performance. BirdNET may have trained on Xeno-canto material. Do not turn this result into an unsupported broad superiority claim.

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

The narrow taxonomic-label coverage hypothesis has now been tested on three curated collections and supported at several low byte caps for the new predicted-label coverage policy, with a recording-depth trade-off. The broader FIDES/field claim remains unverified. STRC still requires a separate leakage-safe synthetic benchmark with source-grouped variants. Do not conflate species-label retention with rare-event detection or field ecology.

## Next work sequence

The original sequence below is retained as the audit-era plan; steps 1, 3 and the direct byte-budget comparison in step 4 have now been completed in versioned research scripts, not by changing notebooks. A fresh clean venv reproduced the complete 150-file BirdNET scores, selections and metrics byte-for-byte. Two external field collections have since been evaluated under separate frozen protocols. Next prioritize paper methods and figures from saved tables, plus another independently sourced field collection with a clear model-overlap assessment if available. Keep the separate grouped STRC benchmark only if it supports the paper question. Do not tune on any of the five inspected BirdNET collections.

1. Use the supplied archive/data; freeze a hash-based manifest and recover the exact 196 list only if needed for historical reproduction.
2. Build a versioned audit runner, not edits to original notebooks. Evaluate exact copies and declared perturbations with source-grouped outer folds, train-only scaling and reference banks, and train-only threshold selection.
3. Run BirdNET on a fixed 150-file set with an explicitly identified model/configuration and join independent species labels.
4. Compare full transmission, random over multiple seeds, size-aware, confidence-only, STRC+confidence, and full FIDES only if SNS is independently validated. Sweep common byte caps and report selected bytes separately from file counts.
5. Generate figures only from saved run tables. If the taxonomic-retention comparison is inconclusive, report that and narrow the paper.
6. If coursework requires a systems simulation, implement the minimum deterministic Python event/byte model from FIDES_SIMULATION_PLAN.md first; Unity playback comes after logs and metrics work. Do not claim 50-node/network results without a validated model.

No notebooks, data, or Unity project files were modified during context transfer. The permanent context files in this root are now the session handover.
