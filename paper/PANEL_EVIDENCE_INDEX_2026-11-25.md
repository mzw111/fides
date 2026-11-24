# FIDES panel evidence index

This is the separate result and citation sheet for the 21-slide panel deck. All paths are relative to the repository root. A result number should be cited with its **pool, cap, denominator, policy, actual bytes when relevant, and verification status**. The original presentation is a historical source, not a verified result file.

## Open these first

| Purpose | File | Status |
|---|---|---|
| Panel-friendly interactive output | `results/mentor_review_2026-11-25/FIDES_FIVE_POOL_PAPER_RESULTS.html` | Saved presentation of the verified result tables. |
| Separate slide-number CSV | `results/panel_review_2026-11-25/PANEL_RESULTS_5_AND_10_PERCENT.csv` | 50 rows: five main policies × two caps × five pools; every row includes the originating verified metrics file and run ID. `provenance.json` hashes all six input metric tables and the export. Regenerate with `python research/export_panel_result_extract_v1.py`. |
| Re-runnable notebook | `notebooks/FIDES_FIVE_POOL_PAPER_RESULTS_2026-11-25.ipynb` | Four cells executed; `results/mentor_review_2026-11-25/verification.json` says `passed`. |
| Five-pool figure | `paper/figures/fides_five_field_curves_v1.png` and `.svg` | Generated from saved tables; provenance file alongside figure. |
| Full paper narrative | `paper/MANUSCRIPT_DRAFT_V5_FIDES_A2O.md` | Draft, not accepted publication. |
| Architecture and pivot | `paper/FIDES_ARCHITECTURE_PIVOT_AND_TITLE_V1.md` | Scope and design explanation. |

## Primary numeric files

| Pool | Expert denominator / original files / bytes | Metric table and verifier | Detailed findings |
|---|---|---|---|
| High Sierras | 21 species / 100 FLAC / 1,419,134,791 B | `results/fides_strc_afc_fusion_v1/metrics.csv` for exploratory hybrid; `results/hsn_external_v1/metrics.csv` and `verification.json` for earlier policies | `research/FIDES_STRC_AFC_FUSION_EXPLORATORY_FINDINGS_V1.md`; `research/HSN_EXTERNAL_FINDINGS_V1.md` |
| Central European Birds test | 58 species / 147 FLAC / 493,367,331 B | `results/fides_strc_afc_fusion_v1/metrics.csv` for exploratory hybrid; `results/ceb_external_v1/metrics.csv` and `verification.json` for earlier policies | `research/FIDES_STRC_AFC_FUSION_EXPLORATORY_FINDINGS_V1.md`; `research/CEB_EXTERNAL_FINDINGS_V1.md` |
| WABAD 2024 | 33 species / 60 WAV / 317,546,280 B | `results/fides_strc_afc_fusion_v1/metrics.csv` for exploratory hybrid; `results/wabad2024_external_v1/metrics.csv` and `verification.json` for earlier policies | `research/FIDES_STRC_AFC_FUSION_EXPLORATORY_FINDINGS_V1.md`; `research/WABAD_2024_FINDINGS_V1.md` |
| WABAD new sites | 60 species / 180 WAV / 921,814,236 B | `results/wabad2023_fusion_v1/metrics.csv`; `verification.json` | `research/WABAD_2023_FUSION_FINDINGS_V1.md` |
| A2O Australia | 157 species / 156 FLAC / 972,609,810 B | `results/a2o_fusion_v1/metrics.csv`; `selections.csv.gz`; `verification.json` | `research/A2O_INDEPENDENT_FINDINGS_V1.md` |

The A2O verifier reports `passed`, 981 policy runs, 153,036 selection decisions, 154,017 per-species rows and 156 audio hashes verified. The presenter notebook verifier reports `passed` and records the notebook, figure, builder and verifier hashes. Earlier pool verifiers and source audits are stored in their own result and research directories. The first three hybrid rows were inspected-data **exploratory** replay; WABAD new-site and A2O rules were fixed before their respective selection outcomes. The two WABAD pools are one released source, not two independent sources.

## Direct result table for the talk

Retained **expert-documented species**, in each pool's own denominator. All rows use the same within-pool original-byte cap. These counts come from the saved results above, not from literature papers.

| Pool | Cap | Hybrid AFC | Predicted coverage | Acoustic facility | Confidence first | Smallest first |
|---|---:|---:|---:|---:|---:|---:|
| High Sierras, of 21 | 5% | 16 | 12 | 8 | 8 | 5 |
| High Sierras, of 21 | 10% | 17 | 16 | 12 | 11 | 6 |
| CEB, of 58 | 5% | 31 | 29 | 23 | 31 | 11 |
| CEB, of 58 | 10% | 38 | 37 | 26 | 35 | 25 |
| WABAD 2024, of 33 | 5% | 11 | 12 | 14 | 11 | 6 |
| WABAD 2024, of 33 | 10% | 16 | 16 | 19 | 18 | 13 |
| WABAD new sites, of 60 | 5% | 24 | 25 | 19 | 21 | 11 |
| WABAD new sites, of 60 | 10% | 32 | 33 | 27 | 27 | 15 |
| A2O, of 157 | 5% | 62 | 64 | 49 | 39 | 11 |
| A2O, of 157 | 10% | 83 | 75 | 72 | 73 | 14 |

For A2O, 5% cap = 48,630,490 B: hybrid uses 48,565,874 B and predicted coverage uses 47,647,207 B. The 10% cap = 97,260,981 B: hybrid uses 97,042,930 B and predicted coverage uses 97,034,769 B. The old confidence/SNS AFC retains 12/157 at 5% and 19/157 at 10%; site-proportional AFC retains 7/157 at 5% and uses only 25,595,123 B of the 48,630,490 B allowance. Full nine-cap results, random seeds and actual bytes are in `results/a2o_fusion_v1/metrics.csv` and `all_cap_summary.json`.

## Dataset citations and what they support

| Citation | Supports | Does not by itself support |
|---|---|---|
| [High Sierras release, Zenodo 7525805](https://zenodo.org/records/7525805) | Source recordings and annotation provenance | Our selection outcomes or network savings |
| [Central European Birds release, Zenodo 21821133](https://zenodo.org/records/21821133) | Test soundscapes and annotations | Our audited 58-species denominator without the documented box filter |
| [WABAD v4, Zenodo 20513304](https://zenodo.org/records/20513304) | Both WABAD site cohorts and source annotation files | Treating those cohorts as two independently released datasets |
| [A2O release, Zenodo 23108062](https://zenodo.org/records/23108062) | Separate Australian source release | Our audited complete-ZIP 156-file/157-positive-species endpoint without the source audit |

The source pages may use broader or approximate counts. Cite FIDES source audits for exact included denominators and exclusions. In particular, A2O's complete ZIP yields 156 files and 157 positive expert scientific names; the source page describes broader approximate figures. CEB's 18 zero-area boxes are excluded from the 58-species primary endpoint. See `research/A2O_SOURCE_AUDIT_V1.md` and the v5 manuscript.

## Method citations and exact claim boundaries

| Citation | Appropriate claim in the talk | Inappropriate claim |
|---|---|---|
| [Kahl et al. (2021), BirdNET](https://doi.org/10.1016/j.ecoinf.2021.101236) | A pretrained bird-audio classifier can provide candidate labels and scores. | BirdNET scores are expert truth, or BirdNET caused our species-retention result. |
| [Krause & Guestrin (2007)](https://las.inf.ethz.ch/files/krause07nectar.pdf) | Cost-aware selection / diminishing-return observation value motivates marginal benefit per byte. | Their paper proves our exact greedy implementation optimal. |
| [Lin & Bilmes (2011)](https://aclanthology.org/P11-1052/) | Combining coverage and representativeness has precedent in summarization. | They supply our 0.5/0.5 weight or our field outcomes. |
| [Carbonell & Goldstein (1998)](https://www.cs.cmu.edu/~jgc/publication/MMR_DiversityBased_Reranking_SIGIR_1998.pdf) | Relevance–diversity ranking is a conceptual predecessor to the older AFC. | They prescribe 0.65 confidence + 0.35 SNS. |
| [Höchst et al. (2022), Bird@Edge](https://jonashoechst.de/assets/papers/hoechst2022birdedge.pdf) | Bird recognition at the edge has prior systems work. | FIDES outperformed Bird@Edge; no matched data/endpoints were tested. |
| [Bernard et al. (2026)](https://doi.org/10.1121/10.0043947) | BirdNET-guided annotation sampling is related but budgets expert review rather than original audio upload. | Its reported outcomes are directly comparable to our byte-budget species retention. |
| [AVISNet](https://doi.org/10.1371/journal.pone.0360378) | Another embedded/field bird-detection direction. | A head-to-head FIDES performance comparison. |

Use `research/FIDES_FUSION_MATHEMATICAL_NOTE_V1.md` for the exact `C(S)`, `A(S)`, `H(S)` definitions and proof that the normalized coverage terms are monotone submodular. It expressly does **not** claim an approximation guarantee for our density-greedy knapsack implementation.

## STRC and SNS evidence for backup slides

| Stage | Files and measured finding | Limit |
|---|---|---|
| Near-duplicate STRC held-out proxy test | `research/STRC_EXTERNAL_225_FINDINGS_V1.md`; `results/strc_external_225_v1/verification.json`. Threshold trained on 150 originals, then tested on 225 disjoint originals: exact copies 225/225; mild variants 41/225; stronger variants 9/225; distinct-ID within-test false flags 5/225, exceeding the prespecified 1% proxy-safety criterion. | Constructed variants and distinct recording IDs are not expert-verified same-event/different-event sensor labels. This rule is disabled for field deletion. |
| Exact-copy field STRC | `results/fides_strc_afc_fusion_v1/verification.json`, `results/wabad2023_fusion_v1/verification.json`, `results/a2o_fusion_v1/verification.json` and the source manifests. All five original field pools have zero within-pool exact SHA-256 repeats. | The byte cap, not STRC, causes the large measured selection reduction. |
| Descriptive SNS on 150 OGG files | `research/SNS_AFC_REVIEW_RESULTS_V1.md`; `results/sns_150_descriptive_v1/`. Median raw novelty 0.0841, median scaled 0.2591, 90th percentile scaled 0.4967. | No independent biological novelty/rarity labels; scores are relative to this pool. |
| Historical confidence + SNS AFC | `results/fides_integrated_150_v1/metrics.csv` and `verification.json`; old rule retains 11/14 metadata species at 5%, versus 12/14 smallest-first and 13/14 predicted coverage. A2O separate-source old-AFC results are in `results/a2o_fusion_v1/metrics.csv`: 12/157 at 5%, 19/157 at 10%. | Do not merge the 150 OGG and 156 A2O FLAC denominators. The 0.65/0.35 weight is a historical heuristic, not a literature-derived optimum. |

## Historical claims to keep separate

The original 161-example slide benchmark (61 original, 25 exact, 75 near), 61→56 STRC result, 41/14/1 BirdNET triage and 43-of-56 AFC upload are **unreproduced** from a matching manifest and result trail. The 150-file local OGG study, 196-file historical runner, 50-file embedding experiment and 8-file prototype are distinct data contexts. None is merged with the five field pools above. `RESULTS_AUDIT.md` and `FIDES_MASTER_HANDOVER.md` document these distinctions.
