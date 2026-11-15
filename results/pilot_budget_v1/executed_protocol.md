# FIDES budget-selection pilot: frozen protocol

Date: 15 November 2026. Freeze this specification before inspecting policy results. This pilot develops the experiment system; it is not a confirmatory claim of FIDES superiority.

## Question and endpoint

On the supplied 150 original OGG recordings, does acoustic representative selection retain more primary species labels under fixed transmission budgets than random selection and smallest-file-first? Labels are metadata primary scientific names, not complete annotations of all species audible in a recording. Preserve the full 150-file denominator and fail explicitly on unreadable or hash-mismatched inputs.

Primary endpoint: number of distinct primary labels selected divided by 14. Secondary endpoint: mean over the 14 species of selected-recording count divided by available-recording count. Report actual bytes, file count, time and species-specific retention. Hash equality only detects byte-identical copies; it does not establish distinct acoustic events.

## Fixed design

- Original OGG bytes are transmission costs; budgets are 0, 1, 2, 5, 10, 25, 50, 75 and 100 percent of total bytes, rounded down.
- Baselines: smallest-first; random greedy packing over seeds 0–99; alphabetical order as an artificial-order reference, never natural arrival FIFO.
- Candidate: acoustic facility-location objective F(S) = sum_i max_{j in S} similarity(i,j), selected by marginal gain per byte. Every step must fit the remaining cap. This is an established subset-selection construction, not a newly invented algorithm or a proven optimum.
- Acoustic features: fixed 32-band log-mel means and standard deviations from resampled audio, without species labels. Corpus-level, label-blind scaling and similarity are transductive offline operations; disclose that the whole candidate batch is available. No claim of streaming performance or unseen-source generalization.
- Any additional acoustic ablation must be named in run config before results are inspected. No choosing a favorable seed, budget, feature setting or subset after seeing labels.
- Label metadata is used only after selected IDs are frozen. Verify permutation of evaluation labels does not change selections. Include zero/full budget, cap, deterministic tie and input identity checks.

Random-seed quantiles describe random-policy variability on this collection; they are not confidence intervals for ecological populations. Adjacent budgets on the same collection are dependent. Do not interpret the 100 seeds as 100 independent datasets.

## BirdNET stage

Before a full FIDES comparison, restore a pinned local BirdNET runtime/model, cache per-file predictions, and add confidence-only, confidence-per-byte, predicted-species coverage and the historical confidence+novelty score. Retain all failed inference records and do not compare different candidate sets. Freeze a coverage-oriented probabilistic selection policy before evaluation; ground-truth species labels must never enter its scoring.

BirdNET was trained using Xeno-canto collections, so overlap with these XC recordings cannot be ruled out. This dataset cannot establish classifier generalization. Record this limitation and seek independently annotated soundscapes for external confirmation. Source: https://birdnet.cornell.edu/about/ .

## Decision rules

A candidate that loses to smallest-first or random is retained as a negative pilot. Do not tune to erase the result. Low-budget gains must be interpreted alongside file-count effects and an equal-file-count diagnostic. A publication claim requires a frozen policy tested on a distinct, preferably author-disjoint collection, stronger baselines, model provenance, and uncertainty over independent recording groups. A singleton species prevents credible class-stratified train/test estimates on the current 150 alone.

Network simulation, Unity, STRC duplicate thresholds and novel-species discovery are outside this first experiment. Existing synthetic-deduplication plans require a separate correction: held-out query/reference pairs must share their held-out source within the evaluation pair, while both are excluded from training/calibration; a bank containing only unrelated training sources cannot test retrieval of held-out exact copies. Do not execute the older training-bank-only prescription as an exact-copy benchmark.

## Prior methods

Facility location and budgeted submodular selection are established methods. Review relevant theory without claiming its guarantees for an arbitrary greedy implementation: Yaroslavtsev et al., AISTATS 2020, https://proceedings.mlr.press/v108/yaroslavtsev20a.html . Scientific contribution must come from the evaluated selection problem, controlled evidence and reproducibility, with algorithm novelty stated only if supported.
