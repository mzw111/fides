# Third collection reservation attempts

On 15 November 2026, the committed v1 rule in
`research/THIRD_COHORT_PROTOCOL.md` was executed against the supplied
BirdCLEF archive and metadata, excluding both already inspected manifests.
The fixed 30 species × 10 distinct authors design failed before creating an
output directory: only 25 species and 250 recordings could be allocated under
the global unseen-author constraint. The command exited with a RuntimeError;
no audio, features, BirdNET outputs or selection outcomes were observed.

The v2 rule in `research/THIRD_COHORT_PROTOCOL_V2.md` fixes the denominator at
25 species × 10 recordings. The candidate ordering, exclusions, randomization
key, global author constraint and validation gates are otherwise unchanged.
This feasibility revision used metadata counts only and was committed before
inspecting any model-policy outcome.
