# Next validation gate: annotated field soundscapes

**Status update, 16 November 2026:** The immediate external field-data gate was completed using the open, expert-annotated [High Sierras Zenodo collection](https://zenodo.org/records/7525805), because it could be acquired and validated in this account without competition credentials. The pre-outcome design, full 100-file manifest, pinned model run and independently verified comparison are in `research/HSN_EXTERNAL_PROTOCOL_V1.md` and `research/HSN_EXTERNAL_FINDINGS_V1.md`. This earlier BirdCLEF+ 2026 access plan remains a candidate **second** field collection and a record of the decision process; statements below about having no external audio were true when this plan was prepared and are no longer current.

Prepared 16 November 2026 after the three curated BirdCLEF 2023 collections were
fully evaluated. This is a **plan**, not an experiment or result. No external
audio or labels were downloaded in this step.

## Source and access status

The [official BirdCLEF+ 2026 data page](https://www.kaggle.com/competitions/birdclef-2026/data)
describes `train_soundscapes/` and expert annotations in
`train_soundscapes_labels.csv`. Its labels identify species codes in five-second
windows; the source also provides `taxonomy.csv` with class information.
This is a stronger external target than another Xeno-canto focal-clip subset:
soundscapes contain background acoustics and expert window annotations. This
would still be a convenience benchmark, not a deployed FIDES sensor network.

The current workspace has one unlabeled BirdCLEF 2023 example soundscape and
no BirdCLEF+ 2026 label CSV/audio. This account has no Kaggle CLI package or
configured Kaggle credential in the checked standard locations. Competition
access may require accepting its data terms. Do not fabricate labels, use a
third-party pseudo-label file as ground truth, or call the one supplied unlabeled
soundscape an evaluation set.

## Frozen design to prepare before seeing external outcomes

1. Acquire the official annotated CSV, taxonomy and **only the referenced
   soundscape OGG files** under their access/licensing rules. Pin dataset
   revision/date, archive and file hashes, terms and exact annotation count.
   Audit duplicate rows, missing intervals, contradictory labels, file joins,
   whether every interval of each included recording was annotated, and all
   decode failures. Keep all failures visible.
2. Map BirdNET's scientific-name outputs to `taxonomy.csv` bird species codes
   using an explicit, reviewed mapping. BirdNET 2.4 is a bird classifier;
   non-bird classes must be reported separately and excluded from the
   bird-only primary endpoint, never silently treated as negatives.
3. Treat a complete original OGG soundscape as the indivisible transmission
   item and its actual compressed file bytes as cost. Define each item's
   reference labels as the union of expert-labeled bird presences in its
   annotated windows, **only if interval completeness is verified**. If labels
   cover partial files, either constrain evaluation to fully annotated files
   or freeze a separately encoded five-second-item protocol with measured new
   byte costs; do not mix those with whole-file results.
4. Freeze cohort membership, model version, configuration and policy code
   before looking at retention outcomes. Reuse the current predicted-label
   coverage policy unchanged and compare it with random (100 fixed seeds),
   smallest-first, confidence-first, confidence/byte, acoustic facility/byte,
   FIDES-inspired confidence/novelty/byte and full transmission at the same
   nine percentage caps. Record actual bytes, selected items and label union.
5. Primary endpoint: fraction and count of expert-annotated bird species
   present in at least one selected soundscape; secondary: retained annotated
   five-second bird-positive windows and per-species window retention. Report
   outcomes by site when sample sizes permit. Do not infer unannotated absences.
6. Reconstruct all metrics independently from saved selections and annotation
   rows. Keep any loss to size-aware baselines and the recording-depth trade-off.
   Do not tune weights or choose a favorable cap on this external collection.

## Stop conditions

- If the official files or terms are inaccessible, stop the field experiment
  and keep the paper claim limited to the three curated collections.
- If label coverage of each candidate file cannot be established, do not use
  file-level label retention as a ground-truth endpoint.
- If scientific-name/code mapping is ambiguous or BirdNET does not cover enough
  bird classes, report the overlap and stop any broad biodiversity claim.
- If the fixed policy loses to smallest-first on the external bird-label
  endpoint, retain that negative result and frame the paper as a controlled
  transfer/limitation study.

## Urgent 24-hour order

1. Freeze the verified three-collection outputs and complete manuscript
   methods/results tables directly from their saved CSVs and figures.
2. Audit official external-data access and annotation completeness. The first
   useful output is a hash-verified manifest and label-coverage report; do not
   run selection before that gate passes.
3. If the gate passes, freeze the exact external cohort and execute the
   unchanged model/baseline comparison with independent result reconstruction.
4. Write the paper around the observed coverage-versus-depth trade-off and
   external outcome. Keep STRC, cross-sensor redundancy and Unity/network
   simulation as separate future work unless independently validated.
