# FIDES submission gates, 19 November 2026

## Paper now supportable

Submit an **offline, fixed-collection study of complete soundscape selection under equal original compressed-file byte caps**. The endpoints are expert-documented species retained in High Sierras (100 files, 21 species) and CEB (147 files, 58 valid species), reported separately. The primary selector uses predicted-label coverage gain per byte. Include every cap, matched baselines, actual selected bytes, random-seed distribution, and the CEB losses. Neither field collection supports new-site generalization or a complete FIDES fog/network claim.

## Priority order

1. **Freeze evidence table.** Cross-check every manuscript number and plotted point against `metrics.csv`, `selections.csv`, `per_species.csv`, both `verification.json` files, and the frozen source manifests. Preserve the 19 November correction to the CEB findings table. Stop the submission build if any plotted or reported value lacks a saved row and denominator.
2. **Complete reproducibility package.** Capture the exact Git revision, clean environment lock, model SHA, dataset/archive references and hashes, commands, and regenerated figures. Re-run the independent verifiers in a fresh output location if needed. Do not change the frozen policy to improve results.
3. **Finish manuscript.** Turn `MANUSCRIPT_DRAFT_V1.md` into venue format. Add full nine-cap tables or supplement, data/provenance table, selected-byte utilization, species-file and species-window depth, a clear objective equation, and a source-to-figure mapping. Expand the literature review from original papers and verify all citations. Include the mixed CEB curve in the main text.
4. **Check interpretation.** Investigate BirdNET training overlap as far as published model provenance permits. State unresolved overlap plainly. Obtain author and supervisor review of the target venue, title, claims, limitations, authorship, licensing, and data/code availability statement.
5. **Optional stronger validation.** Before inspecting outcomes, freeze a third independent expert-annotated collection with site identities and documented model-training separation. Use the same policies and byte caps. This is needed before broad site-transfer claims, not before accurately publishing the existing fixed-cohort comparison.

## Submission stop conditions

- Any primary result is not reproducible from a saved row and verified source join.
- A figure hides a policy loss or pools the 21- and 58-species denominators.
- Text presents the label-aware oracle as deployable, BirdNET scores as truth, or the offline evaluation as fog/network performance.
- Historical 161-item STRC or unvalidated SNS/AFC metrics are used as experimental support for this paper.

The existing manuscript is a working draft. No venue, submission, or accepted result is implied.
