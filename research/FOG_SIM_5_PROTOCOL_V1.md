# FOG-SIM-5-v1: deterministic five-sensor batch model

Frozen 19 November 2026 before model output. This is a **synthetic, algorithmic fog/queue demonstration** over real audio-derived file sizes, hashes, BirdNET scores and acoustic SNS scores. It is not a physical deployment, NS-3 result, Unity result, real sensor network or measured latency/energy claim.

## Event construction

- Select the first 20 filenames in sorted `dataset_manifest.csv` order, independent of labels and model scores. Create one observation for each source. Assign `synthetic_sensor_id = S1..S5` round-robin and synthetic capture times 0, 30, ..., 570 seconds.
- Add one explicitly synthetic exact duplicate of the first source, captured at 15 seconds by `S2`, with the same source recording ID/hash and original OGG byte size. This is a constructed second observation of a file, **not** evidence that two real sensors captured the same ecological event.
- Model sensor-to-fog arrival as capture time + 0.1 seconds. The fog batch closes at the last arrival + 1 second. These are declared assumptions.

## Fog and link decisions

- Compare exact-hash STRC off/on. When on, keep the earliest arrival per SHA-256, tie by observation ID. Near-STRC remains disabled after failed validation. BirdNET model scores and SNS values are read from the independently verified integrated 150-file trace; the simulation does not rerun or time inference.
- On each STRC state, run full transmission at 100% input bytes and, at 50% of all **21 input-observation OGG bytes**, run smallest-first, confidence-first, AFC `(0.65 confidence + 0.35 normalized acoustic difference)/bytes`, predicted-label coverage per byte, and random order over seeds 0–9. Every policy sees the same observations within its STRC state and uses the same 50% cap. Whole files that do not fit are skipped.
- Model one fog-to-cloud serial link at 256,000 bits/s, 0.1-second propagation delay, no loss, no packet or metadata overhead, and no deadline. Start transmission at fog batch close. Record start, finish and cloud receipt for each selected observation in selection order. All selected observations are delivered by construction.

## Saved metrics and checks

Save the input event table, every policy's selected observation IDs, status/reason for every observation, byte cap, selected OGG bytes, source-recording IDs retained, metadata primary species represented, queue timeline, and assumed-time metrics. Count a duplicated source only once for source/label retention. Byte reduction is relative to all 21 input-observation bytes. Report the effect of exact STRC on byte use and content separately. The same sample selection and assumptions must reproduce identical CSV bytes.

Stop if a manifest/file/score hash mismatches, a source label is invented, an observation is missing or double-selected, a cap is exceeded, the exact duplicate's hash differs, STRC-on retains both exact copies, STRC-off removes one, 100% full transmission fails to deliver all eligible observations, or any receive timestamp precedes send completion. No network reliability, bandwidth adaptation, energy, real-sensor deduplication or 50-node scaling is implied.
