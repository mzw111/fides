# FIDES

FIDES (Fog-Integrated Framework for Intelligent Data Reduction in EcoSwarm Intelligence) is a capstone research prototype for selecting ecoacoustic recordings under transmission-byte budgets. The current research deliverable is a reproducible **offline** comparison of whole-recording selection policies, plus a separately verified offline STRC→BirdNET→SNS→AFC stage trace and a small, explicitly synthetic fog/queue model.

## Start here

For a new Codex session, read these files in order:

1. [`AGENTS.md`](AGENTS.md)
2. [`FIDES_MASTER_HANDOVER.md`](FIDES_MASTER_HANDOVER.md)
3. [`CURRENT_STATUS.md`](CURRENT_STATUS.md)
4. [`ARCHITECTURE.md`](ARCHITECTURE.md), [`DATASET_AUDIT.md`](DATASET_AUDIT.md), [`RESULTS_AUDIT.md`](RESULTS_AUDIT.md), and [`EXPERIMENTS.md`](EXPERIMENTS.md)
5. [`paper/MANUSCRIPT_DRAFT_V2.md`](paper/MANUSCRIPT_DRAFT_V2.md) and [`paper/SUBMISSION_GATES_V2.md`](paper/SUBMISSION_GATES_V2.md)

The audit documents distinguish verified implementation from historical claims. Slide metrics are not validated results. The three expert-annotated field evaluations are separate: High Sierras (100 FLAC/21 species), CEB (147 FLAC/58 species), and WABAD 2024 (60 WAV/33 species). Independent verifiers passed all saved policy runs. Findings are mixed: on WABAD at 5%/10% WAV bytes, predicted-label coverage retained 12/33 and 16/33 species, while an unlabeled acoustic facility baseline retained 14/33 and 19/33. Read the full curves and limitations before making a paper claim.

## Reproduce dataset validation

The repository includes the 150-file OGG subset and its BirdCLEF metadata attribution rows. Create the minimal environment and regenerate the manifest:

```powershell
conda env create -f environment.yml
conda activate fides-dataset-validation
python validate_dataset.py --audio-dir dataset/audio --metadata-csv dataset/metadata/train_metadata.csv --output-dir .
```

This regenerates `dataset_manifest.csv` and `DATASET_VALIDATION_REPORT.md`. The originals are read-only inputs. [`ENVIRONMENT_REPORT.md`](ENVIRONMENT_REPORT.md) records the **initial** pre-install runtime audit; later research uses the pinned BirdNET environment below.

## Research environment and evidence

The executed BirdNET runs use CPython 3.11, `birdnet==1.4.0`, LiteRT FP32 acoustic model 2.4, with model-file SHA-256 `55f3e4055b1a13bfa9a2452731d0d34f6a02d6b775a334362665892794165e4c`. Direct package pins are in [`research/birdnet_requirements.txt`](research/birdnet_requirements.txt); the complete observed Windows package set is in [`research/birdnet_clean_lock.txt`](research/birdnet_clean_lock.txt). The original model cache is not committed. Set `BIRDNET_APP_DATA` to a local `models/birdnet_cache` directory and use the official `birdnet.load('acoustic', '2.4', 'tf', library='litert')` loader; verify the resulting model SHA before scoring. The freeze and inference settings are in [`research/BIRDNET_PROTOCOL_V1.md`](research/BIRDNET_PROTOCOL_V1.md).

The repository **does** include all 150 local OGG recordings and their metadata, the source manifests/reference CSVs for the three field studies, model score tables, every saved selection/metric/per-species row, figures, provenance and independent verification records. Large field FLAC/WAV audio archives and model weights are Git-ignored; fetch them from the cited source records when rerunning inference. The source-specific acquisition and integrity steps are in [`research/HSN_EXTERNAL_PROTOCOL_V1.md`](research/HSN_EXTERNAL_PROTOCOL_V1.md), [`research/CEB_EXTERNAL_PROTOCOL_V1.md`](research/CEB_EXTERNAL_PROTOCOL_V1.md), and [`research/WABAD_2024_PROTOCOL_V1.md`](research/WABAD_2024_PROTOCOL_V1.md). For WABAD, the official reference CSVs are **already committed**; run `research/download_wabad_sites_v4.py`, then `research/extract_wabad_2024.py`. The extractor compares every regenerated WAV and the regenerated audit against the committed manifest/audit without overwriting them. `research/verify_wabad_source_reproduction.py` independently re-extracts all 60 files in a temporary directory and has passed byte-for-byte manifest/audit comparison. Use `research/fetch_wabad_reference_v4.py --output-dir <new-directory>` only when independently re-fetching the reference. Existing saved outputs can be reviewed without downloading those large archives.

## Repository contents

- `notebooks/`: six original notebooks, copied without content edits.
- `dataset/audio/`: the 150-file local OGG subset.
- `dataset/metadata/train_metadata.csv`: supplied BirdCLEF metadata table; per-record license and source URL are included.
- `history/`: the latest supplied presentation and substantive Phase 1 report, retained as historical claims, not ground-truth results.
- Root Markdown audits and `FIDES_SIMULATION_PLAN.md`: persistent research context and implementation status.
- `dataset_manifest.csv`, `DATASET_VALIDATION_REPORT.md`, `ENVIRONMENT_REPORT.md`, `environment.yml`, `validate_dataset.py`: reproducible data/environment validation artifacts.
- `research/` and `results/`: frozen protocols, executable evaluators, original-byte policy tables, independent metric verifiers, source/model hashes and figures. See [`FILE_INVENTORY.md`](FILE_INVENTORY.md) for the complete versioned inventory.
- `paper/MANUSCRIPT_DRAFT_V2.md`: current three-field working paper; `paper/ALL_CAP_RESULTS_V1.md` gives generated nine-cap summaries and a source-to-figure map; `paper/MANUSCRIPT_DRAFT_V1.md` preserves the earlier two-field draft.

## Scope and items not bundled

`birdclef-2023.zip` is about 5.27 GB and is not stored in this repository. It is not needed to validate or start work on the 150-file study. It contains inputs for the separate historical 196-file runner; reproduce that run only after obtaining the BirdCLEF 2023 archive under its source terms. The 161-example slide benchmark has no identified 61-file selection or synthetic lineage.

BirdNET Analyzer is a third-party dependency; the supplied Analyzer source checkout is not copied into this repository. **BirdNET inference is now reproducibly runnable through the separately pinned `birdnet==1.4.0` LiteRT environment**, even though the initial environment report predates that setup. The eight-file prototype audio batch is not bundled because its redistribution provenance and licensing were not established. Source-paper PDFs and duplicate institutional/report templates are also not redistributed here.

The included 150 recordings have Creative Commons Attribution-NonCommercial-ShareAlike 3.0/4.0 terms as recorded per row in the metadata. Preserve attribution and apply the relevant license terms when using or redistributing them. The source-code/document license was not specified in the supplied materials.

## Research status

The verified 150-file stage trace uses exact SHA-256 STRC, pinned cached BirdNET, an **acoustic** SNS score and fixed historical AFC weights. Two source-grouped synthetic-lineage STRC studies failed the predeclared near-duplicate safety/recall checks, so near-STRC is disabled. A deterministic five-sensor Python model produces synthetic event/queue accounting; it is not measured fog/network or Unity performance. There is no validated same-event cross-sensor dataset, ecological SNS ground truth, real fog hardware or measured network/energy result. See [`PAPER_AND_PUBLICATION.md`](PAPER_AND_PUBLICATION.md) and [`EXPERIMENT_PLAN.md`](EXPERIMENT_PLAN.md). Do not merge the separate 150-, 196-, 161-, 50-, and 8-file historical contexts with the later 225/250 curated or three field cohorts.
