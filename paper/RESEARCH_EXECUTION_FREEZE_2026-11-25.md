# FIDES offline research execution freeze — 25 November 2026

## Decision

**No further implementation or model experiment is required to present or write the scoped offline paper.** The finished research question is: *Under the same within-pool original-audio byte cap, which label-blind complete-file selection policy retains more expert-documented bird species?* The evaluation includes five field pools from four released source collections, nine caps, simple and randomized baselines, a fixed hybrid AFC, an exact-copy STRC audit, frozen new-site and independent-source follow-ups, source manifests, saved decisions and independent verifiers.

This freeze does **not** declare the original, broader Edge–Fog–Cloud system complete. Actual fog hardware throughput, streaming arrival decisions, network latency, delivery, energy, biological SNS novelty and real cross-sensor same-event STRC remain unmeasured. Those are scope limits or future work, not hidden pending results for this paper.

## Final evidence check performed for this freeze

| Check | Observed status |
|---|---|
| High Sierras, CEB, WABAD 2024 baseline `verification.json` files | All `passed`. |
| Exploratory three-pool hybrid `verification.json` | `passed`. |
| Frozen WABAD new-site and A2O `verification.json` files | Both `passed`; A2O independently replayed 981 runs and verified 156 original audio hashes. |
| `python research/verify_manuscript_table_v5.py` | `passed`; 54 headline numeric cells matched saved metrics. |
| `python research/verify_a2o_findings_v1.py` | `passed`; 108 findings cells matched saved metrics. |
| `python research/verify_fides_five_pool_notebook_v1.py` | `passed`; four read-only notebook cells executed against saved evidence. |
| Tracked-file clean-copy check | Passed saved-result table, notebook and figure regeneration; see `research/CLEAN_COPY_REPRO_CHECK_2026-11-25.md`. It is **not** a second-machine raw-audio/BirdNET rerun. |

The main displayed result is conditional. At 10% of original A2O bytes, hybrid AFC retained 83/157 expert species versus predicted coverage 75/157, confidence-first 73/157, acoustic-only 72/157 and smallest-first 14/157. At 5%, predicted coverage retained 64/157 versus hybrid 62/157. At 5% on WABAD 2024, acoustic-only retained 14/33 versus hybrid 11/33. All losses and the full nine-cap curves remain in the paper. Predicted coverage beats smallest-first at 5% and 10% in all five pools, but no policy dominates every pool and cap.

## Defensible 15–20 minute presentation

| Time | Slides | Message |
|---|---|---|
| 0–2 min | 1–3 | Why limited upload bytes matter; original FIDES motivation and the audited pivot. |
| 2–6 min | 4–7 | Edge–Fog–Cloud design; exact STRC; pinned BirdNET; acoustic score; fixed AFC rule. Clearly separate vision from offline test. |
| 6–9 min | 8–9 | Four sources/five pools, independent expert endpoint, identical candidate sets and byte caps, baselines and random seeds. |
| 9–14 min | 10–14 | Five-percent and ten-percent outcomes, actual bytes, full curves, A2O crossover and WABAD loss. |
| 14–17 min | 15–18 | What literature supports, empirical contribution, limits, and why no network simulation is needed for this endpoint. |
| 17–20 min | 19–21 | Show evidence files, citations, conclusion and questions. Slides 22–23 are STRC/SNS backups if asked. |

The answer to “what is new?” is **a controlled and independently checked ecoacoustic original-byte-budget evaluation of fixed fog-side selection policies across four released sources, including an independent-source transfer test and explicit failure conditions**. It is an empirical contribution. It is not a newly trained classifier, optimizer theorem, proven cross-sensor deduplicator or measured network system. No cross-paper performance victory is claimed because methods such as Bird@Edge were not tested on the same data and endpoint.

## Remaining work is writing and submission preparation

1. Select a venue suitable for an empirical ecoacoustic/edge data-selection paper and follow its length, reference and artifact rules.
2. Edit `paper/MANUSCRIPT_DRAFT_V5_FIDES_A2O.md` for clarity, contributions, related work, figures, limitations and data availability; retain all negative results and denominators.
3. Verify citation metadata and wording against primary sources; settle author order, affiliations and supervisor approval.
4. Render and inspect the final venue-formatted paper and figure captions. Rerun the manuscript table verifier after numerical edits.
5. If time and resources permit, independently repeat raw-audio/BirdNET inference on another machine. This would strengthen reproducibility but is not a prerequisite for the present 15–20 minute panel or for freezing the completed offline experiment. Disclose that it has not been done.

**Stop rule:** Do not tune the AFC weight or choose a favorable dataset/cap after seeing these results. Any new policy needs a newly declared test and remains future work. The existing figures and draft must retain the A2O 5% loss and the WABAD acoustic wins.
