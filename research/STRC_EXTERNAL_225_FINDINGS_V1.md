# STRC-EXTERNAL-225-v1: verified conservative-threshold follow-up

Completed 19 November 2026 under `STRC_EXTERNAL_225_PROTOCOL_V1.md`, frozen before any STRC feature/outcome was computed for the 225-file cohort. This design was explicitly motivated by the prior 150-source nearest-bank failure and is a **prospective separate-cohort test of the revised rule**, not a reproduction of that first protocol. All 225 test OGG files passed SHA-256 and independent scientific-name joins; test XC IDs, author strings after disclosed whitespace trimming, and audio hashes are disjoint from the 150 calibration originals. Eight original metadata author cells contain trailing spaces absent from the manifest; the IDs are recorded in `summary.json`, and source files were unchanged.

Calibration used only the 150 saved original MFCC78 vectors: z-score on those 150, then threshold **2.2520110344** as the first percentile of each training original's nearest *other* training-original distance. The 225 test vectors did not fit the scaler or threshold. The independent verifier rehashed 225 originals and reconstructed all **1,125** test decisions; `results/strc_external_225_v1/verification.json` reports `passed`.

| Test endpoint | Flagged / total | Rate |
|---|---:|---:|
| Exact same-source copies | 225 / 225 | 100% |
| Same-source 20 dB noise/gain variants | 41 / 225 | 18.22% |
| Same-source 10 dB noise/gain plus 0.25 s shift | 9 / 225 | 4.00% |
| Test originals versus nearest 150-source training-bank original, distinct XC ID and author | 0 / 225 | 0% |
| Test originals versus nearest *other* 225-cohort original, distinct XC ID | 5 / 225 | 2.22% |
| Same-species subset of test-bank nearest-original checks | 5 / 157 | 3.18% |

The frozen exploratory proxy-safety criterion required at most 1% distinct-source flags in **both** open-set checks. It **failed** because the within-test-bank rate was 5/225 (2.22%). Near-transformation recall is also low. Hence this threshold cannot justify automatic near-duplicate removal in the integrated pipeline. The training-bank zero flag result does not cancel the within-cohort failure; both checks are reported.

Constructed variants are genuinely derived from the same source audio. Distinct XC IDs and authors are **file-origin proxies**, not independently verified different bird events. These percentages are not real cross-sensor precision or recall and do not validate the historical 161-example slide result. This run did not execute BirdNET, SNS, AFC, fog hardware or network transfer.

Reproduce into a new directory using the same pinned environment:

```powershell
& .venv-birdnet-clean\Scripts\python.exe research\strc_external_225_v1.py --output-dir results\strc_external_225_v1_reproduction
& .venv-birdnet-clean\Scripts\python.exe research\verify_strc_external_225_v1.py --results-dir results\strc_external_225_v1_reproduction
```
