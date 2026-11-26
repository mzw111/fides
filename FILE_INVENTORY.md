# FIDES file inventory

- `deliverables/latest1_question_led_2026-11-26.pptx`: versioned 17-slide presentation with slide 2 rewritten as research questions. All other slide package members, including the editable chart and workbook, match `latest1_revised_crisp_2026-11-25.pptx` byte for byte. Convenience copies are beside the user's capstone deck and in the FIDES parent folder.

- `latest1_revised_crisp_2026-11-25.pptx`, `research/build_fides_crisp_review_v2.py`, `paper/CRISP_17_SLIDE_GUIDE_2026-11-25.md`: 17-slide editable review deck in the first capstone deck's white/black/lavender/PES style, deterministic builder from verified result CSVs and six passed verifiers, and timed panel guide. Convenience copies of the PPTX are in the FIDES parent folder and the capstone folder beside unchanged `latest1.pptx`.

- `FIDES_RESEARCH_REVIEW_2026-11-25.pptx`: editable 23-slide local PowerPoint fallback, with a matching convenience copy one folder above the repository. Built by `research/build_local_fides_panel_pptx.py` from the verified 50-row panel extract and five-panel figure, rendered in PowerPoint and visually checked. It uses the same research narrative as the Spaces copy but has a separately constructed layout; the original `final_ppt_1st.pptx` remains unchanged.

- `paper/RESEARCH_EXECUTION_FREEZE_2026-11-25.md`: bounded offline research completion decision, final verifier statuses, 15–20 minute panel structure and paper-only remaining work.

## Panel presentation package, 25 November 2026

- [FIDES Research Review — Verified Field Study](https://chatgpt.com/space/page_2cd417cd244c819190ca28b5069d0a70): 23-slide Spaces presentation (21 main slides, STRC/SNS evidence backups) imported from and replacing the content of a copy of `final_ppt_1st.pptx`; the capstone original is unchanged. Includes on-slide citations and speaker notes with full source URLs, verified result tables and five-pool figure. The Spaces presentation itself is stored in the user's account rather than as a repository PPTX.
- `paper/PANEL_PRESENTATION_GUIDE_2026-11-25.md`: slide-by-slide script, plain-language algorithm descriptions, panel questions, novelty and publication boundaries.
- `paper/PANEL_EVIDENCE_INDEX_2026-11-25.md`: result file paths, verifiers, exact displayed counts, source records and claim-specific method citations.
- `paper/SLIDE_REVISION_MAP_2026-11-25.md`: old 25-slide claim-to-new-21-slide mapping.
- `research/export_panel_result_extract_v1.py`, `results/panel_review_2026-11-25/PANEL_RESULTS_5_AND_10_PERCENT.csv` and `provenance.json`: reproducible 50-row, two-cap presentation extract from six independently verified metric tables, including source row IDs, selected bytes and hashes.
- `paper/presentation_assets/pes_logo_from_original.jpeg`: logo extracted from the original deck for the imported presentation copy.

## Verified A2O result package, 25 November 2026

- `results/birdnet_scores_a2o_v1/`: complete pinned model segment/file score CSVs and provenance for 156 FLACs; 71,130 prediction rows.
- `results/a2o_fusion_v1/`: 64D acoustic feature and 156×156 similarity arrays, exact STRC audit, 153,036 compressed choices, 981 metrics rows, 154,017 compressed per-species rows, vocabulary crosswalk, provenance, independent verification and all-cap summary.
- `research/A2O_INDEPENDENT_FINDINGS_V1.md`, `research/summarize_a2o_v1.py`: full verified result and checked all-cap extraction.
- `paper/MANUSCRIPT_DRAFT_V5_FIDES_A2O.md`, `research/verify_manuscript_table_v5.py`, `paper/MANUSCRIPT_DRAFT_V5_TABLE_VERIFICATION.json`: v5 paper and 54 checked headline numeric cells.
- `research/render_fides_five_field_figure_v1.py`, `paper/figures/fides_five_field_curves_v1.{png,svg}`, matching provenance JSON: five field pools from four sources, nine fixed caps.
- `research/build_fides_five_pool_notebook_v1.py`, `research/verify_fides_five_pool_notebook_v1.py`, `notebooks/FIDES_FIVE_POOL_PAPER_RESULTS_2026-11-25.ipynb`, `results/mentor_review_2026-11-25/`: pre-rendered mentor notebook and HTML from the saved verified tables; all four reader cells replayed successfully.
- `research/CLEAN_COPY_REPRO_CHECK_2026-11-25.md`: tracked-only clean-copy verification of 54 manuscript cells, 108 A2O findings cells, four notebook cells, and byte-identical regenerated PNG/SVG.

## Pending independent A2O test and paper framing, 24 November 2026

- `research/A2O_INDEPENDENT_FIELD_PROTOCOL_V1.md`: pre-outcome complete-source rule, unchanged policies/caps, positive-label endpoint, site-mapping/date caveats and stop conditions. `research/download_a2o_v1.py`, `research/audit_a2o_source_v1.py`, `research/evaluate_a2o_v1.py`, `research/verify_a2o_v1.py`: versioned acquisition, source validation, fixed evaluation and independent replay code. `dataset/external_a2o_v1/manifest.csv`, `source_audit.json`, `invalid_annotation_geometry.csv` and `reference/` are committed, hash-checked source evidence; `archive/` and `audio/` are Git-ignored source media. `research/A2O_SOURCE_AUDIT_V1.md` records the passed source gate. No verified A2O selection result exists yet.
- `paper/FIDES_ARCHITECTURE_PIVOT_AND_TITLE_V1.md`: plain-language fog architecture, original-plan pivot, applications, simulation scope, contribution boundary and working title.

## Completed fusion follow-up and current paper, 24 November 2026

- `results/birdnet_scores_wabad2023_v1/`: pinned BirdNET 2.4 scores for all 180 metadata-selected WABAD DUNAS/GLEN/SCHF WAVs. `results/wabad2023_fusion_v1/`: 3,897 policy-run metrics, compressed saved choices and per-species outcomes, exact-STRC audit, and passed independent `verification.json`. `research/WABAD_2023_FUSION_FINDINGS_V1.md` gives the full result and limitations; `research/verify_wabad_2023_findings_v1.py` and its JSON record check the report table.
- `paper/MANUSCRIPT_DRAFT_V4_FIDES_FUSION.md`: current combined venue-neutral draft, preserving earlier drafts. `research/verify_manuscript_table_v4.py` and `paper/MANUSCRIPT_DRAFT_V4_TABLE_VERIFICATION.json` check its eight headline result rows against verified saved metrics. `research/render_fides_four_field_figure_v1.py` and `paper/figures/fides_four_field_curves_v1.{png,svg}` show all nine byte caps for four pools from three source datasets, with a source-hash record.
- `notebooks/FIDES_STRC_AFC_PAPER_RESULTS_2026-11-24.ipynb`, `results/mentor_review_2026-11-24/FIDES_STRC_AFC_PAPER_RESULTS.html`, and `research/build_fides_fusion_mentor_notebook_v1.py`: pre-rendered mentor walkthrough, portable HTML and deterministic builder from verified saved result tables and figure. No audio inference or network simulation is run by the notebook.
- `research/CLEAN_COPY_REPRO_CHECK_2026-11-24.md`: tracked-files-only archive check of the v4 manuscript table, new-site findings table, and mentor calculation cells. It documents the scope and remaining raw-audio rerun gap.

## STRC/AFC fusion and prospective source follow-up, 23 November 2026

- `research/FIDES_STRC_AFC_FUSION_PROTOCOL_V1.md`: frozen exact-STRC/hybrid-AFC definitions, cohort/cap rules and pre-inference geometry amendment. `research/fides_strc_afc_fusion_v1.py`, `research/verify_fides_strc_afc_fusion_v1.py`, `research/FIDES_STRC_AFC_FUSION_EXPLORATORY_FINDINGS_V1.md` and `results/fides_strc_afc_fusion_v1/`: exploratory three-field replay, all saved choices/outcomes and passed independent check. The partial failed CEB crosswalk attempt is retained locally in `results/fides_strc_afc_fusion_v1_failed_reference_gate/` and is not a valid result source.
- `research/FIDES_FUSION_MATHEMATICAL_NOTE_V1.md`: definitions and monotone-submodular explanation without an optimizer-optimality claim. `research/render_fides_fusion_exploratory_figure_v1.py` and `results/fides_strc_afc_fusion_v1/fusion_species_curves.{svg,png}`: figure derived from verified full-cap tables, with source-hash record. `paper/FIDES_COMBINED_STORY_V1.md`: plain-language map from the original presentation to current measured evidence and paper direction.
- `research/download_wabad_2023_sites_v1.py`, `research/extract_wabad_2023_sites_v1.py`, `research/evaluate_wabad_2023_fusion_v1.py`, `research/verify_wabad_2023_fusion_v1.py`: pre-outcome public source acquisition, full decode/manifest, fixed policy evaluation and independent reconstruction for the new DUNAS/GLEN/SCHF cohort. `dataset/external_wabad2023_v1/archives/` and `audio/` are ignored source media; `dataset/external_wabad2023_v1/manifest.csv`, `source_audit.json` and `invalid_annotation_geometry.csv` preserve the preliminary nominal-duration audit. `research/audit_wabad_2023_decoded_geometry_v2.py` and `dataset/external_wabad2023_v1/reference_geometry_decoded_duration_v2.csv/.json` record the superseding two-box primary exclusion before model outcomes. `research/WABAD_2023_SITES_SOURCE_AUDIT_V1.md` explains source and limitations. Completed scores and outcomes are listed in the 24 November section above.

## Mentor-facing verified results, 20 November 2026

- `notebooks/FIDES_MENTOR_RESULTS_2026-11-20.ipynb`: pre-rendered, read-only mentor walkthrough with verified field tables, embedded low-cap figures, distinct 150-OGG stage comparison, synthetic-model caveat and plain-language talk track.
- `results/mentor_review_2026-11-20/FIDES_MENTOR_RESULTS.html`: portable browser rendering of that notebook with the saved figures embedded. `research/build_mentor_results_notebook_v1.py` rebuilds both from verified tables and figure files; it does not run BirdNET or touch original recordings.

## Earlier paper and public guide, 20 November 2026

- `README.md`: detailed public guide from initial FIDES concept through current paper scope, implementation status, separate cohorts, verified results, reproduction and limited-time submission priorities.
- `paper/MANUSCRIPT_DRAFT_V3.md`: preserved three-field paper draft; v1 and v2 remain preserved prior states. `research/verify_manuscript_table_v3.py` checks all six primary table rows against verified saved metrics, and `paper/MANUSCRIPT_DRAFT_V3_TABLE_VERIFICATION.json` records the pass and input hashes. No source result was changed.

The 16 November mentor-review notebook, slides, synthetic SNS/AFC demonstration and `.review_build/`/`.review_reference/` files listed below remain **local, untracked review artifacts**. They were preserved in the workspace but are not part of the current public Git clone or scientific result package. The versioned research code, primary source manifests, verified results and manuscript artifacts are tracked.

## WABAD 2024 field validation and paper v2, 20 November 2026

- `research/WABAD_2024_PROTOCOL_V1.md`, `research/fetch_wabad_reference_v4.py`, `research/download_wabad_sites_v4.py`, `research/extract_wabad_2024.py`, `research/WABAD_2024_SOURCE_AUDIT.md`: frozen candidate/source protocol, official-download scripts, full source integrity/annotation audit.
- `dataset/external_wabad_v4/reference/`: original official source metadata, pooled annotations and README with published checksum record; Git preserves their bytes. `dataset/external_wabad_v4/manifest.csv`, `source_audit.json` and `source_reproduction_verification.json`: all 60 source hashes, original WAV byte costs, decode properties, audit and passed independent re-extraction. `research/verify_wabad_source_reproduction.py` is the temporary-root reproduction gate. `archives/` and `audio/` contain locally regenerated source media and are Git-ignored.
- `results/birdnet_scores_wabad2024_v1/`: all 60 pinned BirdNET file/segment scores and model/input hashes. `research/evaluate_wabad_2024.py`, `research/verify_wabad_2024.py`, `results/wabad2024_external_v1/`: 2,889 frozen policy metrics, 115,560 selected-file rows, per-species tables, acoustic features/similarity, provenance and passed independent verification.
- `research/WABAD_2024_FINDINGS_V1.md`, `research/render_wabad_paper_figure.py`, `results/wabad2024_external_v1/wabad_budget_{low,full}.{png,svg}`: full mixed/negative interpretation and figures derived from verified metrics.
- `research/BIRDNET_TRAINING_OVERLAP_AUDIT_V1.md`, `paper/MANUSCRIPT_DRAFT_V2.md`, `paper/SUBMISSION_GATES_V2.md`, `research/verify_manuscript_table_v2.py`, `paper/MANUSCRIPT_DRAFT_V2_TABLE_VERIFICATION.json`, `research/verify_wabad_findings_v1.py`, `research/WABAD_2024_FINDINGS_TABLE_VERIFICATION.json`: model-date boundary, current three-field paper draft, submission gates and checked typed result tables. Preserve v1 drafts as earlier two-field states.
- `research/render_all_cap_supplement.py`, `paper/ALL_CAP_RESULTS_V1.md`: generated all-nine-cap summaries for HSN, CEB, WABAD combined and the two predeclared WABAD site pools; includes a source-to-figure map. The complete per-seed and per-file tables remain in `results/`.

## Five-sensor synthetic model, 19 November 2026

- `research/FOG_SIM_5_PROTOCOL_V1.md`, `research/fog_sim_5_v1.py`, `research/verify_fog_sim_5_v1.py`, `research/FOG_SIM_5_FINDINGS_V1.md`: frozen minimum scenario, algorithmic event/queue runner, independent verifier and finding limits.
- `results/fog_sim_5_v1/`: 21 explicitly synthetic observation records, 30 policy metrics, 630 decisions, 363 modeled transmission timeline rows, config, hashes and passed verification. It is not a Unity or real sensor deployment artifact.

## External STRC follow-up, 19 November 2026

- `research/STRC_EXTERNAL_225_PROTOCOL_V1.md`, `research/strc_external_225_v1.py`, `research/verify_strc_external_225_v1.py`, `research/STRC_EXTERNAL_225_FINDINGS_V1.md`: fixed 150-training/225-test calibration protocol, runner, verifier and negative findings.
- `results/strc_external_225_v1/`: 225×3×78 test features, train-only threshold/scaler, 1,125 decisions, source-format note, summary, provenance and passed independent verification. Original audio and metadata remain unchanged.

## Offline integrated pipeline, 19 November 2026

- `research/FIDES_INTEGRATED_150_PROTOCOL_V1.md`, `research/fides_integrated_150_v1.py`, `research/verify_fides_integrated_150_v1.py`, `research/FIDES_INTEGRATED_150_FINDINGS_V1.md`: frozen stage specification, implementation, independent verifier and verified findings.
- `results/fides_integrated_150_v1/`: 150-file stage trace, 564 AFC selected-file rows across nine caps, metrics, input/output provenance and passed independent verification. Original audio and previous result tables were not altered.

## STRC grouped benchmark, 19 November 2026

- `research/STRC_GROUPED_150_PROTOCOL_V1.md`, `research/strc_grouped_150_v1.py`, `research/verify_strc_grouped_150_v1.py`, `research/STRC_GROUPED_150_FINDINGS_V1.md`: pre-outcome protocol, executable, independent verifier, and verified interpretation.
- `results/strc_grouped_150_v1/`: source folds, 150×3×78 feature array, fold thresholds, 2,775 decisions, summary, provenance hashes and passed independent verification. Synthetic variants were processed in memory; no original recording was changed.

## Manuscript artifacts, 19 November 2026

- `paper/MANUSCRIPT_DRAFT_V1.md`: first evidence-linked working manuscript for the separate HSN and CEB field studies; not a submitted paper.
- `paper/SUBMISSION_GATES_V1.md`: prioritized paper completion and claim-evidence stop conditions.
- `research/render_ceb_paper_figure.py`: renders frozen CEB species-retention curves from `results/ceb_external_v1/metrics.csv` after checking `verification.json`.
- `results/ceb_external_v1/ceb_budget_{full,low}.{png,svg}`: regenerated CEB figures; derived presentation artifacts, not new model or selection results.

## Executed mentor review notebook, 16 November 2026

- `notebooks/FIDES_REVIEW_RESULTS_2026-11-16.ipynb` is an executed, read-only presentation notebook built by `research/build_fides_review_notebook.py`. It recomputes 150-file acoustic difference scores from the saved similarity matrix, displays 5% original-OGG-byte selection outcomes, reads both independently verified external field result tables, and separately labels a hypothetical AFC arithmetic example. It does not run BirdNET, STRC or new audio experiments, and does not reproduce the historical 161-item slide claim. The original six notebooks remain unchanged.

## Mentor review deck, 16 November 2026

- `results/mentor_review_2026-11-16/FIDES_Mentor_Review_5_Slides_v2.pptx` is a five-slide review deck in the original deck's visual style. It separates the historical 161-item STRC recipe, real 150-file SNS score description, synthetic AFC arithmetic, measured 150-file byte comparison, and paper/future-work plan. `results/mentor_review_2026-11-16/MENTOR_TALK_TRACK.md` is the companion speaking script. The initial revision remains in the same folder; the private builder and finalizer records are in `.review_build/mentor_review/`.

## SNS descriptive extraction, 16 November 2026

- `research/summarize_sns_150.py` deterministically derives a per-file acoustic difference score from the saved 150-file similarity matrix and validated manifest. `results/sns_150_descriptive_v1/per_file_sns.csv` and `summary.json` hold the 150 scores and source hash. `research/SNS_AFC_REVIEW_RESULTS_V1.md` explains these descriptive scores, the separately verified mixed confidence-plus-novelty selection outcomes, and the hypothetical AFC arithmetic. There are no independent SNS novelty labels.

## CEB second external field validation, 16 November 2026

- `research/CEB_EXTERNAL_FINDINGS_V1.md` summarizes the separate verified Central European Birds result. The pre-outcome protocol and source audit remain `research/CEB_EXTERNAL_PROTOCOL_V1.md` and `research/CEB_SOURCE_AUDIT.md`.
- `dataset/external_ceb/manifest.csv`, `dataset/external_ceb/reference/`, and local ignored `dataset/external_ceb/audio/` are the frozen 147-file cohort and source annotations.
- `results/birdnet_scores_ceb_v1/` stores 147 file scores, segment predictions, and BirdNET provenance. `results/ceb_external_v1/` stores 963 policy runs, 141,561 file-selection rows, 55,854 per-species rows, features, similarity, taxonomy crosswalk, provenance and independent `verification.json`. `results/ceb_oracle_v1/` stores the separate label-aware maximum-coverage ceiling, not a deployable policy.
- `research/evaluate_ceb_external.py`, `research/verify_ceb_external.py`, and `research/oracle_species_coverage.py` reproduce the policy evaluation, independent metrics check, and label-aware ceiling.
- `research/sns_afc_review_demo_v1.py`, `research/SNS_AFC_REVIEW_DEMO_README.md`, and `results/sns_afc_review_demo_v1/` provide a deterministic synthetic SNS/AFC arithmetic example. Every value is labeled hypothetical and must not be cited as a research result.
- `results/review_sns_afc_2026-11-16/FIDES_SNS_AFC_Review_Supplement_v5.pptx` is the current eight-slide addendum inspired by `history/final_ppt_1st.pptx`; it summarizes both verified field results, restates the unreproduced 61+25+75=161 recipe as a proposed demo workload, then explains illustrative SNS and AFC steps. It explicitly says the 61 source IDs and STRC scores are unrecovered and does not present the SNS/AFC toy arithmetic as output from the 161-item workload. Revisions v1–v4 remain as history. Builder, renders, and finalizer validation receipts are in `.review_build/`.

## Added external field-study artifacts, 16 November 2026

- `dataset/external_hsn/reference/`: official checked `annotations.csv`, `species.csv`, `description.pdf` and range-read ZIP index for Zenodo 7525805. `dataset/external_hsn/manifest.csv` is the 100-row source FLAC hash/audio/reference manifest; `manifest_for_birdnet.csv` adds an empty XC ID column for the existing scorer. `dataset/external_hsn/audio/` holds 100 original FLACs locally and is Git-ignored.
- `research/HSN_EXTERNAL_PROTOCOL_V1.md`, `research/HSN_REFERENCE_AUDIT.md`, `research/HSN_EXTERNAL_FINDINGS_V1.md`: pre-outcome protocol, source audit and verified field result. `research/fetch_hsn_reference.py`, `extract_hsn_audio.py`, `prepare_hsn_birdnet_manifest.py`, `evaluate_hsn_external.py`, `verify_hsn_external.py`, `summarize_hsn_external.py`, `render_hsn_figures.py`: reproducible acquisition, validation, scoring input, selection, verification, aggregation and plotting steps.
- `results/birdnet_scores_hsn_v1/`: 99,995 segment prediction rows, 100 file scores and model/input provenance. `results/hsn_external_v1/`: 963 run metrics, 96,300 file selections, 20,223 species rows, acoustic features/similarity, taxonomy crosswalk, summary, independent verification record and full/tight-cap SVG/PNG figures. These are separate from the three OGG cohorts.

## New local execution artifacts, 15–16 November 2026

- `research/PROTOCOL_V1.md`, `research/selection_benchmark.py`, `tests/test_selection_benchmark.py`: frozen acoustic baseline protocol, implementation and meaningful unit tests. `results/pilot_budget_v1/`, `results/reserved_budget_v1/`, `results/third_budget_v1/`: full per-file selections, features, similarity matrices, metrics, figures, hashes, reproduction snapshots and independent table verification for distinct 150, 225 and 250 file cohorts.
- `research/BIRDNET_PROTOCOL_V1.md`, `research/birdnet_score_cache.py`, `research/birdnet_budget_compare.py`, `research/verify_birdnet_budget.py`, `research/render_budget_figure.py`, `research/birdnet_requirements.txt`, `research/BIRDNET_RUNTIME.md`, `research/BIRDNET_FINDINGS_V1.md`: frozen model comparison, runtime record, code, verification and findings. `results/birdnet_smoke_v1/`, `results/birdnet_scores_{150,225,250}_v1/` and `results/birdnet_budget_{150,225,250}_v1/` contain model segment outputs, file scores, every selected ID/byte/metric, provenance, verification records and figures.
- `research/reserved_evaluation/` and `dataset/reserved_author_disjoint/`: prior author-disjoint reservation and full 225-file validation. `research/THIRD_COHORT_PROTOCOL.md`, `research/THIRD_COHORT_PROTOCOL_V2.md`, `research/THIRD_COHORT_ATTEMPT.md`, `research/reserve_third_cohort.py`, `dataset/third_author_disjoint/`: third reservation rule, documented feasibility failure, source-member map, metadata and full 250-file validation. Both extracted audio folders are local and ignored by Git; original archives remain read only.
- `research/EXTERNAL_VALIDATION_PLAN.md`: original sourced plan for official BirdCLEF+ 2026 soundscapes and a prioritized 24-hour paper order. High Sierras and CEB now supply two open expert-annotated field selection evaluations. BirdCLEF+ 2026 remains a potential additional collection, not a current result.
- `.venv-birdnet/`, `.venv-birdnet-clean/` and `models/birdnet_cache/` are local ignored runtime/model stores. `research/birdnet_clean_lock.txt` records the clean venv package set; `results/birdnet_clean_smoke_v1/`, `results/birdnet_clean_scores_150_v1/` and `results/birdnet_clean_budget_150_v1/` preserve byte-identical one-file and full 150-file inference/selection against the original environment. The downloaded official BirdNET 2.4 model is not tracked. Its SHA-256 and 27 label-file hashes are preserved in score provenance. The original capstone notebooks, presentations, metadata and archives were not modified.

Audit date: 2026-11-15. This inventory covers the Fides workspace and supplied artifacts in the original capstone source folder. Original notebooks, reports, audio, archives, and decks were inspected read-only. Audit and memory files below were created only in the Fides workspace.

## Workspace state

At the start of the first audit the Fides workspace contained only .git. It now contains the 11 requested permanent context documents plus the earlier EXPERIMENT_PLAN.md audit note. Supplied originals remain in the capstone folder; no notebook, source, audio, archive, or deck was modified.

Step 1 added `dataset_manifest.csv`, `DATASET_VALIDATION_REPORT.md`, `ENVIRONMENT_REPORT.md`, `environment.yml`, and the regeneration utility `validate_dataset.py`. These are generated/audit artifacts; they do not replace or modify the supplied audio or metadata.

## Portable GitHub project bundle

The public repository includes copies of all six supplied notebooks, the 150 OGG recordings and full `train_metadata.csv`, the latest presentation, the substantive Phase 1 report, and the project context/audit files. The BirdCLEF ZIP (5.27 GB), eight prototype audio files with unresolved redistribution provenance, source-paper PDFs, duplicate institutional templates, and third-party BirdNET source checkout are not bundled. BirdNET is documented as an external dependency; model weights and TensorFlow were not present in the audited runtime.

## Supplied artifacts

| Artifact | Type / role | Size or count | Audit note |
|---|---|---:|---|
| final_ppt_1st.pptx | Latest supplied presentation | 3,059,487 bytes; 25 slides | Text extracted; Unity editor screenshot is embedded in the deck on the sensor-deployment slide. It shows terrain/editor objects and one bird prefab, not verified sensors or links. Headline result slides are not execution evidence. |
| FIDES_SIMULATION_PLAN.md | Simulation requirements and Codex prompt | 633 lines; 27,086 bytes | Read completely and copied unchanged into the Fides root. Original remains in capstone. |
| FIDES_STRС_BirdNET_Research_Runner_FINAL.ipynb | Current-named FIDES runner | 271,809 bytes; 27 cells | Key calibration and STRC cells are unexecuted in the saved notebook. The code contains global scaling and sequential-reference evaluation before CV. |
| BirdNET_Analyzer_Redundancy_Novelty_Exact_Project (3).ipynb | Separate 50-recording BirdNET-embedding experiment | 79,354 bytes; 20 cells | Saved execution outputs exist. It defines pair labels using manually assigned groups and reports an in-sample threshold sweep. |
| FIDES_STRС_BirdNET_100File_Research_Runner.ipynb | Earlier/later variant, despite filename | 486,791 bytes; 26 cells | Saved outputs are for 196 real input files, not 100. Outputs include a 264-file constructed evaluation set. |
| STRC_BirdNET_50File_Runner.ipynb | Earlier small-run variant | 324,973 bytes; 24 cells | Outputs describe 50 real files, 18 constructed positives and 5-fold stratified CV. |
| STRC_BirdNET_Pipeline.ipynb | Earlier integrated prototype | 217,279 bytes; 19 cells | Includes an explicitly named mock BirdNET alternative; not the latest evidence. |
| STRC_Complete_Pipeline (1).ipynb | Early STRC-only notebook | 29,710 bytes; 23 cells | No saved cell execution outputs. |
| dataset/ and dataset.zip | Local audio subset and archive | 150 OGG files; ZIP has 151 entries including its folder | All files match train_metadata.csv and occur in birdclef-2023.zip. No exact-hash duplicate within dataset/. |
| finale_capstone_dataset/ | Small prototype audio batch | 8 files | wattled_jacana_dup.m4a and wattled_jacana.m4a have identical SHA-256 hashes; 7 unique byte streams. |
| train_metadata.csv | BirdCLEF 2023/Xeno-Canto metadata | 3,599,356 bytes | Supplies species, author, license, source URL, coordinates, and filename for all 150 local files; also maps all 196 runner IDs. |
| birdclef-2023.zip | Full audio/metadata archive | 5,273,565,355 bytes; 16,945 ZIP entries, 5,290,747,364 uncompressed bytes | ZIP directory inspected without extraction. All 150 local files, all 196 runner IDs, and 49/50 embedding-study IDs are present. |
| finale_capstone_dataset.zip | Prototype archive | 3,362,240 bytes on disk; 9 ZIP entries | Contains the same 8 prototype files; identical wattled-jacana pair. |
| test_soundscapes/ | Soundscape benchmark folder | Present | Not shown to be used by FIDES notebook outputs. |
| sample_submission.csv | Benchmark submission schema | 3,744 bytes | Not evidence of a FIDES result. |
| eBird_Taxonomy_v2021.csv | Taxonomy reference | 2,014,496 bytes | No demonstrated use in current FIDES pipeline. |

## Bundled source tree

BirdNET-Analyzer-main is a third-party BirdNET Analyzer checkout, not a FIDES source package. It declares version 2.4.0 in pyproject.toml and contains BirdNET implementation, tests, docs, labels, assets, and a duplicated build/lib tree. The recursive inventory found 151 Python files across the checkout, including the built copy; no standalone FIDES .py/.cs implementation was found outside this dependency tree. The 100File runner uses unpinned birdnetlib; the embedding notebook calls local BirdNET Analyzer v2.4 APIs. No Unity .unity scene, .cs script, prefab, .sln, or .csproj was found in the supplied capstone tree.

## Other document and presentation inventory

- Presentations: 19 PPTX files. FIDES deck variants include cstone.pptx, cstonenew.pptx, cstonenew1.pptx, ESA.pptx, final_ppt_1st.pptx, final_rev2_ph2.pptx, p2s1.pptx, p3s2.pptx, p3s3.pptx, audio.pptx, Capstone_Final PPT_1[1][1].pptx, final.pptx, and two Fog-Integrated-Framework... PPTX variants. Other files are Phase 1/2 assessment or review decks and Review-1-Feedback.pptx. Several FIDES decks repeat content and claims.
- Word documents: 10 DOCX files. SEM5_report.docx is the substantive FIDES phase-one report. Four split Phase 1 report DOCX files are report/template fragments. Four Phase 2 files are institutional format/guideline fragments. They do not provide missing experiment manifests.
- PDFs: 23 files. They include duplicated copies of wildfire/UAV, industrial anomaly detection, compressed-sensing anomaly detection, acoustic novelty, WSN redundancy, BirdNET, AudioMoth, fog-computing survey, and fog placement papers; three FIDES presentation/report PDF exports; and a two-page hardware-aware scheduler proposal. They are literature/context artifacts, not FIDES experiment evidence. Verify citation details and claims from source publications before publication.
- The accessible attachment folder contains the FIDES master handover as pasted text, not an existing FIDES_MASTER_HANDOVER.md. Its other pasted text is an unrelated SeaTunnel/MySQL issue and is excluded.
- The only loose image outside BirdNET assets is sem 5/gantt.png. The Unity screenshot is embedded in final_ppt_1st.pptx. No separate Unity project/source was found.

### Exact report and presentation filenames

The following are the 19 supplied PPTX files (folder prefixes are relative to the capstone root):

- Root: `cstone.pptx`; `cstonenew.pptx`; `cstonenew1.pptx`; `ESA.pptx`; `final_ppt_1st.pptx`; `final_rev2_ph2.pptx`; `p2s1.pptx`; `p3s2.pptx`; `p3s3.pptx`; `Phase2 -Review2(6th  sem).pptx`; `Review1-phase3_ppt.pptx`; `UE23CS320B_Phase2 -ESA.................................pptx`.
- `sem 5/`: `audio.pptx`; `Capstone_Final PPT_1[1][1].pptx`; `final.pptx`; `Fog-Integrated-Framework-for-Intelligent-Data-Reduction-in-EcoSwarm-Intelligence (1).pptx`; `Fog-Integrated-Framework-for-Intelligent-Data-Reduction-in-EcoSwarm-Intelligence (2).pptx`; `Phase 1- ESA.pptx`; `Review-1-Feedback.pptx`.

The 10 DOCX files are: `Report/Report/Page 1-2.docx`; `Report/Report/Page 10 onwards.docx`; `Report/Report/Page 3-8.docx`; `Report/Report/Page 9.docx`; `Report/Report/UE23CS320A-Capstone Project Phase - 1 - Report-  Guidelines.docx`; `sem 5/SEM5_report.docx`; `UE23CS320B-Capstone Project Phase-2 Report format and Guidelines/Page 1-2.docx`; `.../Page 3-8.docx`; `.../Page 9.docx`; `.../UE23CS320B-Capstone Project Phase - 2 - Report-  Guidelines.docx`.

The 23 PDFs are: `sem 5/1-s2.0-S1383762118306349-main.pdf`; `sem 5/1.pdf` through `sem 5/6.pdf`; `sem 5/AI-Driven+Cloud+Resource+Optimization+Framework+for+Real-Time+Allocation.pdf`; `sem 5/d1.pdf` through `sem 5/d8.pdf`; `sem 5/Data Reduction in Fog and Cloud Computing Using Prediction Approaches A Comprehensive Review.pdf`; `sem 5/Data_reduction_in_fog_computing_and_inte.pdf`; `sem 5/Energy-saving_Cross-layer_Optimization_of_Big_Data_Transfer_Based_on_Historical_Log_Analysis.pdf`; `sem 5/final.pdf`; `sem 5/Fog-Integrated-Framework-for-Intelligent-Data-Reduction-in-EcoSwarm-Intelligence (1).pdf`; `sem 5/Fog-Integrated-Framework-for-Intelligent-Data-Reduction-in-EcoSwarm-Intelligence.pdf`; and `sem 5/hardware_aware_adaptive_compression_scheduler.pdf`.

The BirdNET Analyzer checkout is inventoried by package structure and count above rather than reproducing all 151 Python paths in this research-artifact list; it is a third-party dependency tree, not a FIDES-authored source package. Audio collections are inventoried by directory, count, formats, hashes, and metadata joins above; the 150 and 8 input files remain unmodified in their supplied folders.

## Missing project evidence

No FIDES manifest, labels.csv, pairs.csv, 61-file workload list, 161-example split/lineage manifest, 56-file BirdNET result table, AFC per-file byte/score table, saved final_results_summary.json, or notebook environment lockfile was present. The 196-run audio is recoverable by the saved 196 filenames and BirdCLEF ZIP; its generated manifest.csv and prediction/scheduler CSVs are absent. The precise 61-file selection remains unidentified.
