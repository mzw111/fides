# How the original FIDES presentation connects to the paper experiment

**Working research note, 23 November 2026.** This is a narrative map, not a substitute for the checked result tables or a claim that the entire original FIDES system was field validated.

## The question in plain language

A fog computer receives many bird sound recordings, but has room to upload only a small number of bytes. We want the uploaded recordings to preserve as many **expert-documented bird species** as possible. At the same fixed byte limit, which complete files should it send? The byte limit itself causes the large transmission reduction; a better selection rule keeps more documented biodiversity **within that same limit**.

## Slide architecture → measured work

| Original presentation stage | Current implementation and evidence |
|---|---|
| **Edge → Fog** | Original recordings are treated as arriving at a fog-side workstation in an offline experiment. Actual recorders, real-time arrival and hardware throughput are not measured. |
| **STRC** | Exact SHA-256 equality safely detects byte-identical copies. There are zero such repeats in 307 existing expert-annotated field files and zero in the new 180-file source audit, so its measured incremental saving on these originals is **zero**. The presentation's 161-example near-duplicate result remains unreproduced; two later source-grouped near-duplicate tests failed safety/recall gates, so that rule does not discard field data. |
| **BirdNET** | The official pretrained BirdNET acoustic 2.4 model produces label scores for every candidate audio file with pinned settings. These scores are only decision inputs; the independent expert annotations judge outcomes. BirdNET confidence is not assumed to equal ecological value. |
| **SNS / acoustic information** | The older SNS rule computes how different a file is from its nearest acoustic neighbor, but it has no independently validated biological-rarity label. The new AFC also uses unlabeled acoustic similarity to cover different types of sounds. This is acoustic representativeness, not proof of biological novelty. |
| **AFC / upload decision** | A fixed rule greedily chooses whole files by the marginal gain of normalized predicted-label coverage plus acoustic representativeness **per original byte**, subject to the same cap as all baselines. A separately frozen site-proportional version asks whether dividing capacity by source site helps. The historical 0.65-confidence/0.35-SNS heuristic remains a comparison, not a justified optimum. |
| **Cloud / outcome** | We count actual selected original bytes and independently annotated species retained in those files. Network latency, packets, energy, delivery and a 50-node Unity model are outside this paper's measured claims. |

The [mathematical note](../research/FIDES_FUSION_MATHEMATICAL_NOTE_V1.md) defines the new selection objective and its limits. The [frozen protocol](../research/FIDES_STRC_AFC_FUSION_PROTOCOL_V1.md) fixes cohorts, caps, baselines, zero-area handling and independent verification before the new-site outcome.

## What the checked exploratory results say

At a **5% cap** of each collection's own original bytes, the new hybrid AFC retained 16/21 documented High Sierras species versus 12/21 for predicted-label coverage alone and 5/21 for smallest-first. On Central European Birds it retained 31/58 versus 29/58 and 11/58, tying confidence-first at 31/58. On WABAD 2024 it retained 11/33, whereas acoustic-only retained 14/33. At **10%**, the corresponding hybrid results were 17/21, 38/58 and 16/33; WABAD acoustic-only retained 19/33. The [full-cap curves](../results/fides_strc_afc_fusion_v1/fusion_species_curves.svg) and [source table](../research/FIDES_STRC_AFC_FUSION_EXPLORATORY_FINDINGS_V1.md) preserve the losses and exact bytes.

These three datasets were already inspected before this hybrid was designed, so their new-policy comparison is **exploratory**. The next test has 180 independently source-validated original WABAD WAVs from DUNAS, GLEN and SCHF, selected by site metadata. Its BirdNET/selection/species outcome is pending. No weight or site share will be changed after viewing it. It is a new-site follow-up within WABAD, not a fourth independent dataset. A preliminary 20-box nominal-duration flag was corrected before model outcomes: 18 GLEN boxes are valid in their longer decoded WAVs; the primary endpoint excludes only two zero-area boxes, and all 180 audio files remain.

## Honest paper contribution

A defensible combined manuscript can offer: (1) a traceable fog-side STRC–BirdNET–acoustic–AFC design; (2) an audit showing where exact redundancy is absent and near-duplicate deletion is unsafe; (3) matched-byte, independently checked comparisons of multiple upload policies against expert bird annotations; and (4) a prospective new-site test of the fixed hybrid and site allocation. Its mathematical objective uses established coverage ideas, and the large nominal byte saving comes from the cap. The contribution depends on **which policy retains information at that cap**, including where it fails. The current three-dataset manuscript remains the fallback verified paper if the new hybrid does not generalize.

For the mentor: “We kept the FIDES pipeline from the previous slides, but tested the pieces we can measure. Exact-copy STRC is safe but found no real repeats in these field recordings. BirdNET and acoustic features run at the fog-side decision point, and AFC chooses complete files under the same upload-byte limit as simple alternatives. The new combined rule looks better on two previously studied collections but worse on one, so we froze a fresh three-site test before claiming it helps generally. Our paper measures species information preserved per upload budget, not network speed or a Unity deployment.”
