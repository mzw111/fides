# FIDES: research record and reproducibility guide

**Status: 24 November 2026.** FIDES (Fog-Integrated Framework for Intelligent Data Reduction in EcoSwarm Intelligence) is a capstone project about deciding which bird recordings to send from a field or fog layer to a central archive when upload bytes are limited. The current [combined conference-paper draft](paper/MANUSCRIPT_DRAFT_V4_FIDES_FUSION.md) is an **offline comparison of complete-file selection** across High Sierras, Central European Birds, and two separate WABAD field pools. The larger Edge → Fog → Cloud concept has an independently checked offline stage trace and a small synthetic queue demonstration, but it has not been deployed or measured as an end-to-end network. The fixed STRC/AFC fusion replay and prospectively specified 180-file WABAD new-site follow-up have both passed independent result checks.

The short conclusion is deliberately mixed: predicted-label coverage preserved more documented species than smallest-first at 5% and 10% caps in all four evaluated pools, but confidence or acoustic selection won at some caps. The new equal-weight semantic/acoustic AFC improved exploratory low-cap outcomes on High Sierras and CEB, then fell one species behind predicted coverage at 5% and 10% on the prospectively fixed WABAD sites. A site-proportional version led there at 10% but failed to upload any WAV at 1%. The contribution is a reproducible, conditional empirical finding about **species retention at matched original-file byte budgets**, including those failures.

The [frozen STRC/AFC fusion protocol](research/FIDES_STRC_AFC_FUSION_PROTOCOL_V1.md) reconnects this paper direction with the original presentation. Its safe exact-hash STRC gate removed zero copies in each of the four field pools. The new fixed semantic/acoustic AFC had [promising HSN/CEB and weaker WABAD 2024 exploratory results](research/FIDES_STRC_AFC_FUSION_EXPLORATORY_FINDINGS_V1.md); the [new-site follow-up](research/WABAD_2023_FUSION_FINDINGS_V1.md) limits that claim. The v3 manuscript is preserved as the earlier three-pool draft; v4 includes the audited STRC/AFC extension and its negative result.

## Read first

- **Connect the old slides to the new paper:** [`paper/FIDES_COMBINED_STORY_V1.md`](paper/FIDES_COMBINED_STORY_V1.md), with the [four-pool full-cap figure](paper/figures/fides_four_field_curves_v1.svg) and [mathematical note](research/FIDES_FUSION_MATHEMATICAL_NOTE_V1.md).
- **Architecture, pivot and title:** [`paper/FIDES_ARCHITECTURE_PIVOT_AND_TITLE_V1.md`](paper/FIDES_ARCHITECTURE_PIVOT_AND_TITLE_V1.md) explains what runs at the fog layer in the offline prototype, practical uses, why the broader original claims were narrowed, and why Unity/network simulation is outside the current paper endpoint.
- **Independent-source validation now underway:** [`research/A2O_INDEPENDENT_FIELD_PROTOCOL_V1.md`](research/A2O_INDEPENDENT_FIELD_PROTOCOL_V1.md) fixes the complete Australian Acoustic Observatory source and unchanged selection rules before outcomes. A2O is not included in the verified results below until the active pinned-model inference and independent result verifier pass. The full source integrity gate has passed; see `research/A2O_SOURCE_AUDIT_V1.md`.
- **Show a mentor:** open the [current STRC/AFC results notebook](notebooks/FIDES_STRC_AFC_PAPER_RESULTS_2026-11-24.ipynb) in Jupyter or VS Code, or open its [browser-ready HTML report](results/mentor_review_2026-11-24/FIDES_STRC_AFC_PAPER_RESULTS.html) without running code. It connects the original FIDES slides to the checked four-pool results, shows both wins and losses, and explains why network simulation is outside this paper question. The [20 November notebook](notebooks/FIDES_MENTOR_RESULTS_2026-11-20.ipynb) remains as the earlier three-pool snapshot.
- **Paper draft:** [`paper/MANUSCRIPT_DRAFT_V4_FIDES_FUSION.md`](paper/MANUSCRIPT_DRAFT_V4_FIDES_FUSION.md). Its eight headline table rows are checked against verified saved tables by [`research/verify_manuscript_table_v4.py`](research/verify_manuscript_table_v4.py); the v3 draft remains as the earlier three-pool version.
- **Clean-copy saved-result check:** [`research/CLEAN_COPY_REPRO_CHECK_2026-11-24.md`](research/CLEAN_COPY_REPRO_CHECK_2026-11-24.md) records independent table and mentor-cell checks from a committed-files-only extraction. Raw-audio inference on another machine is still open.
- **Full nine-cap field results:** [`paper/ALL_CAP_RESULTS_V1.md`](paper/ALL_CAP_RESULTS_V1.md). Read this before quoting a policy as the overall winner.
- **Present state and submission tasks:** [`CURRENT_STATUS.md`](CURRENT_STATUS.md) and [`paper/SUBMISSION_GATES_V2.md`](paper/SUBMISSION_GATES_V2.md).
- **Permanent context for another Codex account:** [`AGENTS.md`](AGENTS.md), then [`FIDES_MASTER_HANDOVER.md`](FIDES_MASTER_HANDOVER.md). Audits and source artifacts take priority over slides or historical prose.
- **File map:** [`FILE_INVENTORY.md`](FILE_INVENTORY.md). **Historical claims:** [`RESULTS_AUDIT.md`](RESULTS_AUDIT.md). **Data caveats:** [`DATASET_AUDIT.md`](DATASET_AUDIT.md).

The [public GitHub repository](https://github.com/mzw111/fides) contains the versioned code, manifests, reference tables, scores, selections, metrics, checks and figures needed to examine the saved results. The large source FLAC/WAV archives and BirdNET weights are fetched separately under their source terms when rerunning inference. A clone can audit the saved decisions without downloading those archives.

## 1. Where the project started

The original proposal described a forest monitoring system with many edge recorders, a fog computer, and a cloud archive:

```text
Edge recorders → Fog: STRC → BirdNET → SNS → AFC → Cloud
```

STRC (spatio-temporal redundancy control) was intended to suppress repeated recordings; BirdNET would provide predicted bird labels and scores; SNS (sound novelty scoring) would favor acoustically different material; and AFC (adaptive file control) would choose uploads under limited bandwidth. The presentation also described a 50-sensor Unity setting, a 161-example STRC benchmark, and reductions in file count and bytes. This was a **system vision and prototype history**, not a set of fully reproducible field results. The exact 61 source files and constructed lineage for the 161 examples have not been recovered, and the presentation's headline performance numbers remain unreproduced. No validated same-event cross-sensor labels, 50-sensor execution, or measured network result was supplied.

The original notebooks are preserved in [`notebooks/`](notebooks/) and the supplied deck and Phase 1 report in [`history/`](history/). Their code and saved outputs were audited rather than silently replaced. [`DECISIONS_AND_HISTORY.md`](DECISIONS_AND_HISTORY.md) records the sequence and reasoning.

## 2. Why the paper changed direction

The most testable question was narrower: **with a fixed allowance of original recording bytes, which upload policy keeps the most bird species documented by independent experts?** This has a clear outcome, a common cost unit, and fair baseline comparisons. It also avoids treating BirdNET confidence as ecological value or an acoustic-distance score as biological rarity.

We first checked the local 150-file BirdCLEF subset, then built source-disjoint curated cohorts of 225 and 250 OGG recordings. Those studies were informative but the labels were the recordings' primary metadata species, not strong multi-species field-soundscape annotations. We therefore froze and evaluated the same byte-budget policies on **three separate, expert-annotated source datasets**. A later metadata-fixed three-site follow-up added a **fourth pool within WABAD**, not a fourth independent dataset. Reference labels were used to score already fixed selections, never to choose files. The new paper connects the original STRC/AFC path to these measured upload decisions while keeping the unverified stages separate.

The resulting paper is **not** a claim that FIDES invented a new optimizer. Greedy coverage and cost-aware selection are established ideas. Its defensible novelty is the specific ecological upload question, the independent-label evaluation under equal original-file byte caps, a safe STRC audit, fixed policy comparisons including a prospectively checked site follow-up, and analysis of where the idea fails. The related-work review in the draft must still be checked for the chosen venue before any claim of priority.

Recent [Bird@Edge](https://jonashoechst.de/assets/papers/hoechst2022birdedge.pdf), [AVISNet](https://doi.org/10.1371/journal.pone.0360378), and [OrniSonix](https://doi.org/10.3390/electronics15204724) papers make clear that edge bird recognition and edge/cloud architecture already exist. FIDES currently adds no comparable hardware measurement. The current paper asks a different, narrower question: when original audio **must** be retained for upload, which whole files preserve expert-documented species under the same byte allowance? The draft discusses these neighboring systems without claiming to be the first ecoacoustic edge project.

## 3. What was actually built

| Part | Current status | Evidence boundary |
|---|---|---|
| Dataset validation | Complete for the 150 local OGGs; all hashed, decoded, joined and licensed in a regenerable manifest | These are 14 metadata species, not field-box labels. |
| BirdNET inference | Pinned acoustic model 2.4 FP32 via `birdnet==1.4.0`/LiteRT; saved three-second outputs and source/model hashes | BirdNET is pretrained, and its scores are policy inputs, not ground truth. |
| Byte-budget comparison | Executed on curated 150/225/250 OGG cohorts and four HSN/CEB/WABAD field pools, with common policies and caps inside each pool | It is retrospective whole-file selection; all candidate scores are available before selection. |
| Fixed STRC/AFC fusion | Exact SHA-256 gate plus normalized semantic/acoustic hybrid and secondary site-proportional allocation; new-site rule frozen before outcomes | Zero exact repeated originals in all field pools; the hybrid does not beat predicted coverage at every cap. |
| Independent result checks | Passed for all four field pools, including 3,897 new-site runs, plus the 150-file stage trace, STRC follow-ups and small synthetic simulation | They reconstruct saved rows and metrics; they do not prove field deployment or independent model training. |
| Integrated FIDES stage trace | Exact SHA-256 STRC → cached BirdNET → acoustic SNS → fixed AFC on all 150 local OGGs | Offline arithmetic reproduction; exact hashing removes 0/150; near-STRC disabled. |
| Near-duplicate STRC | Tested with source-grouped synthetic lineage on 150 sources and a separate 225-source follow-up | Recall and proxy-safety checks failed; no real same-event cross-sensor labels. |
| Fog/queue model | Deterministic Python model with five **synthetic** sensor IDs, 20 real source files and one constructed exact repeat | Modeled bytes and timing only; no hardware, measured latency/energy, Unity or 50-node result. |
| Unity | A forest scene screenshot exists in the historical deck | No inspected Unity project or verified sensor/network/metric playback. |

The detailed implementation map is [`ARCHITECTURE.md`](ARCHITECTURE.md). The integrated-stage report is [`research/FIDES_INTEGRATED_150_FINDINGS_V1.md`](research/FIDES_INTEGRATED_150_FINDINGS_V1.md); near-STRC reports are [`research/STRC_GROUPED_150_FINDINGS_V1.md`](research/STRC_GROUPED_150_FINDINGS_V1.md) and [`research/STRC_EXTERNAL_225_FINDINGS_V1.md`](research/STRC_EXTERNAL_225_FINDINGS_V1.md). The simulation's assumptions and verification are in [`research/FOG_SIM_5_FINDINGS_V1.md`](research/FOG_SIM_5_FINDINGS_V1.md).

## 4. The current paper experiment, in plain language

1. Validate every source recording and its expert annotation join. Keep the original encoded file and its exact size in bytes. At STRC, remove only byte-identical SHA-256 copies; the four field pools have none, so this gate adds zero savings there.
2. Run the same pinned BirdNET model on every candidate. For each predicted label in a file, keep its maximum emitted three-second score. Also compute fixed unlabeled acoustic features for an acoustic baseline.
3. Choose a cap of 0, 1, 2, 5, 10, 25, 50, 75 or 100% of that **collection's** original-file bytes. Every policy sees the same candidates and cap. A whole file can be chosen only if it fits.
4. Compare predicted-label coverage per byte and the fixed half-semantic/half-acoustic AFC with confidence-first, confidence per byte, the historical confidence-plus-acoustic-score heuristic, acoustic facility per byte, smallest-first, filename order, and random ordering over 100 fixed seeds. The new WABAD pool also tests a frozen site-proportional AFC. Sending all files is the 100% reference.
5. After each choice is fixed, use the expert annotation table to count the named species represented in at least one selected file. Also record actual selected files/bytes and per-species depth. Independently reconstruct the selections and metrics from saved rows.

For file `i`, predicted BirdNET label `l`, and selected set `S`, the coverage rule uses `p(i,l)` as that file's maximum model score and `b(i)` as its original byte size. Its model-output score is `F(S) = Σ_l max_{i∈S} p(i,l)`. It repeatedly takes the whole feasible file with the largest `[F(S∪{i}) − F(S)] / b(i)`. Once a predicted label is already well covered, another file offering the same label gives less extra score. **The expert names do not appear in this selection formula.** The historical AFC instead ranks `(0.65 × BirdNET confidence + 0.35 × normalized acoustic SNS) / bytes`; these weights are a frozen heuristic, not a literature-derived ecological utility or a validated adaptive controller.

The new AFC normalizes that predicted-label coverage to `[0,1]` and combines it equally with an unlabeled acoustic facility score before the same marginal-gain-per-byte choice. The `0.5/0.5` is prespecified, not learned from expert outcomes. The site-proportional version gives each source site the same percentage of its own original bytes and applies the unchanged hybrid within that site. Its per-site cap can be too small for a complete file. See the [exact formula and mathematical limits](research/FIDES_FUSION_MATHEMATICAL_NOTE_V1.md).

A 5% byte cap permits at most 5% of the original encoded bytes to be selected. This gives an **allowed** reduction of at least 95% relative to sending everything. The research outcome is how much known species information remains under that limit; a byte cap by itself is not evidence that one rule is better than another or that network traffic was measured.

## 5. Data and verified headline results

Do **not** add species or bytes across rows. The original encodings, annotations and denominators differ. The table reports named expert species represented in the selected complete files at **5% and 10% of each collection's own original bytes**.

| Field collection | Candidate files; original bytes; expert species | 5%: coverage / smallest / confidence / acoustic | 10%: coverage / smallest / confidence / acoustic |
|---|---|---|---|
| High Sierras (HSN) | 100 FLAC; 1,419,134,791 B; 21 species | **12** / 5 / 8 / 8 of 21 | **16** / 6 / 11 / 12 of 21 |
| Central European Birds (CEB) | 147 FLAC; 493,367,331 B; 58 valid species | 29 / 11 / **31** / 23 of 58 | **37** / 25 / 35 / 26 of 58 |
| WABAD 2024, DEVA + PGF | 60 WAV; 317,546,280 B; 33 species | 12 / 6* / 11 / **14** of 33 | 16 / 13* / 18 / **19** of 33 |
| WABAD new sites, DUNAS + GLEN + SCHF | 180 WAV; 921,814,236 B; 60 species | **25** / 11 / 21 / 19 of 60 | **33** / 15 / 27 / 27 of 60 |

*The **2024** WABAD WAVs have the same size. “Smallest-first” therefore resolves ties by filename, which groups the two sites; it is a weak comparator there. The 2023 metadata-selected sites have different sample rates and WAV sizes across sites. The 100-seed random and separate-site analyses matter. On WABAD 2024, 38/100 random orders matched or exceeded coverage at 5% and 64/100 did so at 10%.

HSN and CEB provide the promising low-cap observation versus smallest-first. CEB also shows that confidence-first can win: 31 versus 29 at 5%, with further wins at some larger caps. WABAD 2024 is a genuine negative stress test for coverage: acoustic facility retains 14 versus 12 species at 5% and 19 versus 16 at 10%; confidence-first retains 18 versus 16 at 10%. On the new WABAD sites, predicted coverage retains 25/60 at 5% and 33/60 at 10%, versus smallest-first 11/60 and 15/60. The hybrid keeps 24/60 and 32/60 there; its exploratory HSN/CEB advantage does not transfer as a consistent gain. Site-proportional AFC keeps 23/60 at 5% and 34/60 at 10%, and uploads nothing at 1%. The pinned BirdNET scientific-name list matches 18/33 WABAD 2024 and 60/60 new-site names exactly as strings. Those comparisons are **not** a resolved taxonomy mapping, classifier accuracy test or proof of model-training nonoverlap.

Every included field file passed documented source integrity, hash, full-decode, and annotation-join checks; zero audio files were silently excluded. Each HSN and CEB comparison has 963 saved policy/seed/cap runs independently verified. WABAD 2024 has 2,889 combined/site runs, and the new three-site follow-up has **3,897** runs independently verified. The new WABAD reference excludes two zero-area boxes after a pre-outcome decoded-duration correction, retaining 3,353 valid boxes. See the exact reports: [`HSN`](research/HSN_EXTERNAL_FINDINGS_V1.md), [`CEB`](research/CEB_EXTERNAL_FINDINGS_V1.md), [`WABAD 2024`](research/WABAD_2024_FINDINGS_V1.md), and [`WABAD new sites`](research/WABAD_2023_FUSION_FINDINGS_V1.md). The checked [four-pool figure](paper/figures/fides_four_field_curves_v1.svg) shows all caps; earlier three-pool tables are preserved in [`paper/ALL_CAP_RESULTS_V1.md`](paper/ALL_CAP_RESULTS_V1.md).

## 6. Other cohorts and historical claims: keep them separate

| Cohort or claim | What it is | What can be said |
|---|---|---|
| 150 local OGGs | 32,626,231 original bytes; 14 primary metadata species | All validated. At 5% original OGG bytes, integrated historical AFC retains 11/14 labels; predicted-label coverage 13/14; smallest-first 12/14. This is not a multi-species field endpoint. |
| 225 curated OGGs | 8 primary metadata species, separate author/ID/hash-disjoint follow-up | Supporting selection and negative near-STRC safety evidence; do not pool with the 150 cohort. |
| 250 reserved OGGs | 25 primary metadata species, globally distinct author strings from the earlier curated cohorts | At 5%, coverage retains 23/25 metadata labels versus 21/25 smallest-first, but with less within-species recording depth. Supporting only. |
| 196-file saved runner | Historical notebook workload; only 3 metadata species among its 196 real inputs | Its saved decisions are inspectable; leaky threshold evaluation and skewed labels do not establish field or duplicate-event generalization. |
| 161-example slide benchmark | Claimed 61 originals + 25 exact + 75 near variants | Exact original subset, synthetic lineage and result table not recovered; the slide's F1 and 61→56 claims remain unreproduced. |
| 50-file embedding study | Pairwise score study; 49/50 IDs map to metadata and the positive groups are species groups | Same-species similarity is not same-event duplication; its in-sample threshold performance is invalid as independent duplicate-detection evidence. |
| 8-file prototype | Separate small audio set, with one byte-identical pair | A local demonstration, not the 161-example benchmark. Its audio is not bundled because redistribution provenance was unresolved. |

The 150-file stage trace removes **zero exact-hash duplicates** among the originals. A synthetic five-sensor queue model adds one declared exact repeat to 20 source files and shows 190,268 fewer **modeled** upload bytes at full cap when exact SHA-256 filtering is enabled. These are distinct experiments. Do not describe either as measured cross-sensor duplicate detection or real network savings.

## 7. Reproduce and audit

### Local 150-file manifest

The repository includes the original 150 OGG files and `dataset/metadata/train_metadata.csv`. Create the small validation environment and regenerate its manifest without changing the originals:

```powershell
conda env create -f environment.yml
conda activate fides-dataset-validation
python validate_dataset.py --audio-dir dataset/audio --metadata-csv dataset/metadata/train_metadata.csv --output-dir .
```

This produces `dataset_manifest.csv` and `DATASET_VALIDATION_REPORT.md`. [`ENVIRONMENT_REPORT.md`](ENVIRONMENT_REPORT.md) is the **initial** pre-BirdNET runtime audit, not a statement that BirdNET still cannot run. See [`DATASET_VALIDATION_REPORT.md`](DATASET_VALIDATION_REPORT.md) for the hash, species, license and source-URL checks.

### Saved field results and model environment

The saved field tables can be inspected in a clone without model weights or source audio. To check the current manuscript's eight headline rows against independently verified result files, run:

```powershell
python research/verify_manuscript_table_v4.py
```

The executed BirdNET path used CPython 3.11, `birdnet==1.4.0`, LiteRT FP32 acoustic model 2.4, and extracted model SHA-256 `55f3e4055b1a13bfa9a2452731d0d34f6a02d6b775a334362665892794165e4c`. See the direct pins in [`research/birdnet_requirements.txt`](research/birdnet_requirements.txt), the observed full Windows package lock in [`research/birdnet_clean_lock.txt`](research/birdnet_clean_lock.txt), and the exact inference settings in [`research/BIRDNET_PROTOCOL_V1.md`](research/BIRDNET_PROTOCOL_V1.md). The model cache is ignored by Git. Set `BIRDNET_APP_DATA` to a local cache and use the official `birdnet.load('acoustic', '2.4', 'tf', library='litert')` loader; verify the downloaded model hash before scoring.

For a full source-audio rerun, follow the frozen source-specific acquisition, integrity and evaluation instructions in [`HSN protocol`](research/HSN_EXTERNAL_PROTOCOL_V1.md), [`CEB protocol`](research/CEB_EXTERNAL_PROTOCOL_V1.md), [`WABAD 2024 protocol`](research/WABAD_2024_PROTOCOL_V1.md), and the [STRC/AFC fusion protocol](research/FIDES_STRC_AFC_FUSION_PROTOCOL_V1.md). Their reference tables, source audits and result records are versioned; large original field archives are Git-ignored. WABAD's committed official reference CSVs can be used with `research/download_wabad_sites_v4.py`/`research/extract_wabad_2024.py` or `research/download_wabad_2023_sites_v1.py`/`research/extract_wabad_2023_sites_v1.py`, followed by the decoded-duration geometry audit. The 2024 extraction has already passed a separate byte-for-byte re-extraction. A complete fresh-machine inference rerun remains a valuable final submission check; the existing verifiers independently reconstruct saved selections and outcomes.

### Source layout

- `notebooks/`: copied original notebooks; do not treat their saved output as current field results.
- `dataset/`: the bundled 150 OGGs and metadata, plus field manifests/reference tables. Source field audio archives are ignored.
- `research/`: versioned frozen protocols, score and selection programs, independent verifiers and findings.
- `results/`: model scores, row-level selections, metrics, checks and figures. All four field-pool verification records report `passed`; the new-site complete decision/per-species tables use deterministic gzip CSVs.
- `history/`: supplied presentation and Phase 1 report, retained as historical claims.
- `paper/`: current draft, preserved older drafts, all-cap supplement, and submission gates.
- Root Markdown files: permanent handover, decisions, architecture, inventory, dataset/results audits, simulation plan and current status.

## 8. What is publishable now, and what to improve with limited time

The realistic paper is an **offline empirical study of file selection under fixed original-byte caps**, anchored in the FIDES STRC→BirdNET→acoustic→AFC vision. The claim is conditional: predicted-label coverage exceeds smallest-first at tight budgets in all four evaluated pools, but confidence-first or acoustic facility can win elsewhere. The fixed hybrid's exploratory HSN/CEB low-cap advantage did not replicate against predicted coverage on the new WABAD sites; site allocation helps at some caps and fails at 1%. Exact STRC found no repeated original field file, and unsafe near-STRC is disabled. The WABAD contrast may relate to vocabulary and site/filename effects, but these are not proven causes. No paper should claim a new optimization theorem, validated same-event deduplication, or measured deployment.

If time is short, prioritize these tasks in order:

1. **Finalize the truthful paper package.** Choose a suitable venue; confirm author order, affiliations, data/code availability, source licenses and disclosure language; verify every citation against its original paper; render v4 and the four-pool figure to the venue template. Keep all nine caps, WABAD losses and the 1% site-allocation failure visible.
2. **Check the final artifact from a fresh clone.** Run the v4 manuscript table checker, inspect all four independent result records, ensure the figure comes from saved metrics, and rerun one field acquisition/inference/selection path on another machine if compute allows.
3. **Prioritize one further independent-site test only if time and source access permit.** Freeze its site rule and endpoint before seeing model or expert outcomes; use it to test the current policies unchanged. Do not tune the 0.5 hybrid or site shares on the existing four pools and call a recheck independent validation.
4. **Treat the rest as future work.** Real fog hardware/compute profiling, streaming decisions, true same-event multi-sensor STRC labels, biological SNS labels, measured latency/delivery/energy, and Unity playback would support a later **system** paper. A full Unity simulation is not required to report the current offline selection findings.

Submission is **not** guaranteed by these results. A venue may judge the empirical contribution too narrow without stronger independent-site or system evidence. Accurate framing and a completed reproducibility package are more useful than reinstating the unreproduced 161-example or 50-node claims.

## 9. Provenance and use

The local 150 recordings have per-record Creative Commons Attribution-NonCommercial-ShareAlike 3.0/4.0 information in the supplied metadata; preserve the recorded attribution and license for each file. HSN, CEB and WABAD have their own source terms in their frozen protocols. The project has not established redistribution rights for the omitted prototype audio or assigned an overall source-code license. Cite the original dataset records and BirdNET paper as well as this project when reusing material. The primary dataset records are [High Sierras](https://zenodo.org/records/7525805), [Central European Birds](https://zenodo.org/records/21821133), and [WABAD v4](https://zenodo.org/records/20513304).
