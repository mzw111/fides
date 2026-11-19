# FOG-SIM-5-v1: verified synthetic fog/queue demonstration

Completed 19 November 2026 under `FOG_SIM_5_PROTOCOL_V1.md`. The model uses the first 20 sorted source recordings from the validated 150-file OGG cohort, assigned to five **synthetic** sensors, plus one explicitly constructed byte-identical repeat of the first recording. Input has **21 observations, 20 unique source recordings, 9 metadata primary species, and 4,745,413 OGG bytes**. The synthetic exact repeat is **190,268 bytes**. There are no real sensor/event pairs in the source data.

The logical fog consumes saved, pinned BirdNET predictions and acoustic difference scores. It applies exact SHA-256 STRC when enabled and selects whole audio observations under the same pre-STRC input-byte cap. At 50% it compares smallest-first, confidence-first, fixed AFC, predicted-label coverage, and random order (10 seeds); the 100% full-transmission check runs with STRC off/on. The modeled cloud link is one serial **256,000 bit/s** link with **0.1 s** propagation, no loss/overhead and a batch-close time derived from stipulated capture arrivals. These are scenario assumptions, not measured throughput, fog compute time, energy, or network performance.

| Full-budget sanity check | Observations uploaded | Modeled cloud OGG bytes | Unique recording sources delivered | Metadata species represented |
|---|---:|---:|---:|---:|
| STRC exact off | 21 | 4,745,413 | 20 | 9 |
| STRC exact on | 20 | 4,555,145 | 20 | 9 |

Under this constructed exact-repeat scenario, hash deduplication saves exactly **190,268 modeled cloud-upload bytes** while preserving all 20 source recordings and nine metadata species. This is deterministic accounting, not an estimate of field duplicate frequency or ecological benefit. At 50%, the policies have mixed source/species retention; their full rows, assumptions and selected observations are in `results/fog_sim_5_v1/metrics.csv`, `decisions.csv` and `timeline.csv`. The modeled capture-to-receipt times include the stipulated batch wait and serial link, and must not be presented as measured latency.

At the fixed **50% cap of 2,372,706 bytes**, the outcomes differ by policy and by exact-gate state:

| Policy | STRC exact off: uploaded bytes / unique sources / species | STRC exact on: uploaded bytes / unique sources / species |
|---|---:|---:|
| Smallest-first | 2,256,827 / 14 / 7 | 2,333,520 / 15 / 8 |
| Confidence-first | 2,346,164 / 10 / 8 | 2,355,509 / 10 / 7 |
| Historical AFC | 2,286,507 / 14 / 8 | 2,333,520 / 15 / 8 |
| Predicted-label coverage | 2,308,068 / 12 / 8 | 2,308,068 / 12 / 8 |
| Random (10 seeds) | mean species 6.8 | mean species 7.1 |

The confidence-first species count worsens after deduplication at this cap because the remaining choices change. A cap is a ceiling, not a guarantee that deleting a repeat improves every policy's selected species breadth. These are small, synthetic-scenario results, not population estimates.

The independent verifier reconstructed **21 observations, 30 policy runs, 630 decisions and 363 timeline rows**, including every selected ID, cap, byte count, label count and timestamp; `results/fog_sim_5_v1/verification.json` reports `passed`. All synthetic IDs and the repeat are flagged in `synthetic_observations.csv`; none was written into the original audio directory. Near-STRC is disabled after the separate failed safety studies. The 161-item slide claim, actual Unity playback and real 50-sensor/cloud delivery remain unverified.

Reproduce into a new directory:

```powershell
& .venv-birdnet-clean\Scripts\python.exe research\fog_sim_5_v1.py --output-dir results\fog_sim_5_v1_reproduction
& .venv-birdnet-clean\Scripts\python.exe research\verify_fog_sim_5_v1.py --results-dir results\fog_sim_5_v1_reproduction
```
