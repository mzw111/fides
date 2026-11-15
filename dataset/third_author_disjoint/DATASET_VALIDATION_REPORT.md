# FIDES dataset validation report

Generated: 2026-11-15 18:16:46 UTC
Audio directory: `dataset/third_author_disjoint/audio`
Metadata file: `dataset/metadata/train_metadata.csv`

Manifest SHA-256: `94ea12d37cd28fe49268ac09818214fd59f47118811926ed4dbb646510abc06a`

## Denominator and file handling

- Audio files found with supported audio extensions: **250**.
- Manifest rows: **250** (one per included audio file).
- Excluded audio files: **0**; failed or ambiguous records remain in the manifest.
- Fully decoded/readable: **250/250**.
- Unique XC IDs extracted: **250**; files without an XC ID: **0**.
- Unique audio filenames: **250/250**.
- Unique metadata joins: **250/250**.
- Duration seconds (min / median / max / total): **0.940406 / 22.610781 / 261.224500 / 9194.702812**.
- File bytes (min / median / max / total): **11039 / 174527.5 / 2098750 / 70440802**.
- Sample-rate counts (Hz): `{'32000': 250}`; channel counts: `{'1': 250}`.

## Integrity, IDs, and metadata

- Duplicate SHA-256 groups: **0**.
- Duplicate XC ID groups: **0**.
- Required metadata columns missing from CSV: `none`.
- Missing values among uniquely joined rows: `{'latitude': 3, 'longitude': 3}`.
- Latitude/longitude are retained verbatim from metadata; blanks remain blank and are counted above.
- Records with missing coordinates: `['XC405092.ogg (XC405092): latitude,longitude', 'XC45473.ogg (XC45473): latitude,longitude', 'XC560510.ogg (XC560510): latitude,longitude']`.
- License values/counts: `{'Creative Commons Attribution-ShareAlike 4.0': 3, 'Creative Commons Attribution-NonCommercial-ShareAlike 3.0': 29, 'Creative Commons Attribution-ShareAlike 3.0': 1, 'Creative Commons Attribution-NonCommercial-ShareAlike 4.0': 217}`.
- Scientific-name label counts: `{'Actitis hypoleucos': 10, 'Alopochen aegyptiaca': 10, 'Andropadus importunus': 10, 'Ardea alba': 10, 'Bubulcus ibis': 10, 'Buteo buteo': 10, 'Butorides striata': 10, 'Cecropis daurica': 10, 'Ceryle rudis': 10, 'Cossypha heuglini': 10, 'Delichon urbicum': 10, 'Egretta garzetta': 10, 'Hirundo rustica': 10, 'Luscinia luscinia': 10, 'Merops apiaster': 10, 'Milvus migrans': 10, 'Motacilla flava': 10, 'Phalacrocorax carbo': 10, 'Phylloscopus trochilus': 10, 'Platysteira cyanea': 10, 'Pycnonotus barbatus': 10, 'Spatula querquedula': 10, 'Streptopelia senegalensis': 10, 'Tringa glareola': 10, 'Upupa epops': 10}`.
- Scientific names with multiple common-name strings: `{}`.

## Failures and warnings

- Metadata join-count distribution: `{1: 250}` (key is number of matching metadata rows).
- Audio decode errors: `[]`.
- Duplicate hash details: `{}`.
- Duplicate XC ID details: `{}`.

## Reproduction

Run from the project root with the validated environment:

```powershell
python validate_dataset.py --audio-dir "dataset/third_author_disjoint/audio" --metadata-csv "dataset/metadata/train_metadata.csv" --output-dir .
```

The script reads source audio and CSV only. It writes this report and `dataset_manifest.csv`; it does not modify source files.
