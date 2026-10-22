---
title: REVIEW
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/standard-ab-review/review
---

# Independent review: Standard-ViTIED A/B(+E5)

Read-only review and independent recomputations. All reviewer code/output is confined to this directory. Line references are to `task_b70_standard_ab_audit.py`.

## T1. Static audit

- **Inputs/features:** lines 56–59 read the public CSV but load every column. Matrices built at 183–260 use duration, post-time fields, text SVD, optional photo, and missingness; forbidden columns do not enter them. The script also reads `SPLIT_MANIFEST.csv` for overlap (368–379) and may read E5 caches, so “only the public CSV is read” is literally false. The public CSV header has no hook column.
- **Fold fitting:** share median/q99 use outer train (159–168); TF-IDF/SVD fit on train and transform test (240–257). Ridge alpha search uses outer-train labels (587–604), but imputation/scaling are fit across the outer train before inner grouped CV (587–594), allowing inner-validation covariates into preprocessing; no outer-test leakage.
- **E5:** uses `query: `, `.eval()`, inference mode, masked mean pooling, and L2 normalization (120–153). Cache validation checks text count only, not model/version/order; cached-row provenance is **UNVERIFIED**.
- **Splits/metrics:** outer GroupShuffleSplit and zero-overlap assertions are at 528–537. Spearman, centered Spearman, ceil-10% precision, and sklearn NDCG on target shifted by its minimum are at 80–107. The paired 2,000-draw bootstrap samples creator IDs jointly across their seed appearances (278–330). Centered bootstrap values are centered across a creator’s pooled seed appearances, not separately within each seed (300–315).
- **Repair:** lines 188–200 fill latest zero durations from the first positive duration in any scrape, then flag only remaining zeros. It uses later-scrape information, so is not publication-time; it does not directly use the target.
- **Wall time:** results say ~34 minutes; artifact timestamps span ~57 minutes. The script times only the current process (1066, 1111–1115); separate runs/pauses are excluded. `--phase p4` reloads prior outputs and can report near-zero elapsed time, so this is not a verified cumulative wall time.

## T2. Independent recomputation

Reimplemented latest-snapshot y1, flag-mode CatBoost A/B. All ten seed rhos match Gemini exactly (see `t2_independent.csv`): A mean **0.36208**, B **0.38209**. Mean of paired seed differences is **+0.02001**. My 2,000-draw creator bootstrap is **+0.03500**, 95% CI **[-0.0121, +0.0796]**, close to Gemini’s +0.0349 [-0.0149, +0.0824]. That bootstrap contrast is not the difference between the reported means.

## T3. Claim checks

1. **Photo claim is false:** B photo-minus-raw = -0.0038 [-0.0107, +0.0025].
2. **E1 attribution unsupported:** protocol gaps are real, but creator ID is not a feature, so “exploit creator identity” overstates the evidence. In random-fold 0, exact normalized captions seen in train cover 4.72% of test rows (2.83% same-creator); their rho is 0.462 versus 0.573 for unseen captions. Exact repeats do not explain B’s gap. Creator-specific lexical/style distributions remain **UNVERIFIED**; this check does not test near-duplicates.
3. **Tail bottleneck not confirmed:** all E4 intervals include zero. Say “no evidence of improvement”; this does not establish no effect. “Does not transfer” for centered rho is similarly too categorical.
4. **Repair mechanism:** it converts 888 of 3,807 latest-zero durations to positive values and reduces the missing flag from 3,807 to 2,919. An exploratory A-only counterfactual retaining the original-zero flag while using repaired values gives mean rho **0.3611**, near flag **0.3621**, versus repair **0.3178**. Lost missingness information explains much of the drop in this check; it does not prove repaired durations help.
5. **Old-cohort overlap verified:** 7,409 public IDs, 7,046 manifest IDs, overlap **5,819**, old-only **1,227**, new-only **1,590** (`t3_diagnostics.json`).

Other unsupported RESULTS.md wording: E5 gains “do not transfer” despite CIs crossing zero; “All numbers are VERIFIED from generated CSV artifacts” is false because P0 is sourced from `audit.json`; cumulative wall time is undefined.

## T4. Verdict

- Reproduced: all A/B seed rhos, approximate bootstrap B-A contrast, and old-cohort overlap. No requested headline means/counts failed reproduction; bootstrap endpoints vary slightly with resampling order, conclusion unchanged.
- Next CPU experiments: (1) within-creator text-row permutation plus same/other-creator nearest-text similarity to test creator-specific text dependence; (2) duration comparisons preserving the original missingness flag across budgets/seeds; (3) fixed-lag view-growth outcomes on repeated snapshots (>=24 h and near-48 h) to test horizon dependence.

Artifacts: `recompute_t2.py`, `t2_independent.csv`, `t2_independent_predictions.csv`, `t3_diagnostics.py`, `t3_diagnostics.json`.