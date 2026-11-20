# Selecting Bird Soundscapes Under Byte Constraints: An Offline Evaluation of Predicted Label Coverage

**Working manuscript v2, 19 November 2026.** This draft describes verified saved experiments on three separate field collections. Author order, venue, formatting, disclosure statements, and final literature review remain open. No fog deployment or measured end-to-end FIDES result is claimed.

## Abstract

Passive acoustic monitoring creates more audio than constrained links may be able to transmit. We evaluate an offline file-selection question: under identical within-collection byte limits, how many expert-documented bird species remain represented when complete soundscapes are chosen using the diversity of pretrained BirdNET predictions? We freeze a greedy predicted-label coverage-gain-per-byte selector and compare it with confidence, size, acoustic, and randomized policies on three separately sourced field collections. High Sierras contains 100 FLACs and 21 named reference species; Central European Birds (CEB) contains 147 test FLACs and 58 valid reference species; two 2024 WABAD sites contain 60 equal-size WAVs and 33 documented species. At 5% original-file bytes, predicted-label coverage retained 12/21 High Sierras species versus 5/21 for smallest-first, and 29/58 CEB species versus 11/58 for smallest-first, although CEB confidence-first retained 31/58. On WABAD it retained 12/33, while an unlabeled acoustic facility policy retained 14/33 and confidence-first 11/33. At 10%, coverage retained 16/21 on High Sierras, 37/58 on CEB, and 16/33 on WABAD; acoustic facility retained 19/33 and confidence-first 18/33 on WABAD. Independent verifiers reconstructed all saved decisions. The performance ranking depends on collection and cap. The study contributes a reproducible, independent-label comparison of whole-file information retention at matched byte costs; it does not establish fog deployment, duplicate-event detection, or network performance.

## 1. Research question and contribution

**Question.** Given a fixed set of complete bird soundscapes and a cap on the bytes that can be uploaded, does selecting files for diversity of pretrained model outputs retain more independently documented species than simpler choices at the same cap?

The contribution is a reproducible **empirical comparison** of file-selection policies and information-retention endpoints under original-file byte costs, including a post-model-date, equal-cost two-site stress test. The predicted-label selector is a coverage-style greedy policy; we do not claim to have invented submodular optimization. The study differs from BirdNET-guided sample selection for **annotation/model fine-tuning** [Bernard et al., 2026](https://doi.org/10.1121/10.0043947): our budget is transmitted file bytes, and the endpoint is retained expert-documented species in complete soundscapes. Cost-constrained observation selection motivates the gain-per-cost form [Krause and Guestrin, 2007](https://las.inf.ethz.ch/files/krause07nectar.pdf). We do not import a theoretical approximation guarantee for this specific implementation.

## 2. Materials and methods

### 2.1. Data and reference labels

**High Sierras.** Use all 100 original complete FLACs from [Zenodo 7525805](https://zenodo.org/records/7525805). They total 1,419,134,791 original compressed bytes. The reference has 21 named bird species among 10,976 call annotations; 680 annotations are unidentified and do not count in named-species breadth. Every candidate file passed source/archive integrity, SHA-256, full decode and annotation joins. The six species found in only one file make low-cap results sensitive to individual choices. The frozen source treatment, including 63 rounded point-time annotations, is in `research/HSN_EXTERNAL_PROTOCOL_V1.md` and `research/HSN_REFERENCE_AUDIT.md`.

**Central European Birds (CEB).** Use all 147 original `test_soundscape` FLACs from [Zenodo 21821133, version 1.1](https://zenodo.org/records/21821133), totaling 493,367,331 original compressed bytes. The source CSV has 15,064 boxes: 15,046 marked `valid` and 18 zero-area boxes retained in the source audit but excluded from the frozen primary endpoint. The valid boxes document 58 scientific names and 1,018 species-file presences. The BirdNET label list exactly matches 55 of these 58 names; the all-58 result remains the primary endpoint. All 147 files passed hash, full decode, and reference joins, with zero excluded. See `research/CEB_EXTERNAL_PROTOCOL_V1.md` and `research/CEB_SOURCE_AUDIT.md`.

**WABAD 2024 sites.** The [WABAD v4 source](https://zenodo.org/records/20513304) records DEVA and PGF, both in New Caledonia, as its only two sites with `Recording date` equal to 2024. The frozen candidate rule includes every one of their 30 + 30 expert-annotated original WAVs, totaling 317,546,280 original bytes. All are 60-second, 44.1 kHz mono files of exactly 5,292,438 bytes each. The 1,243 valid source boxes document 33 distinct scientific names combined (19 DEVA; 26 PGF); site counts overlap and are not summed. Published ZIP and CSV MD5 checks, per-file SHA-256, full decode, annotation bounds and joins passed with zero excluded. The pinned BirdNET label list has an exact scientific-name string match for 18 of 33 source names. This is a vocabulary-string sensitivity measure, not a taxonomy adjudication. See `research/WABAD_2024_PROTOCOL_V1.md` and `research/WABAD_2024_SOURCE_AUDIT.md`.

These collections have different sources, durations, formats and denominators; results are reported separately. WABAD's original **WAV** bytes are not pooled with HSN/CEB original **FLAC** bytes. The 150-, 225- and 250-file curated OGG cohorts are supporting studies, not pooled with the field soundscapes. The historical 161-item STRC slide claim is a distinct unreproduced workload and is not part of this manuscript's main evaluation.

### 2.2. Model inference and file profiles

The frozen inference uses the official BirdNET acoustic model 2.4 FP32 through `birdnet==1.4.0` and LiteRT. BirdNET is an established avian sound classifier [Kahl et al., 2021](https://doi.org/10.1016/j.ecoinf.2021.101236). Every collection used no geographic filter, detection threshold zero, top five labels per nonoverlapping three-second segment, and sigmoid sensitivity 1.0. The extracted model SHA-256 is `55f3e4055b1a13bfa9a2452731d0d34f6a02d6b775a334362665892794165e4c`. For each file and BirdNET label, retain the maximum emitted segment score as its model-output profile. This score is a selection signal, not an expert label or calibrated ecological value. Full model/cache provenance is saved with each score collection. The WABAD candidate and policy protocol was committed before its audio was downloaded or scored.

### 2.3. Selection objective and matched baselines

Let `p(i,l)` denote file `i`'s maximum BirdNET score for predicted label `l`, and let `b(i)` be the original file size in bytes (FLAC for HSN/CEB; WAV for WABAD). For a selected set `S`, define model-output coverage as `F(S) = sum_l max_{i in S} p(i,l)`, with zero for an empty set. Starting with no files, repeatedly add the **feasible** file maximizing `[F(S ∪ {i}) - F(S)] / b(i)`; stop when no whole remaining file fits. The candidate set, model profiles and cap are fixed before reference labels are read. Code: `research/birdnet_budget_compare.py` (`select_model`) as reused by all three field evaluators.

Within each collection, compare the frozen selector with confidence-first, confidence per byte, a fixed FIDES-inspired confidence-plus-acoustic-novelty per byte heuristic, 64-dimensional log-mel acoustic facility per byte, smallest-first, alphabetical filename order, and random order over 100 fixed seeds. Include full transmission at the 100% cap. Each policy receives the same integer cap at 0, 1, 2, 5, 10, 25, 50, 75 and 100% of that collection's summed original-file sizes. Report both cap and **actual selected bytes**. No policy parameter was changed after inspecting any field result. WABAD additionally reports the predeclared DEVA and PGF site pools with their own byte and species denominators. Because all WABAD files have the same byte cost, its smallest-first rule resolves ties by filename; the separate random-order baseline probes that arbitrary tie dependence.

### 2.4. Outcomes and verification

The primary endpoint is the number of named expert-documented species present in at least one selected complete file, divided by all named species in that collection (21 High Sierras; 58 CEB; 33 WABAD). It measures retained documented species breadth, not biological absence, classifier correctness, or within-file detection recall. Secondary endpoints are selected files and bytes, unused cap, species-file presences, species-window presences, and macro per-species retention. Random-seed bands describe variation of randomized ordering on these exact candidate files, not confidence intervals for new sites. The CEB 55-name and WABAD 18-name exact-vocabulary views are secondary string-match sensitivity results. CEB's exact label-aware maximum-coverage solver provides an **evaluation ceiling**, never an operational baseline; it is forbidden to the deployable selector.

Independent verifiers reconstructed all 963 policy/seed/cap runs for each of HSN and CEB from saved selected-file rows and reference annotations. The High Sierras verifier checked 96,300 file-selection rows and 20,223 per-species rows; CEB checked 141,561 and 55,854. WABAD's verifier checked 963 runs in each of its combined and two separate site pools, or 2,889 runs and 115,560 file-selection rows. All three `verification.json` files report `passed`. The result tables and source hashes reside in `results/hsn_external_v1/`, `results/ceb_external_v1/`, and `results/wabad2024_external_v1/`.

## 3. Results

| Collection and cap | Predicted-label coverage / byte | Smallest-first | Confidence-first | Acoustic facility | Random mean (100 seeds) |
|---|---:|---:|---:|---:|---:|
| High Sierras, 5% FLAC bytes; 21 species | **12/21** | 5/21 | 8/21 | 8/21 | 8.24/21 |
| High Sierras, 10% FLAC bytes; 21 species | **16/21** | 6/21 | 11/21 | 12/21 | 10.98/21 |
| CEB, 5% FLAC bytes; 58 species | 29/58 | 11/58 | **31/58** | 23/58 | 22.56/58 |
| CEB, 10% FLAC bytes; 58 species | **37/58** | 25/58 | 35/58 | 26/58 | 29.46/58 |
| WABAD 2024, 5% WAV bytes; 33 species | 12/33 | 6/33* | 11/33 | **14/33** | 10.88/33 |
| WABAD 2024, 10% WAV bytes; 33 species | 16/33 | 13/33* | 18/33 | **19/33** | 16.57/33 |

*WABAD WAV costs are identical; smallest-first ties by filename, which groups sites. Its random-order baseline is a more informative tie sensitivity comparison.

At 5% on High Sierras, the coverage policy selected five complete FLACs totaling 70,275,187 bytes under a 70,956,739-byte cap. It retained seven more named species than smallest-first, which selected six files totaling 69,181,771 bytes. At 10%, it retained 16 versus 6 species. Full verified results: `research/HSN_EXTERNAL_FINDINGS_V1.md`; figure: `results/hsn_external_v1/hsn_budget_low.png`.

At 5% on CEB, the coverage policy selected seven complete FLACs totaling 22,958,763 bytes under a 24,668,366-byte cap. It exceeded smallest-first by 18 named species but trailed confidence-first by two. At 10%, it selected 15 files totaling 48,301,211 bytes and retained 37/58 species versus 35/58 confidence-first and 25/58 smallest-first. At 25%, confidence-first retained 46/58 and coverage 43/58; at 50%, confidence-first retained 51/58 and coverage 47/58, while confidence-per-byte and the FIDES-inspired heuristic each retained 53/58. Thus the coverage policy is not generally best as bytes increase. Full verified results: `research/CEB_EXTERNAL_FINDINGS_V1.md`; figures: `results/ceb_external_v1/ceb_budget_low.png` and `ceb_budget_full.png`.

At 5% on WABAD, all policies could select exactly three 5,292,438-byte WAVs, using 15,877,314 bytes. Acoustic facility retained 14/33 documented species, coverage 12/33, confidence-first 11/33, and the 100-order random mean 10.88/33. At 10%, six selected WAVs used 31,754,628 bytes; acoustic facility retained 19/33, confidence-first 18/33, coverage 16/33, and the random mean 16.57/33. At 5%, 38/100 random orders matched or exceeded coverage; at 10%, 64/100 did. In the separate site analyses, DEVA's 10% result was 9/19 for coverage versus 10/19 confidence and 13/19 acoustic; PGF's was 11/26 for coverage and confidence versus 9/26 acoustic. These site differences caution against treating the pooled ranking as universal. Full verified results: `research/WABAD_2024_FINDINGS_V1.md`; figures: `results/wabad2024_external_v1/wabad_budget_low.png` and `wabad_budget_full.png`.

Every WABAD candidate WAV has the same size, so the deterministic smallest-first policy is exactly alphabetical filename order. Because filenames cluster by site, at the combined 50% cap it chooses all 30 DEVA WAVs and no PGF WAVs. Its 19/33 count at that cap reflects this tie rule and must not be used alone as evidence that the learned selector is superior. The random baseline and within-site comparisons are more informative controls for WABAD.

On CEB, an exact selector given the expert labels could retain 43/58 at 5% and 52/58 at 10%. This oracle uses information unavailable to an actual fog selector. It shows remaining headroom without validating any deployable policy (`results/ceb_oracle_v1/oracle.csv`).

Across the 100 prespecified random file orders, the counts that **matched or exceeded** predicted-label coverage were 5/100 and 2/100 on High Sierras at 5% and 10%, respectively, and 7/100 and 1/100 on CEB. These are descriptive comparisons with randomized ordering on the same fixed files; they are not p-values or evidence of performance on new sites. They come directly from each collection's saved `metrics.csv`.

Supporting curated OGG results have different labels and file structure: at 5% original OGG bytes, the 150/14 cohort retained 13/14 metadata primary labels under predicted-label coverage versus 12/14 smallest-first; the 225/8 cohort retained 8/8 versus 7/8; the reserved 250/25 cohort retained 23/25 versus 21/25. The coverage policy had **lower macro per-species recording retention** than smallest-first in each curated cohort. These are separate exploratory/supporting results, not field-species counts or evidence of model generalization (`research/BIRDNET_FINDINGS_V1.md`).

## 4. Discussion

Predicted-label coverage can preserve more expert-documented species breadth than smallest-first at tight byte caps in High Sierras and CEB, but its advantage against confidence-first is conditional. CEB confidence-first is better at 5% and several higher caps, while coverage is better at 10%. On the post-model-date WABAD sites, coverage is below the acoustic baseline at 5–10% and below confidence-first at 10%; 64 of 100 random orders match or exceed coverage at 10%. The equal-WAV-cost comparison makes this disagreement a ranking difference rather than a byte-use or file-count difference. The selected files' actual byte use and their documented species-file/window presences must accompany headline species counts; otherwise a nominal percentage cap can hide unused budget and within-species depth.

The pinned BirdNET scientific-name list exactly matches 21/21 High Sierras, 55/58 CEB, and only 18/33 WABAD reference names. This exact-string discrepancy may contribute to the WABAD proxy's weaker ranking, but taxonomy synonyms and model behavior have not been adjudicated. It is not evidence that the 15 unmatched source names are biologically absent from the model. WABAD's acoustic facility policy retained 14 total species at 5% while only 6 of the 18 exact-name matches were among them; predicted-label coverage retained 12 total and 8 exact-name matches. This is a descriptive signal of the different selections, not a causal explanation.

The paper's narrow conclusion is **conditional, offline information retention from complete files**. Selection required every candidate audio and BirdNET output to be available before upload. A real fog gateway may face streaming arrival, limited RAM/compute, intermittent connectivity and time deadlines, none of which these offline experiments model. No latency, energy, packet overhead, delivery or 50-node measurements are available. The original FIDES STRC and SNS components have no independent event-duplicate or biological-novelty validation, so this paper does not claim the complete STRC–BirdNET–SNS–AFC pipeline outperforms baselines.

BirdNET training overlap cannot be ruled out for High Sierras or CEB; the High Sierras collection has appeared in earlier BirdCLEF/Kaggle test material. The [official BirdNET documentation](https://github.com/birdnet-team/birdnet/blob/main/docs/models.rst) dates acoustic model 2.4 to June 2023, while WABAD source metadata dates DEVA and PGF recordings to 2024. This gives a temporal separation argument, though no public item-level model-training manifest proves nonoverlap; see `research/BIRDNET_TRAINING_OVERLAP_AUDIT_V1.md`. Reference boxes document recognizable calls but are not exhaustive evidence of all species present. HSN lacks usable site identities in the supplied file/annotation tables; CEB paths and coordinates are anonymized. WABAD has only two sites in one region, so it does not support a broad geographic transfer claim. The collections and reference schemes are too different for a pooled denominator. The 100 random seeds vary only ordering of these fixed files, not the population of future sites.

## 5. Conclusion

Under equal within-collection original-file byte caps, a frozen predicted-label coverage policy retained more documented bird-species breadth than smallest-first at selected tight caps in High Sierras and CEB. Its ranking did not consistently carry to the 2024 WABAD sites, where acoustic facility and confidence-first were stronger at important low caps. The contribution is a reproducible comparison that identifies conditional policy performance and a vocabulary/tie-rule failure mode, not a universally superior selector. Deployed fog-system performance and generalization beyond the evaluated sites remain unestablished.

## Figures and evidence to include

1. High Sierras low-cap curve: `results/hsn_external_v1/hsn_budget_low.png` and its SVG source.
2. CEB low-cap curve: `results/ceb_external_v1/ceb_budget_low.png` and its SVG source; generated only from frozen `metrics.csv` by `research/render_ceb_paper_figure.py`.
3. WABAD combined and two-site low-cap curves: `results/wabad2024_external_v1/wabad_budget_low.png` and SVG source; full-cap counterpart as supplement.
4. `paper/ALL_CAP_RESULTS_V1.md`: generated all-nine-cap tables for HSN, CEB, WABAD combined, DEVA and PGF, with the full saved CSVs as the row-level supplement; includes CEB 25–75% losses and source-to-figure map.
5. Dataset/provenance table showing each collection's file count, recording year where known, original encoding and byte total, annotation policy, species denominator, and exact-name model-vocabulary overlap.
6. Secondary species-file and species-window retention curves/tables from the saved per-species outputs.

## Submission tasks still open

- Confirm authors, affiliations, contributions, data/code availability statement, licensing language, and target venue with the project team and supervisor.
- Expand and verify related work from original papers. The citations above are directly checked primary sources but are not a complete literature review.
- Format the manuscript and figures to the selected venue; check word limits and citation style after choosing it.
- Incorporate the checked model-training-overlap audit and describe unresolved item-level overlap transparently.
- Generate final supplementary full curves and source-to-figure table; cleanly reproduce the field score/selection artifacts in a fresh environment if compute time allows.
- Review the negative/mixed WABAD replication with the project team before choosing the exact conference claim; no broad generalization claim follows from two sites in one region.

## Evidence pointers

- Frozen protocols: `research/HSN_EXTERNAL_PROTOCOL_V1.md`, `research/CEB_EXTERNAL_PROTOCOL_V1.md`, `research/WABAD_2024_PROTOCOL_V1.md`, and the common `research/BIRDNET_PROTOCOL_V1.md`.
- Source audits: `research/HSN_REFERENCE_AUDIT.md`, `research/CEB_SOURCE_AUDIT.md`, and `research/WABAD_2024_SOURCE_AUDIT.md`.
- Primary tables: `results/hsn_external_v1/metrics.csv`, `results/ceb_external_v1/metrics.csv`, and `results/wabad2024_external_v1/metrics.csv`, with matching `selections.csv` and `per_species.csv`.
- Independent verification: all three field folders' `verification.json`.
- Historical discrepancy register: `RESULTS_AUDIT.md`.

## Checked primary references for this draft

- Kahl, S., Wood, C. M., Eibl, M., and Klinck, H. (2021). BirdNET: A deep learning solution for avian diversity monitoring. *Ecological Informatics*, 61, 101236. [DOI](https://doi.org/10.1016/j.ecoinf.2021.101236).
- Bernard, C., McEwen, B., Cretois, B., Glotin, H., Stowell, D., and Marxer, R. (2026). Data-driven sampling strategies for fine-tuning bird detection models. *The Journal of the Acoustical Society of America*, 159(6), 4891–4903. [DOI](https://doi.org/10.1121/10.0043947). Its endpoint is fine-tuning performance under an annotation sample budget, distinct from this paper's transmission-byte endpoint.
- Krause, A., and Guestrin, C. (2007). Near-optimal observation selection using submodular functions. [Author-hosted paper](https://las.inf.ethz.ch/files/krause07nectar.pdf). Cited for the general cost-constrained selection setting, not an approximation guarantee for our implementation.
- [High Sierras source dataset, Zenodo 7525805](https://zenodo.org/records/7525805), [CEB source dataset, Zenodo 21821133, version 1.1](https://zenodo.org/records/21821133), and [WABAD v4, Zenodo 20513304](https://zenodo.org/records/20513304). Final reference style and complete creator lists remain to be formatted for the target venue.
