---
title: ROUND5_REVIEW_RESOLUTION
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/round5-review-resolution
---

# Round 5 reviewer-resolution audit

## New analyses completed

- `task_b18_round5_inference.py` computes creator-centered pooled ranking, a stricter minimum-10-video creator summary, paired creator-cluster bootstrap intervals for D--B NDCG@Top-10% and P@Top-10%, a pooled Holm adjustment across 36 tests (12 contrasts for each of the primary, PCA, and view-excluded targets), and source-cohort paired summaries.
- `task_b19_round5_creator_domain_controls.py` evaluates a within-creator descriptor-row permutation, adds six topic indicators to CatBoost Budgets B and D, and reruns CatBoost under GroupKFold(5) for a same-K comparison with video-random KFold(5).

## Main results

- Creator-centered CatBoost D--B Spearman: `-0.001493`; 95% creator-cluster percentile bootstrap CI `[-0.020159, +0.017320]` (2,000 resamples; 241 creators represented in both budget prediction sets). This estimate is distinct from the mean of creator-specific correlations.
- Restricting creator-specific correlations to creators with at least 10 held-out videos gives CatBoost mean within-creator rho `0.1017` for B and `0.1062` for D (67 creators per seed on average; descriptive across five seeds).
- Within-creator permutation preserves each creator's observed descriptor distribution while shuffling full descriptor rows among that creator's videos separately within train and test. The CatBoost pooled D--B increment is `+0.0285` (seed SD `0.0090`, range `[+0.0178, +0.0426]`), versus aligned `+0.0466`; aligned-minus-permuted mean `+0.0181` (seed SD `0.0104`). These five outer-split summaries are descriptive, not an independent-replicate test.
- CatBoost with six coarse topic indicators: B+domain mean rho `0.4262` (SD `0.0414`); D+domain `0.4549` (SD `0.0339`); paired D--B `+0.0287` (seed SD `0.0125`, range `[+0.0068, +0.0377]`). This is a broad exploratory control, not a full creator/domain adjustment.
- Same-K overlap diagnostic: video-random KFold(5) CatBoost D rho `0.5963` (SD `0.0146`) vs creator-grouped GroupKFold(5) `0.4278` (SD `0.0508`); absolute difference `+0.1684`, relative gap `39.4%` of the GroupKFold mean. This remains a cross-protocol optimism diagnostic, not a causal leakage estimate.
- Creator-cluster bootstrap D--B tail-metric intervals (2,000 resamples) all include zero:

| Model | NDCG@Top-10% D--B (95% CI) | P@Top-10% D--B (95% CI) |
|---|---:|---:|
| Ridge | `-0.0181 [-0.0357, +0.0057]` | `-0.0139 [-0.0531, +0.0112]` |
| Random Forest | `+0.0022 [-0.0158, +0.0179]` | `+0.0103 [-0.0210, +0.0329]` |
| CatBoost | `-0.0232 [-0.0368, +0.0054]` | `-0.0153 [-0.0340, +0.0200]` |

- Cross-target Holm adjustment: the primary CatBoost D--B adjusted p is `0.0108`; Random Forest is `0.1505`. The PCA CatBoost D--B adjusted p across 36 tests is `0.5654`; view-excluded CatBoost is `0.4830`. These are sensitivity-family values; the within-target 12-test adjusted results remain separately reported.
- Source cohorts: initial cohort D--B `+0.0435`, streaming cohort `+0.0566`. The manuscript gives 95% t intervals over only five paired seed differences (`[+0.0252,+0.0617]` and `[+0.0314,+0.0817]`), explicitly not creator-cluster intervals. Source-cohort age medians differ (543.4 h vs 990.4 h).

## Editorial changes

- Reframed the main claim as a pooled cross-creator association with an unresolved within-creator increment; reflected this in the abstract, results, limitations, and conclusion.
- Replaced the older video-random vs creator-disjoint comparison with the same-K KFold vs GroupKFold diagnostic.
- Replaced confirmatory/preregistered claims with “primary family” language; disclosed the Ridge specification history and reported the broader 36-test sensitivity adjustment.
- Added Monte Carlo p-value formula/resolution and approximate MC standard error for the primary `p=0.0003` result.
- Added source-cohort D--B intervals, age/duration/scrape-date/cohort/tokenization descriptors, related work on Szabo--Huberman and SMP Challenge, and explicitly bounded the creator/domain interpretation.
- Updated section/table terminology toward “opening-segment descriptors” and “extraction-intensive”; preserved feature-column names where needed to define the schema.

## Not completed / requires author confirmation

- Engagement-rate and log-views target reruns were not performed. Age-residualized models are explicitly described as train-fit residualization and refitting, but their D--B values still have seed-level SDs only; creator-bootstrap CI and raw p were not computed.
- No spline-Ridge model, richer domain/campaign model, or separate human validation of the automated descriptors was run. Hashtag/caption exact collisions do not rule out semantic campaign identity.
- The supplied project records do not establish an ethics-board determination, consent status, or platform-policy/legal basis for collection and redistribution. Authors must add the applicable institutional and data-governance statement; none was inferred here.
- The manuscript retains named authors. Confirm the target venue's anonymity rules and repository blind-review status before submission.

## Build verification

`main_lncs.tex` compiled twice through `build_and_sync_pdf.ps1`; `TEAM_REVISION.pdf` was refreshed. The PDF has 22 pages. The final log has no fatal errors, undefined citations/references, or overfull boxes. Remaining warnings are underfull boxes/vertical spacing and the local Fontconfig warning.