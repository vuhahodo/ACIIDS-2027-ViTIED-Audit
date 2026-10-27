---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/baseline-style/design
title: DESIGN
type: note
---

# Experimental Design: Baseline-Style Pipeline Adaptation (G12)

**Context & Nature:** This study executes a text-only adaptation of the short-video popularity pipeline described by Gupta et al. (arXiv:2512.21402, preprint). Per task instructions, this is a *baseline-style, text-only adaptation*, NOT a replication of their proprietary data or VLM descriptors. The aim is to audit how much the evaluation unit (post-random vs. creator-disjoint) and global transductive preprocessing change the apparent performance of such a pipeline.

**Pipeline Specifications:**
- Text Input: Multilingual E5 embeddings (384 dims) of caption and hashtags across all 9,114 posts (latest snapshot of public ViTIED).
- Feature Space: PCA reduction to 128 dimensions -> KMeans clustering ($K=10$, $n_{\text{init}}=10$) -> 10 Euclidean centroid distances + 10 one-hot cluster indicator features (20 features total).
- Model: XGBoost Regressor ($n_{\text{estimators}}=500$, $\text{max\_depth}=6$, $\text{lr}=0.05$, $\text{objective}=\text{'reg:squarederror'}$, fixed seed 0, $n_{\text{jobs}}=4$, no Bayesian tuning).
- Outcomes:
  - Primary $y_1$: Velocity target $y_1 = \ln(1 + \min(W, q_{99}) / \max(T, 1.0))$ where $W = V + 3L + 5C + 7S + 4F$, with train $q_{99}$ winsorization and train-median share imputation.
  - Secondary $y_2$: Likes-to-views ratio $L / \max(V, 1)$, rank-normalized within each training fold.

**Four Protocols (70/15/15 splits, 5 outer seeds: 42, 123, 456, 789, 1010):**
- **Split Construction:**
  - Post-random (P1, P2): Seeded random permutation (`RandomState(seed).permutation(9114)`) cut 70/15/15 (6,379 train, 1,367 val, 1,368 test posts).
  - Creator-disjoint (P3, P4): `GroupShuffleSplit(n_splits=1, test_size=0.15, random_state=seed)` on creators to extract test partition; then `GroupShuffleSplit(n_splits=1, test_size=0.15/0.85, random_state=seed)` on remaining creators for validation. Train, validation, and test creator sets are mutually disjoint (enforced by production assertion `assert_split_disjointness`). 70/15/15 refers to prescribed creator split fractions; post counts vary by seed.
- **Fitting Modes:**
  - `P1`: Post-random split + Global (transductive) PCA/KMeans fit on all 9,114 unlabeled posts.
  - `P2`: Post-random split + Train-only (inductive) PCA/KMeans fit on training partition.
  - `P3`: Creator-disjoint split + Global (transductive) PCA/KMeans fit on all 9,114 unlabeled posts.
  - `P4`: Creator-disjoint split + Train-only (inductive) PCA/KMeans fit on training partition.
- **Model Training & Validation Gate:**
  - In all protocols, XGBoost is fitted strictly on the training partition.
  - The validation partition is carried solely for 70/15/15 structural fidelity and is completely unused for model fitting, tuning, early stopping, or metric selection.

**Inferential Protocol & Family Boundaries:**
- **Contrasts:**
  - P1 - P2 & P3 - P4: Global-fit (transductive) effect within the same split type (paired comparison of fits on identical test posts).
  - P1 - P3 & P2 - P4: Cross-protocol gap (held-out posts differ between post-random and creator-disjoint protocols; descriptive gap, not a within-sample or causal effect).
- **Bootstrap Resampling:**
  - Resampling population: Union of test creators across compared protocols and all five seeds.
  - 2,000 creator-cluster bootstrap draws (seed 42), sampled with replacement and jointly across the five outer seed appearances. A drawn creator contributes its held-out test posts to each protocol where it is present.
  - Contrast for a draw is the difference between the two recomputed metrics, paired by the same draw.
- **Multiplicity Boundaries:**
  - **Primary Family ($m=4$):** The four contrasts on outcome $y_1$ and pooled Spearman $\rho$. 95% and Bonferroni 98.75% ($\alpha = 0.05/4 = 0.0125$) confidence intervals reported.
  - **Secondary Exploratory (44 cells):** All other combinations of 4 contrasts $\times$ 2 outcomes $\times$ 6 metrics (pooled $\rho$, centered $\rho$, Kendall $\tau$, pairwise accuracy, P@10%, NDCG@10%). Unadjusted 95% CIs reported; no multiplicity control covers them. Zero draws were undefined across all evaluated conditions.