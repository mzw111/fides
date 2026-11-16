# FIDES operating instructions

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

As of the later 16 November 2026 checkpoint, **one external expert-annotated field-soundscape comparison is complete and independently verified**. Read `research/HSN_EXTERNAL_FINDINGS_V1.md`, `research/HSN_EXTERNAL_PROTOCOL_V1.md`, `dataset/external_hsn/manifest.csv`, `results/hsn_external_v1/verification.json` and the saved full curves before stating a new result. All 100 original High Sierras FLACs were hashed/decoded; the frozen predicted-label coverage policy retained 12/21 expert-documented species at a 5% FLAC byte cap versus 5/21 for smallest-first, and 16/21 versus 6/21 at 10%. This is one field collection, not proof of classifier generalization, network deployment, STRC, or complete FIDES superiority. Its recordings appeared in prior BirdCLEF/Kaggle test material; BirdNET training overlap cannot be excluded. The original OGG cohorts remain separate and have different within-species depth trade-offs. Do not tune on the now inspected HSN result.

The earlier curated-clip record is `research/BIRDNET_FINDINGS_V1.md`: pinned official BirdNET 2.4 scores and frozen byte-budget policies on separate 150/14, 225/8 and 250/25 collections. The predicted-label coverage policy improves metadata primary-label breadth at several low caps but lowers macro per-species recording retention. It is an offline, curated-archive result, not a validated full FIDES deployment or independent field-classifier test. The original capstone notebooks and historical slide metrics remain separate. For new claims, read exact saved tables and independent verification records, not only prose. Do not tune on any of the now inspected collections.

The user supplied notebooks, BirdCLEF archives, metadata, prototype audio, presentations, reports, and a simulation plan. The 196-run audio IDs are present in the BirdCLEF archive; the 150-file dataset is a separate 14-species subset. The 161/61/BirdNET/AFC headline claims remain unverified. No Unity source project is in the inspected capstone tree; a forest-scene screenshot is embedded in the latest deck and shows no verified sensors or network links.
