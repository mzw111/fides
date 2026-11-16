# Expert-labeled High Sierras soundscapes: verified external selection result

Completed 16 November 2026 under the committed, pre-outcome `HSN_EXTERNAL_PROTOCOL_V1.md`. This is a **separate 100-file field-soundscape collection**, never pooled with the 150-, 225- or 250-recording BirdCLEF/Xeno-canto cohorts. The official [Zenodo High Sierras source](https://zenodo.org/records/7525805) supplies expert call annotations. The same frozen BirdNET 2.4 model-output selectors and acoustic/size/random baselines were evaluated on identical candidate files and caps, using **actual original FLAC bytes**.

## Primary endpoint: named expert species retained

Each number below is the count of the collection's **21** named expert-documented bird species present in at least one selected complete soundscape. Random is the mean of 100 fixed seeds, not a population estimate.

| FLAC byte cap | Predicted-label coverage/byte | Smallest-first | Acoustic facility/byte | FIDES-inspired score/byte | Confidence/byte | Random mean |
|---:|---:|---:|---:|---:|---:|---:|
| 0% | 0 | 0 | 0 | 0 | 0 | 0.00 |
| 1% | 5 | 2 | 3 | 2 | 4 | 3.38 |
| 2% | 7 | 3 | 7 | 5 | 5 | 5.16 |
| 5% | **12** | 5 | 8 | 6 | 5 | 8.24 |
| 10% | **16** | 6 | 12 | 8 | 6 | 10.98 |
| 25% | **18** | 16 | 14 | 14 | 16 | 15.02 |
| 50% | **20** | 18 | 17 | 20 | 19 | 17.80 |
| 75% | **21** | 20 | 20 | 21 | 21 | 19.68 |
| 100% | 21 | 21 | 21 | 21 | 21 | 21.00 |

At the **5% cap** (70,956,739 bytes), predicted-label coverage selected five files totaling **70,275,187 bytes** and retained **12/21** named species; smallest-first selected six files totaling **69,181,771 bytes** and retained **5/21**. All five species retained by smallest-first are also in the model-policy set; the model policy adds seven. Random averaged 8.24/21, with a 2.5–97.5 percentile range of 5–12.525 across its 100 fixed order seeds; five seeds matched or exceeded 12. The model policy retained 20 of 362 reference species-file presences versus 17 for smallest-first and 580 of 6,657 distinct species-window presences versus 266. Macro per-species file retention was **0.1032 versus 0.0217**, respectively.

At the **10% cap** (141,913,479 bytes), predicted-label coverage selected ten files using **140,255,766 bytes** and retained **16/21** species; smallest-first selected twelve files using **139,060,288 bytes** and retained **6/21**. The acoustic facility policy retained 12/21, FIDES-inspired 8/21, and random averaged 10.98/21 (2.5–97.5 percentile 7–15). Two of the 100 fixed random seeds matched or exceeded 16. Macro per-species file retention was **0.2199 versus 0.0894** for predicted-label coverage versus smallest-first; distinct species-window presences retained were **968 versus 587**. At 10%, the model policy gained 11 species over smallest-first and missed one of its six, so its set is not a strict superset at that cap.

These are descriptive fixed-collection observations. The random percentile bands describe variation in randomized order on these exact files, **not** confidence intervals for new field sites. The 21-species denominator and 362 species-file presences are expert-documented recognizable calls, not all biology present in the audio. Six named species occur in only one source file each, making low-cap breadth sensitive to particular file choices.

## Implementation and independent verification

- Source audit: **100/100** original FLAC members range-extracted from the official ZIP, ZIP CRC-verified, SHA-256-hashed, fully decoded and joined to annotations; **zero exclusions**. All are mono 32 kHz; 18 are about 596–597 seconds and 82 are 600 seconds. Original FLAC bytes total **1,419,134,791**. The `dataset/external_hsn/manifest.csv` and `research/HSN_REFERENCE_AUDIT.md` record identities and annotation anomalies.
- Source reference: 10,976 call boxes, of which 10,296 have one of 21 named species and 680 are unidentified `????`. There are 63 source rows with start time equal to end time after rounding (62 named); their whole-file presence remains valid, and the five-second-window point-event rule was frozen before outcomes. No annotation extends beyond its recording.
- Inference: pinned official BirdNET acoustic 2.4 FP32 LiteRT through `birdnet==1.4.0` in the clean venv, no geographic filtering, threshold 0, top five labels per nonoverlapping three-second segment. Model SHA-256: `55f3e4055b1a13bfa9a2452731d0d34f6a02d6b775a334362665892794165e4c`. All **100** files scored; **99,995** segment prediction rows, 100 file-score rows, and score hashes match saved provenance. All 21 source scientific names appear in the model label list; the candidate-set model profiles contain 1,215 predicted label strings.
- Comparison: 4 frozen model-output policies, 3 deterministic baselines, and random across 100 seeds at nine byte caps: **963** policy/seed/cap runs. `research/verify_hsn_external.py` independently reconstructed every metric from the saved selections and original annotation rows and passed all **963 runs, 96,300 file-selection rows, and 20,223 per-species rows**. No metadata label entered the selector.
- Full run tables, per-species rows, selections, provenance, aggregated summary and source-derived figures are in `results/hsn_external_v1/`; raw BirdNET predictions and model/cache provenance are in `results/birdnet_scores_hsn_v1/`. The SVG and PNG figures were visually inspected after a layout fix. The versioned selection results themselves were not altered by that figure change.

## Defensible claim and limits

On this fixed, expert-annotated field collection, the frozen **model-predicted label diversity per byte** selector retained substantially more documented bird-species breadth than smallest-first and the other tested deterministic policies at 5% and 10% FLAC byte caps. Here it also retained more macro per-species file depth and documented species-window presences, unlike the recording-depth trade-off seen in the curated clip cohorts. This is evidence that the earlier narrow selection result transfers to one field-soundscape dataset; it does **not** establish complete FIDES system superiority.

High Sierras recordings appeared in earlier BirdCLEF/Kaggle test material, so BirdNET training overlap cannot be excluded. The source has expert presence boxes but no exhaustive proof that unboxed calls are absent. This is a single-region collection with 100 soundscapes; site identities are not available in the provided filename/annotation tables for site-stratified inference. The fixed model-output selector uses BirdNET predictions from all candidate audio; the endpoint evaluates selected complete files against expert annotations. Neither STRC deduplication, cross-sensor event matching, transmission overhead, latency, energy, network scaling nor Unity was tested. The historical 196-run FIDES notebook and 161-example slide claims remain separate and unverified.

The paper can now center on **byte-constrained model-output diversity selection for preserving expert-documented taxonomic breadth**, with a transparent contrast between curated focal clips and one annotated field-soundscape collection. Further independent sites and a reproducible network/codec model are required for broad deployment claims.
