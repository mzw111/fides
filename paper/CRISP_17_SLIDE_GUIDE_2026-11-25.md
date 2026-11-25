# Guide for the revised 17-slide FIDES review deck

**Use:** `latest1_revised_crisp_2026-11-25.pptx`. This version follows the first capstone deck's white background, large black Inter titles, PES logo and lavender content panels. It is built as a versioned copy; `C:/Users/mzwad/OneDrive/Desktop/capstone/latest1.pptx` and `final_ppt_1st.pptx` are unchanged. All displayed results come from the already verified saved metrics; this is a presentation edit, not a new experiment.

## Suggested 15–20 minute route

| Slide | Main sentence to say | Approximate time |
|---|---|---:|
| 1. Title | “We study which original bird recordings to upload when bandwidth is limited.” FIDES is the capstone project name, not the paper's headline claim. | 0:30 |
| 2. Problem and question | “Every policy gets the same maximum original-file byte allowance; experts tell us afterward how many species remained.” | 1:00 |
| 3. Applications | “This could support remote reserve uploads, field stations and scientist review queues. We did not deploy these applications.” | 1:00 |
| 4. Original vision to paper | “The old Edge–Fog–Cloud vision motivated the study. Its historical 161/43-of-56 headlines were not reproducible, and near-duplicate deletion failed safety checks, so the paper tests a narrower measurable question.” | 1:15 |
| 5. Datasets | “Four released datasets give five evaluation pools; the two WABAD rows are different site cohorts of one dataset. Each row has its own species and byte denominator.” | 1:15 |
| 6. Architecture | “The evaluated part is the fog decision logic: exact-copy gate, BirdNET and acoustic scores, then AFC file choice. Expert labels enter only for evaluation.” | 1:30 |
| 7. Components | “STRC found zero exact repeats in original field audio; BirdNET supplies predictions; the acoustic profile measures resemblance; AFC chooses files.” | 1:00 |
| 8. Algorithm | “Coverage rewards new predicted labels, acoustic facility rewards representative sounds, and fixed hybrid AFC combines them equally. Greedy choice uses new score per byte.” | 1:30 |
| 9. Protocol | “Every method sees the same pool and cap, across nine caps. We compare simple rules and 100 random orders; we save choices before consulting expert labels.” | 1:15 |
| 10. Five-percent results | “There is no universal winner. On A2O, prediction alone retains 64/157 species versus hybrid 62/157.” | 1:15 |
| 11. Ten-percent results | “On A2O, the unchanged hybrid retains 83/157 versus prediction alone 75/157; WABAD 2024 still favors acoustic-only.” | 1:15 |
| 12. A2O chart | “The ranking crosses as the byte allowance changes. At 10%, hybrid actually uses 97,042,930 of 97,260,981 permitted bytes.” | 1:30 |
| 13. Findings | “Predicted coverage consistently beats smallest-first at 5–10% in these pools, but hybrid sometimes loses. Exact STRC saves zero on the original field files.” | 1:00 |
| 14. Prior work | “BirdNET and cost-aware coverage are established ideas. Our contribution is the fixed, independently checked field evaluation and transfer/failure analysis, not a new optimizer theorem.” | 1:15 |
| 15. Limits | “We measure original audio bytes and expert-species retention; we do not claim fog-board throughput, wireless latency or biological rarity. A Unity simulation cannot verify this endpoint.” | 1:00 |
| 16. Sources | “These are the four data records and primary method papers. The links are clickable, and saved result paths are listed below.” | 0:30 |
| 17. Conclusion | “Under the same allowance, choice changes what species evidence remains. The best rule depends on source and budget.” | 0:30 |

Total: about 18 minutes before questions. The linked references on slide 16 and the [separate evidence index](PANEL_EVIDENCE_INDEX_2026-11-25.md) support questions about sources, exact files, verifiers and denominators.

## What was removed from `latest1.pptx`

The new deck removes the separate late STRC threshold and 150-OGG SNS score backups, the file-path-only evidence slide, the five-small-panel figure and repeated publication/status statements. It retains STRC and the acoustic stage within the architecture and component-status slide. The 225-file STRC safety test and descriptive 150-file SNS work remain in the repository for questions, but neither is presented as a validated field deduplicator or biological rarity detector. The five-pool results and A2O crossover remain central.

## Evidence boundary

Slides 10–11 contain 50 result cells copied from `results/panel_review_2026-11-25/PANEL_RESULTS_5_AND_10_PERCENT.csv`; that extract points to each independently verified source metric row. Slide 12 reads the A2O metric table directly. The presentation builder checks that six field result verification files report `passed` before saving the deck. Full source/citation and limitation details remain in `paper/MANUSCRIPT_DRAFT_V5_FIDES_A2O.md` and `PANEL_EVIDENCE_INDEX_2026-11-25.md`.
