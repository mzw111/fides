# Bird Soundscape Selection Under Upload Byte Budgets

Code and derived inputs for the conference paper *Bird Soundscape Selection Under Upload Byte Budgets: Species Retention Across Four Field Datasets*.

## Contents

- `paper/` — manuscript PDF, editable IEEEtran source and figure.
- `inputs/provenance.json` — source and snapshot hashes. The per-file snapshots are supplied separately by the authors, subject to source terms.
- `reproduce.py` — whole-file selection, 1,000 random orders per cap, weight sweep and 500 A2O subsamples.
- `results/` — metric summaries, weight results, 45,000 random-order outcomes and paired subsample gaps.
- `random_baseline.py` — exports the 1,000 seeded orders for each pool and cap.
- `plot_figure.py` — regenerates the A2O comparison figure from the summaries.

## Reproduce

Use Python 3.10–3.12. Obtain the authorized input snapshot archive from the authors and extract its `inputs/` folder into this directory. Then run:

```bash
python -m pip install -r requirements.txt
python reproduce.py --output reproduced_results
python verify.py reproduced_results
python random_baseline.py --output random_baseline.csv
python plot_figure.py --metrics reproduced_results/metrics.csv --output a2o_comparison.png
```

The selection experiment uses frozen derived inputs. It does not rerun BirdNET or decode audio. Expert labels are stored separately and are used for evaluation only. Full raw-audio preprocessing and model inference require the source recordings and BirdNET 2.4. The paper describes the feature extraction and score aggregation. The random percentile ranges describe variation in file order; the overlapping A2O subsamples measure sensitivity to the available recordings.

The per-file snapshots are excluded from Git. Share them only when the source terms permit it.

## Data and attribution

The source audio and per-file annotations are not redistributed here. Obtain them from the original releases and observe their terms. The A2O release credits the Australian Acoustic Observatory, Queensland University of Technology, and the Australian Research Council (LE170100033), and identifies CC BY 4.0 terms.

- High Sierras: [annotated soundscapes](https://doi.org/10.5281/zenodo.7525805).
- Central European Birds: [CEB release](https://zenodo.org/records/21821133).
- WABAD: [dataset release](https://doi.org/10.5281/zenodo.20513304) and [Ecology data paper](https://doi.org/10.1002/ecy.70317). The two WABAD pools share a source.
- Australian Acoustic Observatory: [annotated avian acoustics](https://doi.org/10.5281/zenodo.23108062).
- BirdNET: [Kahl et al., 2021](https://doi.org/10.1016/j.ecoinf.2021.101236). Model weights are not included.

The derived snapshots are provided for checking the selection results. Source labels retain their dataset-specific identifiers. See the paper for endpoint definitions and limitations.
