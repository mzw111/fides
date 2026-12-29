# Bird Soundscape Selection Under Upload Byte Budgets

This project compares whole-recording upload policies for passive acoustic monitoring. The conference study uses four annotated sources and five field pools: High Sierras, CEB, WABAD 2024, WABAD new sites, and A2O. Policies share a maximum original-byte allowance. Expert annotations are used for evaluation only.

## Conference paper and reproduction

- [Paper PDF](conference/paper/main.pdf) and [LaTeX source](conference/paper/main.tex)
- [Reproduction instructions](conference/README.md)
- [Results](conference/results/) including the weight sweep, 1,000-order random baseline and 500 A2O subsamples
- [Input provenance](conference/inputs/provenance.json)

The fixed hybrid combines predicted-label coverage and acoustic facility coverage equally. At the A2O 10% cap it retained 83 of 157 documented species versus 75 for predicted coverage. The ranking changes at 5%, and the hybrid does not lead in every pool. These are offline selection results, not measured network savings.

The per-file derived snapshots are available from the authors on request, subject to source terms. They are not included in this repository. The scripts reproduce selection from those snapshots and do not rerun BirdNET or decode source audio. See the conference README for source attribution and commands.

## Earlier project work

The remaining project folders contain historical experiments, source audits and presentations. Their results may use different cohorts or endpoints. The conference paper and its linked results define the current study.
