# Frozen third collection reservation

Prepared before local BirdNET 2.4 model scores and any model-policy outcomes were
inspected. The 150 and 225 recording collections have already been inspected;
this third collection is intended as a stricter, distinct evaluation candidate.
It is still BirdCLEF/Xeno-canto material and is not independent of possible
BirdNET training data.

Use the supplied `dataset/metadata/train_metadata.csv` and original
`birdclef-2023.zip` only. Exclude every recording ID and every normalized author
string already present in either the 150 or 225 manifests. Normalize authors by
stripping, collapsing internal whitespace and Unicode casefolding. Require an
unambiguous metadata basename, a matching `train_audio/...` archive member,
and nonempty primary scientific name, author, license and source URL.

For each eligible primary species, count distinct eligible authors. Sort species
by descending count and then scientific name. Scan that order, taking a species
only if ten recordings can be chosen from ten authors not already used by any
earlier chosen species. Within each species, sort candidate recordings by
SHA-256 of `fides-third-v1|scientific_name|normalized_author|archive_member`;
take the first available recording per new author until ten are chosen. Stop at
30 species, yielding exactly 300 recordings and 300 distinct authors. If fewer
than 30 species qualify, fail rather than silently change the design. No audio
features, BirdNET scores, byte sizes, or policy outcomes enter reservation.

Extract original archive bytes into an ignored local audio directory without
altering the archive, verify each ZIP member by reading it fully, then run
`validate_dataset.py` on all 300. Fail on any missing, corrupt, ambiguous or
unreadable selected file; record and report the failure. Freeze an archive-member
map, candidate metadata, input hashes and cohort reservation record. Evaluate
the existing acoustic policy and all baselines at the same nine byte caps.
Then evaluate the already frozen BirdNET policies at the same caps without
changing thresholds, weights, score aggregation or cohort membership.

This is a deterministic, metadata-designed benchmark sample, not a natural
sensor stream or representative ecological population. Author disjointness is a
proxy: it does not prove independent recording sites, acoustic events, or
absence from BirdNET training. No model selection may use this third collection.
