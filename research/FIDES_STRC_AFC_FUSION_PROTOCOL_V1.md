# FIDES STRC–AFC fusion: frozen protocol v1

Frozen 23 November 2026 **before computing the new fusion-policy outcomes**. This protocol responds to the original `final_ppt_1st.pptx` architecture while respecting the later audit. The historical 161-example STRC F1, 61→56 real pass, 41/14/1 BirdNET decisions and 43/56 AFC result remain unreproduced and are excluded. The two source-grouped near-STRC follow-ups failed their safety/recall gates; no acoustic near-duplicate is automatically deleted here.

## Research questions

1. Can a conservative exact-identity STRC gate remove byte-identical audio without losing expert-documented species in the evaluated collections? Report its **incremental** contribution separately from the byte cap. If zero exact copies occur, report zero.
2. Under the same pre-STRC original-file byte caps, does a fixed hybrid AFC objective combining predicted-label coverage with unlabeled acoustic representativeness retain more expert-documented species than either objective alone and the existing simple baselines? A superior result is a hypothesis, not assumed.
3. Does the exploratory pattern on already inspected field collections carry to a prospectively specified three-site WABAD cohort? No policy weight may be adjusted using any expert outcome.

## Fixed candidates and evidence status

**Exploratory replay:** High Sierras 100 original FLACs, CEB 147 original test FLACs, and WABAD 2024 DEVA+PGF 60 original WAVs. All their existing results have already been inspected, so a new policy score on them is **exploratory**, even if code and this protocol are frozen before that new score is computed. Use their committed manifests, BirdNET score caches, saved acoustic matrices and expert references. Report each collection separately, plus the predeclared 2024 WABAD site views.

**Prospective follow-up:** Use WABAD v4 official `Metadata.csv` rows whose `Recording date` is exactly `2023` and whose `Minutes Annotated` is exactly `60`. Metadata-only inspection identifies DUNAS (Brazil), GLEN (Scotland) and SCHF (Germany). The official pooled annotation file names **60 distinct recordings at each site**, 180 total. Include all listed original WAVs from the three complete site archives if archive integrity, hash, full decode, annotation joins and validity checks pass. The primary candidate pool is all 180; the three 60-file site pools are separately reported sensitivity checks with their own byte and species denominators. This is one new WABAD cohort, not three independent publications. Its 2023 recording-year field does not establish that the fixed BirdNET 2.4 model never encountered these recordings. The cohort was chosen by year, duration and site metadata before examining its species labels or model-selection outcomes.

No field files or annotations may be silently excluded. Preserve the original source bytes, exact filenames, licenses and archive checksums. The source-specific reference anomaly rules must be frozen before reading the prospective cohort's expert species outcomes.

## STRC and upload cost

Use **exact SHA-256 identity** as the only automatic STRC removal rule. Within each candidate pool, sort filenames and keep the first file for every digest. If byte-identical files have inconsistent expert annotation joins, stop and report rather than discard one. Hashes from manifests must be verified against available original audio before a fresh run. Do not call exact identity an ecological same-event or cross-sensor test; the field files have no validated sensor-pair event labels. The 78D MFCC threshold and same-species embedding grouping remain disabled for deletion.

Let `B = floor(q/100 × total original pre-STRC bytes)` for percentage `q`. Apply **the same** `B` to every selector, with and without exact STRC. A complete selected file counts its original archive-member bytes. Report original bytes, STRC survivor bytes, duplicate bytes removed, selected bytes, unused cap and expert species retained. Do not add STRC savings to byte-cap savings as though they were independent observations.

## Pinned model and hybrid AFC

Use the existing official BirdNET acoustic 2.4 FP32 LiteRT configuration, `birdnet==1.4.0`, model SHA-256 `55f3e4055b1a13bfa9a2452731d0d34f6a02d6b775a334362665892794165e4c`, no location filter, nonoverlapping three-second segments, sensitivity 1.0, threshold zero and top five labels per segment. Reuse frozen score caches on inspected collections; score all prospective candidates under the same settings. For each file `i` and model label `l`, let `p(i,l)` be its maximum segment score. Let `s(j,i)` be the frozen 64D log-mel/RBF similarity between candidate files `j` and `i`, computed without expert labels.

For selected set `S`, define semantic coverage `C(S) = [Σ_l max_{i∈S} p(i,l)] / [Σ_l max_{i∈V} p(i,l)]` and acoustic facility `A(S) = [Σ_{j∈V} max_{i∈S} s(j,i)] / |V|`, both zero for an empty set. `V` is the post-exact-STRC candidate set. These denominators are derived only from candidate audio and model outputs. The **primary new AFC policy**, fixed before outcomes, uses `H(S) = 0.5 C(S) + 0.5 A(S)`. Greedily add the whole feasible file with greatest marginal `ΔH / original_file_bytes`, resolving ties by filename. Stop when nothing fits. No expert species name, source annotation or label-aware oracle may enter the decision.

Compare against the unchanged predicted-label coverage per byte (`C` alone), acoustic facility per byte (`A` alone), confidence-first, confidence per byte, the historical `(0.65 × confidence + 0.35 × acoustic SNS) / bytes` AFC heuristic, smallest-first, filename order, 100 fixed random orders (seeds 0–99), and full transmission at the 100% cap. The hybrid's `0.5/0.5` is a declared design choice, **not** a validated optimal weight or a new optimization theorem. No alternative weights will be promoted from these inspected outcomes. Cost-normalized greedy selection is the implementation; do not attach an unproven approximation guarantee.

## Caps, endpoints and verification

Use caps **0, 1, 2, 5, 10, 25, 50, 75 and 100%** of each pool's own summed original bytes. Primary outcome: count of expert-documented named species present in at least one selected complete file, divided by the cohort's all-file documented named species. Reference labels are loaded **only after all policy choices are saved**. Secondary outcomes: selected files/actual bytes, unused cap, species-file and species-window presences, and macro per-species retention. The 100 random orders describe variation on these fixed files, not a confidence interval for new sites. Keep HSN FLAC, CEB FLAC, WABAD 2024 WAV and WABAD 2023 WAV denominators separate.

Independently reconstruct SHA duplicate groups, every selected filename/rank/cumulative byte, policy tie resolution, expert-label joins and every outcome row from saved source artifacts. Save a full decision table, metrics, per-species table, protocol/code/model/input hashes and a verifier JSON. Stop and report any source-integrity failure, incomplete BirdNET score, reference join failure, species-name anomaly, pre-STRC cap mismatch, or policy use of expert labels. Keep all negative or inconclusive results.

## Research positioning

The combined objective is a pragmatic **selection heuristic** using two existing coverage ideas. Cost-constrained observation selection and diminishing returns are established [Krause and Guestrin, 2007](https://las.inf.ethz.ch/files/krause07nectar.pdf); combining representativeness and diversity is also established in submodular summarization [Lin and Bilmes, 2011](https://aclanthology.org/P11-1052/). Potential paper novelty lies in the fixed ecoacoustic upload question, safe-STRC audit, matched-byte expert-species evaluation, failure analysis, and prospective site follow-up. No claim of new submodular mathematics, real fog deployment, sensor-event redundancy detection, network latency or energy follows from this protocol.
