---
title: ROUND10_CREATOR_COLDSTART_METHOD_AUDIT
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/round10-creator-coldstart-method-audit
---

# Round 10: single-video creator-cold-start method audit (exploratory)

## Decision

**Do not submit a new method/SOTA paper from these results.** A creator-aware
pairwise residual did not reliably improve the predeclared primary measure,
macro-averaged within-creator pair concordance. Validation-selected variants
did not beat validation-selected strong baselines at the main threshold. At the
lower exposure threshold, the guarded variant was worse. No independent
confirmation cohort is available. The ACIIDS benchmark paper remains separate.

## Data and protocol

- Official Tsinghua-FIB [ShortVideo dataset](https://github.com/tsinghua-fib-lab/ShortVideo_dataset), using the already-audited local `video_cohort.csv` and `video_text.csv`. The source interaction rows were deduplicated and aggregated by video in `task_b38_tsinghua_sample_audit.py`; a video with conflicting authors is rejected.
- Outcome: observed `effective_view` (>3 s watch) rate with Beta(1,1) smoothing. This is an **observational, post-distribution** response conditioned on receiving exposures, not a fixed-horizon virality label. Filtering by exposure count is post-distribution selection.
- Five existing exploratory outer `GroupShuffleSplit` seeds (42, 123, 456, 789, 1010), with an author-disjoint validation subset inside each outer training partition. No test author occurs in train/validation. These authors and seed results have been explored before, so they are **not a fresh confirmatory test**.
- Input features only: duration, category IDs, and train-fitted title/tag character TF-IDF→SVD. No `n_exposures`, `effective_views`, author ID, user profile, scrape-time statistic, visual/ASR feature of unverified provenance, or held-out batch statistics enters the predictor. Each video is scored independently.
- Primary measure: average over eligible test authors of pair concordance for all non-tied observed-outcome pairs within each author; score ties receive half credit. Secondary: macro-author Spearman (authors with ≥3 videos and nonconstant labels), pooled Spearman, top-decile NDCG and Precision with binary relevance except fractional credit for outcome ties at the top-K boundary. Global continuous-relevance NDCG from earlier pilots is not interchangeable with these top-decile metrics.
- Models: CatBoost text/metadata regression, CatBoost `PairLogit`, CatBoost top-decile classifier, and neural residual pairwise score variants with uniform weights, Beta-posterior uncertainty weights, or uncertainty weights plus a train-score trust-region penalty. The residual is added to the regression score; no test-batch normalization or creator prototype is used. CatBoost and all residual models use the same inner-training authors. Variant choice uses only inner-validation authors.
- 500 creator-cluster bootstrap resamples using the **same sampled creator IDs across all seeds**, followed by averaging available seed contrasts. This retains dependence when a creator appears in more than one held-out split. The five overlapping seeds are not independent studies. Intervals below are descriptive and unadjusted for multiple exploratory contrasts.

## Findings

| Minimum observed exposures | Eligible videos | Authors with ≥2 eligible videos (whole cohort) | CatBoost regression pair accuracy | Guarded pair accuracy | Guarded − regression, 95% creator-bootstrap CI | Validation-selected − best-validation-baseline, 95% CI |
|---:|---:|---:|---:|---:|---:|---:|
| 10 | 23,833 | 3,645 | 0.5167 | 0.5089 | −0.0078 [−0.0155, −0.0011] | −0.0034 [−0.0111, +0.0046] |
| 20 (primary) | 9,116 | 1,241 | 0.5419 | 0.5457 | +0.0038 [−0.0080, +0.0166] | +0.0000 [0, 0] |
| 50 | 1,896 | 199 | 0.5227 | 0.5167 | −0.0061 [−0.0549, +0.0456] | +0.0049 [−0.0454, +0.0564] |

At ≥20 exposures, inner validation selected a baseline rather than a residual
variant in **all five seeds**. Only about 249 test authors per seed support the primary
pair metric; only about 90 support macro Spearman. Regression pooled Spearman
is 0.2647, but guarded residual is 0.2579; top-decile NDCG is 0.1750 versus
0.1635. Thus even the favorable +0.0038 within-author point shift trades off
against global/tail performance and is not statistically resolved. Pure
`PairLogit` yields pair accuracy 0.5203 and pooled Spearman 0.0560 in the same
experiment, making it an informative but weak standalone baseline.

At ≥10 exposures, guarded residual loses 0.0078 pair-accuracy points to
regression and the unadjusted interval excludes zero. At ≥50, only about 38
test authors per seed have a usable pair; its intervals are correspondingly
wide. The eligibility choice materially changes the answer.

## Reproduction and limits

Code: `paper_upgrade/benchmark_scripts/task_b61_creator_coldstart_method.py`.
Tests: `python -m unittest discover -s paper_upgrade/benchmark_scripts -p test_task_b61_creator_coldstart_method.py` (4 passed).
Run the primary analysis with `python paper_upgrade/benchmark_scripts/task_b61_creator_coldstart_method.py`; change `--min-exposures` to 10 or 50 for the sensitivity cohorts. Per-video predictions, seed metrics, validation selections, bootstrap intervals, and protocol manifests are under `paper_upgrade/artifacts/creator_coldstart_method/`. Local run used CPU PyTorch; the script supports `--device cuda` for Kaggle GPU. GPU access does not solve the missing raw Vietnamese videos or independent validation problem.

The code implements a **pilot mechanism**, not a novel method with established
superiority. The trust-region and posterior pair weights were motivated before
these results but their current coefficients are not externally validated.
Further hyperparameter changes on these same outer tests would increase
selection bias. A defensible next method-paper attempt requires a frozen
single-video protocol and an independently held-out author cohort or another
dataset with verified author IDs, content provenance, and sufficient
multi-video author support. Compare with published methods only on the same
outcome, features, split, and evaluation budget. If that cannot be secured,
report an exploratory negative result rather than “SOTA.”

In particular, [SnapUGC](https://www.ecva.net/papers/eccv_2024/papers_ECCV/papers/07122.pdf)
and the later [large-multimodal engagement study](https://openaccess.thecvf.com/content/ICCV2025W/VQualA/papers/Sun_Engagement_Prediction_of_Short_Videos_with_Large_Multimodal_Models_ICCVW_2025_paper.pdf)
use a different platform/outcome; their reported correlation is not a
head-to-head SOTA comparator for this author-disjoint effective-view-rate
task. [CatBoost ranking losses](https://catboost.ai/docs/en/concepts/loss-functions-ranking?lang=en)
and [PCGrad](https://papers.neurips.cc/paper_files/paper/2020/hash/3fe78a8acf5fda99de95303940a2420c-Abstract.html)
are established techniques, not novel contributions merely by inclusion.

The separate TCR-Rank LaTeX draft contains superseded claims about fixed
train ECDF, simultaneous significant gains, latency, and SOTA. It is
**quarantined**, not updated or approved for submission. See the Round 9
benchmark audit for its original-protocol corrections. The previous
creator-prototype idea also does not apply to the selected single-video
inference setting, because it would consume other held-out videos.
