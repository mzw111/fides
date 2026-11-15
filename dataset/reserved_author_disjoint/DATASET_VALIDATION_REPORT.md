# FIDES dataset validation report

Generated: 2026-11-15 13:36:40 UTC
Audio directory: `dataset/reserved_author_disjoint/audio`
Metadata file: `dataset/metadata/train_metadata.csv`

Manifest SHA-256: `89b58e301de1a58455ed347d525b0210dfd5e50bcb7ea4d2f324c8b849a5c4ed`

## Denominator and file handling

- Audio files found with supported audio extensions: **225**.
- Manifest rows: **225** (one per included audio file).
- Excluded audio files: **0**; failed or ambiguous records remain in the manifest.
- Fully decoded/readable: **225/225**.
- Unique XC IDs extracted: **225**; files without an XC ID: **0**.
- Unique audio filenames: **225/225**.
- Unique metadata joins: **225/225**.
- Duration seconds (min / median / max / total): **2.160000 / 23.327000 / 268.992000 / 7499.537469**.
- File bytes (min / median / max / total): **20843 / 183151.0 / 2056043 / 56775522**.
- Sample-rate counts (Hz): `{'32000': 225}`; channel counts: `{'1': 225}`.

## Integrity, IDs, and metadata

- Duplicate SHA-256 groups: **0**.
- Duplicate XC ID groups: **0**.
- Required metadata columns missing from CSV: `none`.
- Missing values among uniquely joined rows: `{}`.
- Latitude/longitude are retained verbatim from metadata; blanks remain blank and are counted above.
- Records with missing coordinates: `[]`.
- License values/counts: `{'Creative Commons Attribution-NonCommercial-ShareAlike 4.0': 218, 'Creative Commons Attribution-NonCommercial-ShareAlike 3.0': 1, 'Creative Commons Attribution-ShareAlike 4.0': 6}`.
- Scientific-name label counts: `{'Apalis porphyrolaema': 10, 'Atimastillas flavicollis': 9, 'Cisticola chubbi': 4, 'Motacilla aguimp': 30, 'Pogoniulus bilineatus': 86, 'Spermestes cucullata': 14, 'Tchagra senegalus': 46, 'Turtur chalcospilos': 26}`.
- Scientific names with multiple common-name strings: `{}`.

## Failures and warnings

- Metadata join-count distribution: `{1: 225}` (key is number of matching metadata rows).
- Audio decode errors: `[]`.
- Duplicate hash details: `{}`.
- Duplicate XC ID details: `{}`.

## Reproduction

Run from the project root with the validated environment:

```powershell
python validate_dataset.py --audio-dir "dataset/reserved_author_disjoint/audio" --metadata-csv "dataset/metadata/train_metadata.csv" --output-dir .
```

The script reads source audio and CSV only. It writes this report and `dataset_manifest.csv`; it does not modify source files.
