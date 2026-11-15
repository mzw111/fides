# RESERVED-BUDGET-225-v1

Status: verified from supplied artifacts by fresh execution; fixed-policy transductive corpus result.

225 original OGG recordings, 8 independent metadata primary species labels, 56,775,522 bytes. All audio hashes and byte counts verified before use; metadata labels independently reconciled. These labels do not annotate every species audible in a recording. No originals modified.

Fixed features: mono 16 kHz resample_poly, Hann STFT 512/160 samples, 32 HTK mel bands 50–7600 Hz, natural log power floor 1e-10, frame mean/population std (64 dimensions). Corpus z-score and RBF median positive squared-distance similarity. Acoustic policy greedily maximizes marginal facility coverage per original byte, with filename ties. Labels never enter features, scaling, similarity, selection, or parameter choice.

This is an explicitly transductive descriptive pilot: the fixed candidate corpus determines scaling and RBF bandwidth. It is not the proposed source-grouped predictive evaluation, a held-out estimate, or a complete FIDES result. No synthetic variants are generated. Independent metadata labels enter evaluation only.

All policies share the same candidate recordings and floor-rounded byte caps. Smallest-first is the size-aware baseline; random uses seeds 0–99 and skip-if-nonfitting packing. FIFO uses artificial lexicographic filenames because arrival times are unavailable. Full transmission is the 100% reference; all policies select all files there. Confidence-only is unrun because complete pinned BirdNET scores are unavailable.

| Cap | Acoustic species /8 | Smallest species /8 | Random species mean [2.5–97.5%] | Acoustic macro retention | Smallest macro retention | Random macro mean |
|---|---:|---:|---:|---:|---:|---:|
| 0% | 0 | 0 | 0.00 [0.00, 0.00] | 0.0000 | 0.0000 | 0.0000 |
| 1% | 4 | 5 | 2.90 [1.00, 5.00] | 0.0857 | 0.0939 | 0.0216 |
| 2% | 7 | 5 | 3.85 [2.00, 6.00] | 0.1372 | 0.1321 | 0.0309 |
| 5% | 8 | 7 | 5.32 [3.00, 8.00] | 0.2074 | 0.2121 | 0.0603 |
| 10% | 8 | 8 | 6.42 [4.47, 8.00] | 0.2840 | 0.3279 | 0.1102 |
| 25% | 8 | 8 | 7.64 [7.00, 8.00] | 0.5473 | 0.5671 | 0.2648 |
| 50% | 8 | 8 | 7.92 [7.00, 8.00] | 0.7762 | 0.8267 | 0.5152 |
| 75% | 8 | 8 | 8.00 [8.00, 8.00] | 0.9109 | 0.9367 | 0.7661 |
| 100% | 8 | 8 | 8.00 [8.00, 8.00] | 1.0000 | 1.0000 | 1.0000 |

Species coverage = represented metadata labels / 8. Macro recording retention = mean over the 8 species of (selected recordings in species / candidate recordings in species). Micro retention = selected recordings / 225. Acoustic coverage is the policy objective and is reported separately; it is not taxonomic ground truth. Exact selected bytes, files and per-species counts are saved. Percentile bands describe the 100 random orderings, not population uncertainty or statistical significance.

Equal-file-count diagnostic: equal_file_count_metrics.csv and equal_file_count_summary.csv contain 100 uniform random subsets at each deterministic policy's selected recording count, including selected IDs and actual bytes. These comparisons deliberately ignore byte caps to separate recording-count effects; do not treat their points as equal-bandwidth comparisons.

Every one of 927 policy/budget/seed runs passes cap, zero/full, deterministic repetition, and fixed-seed label-permutation independence checks. See validation_checks.json and separately saved unittest execution. No superiority, ecological rarity, cross-sensor deduplication, network, energy, delivery, or scaling claim follows from this pilot. The historical 196/161/50/8-file studies are not used.

Reproduce in a fresh output directory from repo root:

```powershell
& "C:\Users\mzwad\AppData\Local\Programs\Python\Python311\python.exe" research/selection_benchmark.py --output-dir results/pilot_budget_v1_reproduction
```

The exact source hash, input manifest/audio hashes, environment, seed list, fixed feature/policy configuration, fitted preprocessing, and command are recorded in run_config.json, input_manifest.csv and companion files. retention_vs_bytes.svg is generated only from saved summary.csv.
