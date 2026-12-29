# FIDES architecture and implementation status

**25 November update:** The frozen independent-source A2O test is verified: 156 original FLACs, 981 checked policy runs, 157 expert species, and a 5%/10% hybrid-versus-prediction crossover. This gives five field pools from four released sources. The offline fog proxy, proposed deployment and simulation boundary below remain unchanged; earlier pending language is historical.

The [plain-language architecture and pivot note](paper/FIDES_ARCHITECTURE_PIVOT_AND_TITLE_V1.md) explains the proposed Edge → Fog → Cloud use, the measured offline fog proxy, applications, and why the current species-retention paper makes no Unity/network performance claim. An independent A2O source test is frozen but has no verified outcome yet; see `research/A2O_INDEPENDENT_FIELD_PROTOCOL_V1.md`.

## Current field fusion prototype, 24 November 2026

The original diagram remains Edge audio → Fog STRC → BirdNET → acoustic SNS/AFC → cloud upload. The field-tested **offline** portion now consists of SHA-256 exact-copy gating, pinned pretrained BirdNET inference, 64-dimensional unlabeled log-mel features/RBF acoustic similarity, and greedy whole-file AFC selection under original-byte caps. The new fixed AFC objective normalizes and equally combines predicted-label coverage and acoustic facility gain per byte. A secondary site-proportional AFC allocates each source site the same percentage of its original bytes. It is evaluated after all candidate recordings and scores are available, on a workstation acting as a fog proxy. The three-field exploratory replay and prospectively fixed 180-file new-site study both passed independent checks, with mixed outcomes and zero exact-copy removals. Neither ecological same-event cross-sensor STRC, biological SNS, physical fog runtime, nor network delivery is implemented or measured by this test.

## Third field evaluator, 20 November 2026

The offline evaluation path now also processes the frozen WABAD 2024 DEVA/PGF cohort: official source ZIP/metadata/annotation integrity audit (`research/extract_wabad_2024.py`) → original-WAV manifest (60 files, 317,546,280 bytes) → pinned BirdNET 2.4 score cache (`research/birdnet_score_cache.py`) plus unlabeled 64D log-mel features → unchanged byte-cap selectors (`research/evaluate_wabad_2024.py`) → reference labels loaded only after choices → independent reconstruction (`research/verify_wabad_2024.py`) → saved tables/figures. The all-60 pool is primary; 30-file sites are secondary. Verification passed 2,889 runs. This extends **offline field selection**, not the 150-file STRC/SNS/AFC integration or real fog/network execution. Read `research/WABAD_2024_FINDINGS_V1.md` for the weaker coverage-policy outcome and uniform-WAV tie caveat.

19 November 2026 simulation addition: `research/fog_sim_5_v1.py` is a deterministic **Python model** of five synthetic sensors, one logical fog node and one logical cloud receiver, consuming 20 actual source recording records plus one explicitly synthetic exact repeat. Its specified lossless serial link produces modeled byte/timing logs, independently verified in `results/fog_sim_5_v1/verification.json`. This adds a reproducible algorithm/queue demonstration, not sensor hardware, a Unity project, real network telemetry or measured fog-device performance.

## Integrated offline stage status, 19 November 2026

`research/fides_integrated_150_v1.py` now gives an executable and independently verified **offline** exact-hash STRC → cached pinned BirdNET → acoustic difference SNS → fixed weighted AFC path on the 150 local OGG recordings. Exact hashes remove 0/150 originals; AFC selection reproduces the earlier FIDES-inspired results exactly. This is a batch dataflow reconstruction with no real sensors, cloud receiver or transmission measurement. Near-STRC is explicitly disabled: the grouped 150-source and separate 225-source synthetic-lineage studies failed safety/recall checks (`research/STRC_GROUPED_150_FINDINGS_V1.md`, `research/STRC_EXTERNAL_225_FINDINGS_V1.md`). SNS remains an acoustic score without biological novelty labels, and AFC weights are historical heuristics. The main paper evidence remains the separate expert-annotated HSN/CEB byte-selection comparisons.

## Second external evaluation path, 16 November 2026

The frozen offline selector has now been applied to two separately annotated field collections. On the 147-file Central European Birds test set, the model-output coverage selector retained 29/58 valid species at 5% original FLAC bytes (confidence-first retained 31/58; smallest-first 11/58) and 37/58 at 10% (confidence-first 35/58; smallest-first 25/58). `research/evaluate_ceb_external.py` and `research/verify_ceb_external.py` produce and independently reconstruct this result. The result varies by cap and policy; the CEB report is `research/CEB_EXTERNAL_FINDINGS_V1.md`. CEB uses 58 species and its own FLAC costs and labels, so never pool it with High Sierras or the OGG cohorts. This extends the offline selection evaluation only. It adds no live sensor, STRC, network, Unity, latency, energy, or field generalization implementation.

## Later external evaluation path, 16 November 2026

The same implemented offline selector was applied without policy tuning to **100 complete High Sierras field FLACs**: official expert annotation CSV + source FLACs → CRC/hash/full-decode manifest → pinned BirdNET 2.4 segment predictions and fixed acoustic features → label-blind whole-file selection at nine identical original-FLAC-byte caps → expert species-file/window retention evaluation → saved selections, metrics, independent verifier and figures. `research/evaluate_hsn_external.py` and `research/verify_hsn_external.py` implement this separate multi-label evaluation. All 21 source species map to the pinned model label vocabulary, but the selector uses the model's full predicted-label profiles, not the expert labels. The primary result is 12/21 versus 5/21 expert species at 5% bytes and 16/21 versus 6/21 at 10% for predicted-label coverage versus smallest-first. See `research/HSN_EXTERNAL_FINDINGS_V1.md`. It is an offline field-data selection evaluation; capture hardware, STRC, transmission/network, Unity and deployment remain unimplemented or unvalidated.

## Executed research system, 16 November 2026

The new reproducible path is an **offline recording selector and evaluator**: original OGG files → SHA-256/metadata manifest → fixed log-mel acoustic features and/or pinned BirdNET 2.4 top-five segment scores → label-blind whole-file policy selection at nine original-OGG-byte caps → metadata primary-label coverage, per-species recording retention and actual-byte accounting → saved tables, verifier records and figures. `research/selection_benchmark.py` implements the acoustic/random/smallest/artificial-order baselines. `research/birdnet_score_cache.py` saves full BirdNET outputs, while `research/birdnet_budget_compare.py` implements four frozen model-output policies. This path has been executed on separate 150, 225 and 250 file collections. It is transductive/offline and assumes all candidate audio and model scores are available at selection time. Results and trade-offs are in `research/BIRDNET_FINDINGS_V1.md`.

This implemented research path does not include the historical STRC filter, an edge capture device, real sensor/event identities, cloud transmission, latency/energy measurements, or Unity playback. The intended deployment diagram and historical prototype descriptions below remain useful design context, not evidence those components are now integrated.

## Intended system

```mermaid
flowchart LR
  E[Edge sensors\naudio capture and segmentation] --> F[Fog node]
  F --> S[STRC\nrecording similarity]
  S --> B[BirdNET\npretrained species/confidence]
  B --> N[SNS\nacoustic novelty, optional]
  N --> A[AFC\nbyte-budget selection]
  A --> C[Cloud storage and analysis]
  C --> M[Ground-truth retention metrics]
```

The diagram is the intended flow, not a validated deployment. Only parts of the fog-side logic exist in notebooks.

## Implemented paths in supplied notebooks

### STRC prototype

The 100File runner and variants convert audio to mono 22,050 Hz WAV, compute 13 MFCCs plus first and second deltas, pool mean/std into 78 features, z-score, then compare each recording to an accumulating nearest-reference pool with Euclidean distance. Thresholds are selected by F1 sweep. The saved runner uses global feature scaling and sequential distances before cross-validation; the current-named FINAL runner groups folds but still globally scales and computes all query distances against a pool containing held-out source examples. This does not establish leakage-safe performance.

The separate embedding experiment uses BirdNET Analyzer v2.4 embeddings: segment vectors are averaged to 1,024 dimensions and L2-normalized; all 1,225 pairs of 50 recordings are scored using 0.75 cosine similarity plus 0.25 BirdNET species agreement. Its same-group label is a species grouping for the 49/50 records with metadata, not same-event redundancy. The later graph uses ground-truth group labels to constrain removals, so it is not a deployable inference path.

### BirdNET

The runner uses birdnetlib Analyzer/Recording with min_conf=0 and selects the top-confidence detection. In the 100File notebook the decision rule is: confidence ≥0.85 → transmit; confidence ≥0.70 or lower nonzero → hold; zero → discard. The model is pretrained. The 100File environment/version is not pinned. The separate embedding notebook uses local BirdNET Analyzer v2.4.0 / V2.4 configuration. These are distinct integrations and should not be silently treated as identical.

### SNS and AFC

SNS is leave-one-out Euclidean distance to the current collection, min-max normalized to [0,1], with Isolation Forest as a comparison. No independent novelty ground truth is present. AFC ranks by (0.65 × confidence + 0.35 × SNS novelty) / bytes and greedily accepts files that fit a fixed cap. That is static, offline, and based on an unvalidated score. It is not adaptive network control or a measured knapsack optimum.

## Component boundary table

| Layer/component | Status | Evidence/limitation |
|---|---|---|
| Edge capture | Proposed | No deployed sensors or capture software supplied. |
| STRC | Prototype | MFCC and embedding variants exist; no valid real cross-sensor labels; current threshold CV invalid/leaky. |
| BirdNET | Implemented inference | Pretrained output is saved for 196-file and 50-file studies; no audit of the deck’s 56-file table. |
| SNS | Experimental | Acoustic scores only; no independently labeled novelty target. |
| AFC | Experimental | Greedy byte-aware selection code; confidence/SNS value has no independent ecological label. |
| Cloud | Proposed | No receiver or cloud data-flow implementation evidenced. |
| Unity scene | Visual prototype shown | Screenshot shows terrain/editor objects and one bird prefab; no verified sensor/network objects or experiment-log integration. |
| Network simulation | Not evidenced | No NS-3 implementation, Unity scripts, or discrete-event network outputs. |

## Target data model for a future simulation

Use explicit records for sensor, fog node, source recording, event, arrival time, bytes, species/event label, duplicate group, transformation, selected policy, decision, send/receive times, and synthetic/real provenance. Real cross-sensor identity must be absent/null unless measured. Synthetic sensor copies must preserve source event ID and transform lineage and remain clearly marked synthetic.

Python should compute selections, byte totals, queues, and metrics. Unity should consume exported event timelines and display states. The Python logs, not rendered visuals, are authoritative evidence.
