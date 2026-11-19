# Selecting Bird Soundscapes Under Byte Constraints: An Offline Evaluation of Predicted Label Coverage

**Working manuscript, 19 November 2026.** This draft describes verified saved experiments. Author order, venue, formatting, disclosure statements, and final literature review remain open. No fog deployment or end-to-end FIDES result is claimed.

## Abstract

Passive acoustic monitoring creates more audio than constrained links may be able to transmit. We evaluate an offline file-selection question: under identical compressed-audio byte limits, how many expert-documented bird species remain represented when complete soundscapes are chosen using the diversity of pretrained BirdNET predictions? We freeze a greedy predicted-label coverage-gain-per-byte selector and compare it with confidence, size, acoustic, and randomized policies on two separately sourced annotated field collections. The High Sierras collection contains 100 FLAC soundscapes and 21 named reference species; Central European Birds (CEB) contains 147 test FLACs and 58 valid reference species. At a 5% original-FLAC byte cap, the coverage selector retained 12/21 High Sierras species versus 5/21 for smallest-first. On CEB it retained 29/58 versus 11/58 for smallest-first, while confidence-first retained 31/58. At a 10% cap, coverage retained 16/21 versus 6/21 smallest-first on High Sierras and 37/58 versus 25/58 smallest-first and 35/58 confidence-first on CEB. All selections used the same candidate files and byte caps within each collection; independent verifiers reconstructed every saved run and selection metric. Results are budget- and collection-dependent. These fixed offline evaluations support the study of information retention under constrained upload, without establishing new-site model generalization, fog execution, duplicate-event detection, or network performance.

## 1. Research question and contribution

**Question.** Given a fixed set of complete bird soundscapes and a cap on the bytes that can be uploaded, does selecting files for diversity of pretrained model outputs retain more independently documented species than simpler choices at the same cap?

The contribution is a reproducible **empirical comparison** of file-selection policies and information-retention endpoints under actual compressed-file byte costs. The predicted-label selector is a coverage-style greedy policy; we do not claim to have invented submodular optimization. The study differs from BirdNET-guided sample selection for **annotation/model fine-tuning** [Bernard et al., 2026](https://doi.org/10.1121/10.0043947): our budget is transmitted file bytes, and the endpoint is retained expert-documented species in complete soundscapes. Cost-constrained observation selection motivates the gain-per-cost form [Krause and Guestrin, 2007](https://las.inf.ethz.ch/files/krause07nectar.pdf). We do not import a theoretical approximation guarantee for this specific implementation.

## 2. Materials and methods

### 2.1. Data and reference labels

**High Sierras.** Use all 100 original complete FLACs from [Zenodo 7525805](https://zenodo.org/records/7525805). They total 1,419,134,791 original compressed bytes. The reference has 21 named bird species among 10,976 call annotations; 680 annotations are unidentified and do not count in named-species breadth. Every candidate file passed source/archive integrity, SHA-256, full decode and annotation joins. The six species found in only one file make low-cap results sensitive to individual choices. The frozen source treatment, including 63 rounded point-time annotations, is in `research/HSN_EXTERNAL_PROTOCOL_V1.md` and `research/HSN_REFERENCE_AUDIT.md`.

**Central European Birds (CEB).** Use all 147 original `test_soundscape` FLACs from [Zenodo 21821133, version 1.1](https://zenodo.org/records/21821133), totaling 493,367,331 original compressed bytes. The source CSV has 15,064 boxes: 15,046 marked `valid` and 18 zero-area boxes retained in the source audit but excluded from the frozen primary endpoint. The valid boxes document 58 scientific names and 1,018 species-file presences. The BirdNET label list exactly matches 55 of these 58 names; the all-58 result remains the primary endpoint. All 147 files passed hash, full decode, and reference joins, with zero excluded. See `research/CEB_EXTERNAL_PROTOCOL_V1.md` and `research/CEB_SOURCE_AUDIT.md`.

These collections have different sources, durations, formats and denominators; results are reported separately. The 150-, 225- and 250-file curated OGG cohorts are supporting studies, not pooled with the field soundscapes. The historical 161-item STRC slide claim is a distinct unreproduced workload and is not part of this manuscript's main evaluation.

### 2.2. Model inference and file profiles

The frozen inference uses the official BirdNET acoustic model 2.4 FP32 through `birdnet==1.4.0` and LiteRT. BirdNET is an established avian sound classifier [Kahl et al., 2021](https://doi.org/10.1016/j.ecoinf.2021.101236). This run used no geographic filter, detection threshold zero, top five labels per nonoverlapping three-second segment, and sigmoid sensitivity 1.0. The extracted model SHA-256 is `55f3e4055b1a13bfa9a2452731d0d34f6a02d6b775a334362665892794165e4c`. For each file and BirdNET label, retain the maximum emitted segment score as its model-output profile. This score is a selection signal, not an expert label or calibrated ecological value. Full model/cache provenance is saved with each score collection. The inference settings were fixed before either field outcome was inspected.

### 2.3. Selection objective and matched baselines

Let `p(i,l)` denote file `i`'s maximum BirdNET score for predicted label `l`, and let `b(i)` be the original FLAC member size in bytes. For a selected set `S`, define model-output coverage as `F(S) = sum_l max_{i in S} p(i,l)`, with zero for an empty set. Starting with no files, repeatedly add the **feasible** file maximizing `[F(S ∪ {i}) - F(S)] / b(i)`; stop when no whole remaining file fits. The candidate set, model profiles and cap are fixed before reference labels are read. Code: `research/birdnet_budget_compare.py` (`select_model`) as reused by both field evaluators.

Within each collection, compare the frozen selector with confidence-first, confidence per byte, a fixed FIDES-inspired confidence-plus-acoustic-novelty per byte heuristic, 64-dimensional log-mel acoustic facility per byte, smallest-first, alphabetical filename order, and random order over 100 fixed seeds. Include full transmission at the 100% cap. Each policy receives the same integer cap at 0, 1, 2, 5, 10, 25, 50, 75 and 100% of that collection's summed original FLAC sizes. Report both cap and **actual selected bytes**. No policy parameters were changed after inspecting either field result.

### 2.4. Outcomes and verification

The primary endpoint is the number of named expert-documented species present in at least one selected complete file, divided by all named species in that collection (21 High Sierras; 58 CEB). It measures retained documented species breadth, not biological absence, classifier correctness, or within-file detection recall. Secondary endpoints are selected files and bytes, unused cap, species-file presences, species-window presences, and macro per-species retention. Random-seed bands describe variation of randomized ordering on these exact candidate files, not confidence intervals for new sites. The CEB 55-name vocabulary view is a secondary sensitivity result. Its exact label-aware maximum-coverage solver provides an **evaluation ceiling**, never an operational baseline; it is forbidden to the deployable selector.

Independent verifiers reconstructed all 963 policy/seed/cap runs for each field collection from saved selected-file rows and reference annotations. The High Sierras verifier checked 96,300 file-selection rows and 20,223 per-species rows; CEB checked 141,561 and 55,854. Both `verification.json` files report `passed`. The result tables and source hashes reside in `results/hsn_external_v1/` and `results/ceb_external_v1/`.

## 3. Results

| Collection and cap | Predicted-label coverage / byte | Smallest-first | Confidence-first | Random mean (100 seeds) |
|---|---:|---:|---:|---:|
| High Sierras, 5% FLAC bytes; 21 species | 12/21 | 5/21 | 8/21 | 8.24/21 |
| High Sierras, 10% FLAC bytes; 21 species | 16/21 | 6/21 | 11/21 | 10.98/21 |
| CEB, 5% FLAC bytes; 58 species | 29/58 | 11/58 | **31/58** | 22.56/58 |
| CEB, 10% FLAC bytes; 58 species | **37/58** | 25/58 | 35/58 | 29.46/58 |

At 5% on High Sierras, the coverage policy selected five complete FLACs totaling 70,275,187 bytes under a 70,956,739-byte cap. It retained seven more named species than smallest-first, which selected six files totaling 69,181,771 bytes. At 10%, it retained 16 versus 6 species. Full verified results: `research/HSN_EXTERNAL_FINDINGS_V1.md`; figure: `results/hsn_external_v1/hsn_budget_low.png`.

At 5% on CEB, the coverage policy selected seven complete FLACs totaling 22,958,763 bytes under a 24,668,366-byte cap. It exceeded smallest-first by 18 named species but trailed confidence-first by two. At 10%, it selected 15 files totaling 48,301,211 bytes and retained 37/58 species versus 35/58 confidence-first and 25/58 smallest-first. At 25%, confidence-first retained 46/58 and coverage 43/58; at 50%, confidence-first retained 51/58 and coverage 47/58, while confidence-per-byte and the FIDES-inspired heuristic each retained 53/58. Thus the coverage policy is not generally best as bytes increase. Full verified results: `research/CEB_EXTERNAL_FINDINGS_V1.md`; figures: `results/ceb_external_v1/ceb_budget_low.png` and `ceb_budget_full.png`.

On CEB, an exact selector given the expert labels could retain 43/58 at 5% and 52/58 at 10%. This oracle uses information unavailable to an actual fog selector. It shows remaining headroom without validating any deployable policy (`results/ceb_oracle_v1/oracle.csv`).

Supporting curated OGG results have different labels and file structure: at 5% original OGG bytes, the 150/14 cohort retained 13/14 metadata primary labels under predicted-label coverage versus 12/14 smallest-first; the 225/8 cohort retained 8/8 versus 7/8; the reserved 250/25 cohort retained 23/25 versus 21/25. The coverage policy had **lower macro per-species recording retention** than smallest-first in each curated cohort. These are separate exploratory/supporting results, not field-species counts or evidence of model generalization (`research/BIRDNET_FINDINGS_V1.md`).

## 4. Discussion

Predicted-label coverage can preserve more expert-documented species breadth than smallest-first at tight byte caps in two source-distinct field collections. The advantage against confidence-first is conditional: CEB confidence-first is better at 5% and at several higher caps, while the coverage policy is better at 10%. The selected files' actual byte use and their documented species-file/window presences must accompany headline species counts; otherwise a nominal percentage cap can hide unused budget and within-species depth.

The paper's narrow conclusion is **conditional, offline information retention from complete files**. Selection required every candidate audio and BirdNET output to be available before upload. A real fog gateway may face streaming arrival, limited RAM/compute, intermittent connectivity and time deadlines, none of which these offline experiments model. No latency, energy, packet overhead, delivery or 50-node measurements are available. The original FIDES STRC and SNS components have no independent event-duplicate or biological-novelty validation, so this paper does not claim the complete STRC–BirdNET–SNS–AFC pipeline outperforms baselines.

BirdNET training overlap cannot be ruled out for either field source; the High Sierras collection has appeared in earlier BirdCLEF/Kaggle test material. Reference boxes document recognizable calls but are not exhaustive evidence of all species present. HSN lacks usable site identities in the supplied file/annotation tables; CEB paths and coordinates are anonymized, preventing a credible site-stratified transfer claim. The collections and reference schemes are too different for a pooled denominator. The 100 random seeds vary only the ordering of these fixed files, not the population of future sites.

## 5. Conclusion

Under equal compressed-audio byte caps, a frozen predicted-label coverage policy retained more documented bird-species breadth than smallest-first at selected tight caps in two separately annotated field collections. Confidence-first remained competitive and won on CEB at 5% and several larger caps. The result supports a reproducible comparison of byte-constrained acoustic selection policies; it does not yet establish deployed fog-system performance or generalization to unseen sites.

## Figures and evidence to include

1. High Sierras low-cap curve: `results/hsn_external_v1/hsn_budget_low.png` and its SVG source.
2. CEB low-cap curve: `results/ceb_external_v1/ceb_budget_low.png` and its SVG source; generated only from frozen `metrics.csv` by `research/render_ceb_paper_figure.py`.
3. Both full nine-cap curves as supplement, including CEB 25–75% losses.
4. Dataset/provenance table showing each collection's file count, total original bytes, annotation policy and species denominator.
5. Secondary species-file and species-window retention curves/tables from the saved per-species outputs.

## Submission tasks still open

- Confirm authors, affiliations, contributions, data/code availability statement, licensing language, and target venue with the project team and supervisor.
- Expand and verify related work from original papers. The citations above are directly checked primary sources but are not a complete literature review.
- Format the manuscript and figures to the selected venue; check word limits and citation style after choosing it.
- Audit model-training overlap where discoverable; describe unresolved overlap transparently.
- Generate final supplementary full curves and source-to-figure table; cleanly reproduce the field score/selection artifacts in a fresh environment if compute time allows.
- Consider a third independent, site-identifiable expert-annotated collection before any broad generalization claim. Freeze its protocol before viewing outcomes.

## Evidence pointers

- Frozen protocols: `research/HSN_EXTERNAL_PROTOCOL_V1.md`, `research/CEB_EXTERNAL_PROTOCOL_V1.md`, `research/BIRDNET_PROTOCOL_V1.md`.
- Source audits: `research/HSN_REFERENCE_AUDIT.md`, `research/CEB_SOURCE_AUDIT.md`.
- Primary tables: `results/hsn_external_v1/metrics.csv`, `results/ceb_external_v1/metrics.csv`, matching `selections.csv` and `per_species.csv`.
- Independent verification: both field folders' `verification.json`.
- Historical discrepancy register: `RESULTS_AUDIT.md`.

## Checked primary references for this draft

- Kahl, S., Wood, C. M., Eibl, M., and Klinck, H. (2021). BirdNET: A deep learning solution for avian diversity monitoring. *Ecological Informatics*, 61, 101236. [DOI](https://doi.org/10.1016/j.ecoinf.2021.101236).
- Bernard, C., McEwen, B., Cretois, B., Glotin, H., Stowell, D., and Marxer, R. (2026). Data-driven sampling strategies for fine-tuning bird detection models. *The Journal of the Acoustical Society of America*, 159(6), 4891–4903. [DOI](https://doi.org/10.1121/10.0043947). Its endpoint is fine-tuning performance under an annotation sample budget, distinct from this paper's transmission-byte endpoint.
- Krause, A., and Guestrin, C. (2007). Near-optimal observation selection using submodular functions. [Author-hosted paper](https://las.inf.ethz.ch/files/krause07nectar.pdf). Cited for the general cost-constrained selection setting, not an approximation guarantee for our implementation.
- [High Sierras source dataset, Zenodo 7525805](https://zenodo.org/records/7525805) and [CEB source dataset, Zenodo 21821133, version 1.1](https://zenodo.org/records/21821133). Final reference style and complete creator lists remain to be formatted for the target venue.
