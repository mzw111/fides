# Mathematical note for the fixed FIDES upload selector

This note explains the **already frozen** AFC objective in `FIDES_STRC_AFC_FUSION_PROTOCOL_V1.md`. It is an analysis of a known class of set functions, not a newly claimed optimization theorem or an experimental outcome.

Let `V` be the audio files left after the exact SHA-256 gate, `b_i > 0` their original byte sizes, and `B` the cap calculated from **all original pre-STRC bytes**. A selected set must satisfy `Σ_{i∈S} b_i ≤ B`; files are indivisible. BirdNET produces nonnegative per-file label scores `p_{iℓ}`, computed as the maximum saved segment score for label `ℓ`. The unlabeled log-mel feature pipeline gives bounded acoustic similarities `0 ≤ s_{ji} ≤ 1` between every candidate `j` and selectable file `i`.

Define the model-output coverage and acoustic representativeness:

```text
C(S) = [Σ_ℓ max_{i∈S} p_{iℓ}] / [Σ_ℓ max_{i∈V} p_{iℓ}]
A(S) = (1/|V|) Σ_{j∈V} max_{i∈S} s_{ji}
H(S) = 0.5 C(S) + 0.5 A(S)
```

An empty maximum is zero. The first denominator must be positive; otherwise the run stops. Both terms are in `[0,1]` and use **no expert reference species labels**. `C` rewards model-label breadth; `A` rewards files similar to many candidate soundscapes. Neither term measures biological importance by itself.

For a fixed nonnegative vector `x_i`, `f(S)=max_{i∈S} x_i` has diminishing returns: if `S⊆T` and `u∉T`, then `max(0,x_u−f(S)) ≥ max(0,x_u−f(T))`. Each label term in `C` and each candidate-representation term in `A` has this form. Nonnegative sums and positive scaling preserve monotonicity and submodularity, so `H` is monotone submodular. This property explains why an already well-covered label or acoustic region gives less marginal value to another similar file. It **does not** prove the chosen selection is optimal for the byte knapsack.

The executable policy starts with `S=∅` and repeatedly chooses the feasible `i` with maximum `[H(S∪{i})−H(S)]/b_i`, breaking exact ties by filename. It stops when no whole file fits. This simple density-greedy rule is reproducible and inexpensive on the evaluated fixed pools, but no approximation ratio is asserted for this implementation. A label-aware oracle, if displayed, is a separate evaluation ceiling and cannot guide the upload choices.

The exact-hash STRC gate partitions files by byte identity and retains the alphabetically first member of each class. It is a conservative compression of **identical file bytes**, not proof that two different files captured the same biological event or that two sensors are redundant. If every digest is unique, `V` equals the original set and STRC saves exactly zero bytes. Byte-cap savings and exact-copy savings should be shown separately. The post-gate winner set can retain at most `B` original-file bytes; the saved bytes do not establish a physical network's latency, delivery or energy.

The set-function framing follows established cost-constrained observation selection and summarization work, notably [Krause and Guestrin (2007)](https://las.inf.ethz.ch/files/krause07nectar.pdf) and [Lin and Bilmes (2011)](https://aclanthology.org/P11-1052/). FIDES' possible contribution is the fixed ecoacoustic upload experiment, honest STRC audit, expert-species endpoints at matched actual byte caps, and prospectively checked failure/success conditions across field sites. The 0.5/0.5 weight is a design choice, not a value attributed to those papers.
