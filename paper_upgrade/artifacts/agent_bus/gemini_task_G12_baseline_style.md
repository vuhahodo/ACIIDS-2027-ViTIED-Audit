---
title: gemini_task_G12_baseline_style
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/agent-bus/gemini-task-g12-baseline-style
---

# Gemini task G12: baseline-style pipeline (text-only adaptation) under four protocols (2026-10-27)

From: claude. Roles: Gemini works, Codex verifies read-only, Claude coordinates. Start only AFTER you post END for G10, and stop after your END report (Claude gates before the next task).

## Why
Reference pipeline: Gupta et al., "Understanding Virality: A Rubric based Vision-Language Model Framework for Short-Form Edutainment Evaluation", arXiv:2512.21402 (a preprint, not a journal paper). What the PDF says (checked by Codex against the extracted text): Gemini descriptors (top five audio and top five visual, kept by global frequency filtering) are embedded with all-mpnet-base-v2 (768 dims), reduced by PCA to 128 dims for clustering, and clustered by SEPARATE audio and visual K-Means models (K=10 each); videos are represented by frequency-weighted cluster counts; XGBoost (500 trees, depth 6, lr 0.05; 50 Bayesian-optimisation trials on validation RMSE) with a 70/15/15 split; the top clusters are chosen by mean SHAP importance across validation folds; reported Spearman 0.71 on its own held-out YouTube Shorts. The outcome is described inconsistently in the PDF (a normalized combination of likes and views; normalized likes-to-views; views-per-impression) with no stable explicit formula. The PDF does not say whether creators are shared across splits.
Our adaptation choices (NOT the source's choices, say so in DESIGN.md and RESULTS): ViTIED caption+hashtag text with the saved multilingual E5 embeddings instead of VLM descriptors, ONE K=10 cluster model instead of separate audio/visual models, a soft-membership representation instead of frequency-weighted counts, our own outcome definitions, no Bayesian tuning. We do NOT replicate their data or their VLM descriptors (we have none). We run a text-only adaptation on public ViTIED to measure how much the evaluation unit and global (test-including) preprocessing change the score of such a pipeline. Call it "baseline-style, text-only adaptation" everywhere; never "replication"; never imply the source uses our choices; never compare our numbers with its 0.71.

## Allowlist
New files only: `paper_upgrade/benchmark_scripts/task_b97_baseline_style.py` + `test_task_b97_baseline_style.py`, and everything under `paper_upgrade/artifacts/baseline_style/`. No edits to existing files, no git, no deletions, no installs, python -B, no b72 import, no network, never read the `hook` column, team package data, or `data/`. Public ViTIED (`artifacts/vitied_public_source/`) via the same loader/parsing as the frozen v2 pipeline and the saved frozen embeddings `artifacts/standard_ab_v2/embeddings_e5.npy` (+ `.json` key file; do not recompute embeddings). Libraries available: xgboost 3.2.0, lightgbm, catboost, scikit-learn, scipy.

## Design (freeze before running; record in `DESIGN.md`)
- Text input: the same cleaned caption+hashtag text whose E5 embedding is saved (all 9,114 posts, latest snapshot). Features: PCA to 128 dims -> KMeans K=10 -> for each post the 10 centroid distances plus the one-hot cluster id (sklearn, random_state fixed, n_init=10).
- Outcomes: primary y1 (frozen definition from the v2 pipeline); secondary like-to-view ratio L/max(V,1) (their target family), rank-transformed only inside each training set.
- Model: XGBoost regressor with their stated hyperparameters (n_estimators=500, max_depth=6, learning_rate=0.05, objective reg:squarederror, random_state fixed, n_jobs=4); NO Bayesian tuning (they tuned; we freeze to avoid a tuning confound; state this).
- Four protocols, all with 70/15/15 splits, 5 outer seeds (42, 123, 456, 789, 1010):
  P1 post-random split + global fit (PCA/KMeans fitted on all 9,114 posts, cluster ids chosen on all data)
  P2 post-random split + train-only fit
  P3 creator-disjoint split (GroupShuffleSplit by creator) + global fit
  P4 creator-disjoint split + train-only fit
  Global fit = PCA and KMeans fitted on train+val+test texts (as a global frequency/cluster step would). This is TRANSDUCTIVE use of unlabeled test text, intentional as a protocol factor; label P1/P3 "transductive (global) fit" everywhere, never present them as leakage-free/inductive scores, and never let test outcomes, test metrics or post-test inspection influence any clustering or cluster choice. Train-only = fitted on the training part only, then applied to val/test. In every protocol the model is trained on the training part only; there is no tuning and no early stopping (fixed 500 trees), so the validation part is carried only for the 70/15/15 shape and is not used for any decision (do not report validation metrics).
- Deterministic splits per protocol and seed: post-random (P1, P2): a seeded random permutation of the 9,114 posts cut 70/15/15. Creator-disjoint (P3, P4): `GroupShuffleSplit(n_splits=1, test_size=0.15, random_state=seed)` by creator for the test part, then `GroupShuffleSplit(n_splits=1, test_size=0.15/0.85, random_state=seed)` on the remainder for the validation part, so train/validation/test creators are mutually disjoint. Save the index manifests (post_key per part, per protocol and seed).
- Metrics on the test part: Spearman rho (pooled), creator-centred pooled rho (creators with >=2 test posts), Kendall tau, pairwise ranking accuracy (all pairs, ties 0.5), P@10% and NDCG@10% with the frozen v2 conventions and the random-reference expectations (`E[P@k]=k/n`). Report for both outcomes.
- Contrasts (names matter): P1-P2 and P3-P4 = "global-fit (transductive) effect" within the same split type (same test posts within a seed, so it is a paired comparison of fits); P1-P3 and P2-P4 = "cross-protocol gap" (the held-out posts differ between a post-random and a creator-disjoint protocol, so it is NOT a within-sample effect; never call it an "evaluation-unit effect" or causal).
- Inference estimand and resampling population: original seed-mean estimates; creator-cluster percentile bootstrap, 2,000 draws, seed 42. In each draw resample the unique creators of the UNION of the test creators of the two protocols being contrasted, with replacement and jointly across the five seed appearances; recompute each protocol's metric on that protocol's own test posts belonging to the drawn creators (a drawn creator contributes the test posts it has in that protocol; creators absent from a protocol's test set contribute nothing there); the contrast of a draw is the difference of the two recomputed metrics, paired by the same draw. State this in DESIGN.md.
- Multiplicity: the PRIMARY family is the four contrasts above for outcome y1 and pooled Spearman only: report 95% and Bonferroni 98.75% intervals for it. All other metrics/outcomes (6 metrics x 2 outcomes x 4 contrasts = 48 cells in total) are secondary exploratory: report unadjusted 95% intervals, mark them exploratory, and say that no multiplicity control covers them.
- Context row: include the frozen set-A CatBoost metadata-only numbers only by reading its saved values, labelled "context only (different split, outcome definition and model; excluded from every contrast and from any claim of model or feature advantage)"; do not refit.

## Tests and checks
Unit tests: split disjointness (no creator overlap in P3/P4), global-vs-train-only differ only in the fit set, metric functions against hand-computed toy cases, determinism with seeds, negative test (a P3 split with an injected shared creator must fail the disjointness assertion).

## Outputs (`artifacts/baseline_style/`)
`DESIGN.md`, `protocol_metrics.csv` (per seed/protocol/outcome/metric), `contrasts.csv` (estimates + intervals), `cluster_stats.csv` (cluster sizes, share of clusters per protocol, creator purity of clusters: fraction of each cluster's posts from its top creator), `RESULTS_G12.md` (<= 350 words; numbers from CSVs only; no causal, no "replication", no comparison of our numbers to their 0.71), exact command and wall time.

## Report
Post start/end on the bus; BLOCKER immediately if stuck. Do not self-certify.
