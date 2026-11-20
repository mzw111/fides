# FIDES submission gates, 20 November 2026

## Evidence-backed paper scope

The current paper is an **offline, fixed-collection comparison of complete soundscape selection under matched original-file byte caps**. Report High Sierras (100 FLAC/21 expert names), CEB (147 FLAC/58 valid expert names), and WABAD 2024 DEVA+PGF (60 equal-size WAV/33 expert names) separately. The frozen predicted-label coverage policy is **conditionally useful**, not consistently best: it wins selected low-cap comparisons on HSN/CEB but trails acoustic facility at 5–10% and confidence-first at 10% on WABAD. Keep WABAD site splits and its filename-tie artifact in the main result narrative. The current draft is `MANUSCRIPT_DRAFT_V2.md`; v1 preserves the earlier two-collection state.

## Required before submission

1. **Freeze and verify every claim.** The three field `verification.json` records must pass against the committed metric, selection, source and code hashes. Re-run `research/verify_manuscript_table_v2.py` and `research/verify_wabad_findings_v1.py` after any prose/table changes. Every plotted point must originate from the verified saved metrics. Do not pool FLAC, WAV or OGG byte denominators or sum overlapping site species counts.
2. **Prepare a reproducibility package.** Record the final Git revision, clean environment lock, pinned BirdNET 2.4 FP32 file hash and configuration, source DOI/license/archive checksums, 60-file WABAD manifest, exact commands, output hashes, and source-to-figure mapping. Confirm a fresh checkout can regenerate the field evaluation with locally downloaded source audio; original WAV/FLAC media need not be redistributed by this repo.
3. **Complete scientific reporting.** Include all nine caps in the supplement, actual selected bytes and file counts, 100-order random distributions, independent species-file/window depth, the CEB confidence-first wins, WABAD acoustic wins, and the WABAD uniform-cost tie issue. State the 18/33 WABAD exact-name match as a string sensitivity check, not a validated taxonomy crosswalk. Explain that WABAD's 2024 dates give a temporal model-training separation argument but no item-level proof.
4. **Finish the conference manuscript.** Select a venue whose scope fits an empirical ecoacoustic/edge data-selection study. Verify and format every citation from its original source. Obtain team/supervisor decisions on author order, affiliations, licensing/data availability, claim wording and final submission version. Apply venue limits and visual checks to the final rendered paper.

## Stop conditions

- Any table, figure, source hash, policy choice or denominator fails independent reconstruction.
- A WABAD loss, site split, random comparison or filename tie is omitted to make coverage appear uniformly superior.
- Historical 161-item STRC claims, the synthetic queue model, or unvalidated biological SNS scores are used as real field/system performance evidence.
- The label-aware CEB oracle is presented as operational; fixed BirdNET scores are presented as expert truth; two WABAD sites are presented as geographic generalization.

The offline experiment and manuscript draft are complete enough for technical review. No conference submission or acceptance is implied.
