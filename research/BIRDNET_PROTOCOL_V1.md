# Frozen BirdNET score comparison specification

Prepared before any local BirdNET predictions or selection outcomes were observed.

Use official `birdnet` 1.4.0 with BirdNET acoustic 2.4 FP32 and LiteRT. Load the model from the official Zenodo record 15050749, preserve archive and extracted model hashes, run all validated files in each collection with one fixed configuration: one producer, one worker, batch size 1, no overlap, no geographic filtering, sigmoid sensitivity 1.0, detection threshold 0 and five highest scores per segment. Preserve every segment row. A file's confidence is the maximum emitted segment score, and its predicted primary label is the corresponding model label; this is a model output, never ground truth.

At the same original OGG byte caps (0, 1, 2, 5, 10, 25, 50, 75, 100 percent), compare:

1. Confidence-first: descending max file confidence, then filename.
2. Confidence per byte: descending max file confidence / original byte size, then filename.
3. Fixed predicted-species coverage: at each selection step, maximize the increment in sum over all model labels of the maximum segment score seen in selected files, divided by original bytes. Use all emitted top-five species scores, with no threshold other than the fixed zero emission threshold.
4. Historical FIDES-inspired heuristic: `(0.65 * max confidence + 0.35 * normalized acoustic novelty) / bytes`, where novelty is `1 - max_{other file} RBF_similarity`. Normalize novelty by corpus min-max; if the range is zero, set all values to zero. This is a reconstruction on new inputs, not a reproduction of the 196-file output.

Use fixed deterministic ties, reject any missing file score, and evaluate against metadata primary scientific names only after selections are fixed. Preserve zero/full budget checks, exact bytes, file counts, per-species recording retention and random variability as already specified in PROTOCOL_V1.md. Report the existing smallest-first, random and acoustic facility policy on the same candidate collections alongside model policies. Label spelling mappings between BirdNET and BirdCLEF must be reported explicitly; model label names do not serve as true labels.

The 150 and 225 collections were already inspected in the acoustic pilot. Model-policy development on them is exploratory. A later frozen evaluation must use additional independent recordings before claiming a general advantage. BirdNET may have trained on Xeno-canto; do not claim species-classifier generalization from these recordings. Do not select the most favorable budget, model version, or score aggregation after seeing results.
