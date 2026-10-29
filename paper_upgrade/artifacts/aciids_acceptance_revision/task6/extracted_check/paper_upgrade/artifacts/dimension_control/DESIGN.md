---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/aciids-acceptance-revision/task6/extracted-check/paper-upgrade/artifacts/dimension-control/design
title: DESIGN
type: note
---

# G16: Same-Dimension Text Control Study Design

## 1. Study Objective
Addresses the core reviewer question: "Is the E5-minus-B performance gain a semantic representation effect or an artifact of comparing 384 E5 dimensions against 20 TF-IDF/SVD dimensions?"

## 2. Experimental Setup
- Universe: 9,114 public ViTIED videos, 384 creators, latest snapshot.
- Splits: 5 creator-disjoint outer seeds (42, 123, 456, 789, 1010), GroupShuffleSplit(0.20).
- Model: CatBoost (500 iters, lr 0.05, depth 6, thread_count=4).
- Target: y1 (winsorized log-velocity).
- Base features: Budget A flag mode (7 features).

## 3. Matched Dimension Arms
- **B (20 text dims):** 10 caption + 10 hashtag train-only SVD components.
- **E5-PCA20 (20 text dims):** PCA of 384-d E5 embeddings down to 20 dims, fitted strictly on outer train fold.
- **E5-RP20 (20 text dims):** Gaussian random projection of E5 to 20 dims (5 random seeds).
- **Dose-Response PCA:** E5-PCA10, E5-PCA50, E5-PCA100.
- **Dose-Response TF-IDF/SVD:** TFIDF-SVD50, TFIDF-SVD100.
- **B_E5 (384 text dims):** Full frozen E5 embeddings.

## 4. Inference & Hypothesis Families
- Primary Family ($m=2$): $\{E5\text{-PCA20} - B, B\_E5 - E5\text{-PCA20}\}$ with 95% and Bonferroni 97.5% creator-cluster bootstrap intervals.
- All other contrasts are exploratory dose-response analyses.