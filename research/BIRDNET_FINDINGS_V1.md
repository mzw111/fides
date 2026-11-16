# Frozen BirdNET byte-budget study — verified exploratory results

**Later separate field validation:** `research/HSN_EXTERNAL_FINDINGS_V1.md` reports the frozen policy on 100 expert-annotated High Sierras FLAC soundscapes. Its 5% and 10% results are stronger than the curated-clip comparisons and, unlike them, show higher macro species-file retention. Keep its 21-species/FLAC denominator and annotations separate from the three OGG/metadata-primary-label cohorts below.

Completed 15–16 November 2026. The four model-based selection rules and nine
byte caps in `BIRDNET_PROTOCOL_V1.md` were committed before any local BirdNET
predictions or model-policy outcomes were inspected. The third collection's
metadata-only reservation rule was also frozen before those outcomes; its
30 × 10 feasibility failure and 25 × 10 revision are preserved separately.

## Question and method

Does selecting recordings to cover distinct **BirdNET-predicted labels** retain
more **independently supplied metadata primary species labels** at the same
original OGG byte cap than smallest-first, random, acoustic facility selection,
confidence-only and the historical FIDES-inspired confidence/novelty heuristic?
The policy never reads metadata labels. Whole recordings are indivisible.
Every policy sees the same candidate files and cap within a collection; actual
selected bytes and selected file counts are saved separately.

BirdNET acoustic 2.4 FP32 TFLite was run through `birdnet==1.4.0` and LiteRT,
with no geographic filter, zero emission threshold, top five scores per
three-second segment, no overlap, sigmoid sensitivity 1.0. The model SHA-256 is
`55f3e4055b1a13bfa9a2452731d0d34f6a02d6b775a334362665892794165e4c`.
The confidence/novelty rule is an explicitly named reconstruction, not a
reproduction of the 196-file notebook score. No STRC deduplication or network
simulation entered this study.

## Primary endpoint: distinct metadata labels retained

Each cell is `predicted-label coverage / smallest-first / FIDES-inspired`, out
of the collection's own metadata-label denominator. The three collections are
never pooled into one denominator.

| OGG byte cap | 150 files, 14 labels | 225 files, 8 labels | 250 files, 25 labels |
|---:|---:|---:|---:|
| 0% | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| 1% | 6 / 6 / 6 | 6 / 5 / 6 | 15 / 9 / 12 |
| 2% | 8 / 8 / 7 | 7 / 5 / 6 | 21 / 16 / 17 |
| 5% | 13 / 12 / 11 | 8 / 7 / 7 | 23 / 21 / 23 |
| 10% | 14 / 13 / 13 | 8 / 8 / 7 | 25 / 24 / 24 |
| 25% | 14 / 13 / 13 | 8 / 8 / 8 | 25 / 25 / 25 |
| 50% | 14 / 13 / 14 | 8 / 8 / 8 | 25 / 25 / 25 |
| 75% | 14 / 14 / 14 | 8 / 8 / 8 | 25 / 25 / 25 |
| 100% | 14 / 14 / 14 | 8 / 8 / 8 | 25 / 25 / 25 |

The predicted-label policy covers more metadata labels than smallest-first at
several low caps in all three collections, and never fewer at the nine fixed
caps. The strongest independent-author evaluation candidate is the 250-file
collection: at 1%, it retains 15/25 labels with 17 recordings versus 9/25 with
21 for smallest-first; at 5%, 23/25 with 44 recordings versus 21/25 with 68.
These are fixed-collection observations, not population confidence estimates.

On that 250-file collection, the policy's retained-label set is a strict
superset of smallest-first at 2%, 5% and 10% caps despite selecting fewer
recordings. At 5%, it adds *Alopochen aegyptiaca* and *Cossypha heuglini*
without losing any of the 21 labels retained by smallest-first. At 1%, it
retains seven labels missed by smallest-first and misses one that smallest-first
retains. These set comparisons come from saved per-species selection tables.

## Trade-off and negative findings

At 5%, the metadata-label coverage gain costs recording depth within each
species. Macro per-species recording retention is lower for predicted-label
coverage in every collection:

| Collection | Predicted-label coverage | Smallest-first | FIDES-inspired |
|---|---:|---:|---:|
| 150 / 14 | 0.1391 (20 files) | 0.2156 (29 files) | 0.1856 (25 files) |
| 225 / 8 | 0.1815 (30 files) | 0.2121 (47 files) | 0.1918 (42 files) |
| 250 / 25 | 0.1760 (44 files) | 0.2720 (68 files) | 0.2440 (61 files) |

Confidence-first without byte normalization performed poorly at tight caps.
The original acoustic facility policy and historical FIDES-inspired score do
not consistently beat smallest-first. Thus the evidence favors a narrow
**taxonomic breadth versus recording depth** trade-off for the new model-output
coverage policy. It does not establish overall FIDES superiority.

## Integrity and provenance

- 150 files: 14 labels, 32,626,231 original OGG bytes. Full SHA-256/metadata
  validation and 150/150 model scores. Model result verifier reconstructed all
  36 policy/cap runs and 5,400 selection rows.
- 225 files: 8 labels, 56,775,522 bytes; author strings and IDs disjoint from
  the 150-file collection. 225/225 model scores; 36 runs and 8,100 rows
  independently reconstructed.
- 250 files: 25 labels, 70,440,802 bytes; 250 unique normalized authors, with
  zero author or XC-ID overlap against the earlier two collections. All 250
  fully decode, uniquely join metadata and have distinct SHA-256 hashes;
  250/250 model scores; 36 runs and 9,000 rows independently reconstructed.
- Every model output has the source audio hash, saved top-five segment rows,
  model and label file hashes, exact inference parameters and package version.
  Every selection output has exact bytes, selected IDs, species counts and
  source/protocol hashes. Core output hashes and independent reconstruction
  records are in each `results/birdnet_budget_*_v1/` directory.
- A raw model top-label scientific-name string matches the metadata primary
  label in 109/150, 172/225 and 202/250 recordings. This is a diagnostic of
  model/metadata agreement only, **not** independent classifier accuracy.
- A fresh clean venv passed dependency checks and reproduced all 150 file-level
  scores, every saved segment prediction, selections and metrics byte-for-byte.
  Its resolved packages are pinned in `research/birdnet_clean_lock.txt` and
  clean-run outputs are saved. The 225 and 250 collections were not rerun in
  that clean venv.

## Publication boundary

The 150 and 225 collections were inspected during acoustic pilot development.
The 250 collection was reserved before model outcomes, but it is a
metadata-designed sample from the same BirdCLEF/Xeno-canto archive. BirdNET may
have trained on some Xeno-canto recordings, so this study cannot prove
classifier generalization or field-ecology benefit. Primary metadata labels
do not enumerate all audible species. Author disjointness does not establish
different recording sites or acoustic events. The random-seed band reflects
policy-order variability on fixed collections, not sampling uncertainty.

The defensible near-term paper direction is a reproducible evaluation of
byte-constrained, model-output diversity selection and its coverage/depth
trade-off. The policy uses an established facility-style objective; algorithmic
novelty and a complete deployed FIDES system are not established. Before a
strong field claim, test the frozen policy on a genuinely external, independently
annotated sensor/soundscape collection and report event-level recall and audio
transfer costs under a documented encoding/network model.

Source tables and figures: `results/birdnet_budget_150_v1/`,
`results/birdnet_budget_225_v1/`, `results/birdnet_budget_250_v1/`. The
earlier acoustic-only pilot results remain in their separate directories.
