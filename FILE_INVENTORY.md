# FIDES file inventory

## Added external field-study artifacts, 16 November 2026

- `dataset/external_hsn/reference/`: official checked `annotations.csv`, `species.csv`, `description.pdf` and range-read ZIP index for Zenodo 7525805. `dataset/external_hsn/manifest.csv` is the 100-row source FLAC hash/audio/reference manifest; `manifest_for_birdnet.csv` adds an empty XC ID column for the existing scorer. `dataset/external_hsn/audio/` holds 100 original FLACs locally and is Git-ignored.
- `research/HSN_EXTERNAL_PROTOCOL_V1.md`, `research/HSN_REFERENCE_AUDIT.md`, `research/HSN_EXTERNAL_FINDINGS_V1.md`: pre-outcome protocol, source audit and verified field result. `research/fetch_hsn_reference.py`, `extract_hsn_audio.py`, `prepare_hsn_birdnet_manifest.py`, `evaluate_hsn_external.py`, `verify_hsn_external.py`, `summarize_hsn_external.py`, `render_hsn_figures.py`: reproducible acquisition, validation, scoring input, selection, verification, aggregation and plotting steps.
- `results/birdnet_scores_hsn_v1/`: 99,995 segment prediction rows, 100 file scores and model/input provenance. `results/hsn_external_v1/`: 963 run metrics, 96,300 file selections, 20,223 species rows, acoustic features/similarity, taxonomy crosswalk, summary, independent verification record and full/tight-cap SVG/PNG figures. These are separate from the three OGG cohorts.

## New local execution artifacts, 15–16 November 2026

- `research/PROTOCOL_V1.md`, `research/selection_benchmark.py`, `tests/test_selection_benchmark.py`: frozen acoustic baseline protocol, implementation and meaningful unit tests. `results/pilot_budget_v1/`, `results/reserved_budget_v1/`, `results/third_budget_v1/`: full per-file selections, features, similarity matrices, metrics, figures, hashes, reproduction snapshots and independent table verification for distinct 150, 225 and 250 file cohorts.
- `research/BIRDNET_PROTOCOL_V1.md`, `research/birdnet_score_cache.py`, `research/birdnet_budget_compare.py`, `research/verify_birdnet_budget.py`, `research/render_budget_figure.py`, `research/birdnet_requirements.txt`, `research/BIRDNET_RUNTIME.md`, `research/BIRDNET_FINDINGS_V1.md`: frozen model comparison, runtime record, code, verification and findings. `results/birdnet_smoke_v1/`, `results/birdnet_scores_{150,225,250}_v1/` and `results/birdnet_budget_{150,225,250}_v1/` contain model segment outputs, file scores, every selected ID/byte/metric, provenance, verification records and figures.
- `research/reserved_evaluation/` and `dataset/reserved_author_disjoint/`: prior author-disjoint reservation and full 225-file validation. `research/THIRD_COHORT_PROTOCOL.md`, `research/THIRD_COHORT_PROTOCOL_V2.md`, `research/THIRD_COHORT_ATTEMPT.md`, `research/reserve_third_cohort.py`, `dataset/third_author_disjoint/`: third reservation rule, documented feasibility failure, source-member map, metadata and full 250-file validation. Both extracted audio folders are local and ignored by Git; original archives remain read only.
- `research/EXTERNAL_VALIDATION_PLAN.md`: original sourced plan for official BirdCLEF+ 2026 soundscapes and a prioritized 24-hour paper order. The subsequently acquired High Sierras collection above supplied one open expert-annotated field validation; BirdCLEF+ 2026 remains a possible second collection, not the present result.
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
