# STRC-GROUPED-150-v1: frozen synthetic transformation benchmark

Prepared 19 November 2026 before computing STRC features or outcomes. Input is the validated 150 original OGG recordings in `dataset_manifest.csv`. This is a **synthetic file-lineage benchmark**, not evidence of real cross-sensor duplicate events. Do not change transforms, threshold rule, folds or metrics after seeing results.

## Task and labels

- One source group is one original XC recording ID. All generated variants of that source remain together in the same outer fold.
- Positive pairs: original versus an exact in-memory copy; original versus a deterministic gain/noise transformation at 20 dB SNR; original versus a deterministic gain/noise transformation at 10 dB SNR with a 0.25-second zero-filled time shift. Each positive is known to share the original source audio. The generated signals are not written over source files.
- Proxy-negative pairs: two distinct original XC IDs. Count same-metadata-species and different-species pairs separately. Different IDs establish distinct file origins, **not** independently verified different ecological events. The event-deduplication claim remains unavailable.
- Keep raw-byte SHA-256 exact matching as a separate baseline: 100% on exact in-memory copies, 0% on constructed non-byte-identical variants, and no false positives among distinct original hashes. Do not count this arithmetic baseline as an acoustic experiment.

## Feature and decision specification

- Decode each complete recording to mono, resample to 16 kHz with `scipy.signal.resample_poly`, and extract 13 MFCC coefficients from 26 HTK mel filters on a 512-sample Hann STFT with 160-sample hop, 50–7600 Hz, natural-log power floor 1e-10, and orthonormal DCT-II. Add first- and second-order finite-difference deltas. Pool population mean and standard deviation for 78 features.
- Generate noise from NumPy `default_rng(20261119 + integer XC ID)`, scale to the stated RMS SNR after 0.8 gain, and preserve clipping-free floating-point samples. Shift is zero-filled without wrap. Exact copy uses the original decoded signal. This is a declared transformation family, not a model of real sensors.
- Five source-grouped folds: sort sources by filename, shuffle indices with `default_rng(20261119)`, distribute round-robin. In each fold, fit feature mean/std **only on training original sources**; zero standard deviations become one. Use Euclidean distance in this standardized 78D space.
- Training threshold: the first percentile of pair distances between distinct training originals, with strict `<` as the duplicate decision. This is a fixed conservative proxy-negative calibration rule. No test features, labels, or distances set the threshold.
- Held-out pair task: compare each held-out variant to its held-out original, and each pair of held-out originals. This tests transform robustness under source-group isolation; the held-out original acts as an available earlier recording in the same group, not as a fitted training bank.
- Separate open-set task: compare each held-out original to the **training-only original reference bank**. All test-to-bank source IDs differ. Report the false-flag count; do not interpret it as positive duplicate recall.

## Outputs and stop conditions

Save input hashes, protocol/code/environment provenance, source-fold membership, all source/variant 78D features, fold thresholds, per-pair distances and decisions, exact and each near transformation recall, distinct-source proxy false-positive rate overall and within species, and open-set train-bank false flags. Include both pooled counts and per-fold values. The threshold is frozen by training data for every fold. No species metadata or BirdNET score enters the feature, scaler or decision; species is used only to stratify proxy-negative reporting.

Stop and report failure if any source file differs from the manifest, decode or feature extraction fails, a transform is byte-identical when it should not be, the fold split has overlap, or a score is nonfinite. A low near-duplicate recall or high same-species false-positive rate remains a result. Do not tune this protocol on its held-out outcomes. Later real cross-sensor claims require explicit sensor IDs and matched event IDs not present here.
