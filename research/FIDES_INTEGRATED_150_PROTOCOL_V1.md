# FIDES-INTEGRATED-150-v1: offline stage integration protocol

Frozen 19 November 2026 before executing the integration runner. This is a **reconstruction on the already inspected 150-OGG cohort**. Its policy and outcomes were previously evaluated; the integration verifies stage joins and byte accounting, not new held-out efficacy. It must not be presented as a field fog deployment.

## Inputs and stages

1. Validate every source file against `dataset_manifest.csv` and metadata. The cohort is 150 OGG files, 14 metadata primary species, 32,626,231 original OGG bytes.
2. STRC safety gate: group only exact SHA-256 matches and keep the lexicographically first filename. The near-MFCC rule from `STRC-GROUPED-150-v1` is **disabled** because it failed the frozen safety evaluation. Record zero or more exact removals explicitly. No cross-sensor deduplication claim follows from hashes.
3. BirdNET: consume the pinned, saved official acoustic 2.4 FP32 LiteRT file/segment scores from `results/birdnet_scores_150_v1/`, requiring exact manifest, score-row and model hashes. This integration run does not time or rerun model inference. BirdNET scores are predictions, not truth.
4. SNS: for each survivor, use the frozen acoustic RBF similarity in `results/pilot_budget_v1/similarity.npy`; score `1 - max(similarity to another surviving original)` and min-max normalize over survivors, zero when constant. This is **acoustic difference**, not validated ecological novelty.
5. AFC: rank by `(0.65 * maximum BirdNET confidence + 0.35 * normalized SNS score) / original OGG bytes`, filename ties; greedily upload whole fitting files. Run 0, 1, 2, 5, 10, 25, 50, 75, 100% of the original 150-file byte total. Both weights are historical fixed heuristics, not optimized or externally justified.

## Evaluation and controls

The independent metadata label is revealed only after selection. Save stage trace, all selected IDs and bytes, cap, selected byte total, unused bytes and retained metadata primary species. For controls, use existing independently verified same-candidate/same-cap results for random 100 seeds, smallest-first, confidence-first, predicted-label coverage and full transmission; identify exact source tables. Because the 150 files have unique hashes, the integrated AFC choices must exactly match the earlier `fides_inspired_confidence_novelty_per_byte` choices for every cap. Treat any difference as failure, not an improved result.

Stop if source/metadata/score/cache hashes or joins fail, any stage loses a file without a logged reason, a selected set exceeds its cap, or integrated AFC selections differ from the prior verified table. Report stage status explicitly; no sensor IDs, arrival schedule, latency, energy, network delivery or Unity metric is inferred. A later discrete-event model must use declared synthetic sensors and measured or stipulated link parameters separately.
