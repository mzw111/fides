# FIDES dataset validation report

Generated: 2026-11-15 13:09:54 UTC
Audio directory: `dataset/audio`
Metadata file: `dataset/metadata/train_metadata.csv`

Manifest SHA-256: `9e62918614dff868ee3705110626a033357565bfc1869bcb73e4b60b94cb7831`

## Denominator and file handling

- Audio files found with supported audio extensions: **150**.
- Manifest rows: **150** (one per included audio file).
- Excluded audio files: **0**; failed or ambiguous records remain in the manifest.
- Fully decoded/readable: **150/150**.
- Unique XC IDs extracted: **150**; files without an XC ID: **0**.
- Unique audio filenames: **150/150**.
- Unique metadata joins: **150/150**.
- Duration seconds (min / median / max / total): **2.063687 / 21.041641 / 201.848156 / 4304.409656**.
- File bytes (min / median / max / total): **19560 / 162467.0 / 1548741 / 32626231**.
- Sample-rate counts (Hz): `{'32000': 150}`; channel counts: `{'1': 150}`.

## Integrity, IDs, and metadata

- Duplicate SHA-256 groups: **0**.
- Duplicate XC ID groups: **0**.
- Required metadata columns missing from CSV: `none`.
- Missing values among uniquely joined rows: `{'latitude': 1, 'longitude': 1}`.
- Latitude/longitude are retained verbatim from metadata; blanks remain blank and are counted above.
- Records with missing coordinates: `['XC116734.ogg (XC116734): latitude,longitude']`.
- License values/counts: `{'Creative Commons Attribution-NonCommercial-ShareAlike 3.0': 40, 'Creative Commons Attribution-NonCommercial-ShareAlike 4.0': 110}`.
- Scientific-name label counts: `{'Apalis porphyrolaema': 9, 'Atimastillas flavicollis': 14, 'Bradornis microrhynchus': 5, 'Cisticola chubbi': 9, 'Dinemellia dinemelli': 14, 'Lybius bidentatus': 3, 'Motacilla aguimp': 11, 'Ortygornis sephaena': 1, 'Pogoniulus bilineatus': 21, 'Serinus flavivertex': 13, 'Spermestes cucullata': 13, 'Tauraco hartlaubi': 18, 'Tchagra senegalus': 8, 'Turtur chalcospilos': 11}`.
- Scientific names with multiple common-name strings: `{}`.

## Failures and warnings

- Metadata join-count distribution: `{1: 150}` (key is number of matching metadata rows).
- Audio decode errors: `[]`.
- Duplicate hash details: `{}`.
- Duplicate XC ID details: `{}`.

## Reproduction

Run from the project root with the validated environment:

```powershell
python validate_dataset.py --audio-dir "dataset/audio" --metadata-csv "dataset/metadata/train_metadata.csv" --output-dir .
```

The script reads source audio and CSV only. It writes this report and `dataset_manifest.csv`; it does not modify source files.
