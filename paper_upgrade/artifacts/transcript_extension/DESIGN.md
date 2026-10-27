---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/transcript-extension/design
title: DESIGN
type: note
---

# Experimental Design: Supplied-Transcript Extension (SPEC_V3 Adaptation)

**Context & Scope:** This study evaluates whether adding automated speech-recognition (ASR) transcript text ($M$) improves cold-start engagement velocity ranking on the 7,046 posts matched to the public ViTIED universe. Per project owner authorization (2026-10-27), Tier 1 inputs (transcript text and non-empty flag) are examined as an exploratory extension; no hook annotations or categorical proxies enter models.

**Evaluated Arms:**
- `A` (7 feats): 5 time features (post_hour, sin/cos hour, post_day_num, is_weekend) + duration in flag mode (missingness indicator + NaN duration).
- `B` (27 feats): Budget A + 10 caption TruncatedSVD + 10 hashtag TruncatedSVD (fitted on train fold).
- `B_E5` (391 feats): Budget A + 384-dimensional frozen multilingual E5 embeddings (caption + normalized hashtags).
- `A+M` (392 feats): Budget A + $M$ (384 transcript E5 + 1 nonempty flag).
- `B_E5+M` (776 feats): Budget B_E5 + $M$ (384 transcript E5 + 1 nonempty flag).
- `M` (385 feats): $M$ alone (diagnostic baseline).

**Protocol & Guardrails:**
- 5 repeated outer splits via `GroupShuffleSplit(n_splits=1, test_size=0.2)` on creators (seeds 42, 123, 456, 789, 1010) with 0.0% creator overlap between train and test.
- Model: CatBoostRegressor (500 iterations, lr=0.05, depth=6, RMSE loss, seed=0, thread_count=4, no test tuning).
- Target: Frozen velocity $y_1 = \ln(1 + \min(W, q_{99}) / \max(T_{\text{exist}}, 1))$, winsorized using outer-train $q_{99}$ with train-median share imputation.
- Controls: 10 within-creator permutation seeds (0--9) permuting complete $M$ feature rows among posts of the same creator separately inside train and test partitions.
- Selection sensitivities: Held-out evaluation and within-stratum refits across CLEAN, NEEDS_REVIEW, and LYRICS_NOISE_MASKED strata.
- Inference: 2,000 creator-cluster bootstrap draws (seed 42) reporting 95% and Bonferroni 97.5% confidence intervals.
