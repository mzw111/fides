# FIDES: architecture, pivot, application and paper framing

**Working title:** **FIDES: Auditing Fog-Side Bird Soundscape Selection Under Upload Byte Budgets**

**Realistic motive:** A remote wildlife recorder can collect far more audio than a limited uplink can send. A nearby fog computer can examine a batch and decide which **complete original recordings** to upload. The paper asks whether that decision retains more bird species documented by independent experts than simple selection rules when every rule has the same compressed-byte allowance. It does not assert that more detected species equals total ecological value or that every bird in an unselected recording was absent elsewhere.

## Architecture: vision and measured subset

```text
Field recorder(s)             Fog decision computer                        Cloud archive
original soundscapes  ──►  exact SHA-256 STRC gate  ──►  chosen complete files  ──►  stored audio
                              │
                              ├─► pinned pretrained BirdNET 2.4 scores
                              ├─► unlabeled acoustic profile (SNS input)
                              └─► AFC ranking under original-byte cap
                                      │
                                      └─► saved choices and actual bytes
Expert annotation files ───────────────────────────────────────────────► offline evaluation only
```

The evaluated part runs on a workstation **as an offline fog proxy** after a fixed candidate batch is available. STRC removes only files with identical SHA-256 audio bytes. BirdNET produces predicted labels and confidence scores from each three-second segment. The acoustic profile is a 64-dimensional log-mel summary; it measures acoustic resemblance to the candidate pool, **not biological rarity**. AFC greedily chooses a whole file if it fits the remaining byte cap. The fixed hybrid values half normalized predicted-label coverage and half acoustic facility gain per original byte. The expert reference is withheld from selection and used only afterward to count documented species in uploaded files. The source files, decisions, bytes, model scores and results are saved and independently checked.

The diagram is a **deployment interpretation**, not a report of installed sensors, network transfers or cloud latency. Available experiments do not establish on-device BirdNET throughput, memory, energy or online scheduling. The selection rules presently see the whole fixed batch, so a streaming fog implementation would require additional engineering and measurement.

| Original FIDES block | What the current paper actually tests |
|---|---|
| Edge recorders | Released field recordings stand in for captured audio; recorder operation is not measured by us. |
| STRC | Exact byte-identical SHA-256 copies only; unsafe acoustic near-duplicate deletion is disabled. |
| BirdNET | One pinned pretrained model supplies predictions at the fog decision stage; the team did not train it. |
| SNS | An unlabeled acoustic resemblance score helps rank diverse sounds; biological rarity is unverified. |
| AFC | Fixed whole-file ranking under a real compressed-byte cap, compared with simpler rules. |
| Cloud and network | Saved selected-file IDs and byte totals are evaluated offline; packet delivery, energy and latency are not measured. |
| Unity scene | Historical visualization concept; no verified 50-sensor performance result. |

## Why the original FIDES claim changed

The first slides proposed a broader Edge → Fog → Cloud system: near-duplicate STRC, BirdNET recognition, SNS novelty, AFC upload control and a 50-sensor Unity demonstration. That is still the motivation. The slide's 161-example STRC and 43-of-56 upload figures could not be traced to a reproducible manifest and result table. Later source-grouped near-STRC tests missed many altered copies and flagged distinct recordings, so automatic near-duplicate deletion was unsafe. No same-event cross-sensor labels exist to validate that stage. SNS has acoustic-distance scores but no independently verified biological-novelty or rarity labels. No measured 50-sensor fog or network deployment was supplied.

We therefore narrowed the paper to a question that the available evidence **can answer directly**: under identical allowances of original-file bytes, which policy retains the most independently annotated species? The paper still includes STRC and AFC: it audits the conservative exact-copy STRC stage (zero repeated originals in five field pools) and compares the fixed hybrid AFC with prediction-only, acoustic-only, confidence, size and random baselines. It reports the hybrid's losses as well as its exploratory gains. The separately released A2O source passed its frozen complete-audio test and independent checks; prediction-only retained 64/157 versus hybrid 62/157 species at 5%, while hybrid retained 83/157 versus prediction-only 75/157 at 10%.

## Applications and scope

Possible applications are remote reserve soundscape archiving, field-station upload queues and scientist review queues where original audio must remain available for later listening or reanalysis. The output is a ranked set of whole files under a stated byte limit. Deployment suitability requires measuring fog hardware capacity and ecological sampling effects; the current comparisons only assess retrospective selection on released datasets. The method should not be sold as a rare-species detector, an automatic biodiversity census, or a verified cross-sensor duplicate suppressor.

## Why Unity or network simulation is not required for this paper

The paper's dependent variable is **expert-documented species retained among selected real audio files**. Its cost is the **actual original compressed bytes** of those selected files. Both can be computed and checked without inventing packet rates, delays, sensor schedules or a visual scene. A Unity animation cannot validate this ecological endpoint. A network simulation would be needed if the paper claimed reduced latency, energy, delivery failures, online adaptation or 50-node scalability; this draft makes none of those claims. The existing five-sensor Python queue model is synthetic and remains a separate illustration.

## Defensible contribution and remaining boundary

This is an empirical, reproducibility-focused contribution: a fixed fog-side selection formulation, safe exact-copy audit, expert-label retention under matched original-byte caps, four source datasets, complete budget curves, and frank transfer/failure analysis. Predicted-label coverage has repeatedly beaten smallest-first at tight caps, but confidence or acoustic baselines sometimes win. The equal-weight hybrid's HSN/CEB gains did not consistently carry over to new WABAD sites. On separately released A2O, the unchanged hybrid helped at 10% but lost to prediction-only at 5%. The work does **not** introduce a new optimizer theorem or prove that the full original FIDES deployment works.
