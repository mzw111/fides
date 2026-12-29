# FIDES panel guide — verified field study

**Use with:** `FIDES_RESEARCH_REVIEW_2026-11-25.pptx` at the repository root (and an identical convenience copy in the parent FIDES folder). It is a local, editable 23-slide fallback because the saved Spaces Page is unavailable in the current ChatGPT window. Slides 1–21 form the main talk; slides 22–23 are STRC and SNS evidence backup for questions. The original `final_ppt_1st.pptx` is preserved. This file is the full speaker guide. Result filenames and source URLs are separately indexed in `PANEL_EVIDENCE_INDEX_2026-11-25.md`.

**Truth boundary:** The offline upload-selection research is complete enough to draft a bounded empirical paper. A conference submission is not complete: final venue formatting, author approval, citations, figure checks, and a clean-machine reproduction remain. This is not a deployed fog system, network benchmark, or validated same-event cross-sensor deduplicator.

## The 90-second opening

> Our original FIDES idea was to reduce the audio sent from wildlife recorders through a fog computer to the cloud. We proposed four steps: remove redundancy with STRC, recognize birds with BirdNET, describe unusual sounds with SNS, and choose uploads with AFC. When we audited the old results, the 161-example and 43-upload claims could not be reproduced, and near-duplicate deletion was not safe enough. We therefore tested the part we can measure rigorously: which original recordings should the fog computer upload when it has a fixed byte allowance? We used five field pools from four released sources, expert bird annotations for evaluation, the same byte cap and candidate files for every policy, and an independent replay of the saved decisions. At 10% on the independent Australian pool, the fixed BirdNET-plus-acoustic AFC retained 83 of 157 annotated species, versus 75 for BirdNET-label coverage alone, 73 for confidence-first, and 14 for smallest-first. At 5%, coverage alone beat the hybrid 64 to 62. That crossover is part of our finding. We make an offline species-retention claim, not a measured network or universal superiority claim.

## Slide-by-slide speaking script

| Slide | What to say, in plain language | Evidence or caution |
|---|---|
| 1. Title | “We study which bird soundscapes to send when upload bytes are scarce.” Read the title as a **fog-side decision problem**. | The fog machine is a proposed placement; the experiment ran offline. |
| 2. Research question | “Every method gets the same *maximum original compressed-byte allowance*. We ask how many species documented by independent experts remain in the chosen files.” | One pool is compared only with itself. |
| 3. Pivot | “The old deck proposed a full Edge–Fog–Cloud system. Its 161 constructed samples, 61-to-56 real pass and 43-of-56 transmission number lack reproducible lineage. We kept the idea but narrowed the tested claim.” | Do not repeat those old numbers as validated outcomes. |
| 4. Architecture | Point left to right: field recorder audio → exact-copy STRC → BirdNET and acoustic profile on the fog decision computer → AFC file choice → proposed cloud archive. Expert labels enter **only after** file choice. | A workstation stood in for the fog decision stage; no wireless transfer was measured. |
| 5. STRC | “We hash each original file. Identical SHA-256 means identical bytes, so we would keep one. Across the five original field pools, every file hash was unique: STRC itself removed zero.” | Different recordings of the same event are not proven duplicates. |
| 6. BirdNET and SNS input | “BirdNET is a pretrained model giving label scores in three-second windows. Separately, we summarize each file’s sound with 64 log-mel features and compare acoustic resemblance.” | Neither BirdNET confidence nor acoustic oddness equals biological value or rarity. |
| 7. AFC | “Coverage asks whether chosen files add new predicted labels. Acoustic facility asks whether they represent sounds in the pool. We give each half the normalized score, then repeatedly add the whole file with the largest *new benefit per original byte* that fits.” | The 0.5/0.5 weight was fixed before new follow-ups; it is our design choice, not a published optimum. |
| 8. Datasets | “These are five distinct evaluation pools from **four** separately released source collections. The two WABAD site cohorts share one source. Each denominator is its own expert-species count.” | See exact files/bytes and reference treatments in the v5 manuscript and evidence index. |
| 9. Fair protocol | “At each of nine caps, every policy sees the same surviving files and cap. Experts evaluate afterward. We include confidence, smallest-file, acoustic-only, predicted coverage, random orders, and the old AFC.” | Caps are 0, 1, 2, 5, 10, 25, 50, 75, 100%; whole files cause unused space. |
| 10. Five-percent results | “There is no universal winner. The hybrid leads in High Sierras and ties confidence in CEB, but acoustic-only wins WABAD 2024. On Australia, predicted coverage retains 64 of 157, just above hybrid’s 62.” | High Sierras/CEB/WABAD 2024 hybrid analyses were exploratory. |
| 11. Ten-percent results | “On Australia, the unchanged hybrid wins: 83 of 157 versus 75 for predicted coverage, 73 for confidence, and 14 for smallest-first. WABAD 2024 still favors acoustic-only.” | This A2O result uses a separately released source and a frozen rule. |
| 12. Actual A2O bytes | “The 10% Australian cap is 97,260,981 bytes; the hybrid actually sends 97,042,930. At 5%, it sends 48,565,874 of the permitted 48,630,490 bytes. Report both allowance and actual bytes.” | A 10% cap implies at least ~90% fewer original audio bytes selected; the selector’s value is *retention inside the cap*, not the cap itself. |
| 13. Complete curves | “These show all nine caps. Look for crossings: the best method changes with dataset and allowance. We do not pick one cap after seeing the outcome.” | Figure regenerated from saved metric tables, with provenance. |
| 14. Negative results | “The older confidence-plus-SNS AFC performs poorly on Australia: 12 species at 5%, 19 at 10%. A site-split cap sometimes wastes capacity because no whole file fits. We keep these failures.” | Do not call a low-used-byte method a fair equal-**used**-byte win. |
| 15. Literature | “BirdNET supplies recognition; Krause and Guestrin support cost-aware selection; Lin and Bilmes support combining coverage and representativeness; Bird@Edge motivates edge recognition. None validates our exact weights or claims our field result.” | Full source links and claim mapping are in the evidence index. |
| 16. Novelty | “Our contribution is a reproducible, expert-labeled, original-byte-budget study of a fixed FIDES selection pipeline across four released sources, including a frozen independent-source test, exact-copy audit, and failures.” | It is empirical systems/ecology evaluation, not a new classifier or optimizer theorem. |
| 17. Limits | “The recordings were selected offline as complete batches. We did not measure a fog board, Wi-Fi, energy, delay, or rare-species discovery. BirdNET training overlap is possible.” | Explicit limits make the claim defensible. |
| 18. Publication | “We can submit a polished applied/short empirical paper if the venue accepts an offline method evaluation. The next essential work is clean-machine rerun, paper figures/tables, author review and venue fit.” | Acceptance cannot be guaranteed. |
| 19. Evidence files | Open the mentor HTML or notebook for the panel; open the CSV and verification JSON when challenged on any number. | Paths are in the evidence index. |
| 20. Citations | “Data records establish provenance, method papers motivate components, and the saved FIDES outputs establish our **own** results.” | Do not cite a method paper as evidence that our result happened. |
| 21. Discussion | Finish: “The strongest practical lesson is that choosing soundscapes intelligently matters under a fixed cap, but the best rule depends on source and budget.” | Invite questions on the exact scope. |
| 22. STRC backup | “A threshold set from 150 training originals found all 225 exact constructed copies in a disjoint test, but only 41/225 mild altered copies and 9/225 stronger altered copies. It also flagged 5/225 distinct-ID test originals, failing our prespecified safety limit.” | These are source-origin proxies, not real cross-sensor same-event labels. This is separate from the five field pools. |
| 23. SNS backup | “On a separate 150-file OGG pool, scaled acoustic novelty had median 0.2591. This tells us the score varies, not that high-scoring files contain rare species. The old confidence-plus-SNS AFC retained 11/14 metadata labels at a 5% cap, below two simple comparators.” | Keep the 150-OGG denominator separate from the expert field-pool denominators. |

## Explain the four blocks without jargon

**STRC — similarity and redundancy checking.** Original ambition: remove repeated events recorded by nearby sensors. Tested rule: remove only byte-identical files by SHA-256. It is safe but saved **zero** original field bytes because there were no exact repeats in these five pools. Near-duplicate STRC was investigated separately and did not pass the safety/recall checks needed for automatic deletion. No sensor IDs and same-event labels exist in these field tests.

**BirdNET — a pretrained listener.** It reads each recording in three-second windows and outputs candidate bird labels and scores. FIDES did not train BirdNET. A high score means model confidence, not an expert-confirmed bird or ecological importance. Our species-retention endpoint uses the released expert annotations, separately from the model's scores.

**SNS/acoustic profile — what the sound resembles.** A 64-dimensional log-mel summary allows acoustic comparisons. The facility score favors a selected file that sounds representative of many files. The older SNS outlier-style score favored unusual sounds. Neither has independent biological rarity ground truth. In this paper say **acoustic resemblance/representativeness**, not “rare bird discovery.”

**AFC — upload choice.** A file has a benefit and an original compressed-byte cost. The main AFC benefit combines normalized predicted-label coverage `C(S)` and acoustic facility `A(S)` as `H(S)=0.5 C(S)+0.5 A(S)`. At each step, choose a fitting file with greatest new `H` divided by its bytes. Stop when no complete file fits. The same cap is used for every comparator. The weight is prespecified and no approximation guarantee is claimed for this greedy implementation.

## What to say about novelty and outperformance

The tested FIDES contribution is the **question, fixed pipeline, matched-byte evaluation and transfer analysis**, rather than the isolated idea of “use BirdNET” or “combine two scores.” The distinctive evidence is five expert-annotated pools from four released sources, original-byte costs, simple and randomized baselines, frozen new-site and independent-source follow-ups, independent decision replay, an exact-copy STRC finding of zero, and explicit budget-dependent losses.

Say **“outperformed these baselines on this same dataset and cap”**. For example, at 10% of A2O original bytes the hybrid retained 83/157 species versus 75 predicted coverage, 73 confidence-first, 72 acoustic-only and 14 smallest-first. At 5%, predicted coverage beat the hybrid 64 to 62. At 5% on WABAD 2024, acoustic-only beat the hybrid 14 to 11. Predicted coverage beat smallest-first at 5% and 10% in all five pools. Do **not** say FIDES outperformed Bird@Edge or other published systems: they have different data, budget and endpoints, and there was no matched cross-paper experiment.

This is potentially publishable as a carefully scoped empirical paper, subject to venue fit and review. The claim is more modest than “the full FIDES architecture works.” It does not establish a new optimality theorem, safe acoustic event deduplication, generalizable classifier accuracy, or real fog/network savings.

## Likely panel questions and short answers

**“Is the research complete?”** The offline five-pool experiment and independent verification are complete. The full deployment and conference submission are not. A paper can focus on the completed offline question.

**“Why no simulation?”** The measured endpoint is expert species in selected *real* files, and the cost is the actual original file bytes. A Unity or packet simulator adds assumptions but cannot verify those labels. We would need simulation or hardware tests only for latency, energy, delivery or scalability claims, which this paper does not make.

**“Did you reduce 90–95% of data?”** The 5%/10% cap enforces that the selected original audio occupies at most 5%/10% of the source bytes. That is a budget constraint, not evidence our algorithm compresses audio or speeds a network. We compare retained species and actual selected bytes under the same cap.

**“Why not remove similar clips?”** Similar sound does not prove the same bird event, particularly across sensors. Our grouped proxy studies failed declared safety or recall thresholds. Deleting such clips could erase independent evidence.

**“Did expert labels leak into selection?”** No. Selection uses file bytes, pinned BirdNET outputs and unlabeled acoustic features. Expert intervals are loaded only for evaluating the saved choices. A label-aware ceiling, if shown elsewhere, is an evaluation bound only.

**“Why does the hybrid lose at 5% but win at 10% in Australia?”** Greedy whole-file choices are discrete. At a tighter cap, acoustic representation can displace a file carrying an additional expert species; with more room, the blend can cover complementary sounds and labels. This is an observed crossover, not a proven causal mechanism. We need file-level error analysis before claiming why particular species were retained.

**“Are there four or five datasets?”** Four independently released source collections, five evaluated pools. WABAD contributes two different site cohorts from one release.

**“Can this run on fog hardware?”** The decision logic is suitable as a proposed fog-stage workflow, but its model runtime, memory and energy on actual fog hardware were not measured. The experiment ran on a workstation with the full batch available.

**“Is this a new algorithm?”** The individual coverage functions and marginal-gain-per-cost idea are established. The contribution is their fixed ecoacoustic upload formulation plus controlled, reproducible, independent-source evidence and honest failure boundaries. We should not claim an optimizer theorem.

**“Did you prove BirdNET generalizes to these sites?”** No. We used a pinned pretrained model to rank files. We did not prove that any test recording was absent from its training material. Independent *source release* is not proof of model-training nonoverlap.

## Final rehearsal checklist

1. Open the revised deck, the mentor HTML, the separate `results/panel_review_2026-11-25/PANEL_RESULTS_5_AND_10_PERCENT.csv`, and `PANEL_EVIDENCE_INDEX_2026-11-25.md` before presenting.
2. Rehearse slides 4–7 until you can explain each box without reading the formula.
3. On results slides, state the pool, its species denominator, byte cap, policy, and retained-species count in that order.
4. Show one positive A2O result **and** the 5% crossover and WABAD negative result.
5. Use “four sources / five pools” and “offline fog decision proxy” consistently.
6. If asked for a claimed historical result, say it is unreproduced and point to the current evidence table.
