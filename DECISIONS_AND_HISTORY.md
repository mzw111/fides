# FIDES decisions and research history

This log preserves the rationale behind the current narrow direction. Dates before November 2026 are based on file timestamps and the handover; exact run dates are not always recorded.

## Chronology

| Period | Decision or experiment | Evidence/status | Reasoning carried forward |
|---|---|---|---|
| Aug–Dec 2025 | FIDES begins as a fog/eco-swarm concept for distributed acoustic monitoring; Edge–Fog–Cloud with STRC, SNS, AFC; 50-node simulation planned. | Phase-one report and presentations. Proposal text contains unsupported assertions that datasets were explored and a 50-sensor simulation was evaluated. | Keep architecture motivation, but mark simulation and field conditions as targets, not results. |
| 2025–early 2026 | Literature review and broad system framing; RFCx, Xeno-Canto, BirdCLEF, AudioMoth, fog computing, anomaly detection, UAV swarm sources. | Supplied phase-one report, PDFs, and slide variants. Citation/summary mismatches exist; e.g. some sources are UAV/industrial sensor work, not ecoacoustic data-reduction evaluations. | Verify titles, venues, years, abstracts, and numerical claims against primary sources before manuscript use. |
| Apr 2026 | Early STRC/BirdNET pipeline notebooks. | STRC_BirdNET_Pipeline.ipynb and STRC_Complete_Pipeline (1).ipynb; saved outputs include an explicitly named mock BirdNET option in the pipeline notebook. | Preserve as prototype history; do not mix mock and pretrained model outputs. |
| Aug 2026 | 50-file STRC runner; 50-file BirdNET embedding/group experiment; 100File runner; FINAL runner; latest presentation. | Saved notebooks and decks. The name 100File does not match 196 actual input outputs. | Record notebook content and execution state, not filename or deck wording, as the run identity. |
| Aug 2026 50-file runner | 50 real + 6 exact + 12 near; threshold 3.9876; 5-fold stratified mean F1=.609; 5/50 flagged; BirdNET output 31/13/1. | Saved STRC_BirdNET_50File_Runner outputs. | CV uses globally scaled features and shared sequential distances; synthetic siblings are not group-isolated. Invalid as held-out generalization. |
| Aug 2026 50 embedding experiment | 50 XC recordings in five groups of ten; 1,225 pair scores; threshold=.539259; P=.9793/R=.6311/F1=.7676; 12 representatives/38 removed. | Saved exact-project notebook. Metadata shows 49/50 IDs and group membership by species. | Same-species pairs are not same-event duplicates. Threshold is optimized and scored in-sample; group labels are used during removal. Do not claim 76% deduplication. |
| Aug 2026 196-file runner | 196 real + 19 exact + 49 near; 264 total; global threshold 2.4947; CV P=.900/R=.646/F1=.717; operational pass reports 196 unique/0 removed; AFC 158/196 under 50% bytes. | Saved FIDES_STRС_BirdNET_100File_Research_Runner outputs; all 196 inputs recoverable in BirdCLEF ZIP. | This input set has only 3 species (142/48/6). CV leakage invalidates the estimate. AFC reports a heuristic score, not independent ecology retention. |
| Aug 2026 FINAL notebook revision | Source now targets up to 25 exact + 75 near; uses GroupKFold in cell 12. Calibration and STRC cells are unexecuted; feature output still says 264. | Current-named FIDES_STRС_BirdNET_Research_Runner_FINAL.ipynb. | Saved outputs are stale relative to current source. GroupKFold is insufficient because scaling and reference distances are already global. |
| 12–13 Nov 2026 | Historic slide result: 61 real, 25 exact, 75 near, threshold 5.1376, GroupKFold F1=.920; 61→56; BirdNET 41/14/1; AFC 43/56. | Handover and slide deck only; no exact manifest/output. | Treat as unverified and unreproducible until code, subset, and execution evidence are mapped. |
| 12–15 Nov 2026 | Equal-byte-budget species/event retention becomes primary hypothesis; separate research from visual/network system claims. | Handover, simulation plan, current audit. | Compare same candidate set at same bytes against random, confidence-only, size-aware, and full-transmission baselines. Independent labels required. |
| 15 Nov 2026 context transfer | Archive audit: 150 local files and 196-run IDs are in BirdCLEF ZIP; 196 set has 3 labels; Unity screenshot is embedded in deck but no Unity project source is present. | Direct archive/listing/metadata inspection. | Do not ask for these existing materials again. Primary class-retention candidate is the 150-file/14-species set; keep 196 as historical replication. |
| 15 Nov 2026 Step 1 validation | Fully decoded and hashed the 150 local OGGs; all filenames/XC IDs unique, metadata joins 1:1, no duplicate hashes, all requested metadata complete; generated deterministic manifest and environment report. | `dataset_manifest.csv`, `DATASET_VALIDATION_REPORT.md`, `ENVIRONMENT_REPORT.md`; repeated manifest generation produced identical bytes. | Dataset validation passes. Current BirdNET execution is blocked by missing TensorFlow/model weights; FFmpeg unavailable on PATH; librosa imports but representative load/MFCC calls were inconclusive. Do not begin inference until environment is isolated and validated. |

## Decisions retained

- Preserve every original input and work from versioned copies.
- Do not use species identity as duplicate-event ground truth.
- Do not report F1=.920 or the 61-file operational/AFC figures as validated.
- Separate data-driven threshold calibration from the separate operational selection stream.
- Keep synthetic duplicate benchmark findings separate from real-file workload counts.
- Make a narrow equal-byte-budget evaluation the next scientific test; SNS/AFC/Unity/network expansion comes later.
- If the candidate data cannot support a valid comparison, retain that negative result and narrow the paper to a reproducibility/prototype case study.
