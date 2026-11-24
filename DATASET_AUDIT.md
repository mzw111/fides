# FIDES dataset audit

## Pending A2O independent-source validation, 24 November 2026

The complete [A2O v1 Zenodo archive](https://zenodo.org/records/23108062) was fixed before FIDES outcomes. Its remote directory provisionally lists 156 FLACs across 39 nonempty point folders; the released metadata list ten geographic sites and recording years 2019–2023. A provisional schema check found 22,668 positive and 23,303 explicit negative time-interval rows in `hoplite_annotations.csv`, with no frequency columns; three Mourachan point names disagree between location and deployment metadata but share geographic site. These observations are **not yet a source-validated experiment denominator**. The 973,349,954-byte ZIP download, published MD5 `1a62d2683b72c7dc7922ece818840b29`, full CRC/decode, exact audio/reference joins and source overlap audit are required before BirdNET inference. Do not quote the source page's aggregate species or box counts as this selected archive's verified endpoint. See `research/A2O_INDEPENDENT_FIELD_PROTOCOL_V1.md`.

## Completed WABAD new-site source audit, 24 November 2026

The predeclared metadata rule (`Recording date = 2023` and `Minutes Annotated = 60`) selects DUNAS, GLEN and SCHF, with 60 referenced WAV filenames and 1,718/753/884 pooled annotation rows, respectively. One DUNAS filename encodes 2022, so the metadata year does not mean every member was recorded in 2023. All three official ZIPs passed published MD5 checks; all **180/180** original mono WAVs (921,814,236 bytes) passed SHA-256, full decode, archive membership, and reference/audio-bound joins. All 180 hashes are unique and zero audio files are excluded. A preliminary nominal-duration scan before BirdNET inference flagged 20 boxes: one DUNAS zero-frequency-width, one SCHF zero-time-width and 18 GLEN ends beyond nominal 60 seconds. Full decodes showed all 18 GLEN boxes beyond nominal 60 seconds are inside their actual WAVs. The superseding primary endpoint excludes only the two zero-area boxes, keeps all 180 WAVs, and includes **3,353 valid boxes documenting 60 distinct expert species**. The 60-species denominator was fixed before selection outcomes; expert labels were never used to choose files. Source details and reproducible manifest are in `research/WABAD_2023_SITES_SOURCE_AUDIT_V1.md`, `research/WABAD_2023_FUSION_FINDINGS_V1.md` and `dataset/external_wabad2023_v1/`.

## WABAD 2024 source cohort, 20 November 2026

Under the pre-outcome WABAD protocol, the only official sites with `Recording date` exactly `2024` were DEVA and PGF, both in New Caledonia. All **60/60** original WAVs (30/site) passed published archive MD5, per-file SHA-256, ZIP CRC, full decode and annotation joins; zero excluded or duplicate hashes. All are 60 seconds, 44.1 kHz, mono and exactly **5,292,438 bytes each**; total original WAV cost **317,546,280 bytes**. Their **1,243** valid expert boxes document **33 distinct scientific names combined**, 19 in DEVA and 26 in PGF (site counts overlap). No selected source row has an empty label, zero-area box or out-of-audio/frequency bound. Exact BirdNET-vocabulary string matches cover 18/33 names, not an adjudicated taxonomy mapping. Source license is CC BY-NC 4.0. See `research/WABAD_2024_SOURCE_AUDIT.md`, `dataset/external_wabad_v4/manifest.csv` and `dataset/external_wabad_v4/source_audit.json`. Original ZIP/WAV bytes stay Git-ignored; raw source reference CSV bytes are committed without line-ending conversion. Keep this WAV byte denominator separate from FLAC/OGG cohorts.

19 November 2026 metadata-format note from the 225-source STRC follow-up: eight `train_metadata.csv` author cells have a trailing space absent in the validated 225-file manifest (XC336628, XC364462, XC467987, XC467988, XC468000, XC468001, XC605875, XC659643). XC IDs and scientific names join exactly; author disjointness was checked after trimming surrounding whitespace only. The source CSV and manifest were not edited. See `research/STRC_EXTERNAL_225_FINDINGS_V1.md`.

## New external field collection, 16 November 2026

`dataset/external_hsn/` is the separate [High Sierras Zenodo v1](https://zenodo.org/records/7525805) expert-annotated field-soundscape collection (record API license CC BY 4.0). All **100/100** original FLACs passed ZIP CRC, SHA-256, full decode and unique annotation filename join; zero excluded or duplicate hashes. The manifest records **1,419,134,791** original FLAC bytes, mono 32 kHz, 82 files of 600 seconds and 18 of 596.005344–597.002687 seconds. The source has 10,976 bounding boxes: 10,296 named calls from 21 species, 680 unidentified `????`, and 63 zero-duration rows after timestamp rounding. There are 362 named species-file presences; six species occur in only one file. No annotation extends beyond the actual file duration. The source files, archive index, hash manifest, point-event convention and limitations are documented in `research/HSN_REFERENCE_AUDIT.md` and `research/HSN_EXTERNAL_PROTOCOL_V1.md`. Original audio is local and Git-ignored; reference CSV/PDF, archive index and manifest are tracked. This source is independent of the BirdCLEF 2023 OGG cohorts as a collection, but prior BirdCLEF/Kaggle use means BirdNET training overlap cannot be excluded. Never pool its FLAC denominator with the earlier OGG datasets.

## Execution collections added after the initial audit

- The separately reserved 225-file collection is under `dataset/reserved_author_disjoint/`. It has eight metadata primary species, 56,775,522 original OGG bytes, complete audio/metadata joins and unique hashes. Its authors and XC IDs were absent from the initial 150-file collection; the full validation report and archive-member map are saved there.
- The third collection is under `dataset/third_author_disjoint/`. The first frozen 30 species × 10 authors design failed a metadata-only feasibility gate at 25 species; this is preserved in `research/THIRD_COHORT_ATTEMPT.md`. Version 2 fixed 25 × 10 before model outcomes. All 250 original OGG files fully decoded, hashed, uniquely joined to metadata and have distinct SHA-256 hashes; none was excluded. They span 25 primary labels, 250 unique normalized authors and 70,440,802 bytes. No author string or XC ID overlaps either earlier collection. Three records lack coordinates; species, author, license and source URL are present. Audio is ignored by Git, while its manifest, source-member map, metadata and validation report are tracked. The original 5.27 GB archive was read only.
- All three collections are curated BirdCLEF/Xeno-canto clips. Author disjointness is a useful but limited proxy for source independence; it does not establish distinct sites/events or independence from BirdNET training. They have separate denominators and byte totals. See `research/BIRDNET_FINDINGS_V1.md` for results.

Audit date: 2026-11-15. Original audio and metadata were not modified.

## Supplied audio collections

### dataset/

- 150 files, all OGG/Vorbis, mono, 32 kHz.
- Full-decode manifest duration range 2.063687–201.848156 seconds; median 21.041641 seconds; total duration 4,304.409656 seconds. This recomputation supersedes the earlier median noted in the initial audit.
- All 150 filenames match train_metadata.csv by basename and therefore have a metadata row containing species, author, license, source URL, and recording coordinates. There are 14 unique scientific-name labels, 38 authors, and one record with a missing coordinate field.
- Licenses in this subset: 40 CC BY-NC-SA 3.0 and 110 CC BY-NC-SA 4.0. Preserve attribution and noncommercial/share-alike terms when reusing the audio; check source terms before redistribution or publication.
- No exact duplicate file hashes were found within this folder.
- The 150 source IDs all occur in dataset.zip and birdclef-2023.zip. Metadata species counts range from 1 to 21: Pogoniulus bilineatus 21; Tauraco hartlaubi 18; Atimastillas flavicollis 14; Dinemellia dinemelli 14; Serinus flavivertex 13; Spermestes cucullata 13; Motacilla aguimp 11; Turtur chalcospilos 11; Apalis porphyrolaema 9; Cisticola chubbi 9; Tchagra senegalus 8; Bradornis microrhynchus 5; Lybius bidentatus 3; Ortygornis sephaena 1.
- Step 1 full validation recomputed a one-row-per-file manifest. All 150 files fully decoded; all 150 filenames and extracted XC IDs are unique; each XC ID has exactly one metadata row. SHA-256 uniqueness is 150/150. Scientific/common names, author, license, and source URL are populated for every included file. All scientific labels have one consistent common-name string. See DATASET_VALIDATION_REPORT.md and dataset_manifest.csv for per-file records and the reproducible command.
- The manifest sums to 32,626,231 file bytes. Exact decoded duration totals 4,304.409656 s (median 21.041641 s); all files are 32 kHz mono. This full-decode measurement supersedes the preliminary median in the initial audit.
- These are curated recordings, not continuous field sensor streams. Metadata coordinates are recording metadata, not sensor IDs or proof of co-located paired captures. No sensor identity, sensor timestamp, event pairing, or independently verified duplicate label is present.

### finale_capstone_dataset/

- 8 files across WAV, MP3, and M4A; no accompanying metadata/label manifest was supplied.
- wattled_jacana_dup.m4a and wattled_jacana.m4a have identical SHA-256 hashes, directly verifying one exact file copy. This is a constructed duplicate, not a cross-sensor pair.
- This collection is small prototype material and is not the 61-file or 161-example dataset described in the presentation.

## Notebook-linked data and absent provenance

- The 100File runner’s saved conversion output lists 196 XC*.ogg inputs. All 196 IDs match train_metadata.csv and occur under train_audio in birdclef-2023.zip; none overlaps dataset/. The audio is available without another upload, though the notebook’s my_audio_files folder and generated manifest.csv are not materialized. The 196 set maps to only three species: Motacilla flava 142, Haliaeetus vocifer 48, and Threskiornis aethiopicus 6. This class imbalance limits biodiversity-retention interpretation.
- The current-named FINAL runner’s saved output says 196 real files and 264 feature vectors; its current construction cell is unexecuted. Source text targets up to 25 exact and 75 near copies, while the saved 100File execution says 19 exact and 49 near. Preserve that version/run discrepancy.
- The 161-example corpus (61 real + 25 exact + 75 near) has no source manifest or saved audio batch in the supplied materials. The BirdCLEF archive may contain the underlying originals, but the 61 IDs and mapping from each perturbation to its source are not identified, so the benchmark cannot be reconstructed from the archive alone.
- The 50-file embedding notebook lists 50 XC recording IDs and manually assigns five groups of ten. Forty-nine IDs occur in the BirdCLEF archive/metadata; XC232393 does not. Metadata shows that groups correspond to species for all 49 matched recordings (Group1 Eurillas latirostris; Group2 Pogoniulus bilineatus for its nine matched IDs; Group3 Buccanodon duchaillui; Group4 Gymnoris pyrgita; Group5 Atimastillas flavicollis). Same-group pairs therefore mean same-species pairs, not same-event duplicate ground truth.
- train_metadata.csv is a broad metadata table, not a project-specific manifest. The user-supplied 150-file dataset is a separately identified subset and should not be silently substituted for notebook input.

## Leakage and validity risks

1. Grouping by source recording is required for any synthetic perturbation benchmark. The 100File notebook uses shuffled StratifiedKFold on query distances and does not use source groups.
2. The FINAL notebook adds GroupKFold but computes query distances against the full sequential pool first; each constructed query can compare to its source recording before a fold split. Its scaler is also fitted over the full feature matrix.
3. In the 50-file embedding notebook, same-group labels are used to score all pair rows and later to restrict which edges may remove files. The score also uses BirdNET species agreement. This is circular for an independent redundancy evaluation.
4. Exact duplicates and controlled near-duplicates need separate results. Synthetic transformations measure sensitivity to those transformations, not performance on independent field recordings.
5. Curated species labels can support a taxonomic-label retention endpoint. They do not establish rare-species importance, event recall, or ecological value without an explicit study definition.

## Dataset decision for next experiments

Use the 150 locally supplied OGG files as the primary candidate pool: it has 14 labels, compared with only 3 labels in the 196-file saved run. Join labels and license fields by XC filename, retain the original metadata table, and record a manifest with file hash, source ID, species, license, sample rate, channel count, duration, and lineage. Do not claim cross-sensor evaluation. If synthetic duplicate examples are used, store source ID and transformation explicitly and group every copy with its source in all splits. The 196-file set remains available for a separate historical reproduction and must not be mixed into the 150-file analysis.
