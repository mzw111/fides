# FIDES

FIDES (Fog-Integrated Framework for Intelligent Data Reduction in EcoSwarm Intelligence) is a capstone research prototype for selecting ecoacoustic recordings under transmission-byte budgets.

## Start here

For a new Codex session, read these files in order:

1. [`AGENTS.md`](AGENTS.md)
2. [`FIDES_MASTER_HANDOVER.md`](FIDES_MASTER_HANDOVER.md)
3. [`CURRENT_STATUS.md`](CURRENT_STATUS.md)
4. [`ARCHITECTURE.md`](ARCHITECTURE.md), [`DATASET_AUDIT.md`](DATASET_AUDIT.md), [`RESULTS_AUDIT.md`](RESULTS_AUDIT.md), and [`EXPERIMENTS.md`](EXPERIMENTS.md)

The audit documents distinguish verified implementation from historical claims. Slide metrics are not validated results. The primary research question is a hypothesis about species-label retention under equal transmission-byte budgets.

## Reproduce dataset validation

The repository includes the 150-file OGG subset and its BirdCLEF metadata attribution rows. Create the minimal environment and regenerate the manifest:

```powershell
conda env create -f environment.yml
conda activate fides-dataset-validation
python validate_dataset.py --audio-dir dataset/audio --metadata-csv dataset/metadata/train_metadata.csv --output-dir .
```

This regenerates `dataset_manifest.csv` and `DATASET_VALIDATION_REPORT.md`. The originals are read-only inputs. See [`ENVIRONMENT_REPORT.md`](ENVIRONMENT_REPORT.md) for the current runtime audit and BirdNET limitations.

## Repository contents

- `notebooks/`: six original notebooks, copied without content edits.
- `dataset/audio/`: the 150-file local OGG subset.
- `dataset/metadata/train_metadata.csv`: supplied BirdCLEF metadata table; per-record license and source URL are included.
- `history/`: the latest supplied presentation and substantive Phase 1 report, retained as historical claims, not ground-truth results.
- Root Markdown audits and `FIDES_SIMULATION_PLAN.md`: persistent research context and implementation status.
- `dataset_manifest.csv`, `DATASET_VALIDATION_REPORT.md`, `ENVIRONMENT_REPORT.md`, `environment.yml`, `validate_dataset.py`: reproducible data/environment validation artifacts.

## Scope and items not bundled

`birdclef-2023.zip` is about 5.27 GB and is not stored in this repository. It is not needed to validate or start work on the 150-file study. It contains inputs for the separate historical 196-file runner; reproduce that run only after obtaining the BirdCLEF 2023 archive under its source terms. The 161-example slide benchmark has no identified 61-file selection or synthetic lineage.

BirdNET Analyzer is a third-party dependency; the supplied source checkout is not copied into this repository. Analyzer 2.4.0 was present locally, but this environment lacked TensorFlow and verified model weights, so BirdNET inference was not runnable. The eight-file prototype audio batch is not bundled because its redistribution provenance and licensing were not established. Source-paper PDFs and duplicate institutional/report templates are also not redistributed here.

The included 150 recordings have Creative Commons Attribution-NonCommercial-ShareAlike 3.0/4.0 terms as recorded per row in the metadata. Preserve attribution and apply the relevant license terms when using or redistributing them. The source-code/document license was not specified in the supplied materials.

## Research status

The current evidence supports a prototype, not a validated end-to-end FIDES deployment. There is no verified cross-sensor event-pair dataset or network/Unity implementation. See [`PAPER_AND_PUBLICATION.md`](PAPER_AND_PUBLICATION.md) and [`EXPERIMENT_PLAN.md`](EXPERIMENT_PLAN.md) before starting experiments. Do not merge the separate 150-, 196-, 161-, 50-, and 8-file evidence contexts.
