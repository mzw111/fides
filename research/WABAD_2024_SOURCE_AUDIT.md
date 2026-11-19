# WABAD 2024 two-site source audit, before model scoring

Completed 19 November 2026 under the pre-outcome [WABAD-2024-60-v1 protocol](WABAD_2024_PROTOCOL_V1.md). The [official WABAD v4 Zenodo record](https://zenodo.org/records/20513304) supplies the original DEVA and PGF ZIP archives, site metadata and pooled expert annotations under **CC BY-NC 4.0**. The protocol chose every site whose official `Recording date` field is `2024`: DEVA and PGF, both in New Caledonia. No files or sites were selected by model score or expert species outcome.

| Source component | Integrity result |
|---|---|
| DEVA.zip | 115,470,683 bytes; published MD5 `0551f4f5de89ae26edfef7cdc2108cd0` matched; SHA-256 `b54bead865104f24ebecca4094f15d60f972957314c7fdd396d6e12b70f3a18f` |
| PGF.zip | 132,219,252 bytes; published MD5 `a0c8d5666c61d55bae0392c10b5b5f33` matched; SHA-256 `3d081c2ef8c41ffdbd73178e01f22dcfcb1e5612a732aaa14f2f2b0fdc38e2c7` |
| Metadata.csv | Published MD5 `e2b7d4f52a955ee5d6e2c6b7e8444ee6` matched; original file retained byte for byte |
| Pooled annotations.csv | Published MD5 `b9e5d87885ee87b10fd93bee70fab534` matched; original file retained byte for byte |

Both ZIPs contain the **30** expected WAVs referenced by the pooled annotation table, plus **120 non-WAV files** across the two archives (source Audacity annotation material). Every WAV archive member passed ZIP CRC extraction, exact member-size and SHA-256 recording, and **full** decoded-sample traversal with finite samples. All 60 SHA-256 hashes are unique. All 60 filenames join source annotations and site metadata; there are **zero exclusions or missing joins**. Each is a 60-second, 44,100 Hz mono WAV. The complete original WAV byte denominator is **317,546,280**. The per-file original WAV byte cost, hash, sample rate, channel count, duration, source archive, annotation count and source license are in `dataset/external_wabad_v4/manifest.csv`; `dataset/external_wabad_v4/source_audit.json` carries the machine-readable audit.

The selected sites have **1,243** expert annotation rows: 729 DEVA and 514 PGF, covering **33 distinct source scientific names combined** (19 in DEVA; 26 in PGF). Every selected row has a nonempty species, positive time span and frequency range, and bounds within the fully decoded WAV duration and Nyquist frequency. The 33-species combined endpoint is a count of expert-*documented* names, not proof that all unannotated species are absent. The per-site denominators remain separate. This is a source audit, **not** a BirdNET inference or selector outcome.

Reproduce from a fresh checkout by running `research/fetch_wabad_reference_v4.py`, then `research/download_wabad_sites_v4.py`, then `research/extract_wabad_2024.py` from the repository root in the pinned environment. The download script regenerates the ignored original ZIP files and `archives/archive_checksums.json`; the extractor refuses to overwrite an existing audio directory or manifest. The original reference CSVs are committed with Git attributes that disable line-ending conversion, so their published checksums survive cloning.
