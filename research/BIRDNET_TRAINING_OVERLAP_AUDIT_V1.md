# BirdNET acoustic-model training overlap: evidence boundary

Checked 19 November 2026 against the [official BirdNET model documentation](https://github.com/birdnet-team/birdnet/blob/main/docs/models.rst), [BirdNET-Analyzer FAQ](https://github.com/birdnet-team/BirdNET-Analyzer/blob/main/docs/faq.rst), [official model archive](https://zenodo.org/records/15050749), and [WABAD v4 source record](https://zenodo.org/records/20513304). This audit concerns the **acoustic model 2.4** used in the saved FIDES experiments, with no geographic range filter.

| Evaluation collection | Evidence available | Conservative conclusion |
|---|---|---|
| Curated Xeno-Canto/BirdCLEF OGG cohorts, including 150/225/250 | BirdNET's FAQ states that Xeno-Canto recordings are regularly downloaded for model improvement. The exact per-recording model training list is unavailable here. | Training overlap cannot be ruled out. Author-disjoint FIDES splits do not establish model-training separation. |
| High Sierras field soundscapes | Source material predates this study and its exact model-training relationship is undocumented. | Training overlap cannot be ruled out. |
| Central European Birds test soundscapes | Dataset publication date is not a recording-date or model-training-membership certificate; item-level overlap evidence is unavailable. | Training overlap cannot be ruled out. |
| WABAD v4 DEVA and PGF | Official site metadata marks both recording dates `2024`. BirdNET's official documentation dates **acoustic model 2.4 to June 2023**. The WABAD v4 record was published in 2026. | Date evidence argues against these 2024 audio recordings occurring in a fixed June 2023 acoustic model's original training set. There is no item-level training manifest or independently attested freeze hash, so describe this as a strong temporal separation argument, **not proof of zero overlap**. |

The [model Zenodo archive](https://zenodo.org/records/15050749) was published in March 2025; that is the archive publication date, not evidence that the acoustic model was retrained in 2025. The model documentation's June 2023 acoustic-model date and the pinned model file hash must both be reported. A model version label alone cannot certify training membership. Do not turn WABAD's site dates into a cross-region generalization claim: DEVA and PGF are both in New Caledonia.

Paper wording should identify BirdNET as pretrained and avoid claiming independent classifier generalization where overlap remains possible. The WABAD field evaluation, if completed and verified, can be described as **post-model-date recordings with source-documented 2024 capture dates** and the above caveat. Selection still uses only model outputs and unlabeled acoustic signals; expert species labels remain evaluation-only.
