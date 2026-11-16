# CEB test-soundscape source audit (before model outcomes)

Checked 16 November 2026 against the official [Zenodo 21821133 version 1.1](https://zenodo.org/records/21821133). This is a **separate** Central European Birds test collection, not part of the earlier High Sierras or BirdCLEF 2023 cohorts. The record identifies test soundscape audio and annotations as CC BY 4.0 and distinguishes them from the separately licensed Xeno-canto training audio.

## Exact source identity and joins

The official `test_soundscape.tar.gz` has **489,812,822** archive bytes, published MD5 `82596a26bafe944c70d8789bf7456ead`, and locally verified SHA-256 `9100d0b66c510814b0f5fec8bb4909f545fda3dd45be7de486b2f0ed7c29bd34`. The official `test_soundscape.csv` has published MD5 `f572155ae41714e17b218e95d97b1ce9`; it and the source schema, species counts and vocalization-type JSON matched their published checksums. `dataset/external_ceb/reference/download_checksums.json` records the exact reference hashes.

The TAR has **147/147** original FLAC members and no extra members. Its source paths exactly match the **147** distinct paths in the test CSV; all flattened basenames are unique. All **147/147** FLACs were extracted byte-for-byte, SHA-256-hashed and fully decoded; **zero excluded**, **zero duplicate audio hashes**, and **zero annotation intervals beyond actual audio duration**. The manifest records **493,367,331 original FLAC bytes**. Every file is mono, 28,000 Hz, 180.041143 seconds. `dataset/external_ceb/manifest.csv` stores the archive member path, local basename, hash, source byte size, audio properties, reference counts, license, and archive hash. The original compressed audio and archive are local and ignored by Git.

## Label audit and primary endpoint boundary

The official CSV has **15,064** annotation rows across all 147 files: **15,046 `valid`** and **18 `zero_area_box`**. The [source schema](https://zenodo.org/records/21821133) calls the latter degenerate point boxes and instructs users to filter them from detection evaluation. They remain in the original CSV and per-file manifest counts. The frozen primary endpoint uses only valid boxes: **58** scientific names and **1,018** distinct species-file presences. One of the CSV's 59 names, `Luscinia megarhynchos`, appears only in a zero-area box and is outside the primary denominator. No exact duplicate annotation rows or multi-species test rows were found. All source annotation licenses read `CC-BY 4.0`.

The pinned BirdNET 2.4 English label list matches **55/58** valid source scientific names exactly. The non-exact names are `Astur atricapillus`, `Coloeus monedula`, and `Phylloscopus sibillatrix`. The primary all-58 label endpoint retains these as supplied and does not infer a synonym. A 55-name exact-vocabulary sensitivity result is frozen separately in `research/CEB_EXTERNAL_PROTOCOL_V1.md`. This vocabulary comparison is not a classifier accuracy result.

No BirdNET inference or selection outcome was inspected before the protocol and this source audit were frozen. Source paths and locations are anonymized/coarsened; the test CSV has project code `TE001` throughout, so precise-site generalization cannot be inferred from these rows.
