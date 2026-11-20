# FIDES operating instructions

**Latest field evidence, 20 November 2026:** The pre-outcome WABAD-2024-60-v1 protocol is complete on 60 equal-size original WAVs from two 2024 New Caledonia sites, with 33 combined expert-documented species. The independent verifier passed 2,889 combined/site policy runs. At 5% WAV bytes, predicted-label coverage retained 12/33, confidence-first 11/33 and acoustic facility 14/33; at 10%, 16/33, 18/33 and 19/33. Only 18/33 expert scientific names match the pinned BirdNET label list by exact string. WABAD smallest-first ties by filename, which groups sites. Read `research/WABAD_2024_FINDINGS_V1.md` and the saved metrics before making any claim. This negative/mixed result must accompany HSN/CEB, not be hidden. `paper/MANUSCRIPT_DRAFT_V3.md` is the current working manuscript and `README.md` is the detailed public handover; v1/v2 drafts are preserved. Run `research/verify_manuscript_table_v3.py` after editing the main result table.

Read FIDES_MASTER_HANDOVER.md before project work, then consult the relevant audit, architecture, experiment, simulation, and paper documents. Treat supplied code, data, execution artifacts, and their hashes as primary evidence; treat reports, slides, and historical handover text as claims to reconcile.

## Preserve evidence

- Do not overwrite, delete, or silently normalize original notebooks, data, Unity assets, or reports. Work from versioned copies and store generated outputs separately.
- Do not fabricate labels, sensor identities, event relationships, citations, metrics, or simulation outcomes. Keep negative and inconclusive results.
- Separate the 150-file local subset, 196-file saved runner, 161-example slide claim, 50-file embedding study, and 8-file prototype. Never combine their counts or metrics.
- Mark every result as verified from supplied artifacts, unverified, invalidated as an estimate, or unreproduced. Record the exact data subset, denominator, code cell, parameters, and evaluation protocol.
- Distinguish recordings, segments, pairs, events, files, and bytes. Use byte budgets for bandwidth comparisons.
- Do not call file similarity cross-sensor deduplication without sensor IDs and same-event pairing. Do not call acoustic novelty biological rarity or BirdNET confidence ecological value.
- Treat BirdNET as pretrained inference. Record the exact model/release and configuration for each run.
- Do not claim network simulation, latency, delivery, energy, 50-node scalability, or adaptive scheduling unless a reproducible model measures it.

## Workflow

- Inspect and document before changing implementation. Do not start broad refactors or new modules during context transfer.
- For experiments, use group-isolated evaluation: all variants from a source stay together; fit preprocessing and thresholds using training data only; compute held-out query distances against training-only reference banks.
- Compare all policies on the same candidate set and byte cap. Include random over multiple seeds, confidence-only, size-aware, and full transmission. Report label retention independently from policy scores.
- Use Python as the numerical source of truth and Unity as a visualization of exported, saved results. Do not make Unity visuals authoritative metrics.
- Keep FILE_INVENTORY.md, RESULTS_AUDIT.md, DATASET_AUDIT.md, CURRENT_STATUS.md, EXPERIMENTS.md, and DECISIONS_AND_HISTORY.md current after new evidence is verified.
- Do not run tests or execute expensive notebook/model workloads unless the user requests verification or the task requires it. For any run, capture environment, code version, inputs, seed, command, outputs, and errors.

## Current evidence boundary

19 November 2026 simulation note: `research/FOG_SIM_5_FINDINGS_V1.md` and `results/fog_sim_5_v1/verification.json` cover a verified deterministic five-sensor **synthetic** Python queue demonstration with one declared exact duplicate. Its modeled bytes and timestamps depend on stipulated arrivals and a lossless 256 kbit/s link; they are not real latency, delivery, energy or sensor measurements. Do not treat the Unity screenshot as this simulation's implementation.

19 November 2026 execution note: `research/FIDES_INTEGRATED_150_FINDINGS_V1.md` records a verified **offline** 150-file STRC(exact-hash) → cached BirdNET → acoustic SNS → AFC reconstruction; it reproduces the earlier heuristic and is weaker than predicted-label coverage at 5% OGG bytes. Do not enable near-STRC as automatic deletion: both `STRC_GROUPED_150_FINDINGS_V1.md` and `STRC_EXTERNAL_225_FINDINGS_V1.md` report verified negative safety/recall outcomes, with only synthetic lineage positives and distinct-XC-ID proxy negatives. The original 161-item slide metrics remain unreproduced.

As of 19 November 2026, the paper work is tracked in `paper/MANUSCRIPT_DRAFT_V1.md` and `paper/SUBMISSION_GATES_V1.md`. A fact-check corrected five transcribed confidence-first CEB values in `research/CEB_EXTERNAL_FINDINGS_V1.md`; the verified `results/ceb_external_v1/metrics.csv` and policy outputs were not changed. When drafting or presenting the full CEB curve, read the saved metrics directly. `research/render_ceb_paper_figure.py` regenerates the CEB figures from that table.

As of 16 November 2026, **two distinct external expert-annotated field-soundscape selection evaluations are complete and independently verified**. Read both `research/HSN_EXTERNAL_FINDINGS_V1.md` and `research/CEB_EXTERNAL_FINDINGS_V1.md`, their frozen protocols, and their result verifiers before making a claim. High Sierras (100 FLACs, 21 species) retained 12/21 versus smallest-first 5/21 at 5%, and 16/21 versus 6/21 at 10%. Central European Birds (147 FLACs, 58 species) retained 29/58 at 5% versus smallest-first 11/58, but confidence-first retained 31/58; at 10%, the coverage policy retained 37/58 versus confidence-first 35/58 and smallest-first 25/58. This evidence is mixed and budget-dependent, not proof of universal superiority. BirdNET training overlap cannot be excluded. Neither evaluation measures a deployed FIDES network, STRC, latency, energy, or new-site generalization. Keep all field and OGG cohorts separate and do not tune on any inspected outcomes.

The earlier curated-clip record is `research/BIRDNET_FINDINGS_V1.md`: pinned official BirdNET 2.4 scores and frozen byte-budget policies on separate 150/14, 225/8 and 250/25 collections. The predicted-label coverage policy improves metadata primary-label breadth at several low caps but lowers macro per-species recording retention. It is an offline, curated-archive result, not a validated full FIDES deployment or independent field-classifier test. The original capstone notebooks and historical slide metrics remain separate. For new claims, read exact saved tables and independent verification records, not only prose. Do not tune on any of the now inspected collections.

The user supplied notebooks, BirdCLEF archives, metadata, prototype audio, presentations, reports, and a simulation plan. The 196-run audio IDs are present in the BirdCLEF archive; the 150-file dataset is a separate 14-species subset. The 161/61/BirdNET/AFC headline claims remain unverified. No Unity source project is in the inspected capstone tree; a forest-scene screenshot is embedded in the latest deck and shows no verified sensors or network links.
