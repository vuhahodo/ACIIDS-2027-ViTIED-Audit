---
title: SPEC_REVIEW_G12_G14
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/team-data-review/spec-review-g12-g14-1
---

# G12/G14 spec review — blocking issues only

**Verdict: HOLD both specs until the clarifications below are added.** Read-only review on 2026-10-27. Gupta statements were checked against the supplied extracted PDF text. No experiment or manuscript claims were verified here.

## G12 — required spec edits

1. **Correctly distinguish source pipeline from adaptation.** The Gupta PDF describes separate audio and visual K-means models (K=10 each), not one K=10 model; it says 768-dimensional `all-mpnet-base-v2` embeddings, globally frequency-filtered top-five audio and visual descriptors, and frequency-weighted cluster counts. It describes the outcome inconsistently as a normalized combination of likes/views, normalized likes-to-views, and views-per-impression; it does not provide a stable explicit formula in the supplied text. Edit the “Per the PDF” summary to record those facts/ambiguities. State that this experiment substitutes ViTIED caption/hashtag E5 text, one K=10 cluster model, and its own defined representation/outcome as adaptation choices. Do not imply the source uses those choices or that its reported 0.71 is comparable. The current spec already prohibits calling it a replication or comparing to 0.71.
2. **Label global fitting as transductive test-text use.** P1/P3 explicitly fit PCA and KMeans on train+validation+test. This is test-row use in clustering, though unlabeled and intentional as a protocol factor. State that it is not a leakage-free/inductive score; keep it separate from P2/P4 and do not let test outcomes, test metrics, or post-test inspection influence any cluster selection. Rename “evaluation-unit effect” for P1–P3/P2–P4 to “cross-protocol gap” because their held-out posts differ.
3. **Freeze the split and inference estimands.** Specify the exact deterministic construction of 70/15/15 splits for each protocol/seed (including whether validation creators are disjoint in P3/P4); remove or define “validation is used only for early reporting” since the model has fixed 500 trees, no early stopping, and test-only metrics are listed. For the four contrasts, state the resampling population and paired creator-cluster draw precisely when protocols have different test creators/posts. The 98.75% interval controls four contrasts only for one fixed metric/outcome; specify separate four-contrast families per metric/outcome or define a primary family and adjust accordingly. As written, applying all six metrics to both outcomes creates 48 reported contrast cells, not one family of four.
4. **Bound the metadata context row.** The frozen set-A CatBoost result uses the existing v2 split and primary outcome, whereas G12 uses XGBoost, 70/15/15 splits, and two targets. Label it context only and exclude it from matched contrasts/claims of model or feature advantage.

## G14 — required spec edits

1. **Define test score normalization.** “Rank-normalised within the evaluated set” can rank-normalize using outer-test score distributions. State whether this is an intentional unlabeled transductive batch-ranking step, applied identically to all heads and reported as such, or specify a train/OOF-fitted transform applied unchanged to test. Never fit weights, choose transforms, restart winners, objectives, or heads using outer-test rows/labels/metrics.
2. **Make the two primary comparator choices explicit.** “Strongest conventional head” must be selected separately for H1 by inner-OOF NDCG@10% and H2 by inner-OOF creator-centred rho (or specify one shared predeclared selection rule). “The same head” is currently ambiguous and can change the primary contrasts. Freeze deterministic tie-breaking and confirm each seed uses only its outer-training OOF values.
3. **Define the search domain and budget.** Constrain weights to a simplex (nonnegative, sum one), specify whether the optional shape parameter is enabled and its bounds, and define invalid candidates. Clarify whether 2,000 fitness calls are total per optimizer or per each of five restarts; make the 100/500/2,000 budget curve use the same counting convention. This is needed to make optimizer comparisons reproducible and equally budgeted.

## Gupta consistency check

Consistent: the PDF is an arXiv preprint; it reports 70/15/15, 50 Bayesian trials on validation RMSE, XGBoost with 500 trees/depth 6/learning rate 0.05, SHAP analysis/top-five cluster selection, and a reported Spearman 0.71 on its held-out YouTube Shorts data. It does **not** specify creator-disjointness. Corrections and qualifications in G12 item 1 are required so the source’s two-modality clustering and target ambiguity are not flattened into stronger claims.