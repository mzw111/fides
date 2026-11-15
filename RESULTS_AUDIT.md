# FIDES results audit

## Verified execution results, 15–16 November 2026

These are new runs, separate from the historical claims audited below. The complete nine-cap tables and independent verifier records are in `results/birdnet_budget_150_v1/`, `results/birdnet_budget_225_v1/`, and `results/birdnet_budget_250_v1/`; interpretation is in `research/BIRDNET_FINDINGS_V1.md`.

| Run / denominator | Verified result at 5% original OGG byte cap | Verification status and limit |
|---|---|---|
| 150 recordings / 14 metadata primary labels | Predicted-label coverage per byte 13/14 labels, 20 files; smallest-first 12/14, 29 files; FIDES-inspired heuristic 11/14, 25 files. | **Verified** from all input hashes, saved BirdNET segments, selected IDs, output hashes and independent reconstruction of 36 model-policy/cap runs. Curated XC subset; not a classifier-generalization result. |
| 225 recordings / 8 labels | Predicted-label coverage 8/8, 30 files; smallest-first 7/8, 47 files; FIDES-inspired 7/8, 42 files. | **Verified** by the same protocol, independently reconstructed. Author/ID disjoint from the 150 collection but curated from the same source archive. |
| 250 recordings / 25 labels | Predicted-label coverage 23/25, 44 files; smallest-first 21/25, 68 files; FIDES-inspired 23/25, 61 files. At 1%, predicted 15/25 versus smallest 9/25. | **Verified** by full decode/hash/metadata checks and independent reconstruction. The rule was frozen before model outcomes; 250 unique authors with zero overlap against the earlier collections. Still BirdCLEF/Xeno-canto material. |

The predicted-label policy has lower macro per-species recording retention than smallest-first at 5% in all three collections (0.1391 versus 0.2156; 0.1815 versus 0.2121; 0.1760 versus 0.2720). The observed gain is label breadth under fixed caps, not overall ecological benefit or validated FIDES superiority. BirdNET may have trained on Xeno-canto recordings. No historical 196/161/50/8-file metric is merged with these denominators.

Audit date: 2026-11-15. Status terms: **verified** means recomputed directly from supplied files; **unverified** means saved output or slide exists without independent reproduction; **invalidated** means the method cannot support the claimed generalization; **unreproducible** means the exact data selection/lineage/output is absent. Notebook output text is historical evidence, not a clean rerun.

| Reported result | Evidence and exact source | Reproducibility / finding |
|---|---|---|
| 161 examples = 61 real + 25 exact + 75 near; threshold 5.1376; P=.921, R=.920, F1=.920 | final_ppt_1st.pptx slides 17–18. The 161 count and threshold/metrics were not found in any notebook source/output or supplied result table. Current FINAL cells 12 and 14 are unexecuted. | **Unreproducible.** Exact 61-file selection, source lineage, and run output are absent. The BirdCLEF archive is available, but the slide does not identify which 61 IDs it used. Do not report the metrics. |
| Current FINAL runner has leakage-safe GroupKFold | FINAL notebook cell 12 uses GroupKFold and fits thresholds inside train indices, but cell 10 standardizes over all examples and cell 12 first computes every query distance against one global sequential pool. A transformed example's source is therefore already in its reference pool. | The intended grouping is present, but evaluation is still contaminated. The key cells are unexecuted, so no current metric is available. |
| 61 real recordings → 56 STRC-unique; 5 flagged (8.2%) | Presentation slide 17. No 61-file manifest, pair list, output table, or matching code run was supplied. | **Unreproducible.** Separate from the 196-file run, which saved 196 real, 196 unique, zero removed. Slide wording also conflates flagged recordings with duplicate pairs. |
| BirdNET on 56: 41 TRANSMIT, 14 HOLD, 1 DISCARD | Presentation slide 19. No corresponding 56-file result table or exact model/config record is supplied. The 100File runner cell 17 instead has a different 196-file stream and hard-coded rules: transmit at confidence ≥0.85, hold otherwise, discard only at zero. | **Unreproducible.** Even if recounted, these are rule outputs, not species accuracy or ecological value. |
| AFC at 50%: 43/56 files, 40,516,926 / 81,033,852 bytes | Presentation slide 21. Per-file selection scores and byte table are absent. | **Unreproducible.** The separate 196-file run reports 135,847,730 B budget, 135,341,880 B selected, and 158/196 files; this is a saved output, not the slide experiment. It has no ecological endpoint. Confidence-only also selects 158 files and the displayed average score matches to three decimals. |
| 50-file pair benchmark: threshold .539259, P=.9793, R=.6311, F1=.7676 | Exact project notebook cells 13–16 and saved outputs. It evaluates 1,225 pairs (225 positive same-group and 1,000 negative different-group), chooses the best threshold on all pairs, and scores those same pairs. train_metadata.csv maps 49/50 IDs and confirms each group is a species grouping. | **Invalidated** as a duplicate-detection/generalization result. It is in-sample same-species pair classification; the score includes BirdNET species agreement, pairs share recordings, and group labels also constrain later removals. |
| 50-file pipeline: 50 inputs, 5 flagged (10%); BirdNET 31/13/1; CV F1=.609 | STRC_BirdNET_50File_Runner cells 7, 11, 13, 15, 23. Cell 11 reports 67 finite examples (18 synthetic positives, 49 distinct), threshold 3.9876, and 5-fold stratified mean P=.786/R=.617/F1=.609. Cell 23 reports 45 passed and 31/13/1 decisions. | **Invalidated** as held-out generalization: synthetic siblings can split across folds; distances use a shared sequential pool; scaling is global. Flag count is not confirmed redundancy ground truth. Separate from 61-file slide claim. |
| 100File runner: F1=.717; STRC 0/196 flagged; AFC 158/196 at 50% bytes | FIDES_STRС_BirdNET_100File_Research_Runner cells 3, 7, 9, 11, 13, 17, 19, 21, 25. Saved outputs list 196 inputs, 19 exact + 49 near constructed copies. Cell 11: n=263 finite, 68 positives, global threshold 2.4947, fold means P=.900/R=.646/F1=.717. Cell 13: 196 real, 196 unique. Cell 19: 158 selected. | **Invalidated** CV as generalization. **Unverified** workload/scheduler performance pending rerun. The 196 audio files are recoverable from BirdCLEF ZIP, but saved manifests and execution environment are absent. AFC scores are not ecological retention. |
| Exact six-file duplicate demonstration | finale_capstone_dataset contains 8 files. SHA-256 confirms wattled_jacana_dup.m4a is byte-identical to wattled_jacana.m4a; folder has 7 unique byte streams. | **Verified** one exact file copy from current supplied audio. The reported six-file end-to-end metrics remain **unverified** because this folder has 8 inputs and no matching run output. |
| 150-file species metadata and media facts | dataset/ plus train_metadata.csv; every audio file fully decoded and hashed in dataset_manifest.csv. | **Verified:** 150 OGG, mono 32 kHz, 14 species, durations 2.063687–201.848156 s (median 21.041641 s; total 4,304.409656 s), all IDs in BirdCLEF ZIP. Not a performance result. The full-decode recomputation supersedes the earlier median. |
| 196-file source-label composition | Saved runner names joined to train_metadata.csv and BirdCLEF ZIP entries. | **Verified:** all 196 input IDs available; only 3 species (142/48/6). No direct sensor/event pairing evidence. |
| Broad slide claims: 70–90% reduction, 50-node simulation, high-priority delivery 98.7%, rare-species detection 91.3% | Phase-one report and repeated proposal decks; no matching simulator or run logs. | **Unverified** / not implemented in inspected artifacts. Treat as goals or narrative, never results. |

## Metrics that must not be reported as established

- F1=0.920 or threshold 5.1376.
- 8.2% real-world or cross-sensor redundancy reduction from the 61-file slide.
- BirdNET detection recall or ecological importance from transmit/hold/discard counts.
- Ecological retention, bandwidth improvement over baselines, or adaptive scheduling from the AFC slides.
- 76% valid duplicate removal from the separate 50-file grouped experiment. Its 12 representatives/38 removals are selected under same-group constraints derived from the benchmark labels.

## Most supportable current numerical statements

- The local dataset folder has 150 OGG files; all 150 filenames join uniquely to train_metadata.csv and fully decode. Audio metadata gives 32 kHz mono, durations 2.063687–201.848156 seconds (median 21.041641 seconds; total 4,304.409656 seconds).
- The 196-file notebook output is a different workload; none of its filenames overlaps the supplied 150-file dataset folder, but all 196 are available in birdclef-2023.zip.
- The two wattled-jacana files in the small prototype folder are byte-identical.

These are inventory facts, not evidence of model performance.
