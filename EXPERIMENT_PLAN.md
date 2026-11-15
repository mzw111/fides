# FIDES experiment plan — 24-hour priority

Status: proposal based on the supplied evidence. No implementation changes or notebook executions were made during this audit.

## Research position

No headline result is currently verified. The defensible candidate question is: under matched transmission-byte limits, how well do simple selection policies preserve the known species labels in a curated audio collection? Describe the outcome as taxonomic-label coverage/retention, not ecological event retention. Treat STRC benefit as a separate question because the local real set has no duplicate ground truth and the saved 196-file run flags no real files.

Proceed with this paper angle only if an independent-label endpoint is available and at least one meaningful baseline comparison is completed. Otherwise report a reproducibility-focused capstone evaluation and narrow the claim further.

## Priority sequence

### 0. Freeze inputs and select one dataset — first hour

- Preserve the supplied originals as read-only inputs.
- Select dataset/ (150 audio files + train_metadata.csv) for the primary new experiment. Its 14 species provide more label diversity than the 196-file historical set, which is recoverable from birdclef-2023.zip but contains only 3 species. Do not mix them or the 8-file demo batch.
- Create a run manifest with SHA-256, XC source ID, metadata label/license, duration, sample rate/channels, and file bytes. Record software versions and BirdNET model identifier.
- Stop if any file-to-metadata join is ambiguous or source/license cannot be resolved.

Expected output: immutable input manifest and a clear dataset denominator.

### 1. Reconstruct a leakage-safe STRC benchmark — hours 1–5

- Define the target as whether a query is an exact copy or one of a prespecified synthetic perturbation family of a source recording. Keep exact and near-duplicate outcomes separate.
- Build source-grouped pairs. Every source and all its copies must remain in the same outer fold.
- Fit scaling on each training fold only. Build the reference bank using only training-fold sources for held-out queries. Select the threshold on training data (or nested validation), then score the held-out fold.
- Report confusion matrices, precision, recall, F1, and per-transform performance. Include a simple byte-identical hash baseline for exact copies.
- Preserve any failed or ambiguous perturbation settings; do not tune on the held-out fold.

Expected output: out-of-fold predictions, fold thresholds, metrics by duplicate type and perturbation, plus a split leakage assertion.

Stop condition: if the validation set cannot define a meaningful distinct-vs-duplicate negative class independently of the synthetic-generation procedure, do not present the result as field generalization.

### 2. Run a fair byte-budget policy comparison — hours 5–12, conditional on BirdNET completion

- Use the same 150 recordings, exact raw file sizes, and metadata label set for every policy. The BirdCLEF archive also contains all 196 historical-run IDs if a separate reproduction is scheduled.
- Compare full transmission, random selection over repeated seeds, smallest-file-first, BirdNET-confidence-only, and confidence plus a validated redundancy rule if STRC passes step 1.
- Use byte caps (suggest 10%, 25%, 50%, 75%, 100% of total bytes); report actual selected bytes and recording counts separately.
- Primary endpoint: fraction of known species labels represented among retained files and per-species recording retention. Report unweighted taxonomic coverage; do not call it rarity or ecological importance.
- Add uncertainty across random seeds and, where possible, source-recording bootstrap intervals. Keep the same BirdNET model/config and candidate set across baselines.
- Omit SNS from the main claim unless it gets an independent acoustic-novelty ground truth. Omit network adaptation, NS-3, latency, and delivery claims.

Expected output: CSV of per-policy selections, exact bytes, retained labels, and one bytes-versus-label-coverage figure.

Stop condition: if BirdNET cannot be run reproducibly on all 150 files within the deadline, do not compare policies that depend on its scores. Report only experiments that completed with the same candidate set.

### 3. Reconcile old claims and produce paper assets — hours 12–18

- Keep the 161/F1=.920, 61→56, 41/14/1, and 43/56 figures in a historical-results table marked unverified unless original audio, manifests, code state, and outputs are recovered.
- Compare all baseline byte totals and make no superiority claim if FIDES does not beat the baselines on the independent endpoint.
- Create figures only from the new run outputs: dataset/provenance; leakage-safe STRC performance; byte-budget label coverage.
- Draft a methods/limitations section that states curated-data limitations and lack of real cross-sensor pairs.

### 4. Final review and stop conditions — hours 18–24

- Recompute all displayed values from saved machine-readable tables; ensure denominators and units are explicit.
- Freeze environment/model versions, seeds, manifest hashes, commands, and outputs in the experiment registry.
- If equal-byte comparisons are inconclusive, retain the negative result and narrow the paper to a prototype/method audit. Do not spend remaining time adding SNS/AFC/network features.

## Exact notebooks/cells to touch after review

Do not edit originals. Work from versioned copies.

- FIDES_STRС_BirdNET_Research_Runner_FINAL.ipynb: cells 8–14 for manifest, scaling, grouped threshold calibration, and sequential STRC; cells 17–22 for BirdNET/novelty/scheduler only if retained; cells 26 for outputs. Current cells 12 and 14 are unexecuted.
- FIDES_STRС_BirdNET_100File_Research_Runner.ipynb: cells 7–13 establish the older synthetic benchmark and STRC; cells 17, 19, 21, 25 contain BirdNET/AFC and saved summaries. Do not treat its CV output as validated.
- BirdNET_Analyzer_Redundancy_Novelty_Exact_Project (3).ipynb: cells 3, 13–17 are the 50-file manual-group pair experiment; retain only as historical unless independent event-pair labels are established.

No code modifications are requested or made in this audit. This plan identifies the smallest experiments and their stop conditions before any implementation work begins.
