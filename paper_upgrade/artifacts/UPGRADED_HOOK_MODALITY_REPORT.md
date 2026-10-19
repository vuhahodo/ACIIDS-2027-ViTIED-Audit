---
title: UPGRADED_HOOK_MODALITY_REPORT
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/upgraded-hook-modality-report
---

# Upgraded CatBoost attribution and hook-modality analysis

All analyses use the upgraded CatBoost Budget D specification (500 iterations, depth 6, learning rate 0.05) across the same five creator-disjoint outer splits. Ablation values are paired changes in test Spearman rho (ablated minus full); group permutation changes predictions with model weights frozen. No inferential tests comparing the three modality groups were prespecified, so the ordering below is descriptive.

## Retrained group ablation
| Removed group | Mean delta rho | SD across splits |
|---|---:|---:|
| Duration | -0.1745 | 0.0147 |
| Hook (14) | -0.0466 | 0.0127 |
| Temporal (5) | -0.0186 | 0.0115 |
| Text SVD (20) | -0.0030 | 0.0196 |

## Hook modality ablation
Stored feature names do not exactly match the task aliases. `hook_has_text` maps to `hook_has_onscreen_text`, and `hook_has_audio` maps to `hook_has_speech`. The six-feature cue/presence group therefore includes an on-screen-text indicator and is not pure audio.
| Group | Stored features | Mean delta rho | SD |
|---|---:|---:|---:|
| Audio/presence cues (includes on-screen text) | 6 | -0.0167 | 0.0052 |
| Linguistic pacing | 5 | -0.0127 | 0.0055 |
| Visual dynamics | 3 | -0.0097 | 0.0080 |

The audio/presence block has the largest observed ablation decrease, followed by linguistic pacing and visual dynamics. This is not evidence of statistically significant differences among modalities.

## Updated TreeSHAP group shares
| Feature group | Mean absolute SHAP | Share of total |
|---|---:|---:|
| Duration | 0.6572 | 24.11% |
| Hook | 0.5771 | 21.17% |
| Temporal | 0.2082 | 7.64% |
| Text_SVD | 1.2838 | 47.09% |

### Within-hook summed SHAP by modality
| Modality | Mean absolute SHAP sum |
|---|---:|
| Audio/presence cues (includes on-screen text) | 0.2391 |
| Linguistic pacing | 0.2822 |
| Visual dynamics | 0.0558 |

## Frozen-weight group permutation
| Group | Mean delta rho | SD across splits |
|---|---:|---:|
| Duration | -0.2480 | 0.0252 |
| Hook (14) | -0.0603 | 0.0111 |
| Temporal (5) | -0.0212 | 0.0034 |
| Text SVD (20) | -0.1053 | 0.0331 |

## Outputs
- `UPGRADED_ABLATION_RESULTS.csv`
- `HOOK_MODALITY_ABLATION.csv`
- `UPGRADED_GROUP_PERMUTATION.csv`
- `UPGRADED_SHAP_FEATURE_VALUES.csv`
- `UPGRADED_SHAP_GROUP_IMPORTANCE.csv`
- `HOOK_MODALITY_SHAP.csv`