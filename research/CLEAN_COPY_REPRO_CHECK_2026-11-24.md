# Saved-result clean-copy check, 24 November 2026

**Status: passed for the committed saved-result package.** Checked commit `3c5f5bb20069d2fa1b91e8ed29ed243ada607318` on Windows with Python 3.11.9. `git archive --format=zip HEAD` produced an archive of tracked files only; it was extracted into an empty temporary directory under the workspace. The temporary copy was removed after verification. A local `git clone` attempt failed before checkout because Git for Windows could not create an MSYS named object in this execution environment, so this is an archive-based clean-copy check, not a network clone or another-machine test.

| Check run inside the clean copy | Outcome |
|---|---|
| `python research/verify_manuscript_table_v4.py` | Passed; 42 numeric manuscript cells checked. |
| `python research/verify_wabad_2023_findings_v1.py` | Passed; 114 report table and byte cells checked. |
| `nbformat.validate` plus sequential execution of all five read-only code cells in `notebooks/FIDES_STRC_AFC_PAPER_RESULTS_2026-11-24.ipynb` | Passed from committed saved tables and figure. |

The two verifiers checked the committed metrics SHA-256 values, including new-site metrics `e187cc533fb1a791a89da328b9cb5df2e69bdfaa4a4a2a8152b460b18d8fa172`. The mentor notebook SHA-256 was `82914f668fe3dbe96c0387dcf05012246a6d2abfeb149226ee08a8731b3a892d`; its browser HTML SHA-256 was `2e778df08159c2a2b67726550763d01e77f1ff55ecf8b4d5bb3da88e2a29d5d9`.

This check establishes that the **saved** manuscript numbers and mentor calculations are reproducible without untracked local files. It does not rerun source-audio acquisition, BirdNET inference, feature extraction, or full selection from raw audio on a second machine. Those remain valuable final submission checks and require the ignored source archives and pinned model weights.
