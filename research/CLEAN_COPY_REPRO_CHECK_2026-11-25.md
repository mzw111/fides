# FIDES v5 tracked-package clean-copy check

**25 November 2026, source commit `8c4fbf9` (`codex/research-budget-system`).** Exported only files tracked at this commit with `git archive`, extracted to a new local review directory, and ran saved-artifact checks there. The export did **not** include original A2O/other field audio, BirdNET weights, prior untracked scratch directories, or a second independent model inference. It tests whether a fresh checkout can reproduce the *saved table, report, notebook and figure* claims from the public package.

| Check in clean copy | Observed |
|---|---|
| `python research/verify_manuscript_table_v5.py` | Passed; 54 headline numeric cells matched independently verified metric tables. |
| `python research/verify_a2o_findings_v1.py` | Passed; 108 full-cap and main-result numeric cells matched the verified A2O summary. |
| `python research/verify_fides_five_pool_notebook_v1.py` | Passed; four read-only calculation cells executed and source hashes matched. |
| `python research/render_fides_five_field_figure_v1.py` | Passed; PNG SHA-256 `e5a6be64bc26253dd9b2f55e5974e89075173fc2775956f28ee8565afbe01dfa` and SVG SHA-256 `0775506fa4f471e01f1dccbb81a1dda54cc667c01c75e725e7b41e06670aca89` matched the committed figures. |

The first clean-copy figure check detected a run-dependent SVG metadata/hash difference while the PNG and numerical tables matched. Before the final export, the figure script was changed to a fixed SVG hash salt and date, and two runs plus this final clean-copy regeneration produced the same SVG hash. This is an artifact-reproducibility fix, not a policy or result change.

The independent A2O verifier (`research/verify_a2o_v1.py`) has separately passed against all local original audio and saved predictions: 156 audio hashes, 981 policy replays, 153,036 choices and 154,017 per-species rows. A **second-machine raw-audio/BirdNET rerun** remains open and should be distinguished from this clean-copy saved-result check.
