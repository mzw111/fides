# A2O independent-source audio and reference audit

**Source validated on 24 November 2026, before A2O BirdNET inference or FIDES selection outcomes.** The cohort is the complete FLAC membership of [Annotated Avian Acoustics from the Australian Acoustic Observatory, Zenodo v1](https://zenodo.org/records/23108062). This is a separate released source collection from HSN, CEB and WABAD. The source credits expert annotation by Brendan Doohan and original collection by the Australian Acoustic Observatory. The released materials state CC BY 4.0 terms; original audio remains Git-ignored and must be fetched from the source.

| Integrity item | Checked value |
|---|---:|
| Complete ZIP bytes | 973,349,954 |
| Published and observed ZIP MD5 | `1a62d2683b72c7dc7922ece818840b29` |
| ZIP SHA-256 | `c73bbccf40b37d1ab20032721dad130204d851df7f3fb7a8fbcb3145e27c44b9` |
| ZIP members / original FLACs | 202 / **156** |
| Original extracted FLAC bytes (upload denominator) | **972,609,810** |
| FLACs hashed, fully decoded and joined to recording metadata | **156/156** |
| Distinct audio SHA-256 hashes / excluded audio | **156 / 0** |
| Exact SHA-256 overlap with prior HSN, CEB and WABAD field manifests | **0** |
| Sample rate / channels | 22,050 Hz / mono for every FLAC |
| Decoded audio duration | 42,604.842267574 s total (about 11.83 h); 30–355 s per file |
| Geographic source sites / nonempty point directories | 10 / 39 |
| Expert reference rows | 45,971: **22,668 positive** and 23,303 explicit negative |
| Distinct positive expert scientific names | **157** |
| Positive intervals outside decoded audio | **0** |

The published source page describes approximately 13 hours, 173 species and 22,828 bounding boxes. The **complete ZIP audited here** yields 42,604.842267574 decoded seconds, 157 distinct positive scientific names and 22,668 positive interval rows. These are different quantities; neither description was silently substituted for the other. The released CSV is `hoplite_annotations.csv` and contains time intervals and `positive`/`negative` labels, **not frequency bounds**. Only exact positive scientific names that match the released `species.csv` contribute to the FIDES species-presence endpoint. Explicit negative rows are preserved but never counted as detections. The primary denominator and all policies were fixed before retention outcomes.

One source geometry anomaly is preserved in `dataset/external_a2o_v1/invalid_annotation_geometry.csv`: 156 negative-only rows on one Bowra recording end at 260.0 s, 0.157732426 s beyond its decoded 259.842267574 s. **No positive bird interval is affected.** The pre-inference amendment in `A2O_INDEPENDENT_FIELD_PROTOCOL_V1.md` retains the original recording and all valid positive rows; it does not fabricate a clipped positive event.

The exact numeric point ID crosswalk maps all selected audio to ten geographic source sites. Three Mourachan point condition/name labels disagree between `recording_locations.txt` and deployment metadata, although the geographic site is Mourachan in both. The secondary site-allocation selector uses only this undisputed geographic site, not disputed dry/wet point identities. The released recording metadata have 9 files from 2019, 62 from 2020, 45 from 2021, 29 from 2022 and 11 from 2023; none of these 156 is source-dated 2024. Thus this independent source does **not** establish BirdNET 2.4 training-set separation.

The regenerable manifest is `dataset/external_a2o_v1/manifest.csv` (SHA-256 `7434d5db7d065cf63b8bc2239af4290bcd9bd83a8d81c9655773f82a4cc09821`). Each row records exact source member, local unique filename, recording key/date, geographic site, SHA-256, FLAC bytes, decoded duration, sample rate, channels, source URL and license. `dataset/external_a2o_v1/source_audit.json` records the ZIP and reference hashes, site/year counts, row types and anomaly ledger hash. Regenerate with `python research/download_a2o_v1.py` followed by `python research/audit_a2o_source_v1.py`; both reject unexpected source changes and preserve original bytes.

This audit establishes source integrity and reference eligibility, **not** a species-retention result, fog deployment, same-event sensor deduplication or biological novelty score. The source intentionally prioritizes acoustically complex spring recordings, which limits inference to arbitrary continuous field streams.
