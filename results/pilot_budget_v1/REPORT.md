# PILOT-BUDGET-150-v1

Status: verified from supplied artifacts by fresh execution; fixed-policy transductive corpus result.

150 original OGG recordings, 14 independent metadata primary species labels, 32,626,231 bytes. All audio hashes and byte counts verified before use; metadata labels independently reconciled. These labels do not annotate every species audible in a recording. No originals modified.

Fixed features: mono 16 kHz resample_poly, Hann STFT 512/160 samples, 32 HTK mel bands 50–7600 Hz, natural log power floor 1e-10, frame mean/population std (64 dimensions). Corpus z-score and RBF median positive squared-distance similarity. Acoustic policy greedily maximizes marginal facility coverage per original byte, with filename ties. Labels never enter features, scaling, similarity, selection, or parameter choice.

This is an explicitly transductive descriptive pilot: the fixed candidate corpus determines scaling and RBF bandwidth. It is not the proposed source-grouped predictive evaluation, a held-out estimate, or a complete FIDES result. No synthetic variants are generated. Independent metadata labels enter evaluation only.

All policies share the same candidate recordings and floor-rounded byte caps. Smallest-first is the size-aware baseline; random uses seeds 0–99 and skip-if-nonfitting packing. FIFO uses artificial lexicographic filenames because arrival times are unavailable. Full transmission is the 100% reference; all policies select all files there. Confidence-only is unrun because complete pinned BirdNET scores are unavailable.

| Cap | Acoustic species /14 | Smallest species /14 | Random species mean [2.5–97.5%] | Acoustic macro retention | Smallest macro retention | Random macro mean |
|---|---:|---:|---:|---:|---:|---:|
| 0% | 0 | 0 | 0.00 [0.00, 0.00] | 0.0000 | 0.0000 | 0.0000 |
| 1% | 7 | 6 | 2.94 [1.48, 5.00] | 0.0553 | 0.0552 | 0.0220 |
| 2% | 7 | 8 | 4.12 [2.00, 6.00] | 0.0921 | 0.0955 | 0.0315 |
| 5% | 10 | 12 | 6.86 [4.00, 9.00] | 0.1575 | 0.2156 | 0.0667 |
| 10% | 13 | 13 | 9.59 [6.00, 12.00] | 0.2937 | 0.3102 | 0.1185 |
| 25% | 13 | 13 | 12.46 [11.00, 14.00] | 0.4907 | 0.5466 | 0.2705 |
| 50% | 14 | 13 | 13.38 [12.00, 14.00] | 0.8156 | 0.7624 | 0.5172 |
| 75% | 14 | 14 | 13.79 [13.00, 14.00] | 0.9297 | 0.9384 | 0.7660 |
| 100% | 14 | 14 | 14.00 [14.00, 14.00] | 1.0000 | 1.0000 | 1.0000 |

Species coverage = represented metadata labels / 14. Macro recording retention = mean over the 14 species of (selected recordings in species / candidate recordings in species). Micro retention = selected recordings / 150. Acoustic coverage is the policy objective and is reported separately; it is not taxonomic ground truth. Exact selected bytes, files and per-species counts are saved. Percentile bands describe the 100 random orderings, not population uncertainty or statistical significance.

Equal-file-count diagnostic: equal_file_count_metrics.csv and equal_file_count_summary.csv contain 100 uniform random subsets at each deterministic policy's selected recording count, including selected IDs and actual bytes. These comparisons deliberately ignore byte caps to separate recording-count effects; do not treat their points as equal-bandwidth comparisons.

Every one of 927 policy/budget/seed runs passes cap, zero/full, deterministic repetition, and fixed-seed label-permutation independence checks. See validation_checks.json and separately saved unittest execution. No superiority, ecological rarity, cross-sensor deduplication, network, energy, delivery, or scaling claim follows from this pilot. The historical 196/161/50/8-file studies are not used.

Reproduce in a fresh output directory from repo root:

```powershell
& "C:\Users\mzwad\AppData\Local\Programs\Python\Python311\python.exe" research/selection_benchmark.py --output-dir results/pilot_budget_v1_reproduction
```

The exact source hash, input manifest/audio hashes, environment, seed list, fixed feature/policy configuration, fitted preprocessing, and command are recorded in run_config.json, input_manifest.csv and companion files. retention_vs_bytes.svg is generated only from saved summary.csv.
