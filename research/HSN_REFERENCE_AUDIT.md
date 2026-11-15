# High Sierras external reference audit (pre-outcome)

Checked 16 November 2026, before BirdNET scoring or selection on this collection.

## Source and identity

Official source: [Zenodo 7525805, version 1](https://zenodo.org/records/7525805), **CC BY 4.0** per the record API. It describes 100 ten-minute field soundscapes selected from ten Sierra Nevada sites and expert bounding-box annotations of recognizable bird calls. The files have appeared in earlier BirdCLEF/Kaggle testing, so possible BirdNET training overlap remains a limitation.

| Official file | Published MD5 | Locally verified SHA-256 |
|---|---|---|
| `annotations.csv` | `0f300f5536784cc34f51f9f42e80756e` | `998f93db39ae67a66ab04eb9efda4213598b1b34157ea15c977d1d3589c4ff07` |
| `species.csv` | `7b534749a91070a9180e7d32be7f3ea9` | `56c5b0efb151052c076413b94dde9a5f33e1ec4885d2fc91840c298fac6c0ff8` |
| `description.pdf` | `4bb248f747fe43a4578052fc7853deaf` | `63ce53547c5427fedbb405d4d33f35c938c677111f04cb3d596f5fb2c2a2e5a9` |

The published archive `soundscape_data.zip` is 1,417,361,859 bytes and has MD5 `b7796e5e28d1f6b1a8bb16f0ba294c9d`. Its 100-entry central directory was read via HTTP byte ranges without downloading the whole archive. The sum of original FLAC member sizes is 1,419,134,791 bytes; these are the intended cost bytes once every member passes extraction and hashing. Full archive MD5 has **not** been locally verified; each extracted member must pass its ZIP CRC and SHA-256 audit.

## Reference structure

- **100/100** ZIP filenames occur in the annotation CSV; no extra annotation filename, duplicate ZIP filename, or duplicate species code was found.
- The CSV has **10,976** annotation rows: **10,296** named-species call boxes and **680** `????` unidentified calls. `species.csv` has 21 named bird species plus an `unknown` row. All 21 scientific names match the pinned BirdNET 2.4 English label list exactly; this checks vocabulary, not recognition performance.
- All annotation times are within 0–600 seconds and none have end before start. **63** rows have equal start and end after source rounding (62 named, 1 unidentified). No exact duplicate annotation rows were found. The frozen protocol counts these point boxes for whole-file presence and defines their five-second-window handling separately.
- All frequency bounds fall within 0–16,000 Hz, with no inverted range. One box has equal low/high frequency after source rounding. The 63 time-point boxes occur in 18 files.
- Every file has at least one named species; the per-file distinct named-species count ranges from 1 to 8. No file or label has been excluded.
- There are **362** named species-file presences. Six named species occur in exactly one source file each, so low-budget species coverage is sensitive to retaining particular files. This is a property of the frozen reference, not a policy outcome.

## Completed full-audio gate

`dataset/external_hsn/manifest.csv` has exactly 100 rows and 100 distinct SHA-256 hashes. All 100 source FLACs passed ZIP CRC, size, full decode, duration/channel/rate extraction and annotation join, with **zero excluded files**. The sum of actual original FLAC bytes is **1,419,134,791**. All files are mono 32 kHz. Eighteen are 596.005344–597.002687 seconds rather than exactly 600; the other 82 are 600 seconds. No annotation extends beyond its file's actual duration. `manifest_for_birdnet.csv` adds an empty `xc_recording_id` field solely for the existing score-cache script; HSN files are not Xeno-canto recordings. A clean-runtime single-file smoke check processed a complete HSN FLAC with zero unprocessed files. No BirdNET prediction or selection outcome is claimed by this audit.
