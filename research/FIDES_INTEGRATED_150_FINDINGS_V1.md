# FIDES-INTEGRATED-150-v1: verified offline stage reconstruction

Completed 19 November 2026 under `FIDES_INTEGRATED_150_PROTOCOL_V1.md`. The versioned runner verified all 150 local OGG hashes and metadata joins, matched the pinned BirdNET 2.4 FP32 LiteRT score cache, computed the previously specified acoustic SNS score, and replayed the fixed 0.65-confidence/0.35-SNS value-per-byte AFC heuristic. Near-STRC was disabled after the separately verified grouped benchmark failed its safety check. Exact SHA-256 deduplication removed **0/150** files. This is a **stage integration and arithmetic reproduction of an already inspected cohort**, not new held-out policy evidence or a deployed fog run.

| Original OGG byte cap | Exact-hash survivors | AFC selected files | Actual selected bytes | Metadata species retained |
|---:|---:|---:|---:|---:|
| 0% | 150 | 0 | 0 | 0/14 |
| 1% | 150 | 8 | 323,603 | 6/14 |
| 2% | 150 | 12 | 640,761 | 7/14 |
| 5% | 150 | 25 | 1,615,718 | 11/14 |
| 10% | 150 | 41 | 3,231,681 | 13/14 |
| 25% | 150 | 76 | 8,118,310 | 13/14 |
| 50% | 150 | 114 | 16,288,323 | 14/14 |
| 75% | 150 | 138 | 24,382,718 | 14/14 |
| 100% | 150 | 150 | 32,626,231 | 14/14 |

Every AFC choice exactly matches the previously saved and verified `fides_inspired_confidence_novelty_per_byte` policy rows in `results/birdnet_budget_150_v1/`. The independent integration verifier reconstructed **150 stage rows, 564 selected-file rows, and nine metric rows**, with `results/fides_integrated_150_v1/verification.json` reporting `passed`.

At the shared 5% cap, this AFC heuristic retained **11/14** metadata labels. The frozen predicted-label coverage policy retained **13/14**, smallest-first **12/14**, confidence-first **4/14**, and 100-seed random mean **6.86/14** on the same 150 candidates. At 10%, AFC retained **13/14**, coverage **14/14**, smallest-first **13/14**, confidence-first **6/14**, and random mean **9.59/14**. These comparator values come from the earlier independently verified `results/birdnet_budget_150_v1/` and `results/pilot_budget_v1/` tables. The integrated heuristic therefore is not the strongest policy on this cohort; the 0.65/0.35 weights are historical choices, not supported by a separate utility study.

`results/fides_integrated_150_v1/stage_trace.csv` records each file's exact-hash action, pinned model score, acoustic difference score and AFC value. `afc_selections.csv` records the upload candidates and cumulative original OGG bytes. No network transfer, live sensor, fog-device runtime, end-to-end latency, energy or cloud receipt was measured. Species labels are metadata primary labels for curated focal recordings; SNS is not validated biological novelty. The same historical 161-example STRC claim remains unreproduced.

Reproduce in a new output directory:

```powershell
& .venv-birdnet-clean\Scripts\python.exe research\fides_integrated_150_v1.py --output-dir results\fides_integrated_150_v1_reproduction
& .venv-birdnet-clean\Scripts\python.exe research\verify_fides_integrated_150_v1.py --results-dir results\fides_integrated_150_v1_reproduction
```
