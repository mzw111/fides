# Frozen third collection reservation, version 2

The version 1 rule failed its predeclared feasibility gate at 25 species under
the ten-recordings-per-species, globally unique author constraint. See
`research/THIRD_COHORT_ATTEMPT.md`. This version fixes the attainable target
at 25 species × 10 recordings = 250 recordings, 250 distinct authors.

Use the supplied `dataset/metadata/train_metadata.csv` and original
`birdclef-2023.zip` only. Exclude every recording ID and every normalized author
string already present in either the 150 or 225 manifests. Normalize authors by
Unicode NFKC, stripping, collapsing internal whitespace and casefolding.
Require an unambiguous metadata basename, matching `train_audio/...` archive
member, and nonempty primary scientific name, author, license and source URL.

For each eligible primary species, count distinct eligible authors. Sort species
by descending count and then scientific name. Scan that order, taking a species
only if ten recordings can be chosen from ten authors not already used by any
earlier chosen species. Within a species sort candidate recordings by SHA-256
of `fides-third-v1|scientific_name|normalized_author|archive_member`; take the
first available recording per new author until ten are chosen. Stop at 25
species. If fewer qualify, fail. No audio features, BirdNET scores, byte sizes,
or policy outcomes enter reservation.

Extract original archive bytes to ignored local audio, verify ZIP CRC and file
size, hash each file, then run `validate_dataset.py` on all 250. Fail and report
any missing, corrupt, ambiguous or unreadable selected file. Preserve archive
member mapping, source metadata, hashes and sampling rule. Evaluate the frozen
acoustic and BirdNET policies at the same nine byte caps; never tune on this
collection. Metadata primary scientific names are evaluation labels only.

This deterministic, metadata-designed collection is not a natural sensor stream
or representative ecological population. Author disjointness is a proxy and
does not prove independent recording site/event or absence from BirdNET training.
