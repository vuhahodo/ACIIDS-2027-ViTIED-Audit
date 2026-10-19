---
title: CLAIM_EVIDENCE_MATRIX
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/claim-evidence-matrix
---

# Claim–Evidence Matrix

| Claim | Source | Available evidence | Verdict | Defensible replacement / required evidence |
|---|---|---|---|---|
| The rejected split is creator-disjoint | Rejected paper implication | 322/324 stream creators occur in training | **Contradicted** | Describe it as video-disjoint with near-complete creator overlap. |
| Creator history prevents leakage because only prior videos are used | Rejected methods | No surviving fold-local, cutoff-aware history implementation | **Unsupported** | Rebuild histories within each split/fold using only records and snapshots available before prediction time. |
| Prediction occurs before or shortly after publication | Rejected abstract/introduction | Age range 30.8–22,403.6 h; medians 543.4 h and 990.4 h in retained files | **Contradicted** | Retrospective prediction from publication-observable content to mature, variably aged outcomes. |
| Rejected Viral Score measures video popularity/virality | Rejected paper | It is a clipped/min-max interaction-per-view ratio | **Construct underdefined** | Name it view-normalized interaction rate; validate against external/fixed-horizon outcomes. |
| New Viral Score is a valid virality target | Teammate revision | Explicit formula and weight sensitivity only | **Unsupported** | Call it log weighted interactions per lifetime hour; test age-stratum behavior and external validity. |
| Age division solves target-age shift | Teammate revision | No lifecycle model or fixed-horizon validation | **Unsupported** | Treat age as a design dimension; stratify/match or acquire longitudinal fixed-horizon labels. |
| Set A < B < C consistently proves incremental information | Both studies / teammate | Mean ordering in saved multi-seed table; differences small for some models; splits correlated | **Partially supported descriptively** | Report paired creator-cluster intervals and per-split differences; preserve null/negative contrasts. |
| Bigrams and higher-dimensional SVD improve ranking without overfitting | Rejected conclusion | Current vectorizer uses default unigrams and 10 components/channel; no capacity experiment | **Contradicted by artifact absence** | Discard or run a leakage-safe predefined ngram×dimension ablation. |
| Text is valuable beyond metadata | Both | Revised multi-seed tree models usually improve; linear model essentially unchanged | **Provisionally supported** | Paired clustered intervals; vocabulary-overlap/OOV diagnostics; frozen sets. |
| Hook features add value beyond text | Teammate | In 43-feature pipeline, C mean exceeds B for all five models, but increments range ~0.001–0.027; Top-K CatBoost B exceeds C | **Partially supported, metric-dependent** | Paired intervals/effect sizes; state negative Top-K result; validate annotation quality. |
| Hook is the dominant predictive group | Teammate PDF variant | One 23-feature model reports ~39%; current 43-feature pipeline reports text 43.5%, hook 19.0% | **Contradicted / version-dependent** | Freeze model/set. Use within-model SHAP plus group permutation/removal; never merge variants. |
| Creator history dominates prediction | Rejected paper | Cross-estimator raw SHAP and creator-overlap test | **Unsupported** | Same-estimator ablation on properly constructed histories, with creator-overlap and unseen-creator tasks separated. |
| Additional groups enhance generalization | Rejected results | One overlapping-creator stream test; no uncertainty | **Unsupported** | Define generalization population, then use grouped/temporal held-out evaluation and paired intervals. |
| Revised evaluation generalizes to unseen creators | Teammate | Zero creator overlap in random group splits, five split seeds | **Supported within retained population** | Narrow claim to random unseen creators drawn from the same pooled corpus; add near-duplicate controls. |
| Revised evaluation handles temporal distribution shift | Proposed framing | Train/test dates overlap in every random split | **Not tested** | Chronological creator-disjoint stress test with explicit cutoff and support table. |
| Metadata/text/hook are all available at publication | Teammate framing | Most content fields plausibly are; `music_nused` is scrape-time and timestamp provenance absent | **Partially false** | Exclude `music_nused` from publication-time budget or recover timestamped values. |
| Dataset contains no target-derived predictors | Teammate | Revised sets omit view/like/comment/share/save; target age is not a feature | **Supported for listed columns** | Also audit derived raw text/hook provenance and post-outcome platform fields. |
| No duplicates threaten evaluation | Implicit | IDs/full rows unique; many duplicated captions/hashtags; near-duplicate media untested | **Partially supported** | Add exact/near-duplicate text, video, and audio cluster audit before splitting. |
| Curiosity hooks perform best across industries | Teammate | Rule-based label defaults 85.3% to Informational; only limited unadjusted significance; no manual validation | **Unsupported as a general recommendation** | Exploratory association only; human labels, multiplicity correction, adjusted models, and external validation required. |
| Machine hook annotations are reliable | Teammate dataset claim | JSON parses; no human gold set; visible transcription/schema problems | **Unsupported** | Stratified double-coded validation sample with agreement and field-level precision/recall. |
| Weight sensitivity validates the target | Teammate | Spearman changes <0.006 over six weight schemes | **Incorrect inference** | It establishes ranking robustness to tested weights, not construct validity. |
| SHAP group percentages quantify causal contribution | Potential interpretation | Predictive decomposition only; correlated features and group size bias | **Not defensible** | Label descriptive predictive attribution and triangulate with held-out group ablation/permutation. |
| Best revised model is practically strong | Teammate | Spearman ~0.435, R² ~0.189, Top-10 precision ~0.334 depending configuration | **Context-dependent** | Compare with creator/topic/time baselines, calibration, uncertainty, and decision-relevant utility. |

## Evidence that should be preserved even if negative

- Linear Regression gains essentially nothing from text/hook features.
- Combining text and hook does not consistently improve Top-10 retrieval over text alone.
- Most hook-type industry tests are nonsignificant and uncorrected.
- Rule-based and unsupervised hook taxonomies agree only weakly in practical magnitude.
- Creator-disjoint performance is not necessarily lower than the original split, showing that overlap alone does not explain every metric; population/target shifts matter.