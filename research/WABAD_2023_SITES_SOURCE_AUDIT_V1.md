# WABAD DUNAS/GLEN/SCHF prospective source audit

**Completed before BirdNET inference or species-retention evaluation, 23 November 2026.** The cohort was fixed from official WABAD v4 `Metadata.csv` by `Recording date = 2023` and `Minutes Annotated = 60`, yielding DUNAS, GLEN and SCHF. This is a metadata-defined site cohort: one DUNAS filename contains a 2022 timestamp. It is not a guarantee that every recording was captured in 2023 or that BirdNET did not train on any source item.

The official [WABAD v4 record](https://zenodo.org/records/20513304) supplied three complete site ZIPs. The download script checked each against its published MD5 and saved its SHA-256: DUNAS 228,206,867 archive bytes, GLEN 157,344,380, SCHF 245,861,934. `dataset/external_wabad2023_v1/archives/archive_checksums.json` is a locally regenerated fetch record; the archives themselves are ignored by Git. The extraction script checked the ZIPs again, joined every WAV basename to the supplied pooled reference, wrote every source member's CRC and archive SHA into the manifest, and fully decoded each audio file with finite samples. The original WAV bytes were not altered.

| Source group | Candidate WAV files | Original WAV bytes | Source annotation rows | Sample rate |
|---|---:|---:|---:|---:|
| DUNAS | 60 | 345,629,280 | 1,718 | 48 kHz |
| GLEN | 60 | 230,555,676 | 753 | 32 kHz |
| SCHF | 60 | 345,629,280 | 884 | 48 kHz |
| **All** | **180** | **921,814,236** | **3,355** | All mono |

All 180 files passed full decode, size, archive membership and SHA-256 checks. Their SHA-256 digests are unique, so exact-copy STRC has zero removals for this new pool as well. Zero audio files are excluded. The machine-readable source record is `dataset/external_wabad2023_v1/manifest.csv` (SHA-256 `2e2275f2797b8e5bbe885fd4e2015a2f79097a09e74232b60498db7ab16e5d0c`) and `source_audit.json`. The three downloaded archives and extracted WAVs remain ignored source media; rerun the versioned download/extraction scripts under the source license to reconstruct them.

Before model inference, an annotation-geometry scan found 20 source anomalies: one DUNAS zero-frequency-width box, one SCHF zero-time-width box and 18 GLEN boxes extending beyond the nominal 60-second recording. Their categories, filenames, bounds and source row positions are saved in `dataset/external_wabad2023_v1/invalid_annotation_geometry.csv`. The frozen primary expert endpoint will exclude **those boxes only**, leaving 3,335 valid boxes and all 180 audio candidates. No expert-species denominator or model-selection result was calculated during this source audit. The source record lists the collection's CC BY-NC 4.0 terms; source audio is not redistributed in this Git repository.
