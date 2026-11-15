# First executed selection study — 15 November 2026

The experiment system now runs from original audio to hashed input records, acoustic features, byte-constrained selections, primary-label retention tables, random-policy variability and SVG figures. The policy and evaluation design were fixed before inspecting outcomes. This is an exploratory systems study, not a complete FIDES or classifier-generalization result.

## Observed results

| Collection | Byte cap | Acoustic representative selection | Smallest-first | Random mean over 100 seeds |
|---|---:|---:|---:|---:|
| Pilot: 150 recordings, 14 primary labels | 5% | 10 / 14 | 12 / 14 | 6.86 / 14 |
| Pilot: 150 recordings, 14 primary labels | 50% | 14 / 14 | 13 / 14 | 13.38 / 14 |
| Reserved: 225 recordings, 8 primary labels | 5% | 8 / 8 | 7 / 8 | 5.32 / 8 |
| Reserved: 225 recordings, 8 primary labels | 50% | 8 / 8 | 8 / 8 | 7.92 / 8 |

All rows measure retained metadata primary labels, not all audible species. These are selected illustrative budgets; full nine-budget results, including losses, are in both REPORT.md files and summary.csv tables. Actual bytes and file counts are recorded. There is no claim that this candidate dominates smallest-first: it loses at several budgets and generally retains fewer recordings per species than smallest-first. Random-seed intervals are policy variability, not statistical population confidence.

The reserved collection was selected before policy outcomes were inspected, using new recording IDs and normalized author strings absent from the pilot. All 225 recordings were found in the existing BirdCLEF archive, extracted without modifying it, fully decoded and hashed; no files were excluded. Its eight-class denominator differs from the pilot's fourteen. Author strings are a proxy for recording-source independence, and both collections are curated XC recordings. Both collections have now been evaluated; later tuning requires fresh evaluation data.

## Validation and limitations

Eight unit tests cover budget packing, boundary budgets, feature construction, deterministic ties, independent metrics and label-input separation. Each collection passes 927 policy/budget/seed checks. Equal-file-count random diagnostics are separate from the byte-budget results. Acoustic preprocessing is explicitly transductive: it uses the whole unlabeled candidate batch. This is valid for offline selection, but does not establish streaming or unseen-recording classifier performance.

The earlier librosa runtime blockage was traced to Numba cache temporary-file creation. A writable NUMBA_CACHE_DIR fixes the tested load/MFCC paths without package changes. Evidence is under results/runtime_probe/. BirdNET inference still needs TensorFlow, pinned model weights and complete prediction caches; confidence and predicted-species baselines have not been run.

## Next scientific step

Add a verified BirdNET feature/prediction provider with exact model and preprocessing provenance. Compare confidence-only, confidence-per-byte, predicted-species coverage, the original FIDES heuristic and a fixed coverage-oriented candidate at the same byte caps. Keep these acoustic results as baselines. Use new evaluation recordings for any policy developed after inspecting the present results. No increase in paper claims is justified until those comparisons are complete.

## Artifacts

- research/PROTOCOL_V1.md: frozen initial scope and interpretation rules.
- research/selection_benchmark.py and tests/test_selection_benchmark.py: executable implementation and checks.
- results/pilot_budget_v1/: 150-file raw outputs and figure.
- results/reserved_budget_v1/: separate 225-file raw outputs and figure.
- research/reserved_evaluation/: deterministic cohort reservation and metadata.
- dataset/reserved_author_disjoint/: validation manifest and source-member provenance; audio is locally extracted and ignored by Git.
- results/runtime_probe/RUNTIME_DIAGNOSIS.md: observed runtime diagnosis.

Use companion reproduction instructions where present: the original generated report's command defaults to the pilot and is incorrect for the reserved collection. Exact commands are also recorded in run_config.json. Preserve executed-source hashes and raw outputs.
