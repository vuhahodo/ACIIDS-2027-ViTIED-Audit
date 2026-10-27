---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/team-data-review/verify-g3
title: VERIFY_G3
type: note
---

# VERIFY G3 — FAIL overall; numerical experiment PASS

The frozen LightGBM experiment is numerically reproducible. Two output/reproduction defects require repair before G3 clears the G4 gate: misleading comparison-column semantics and a loader that writes to the historical v2 log. The existing predictions do not need to be discarded or all fits rerun to fix these defects.

## Independent verification

Verifier: `verify_g3_independent.py`; evidence: `VERIFY_G3_checks.csv` (222 checks, zero failures) and `VERIFY_G3_bootstrap_draws.csv` (2,000 draws for each of six contrasts). No original loader, feature helper, model runner or bootstrap function was imported or executed by my verifier.

- Independently rebuilt public metadata, duration parsing, snapshot grouping, creator split, train-median share imputation and train-q99 target for seed 42. Used only allowlisted public columns. Independent A/flag and B_E5/flag full LightGBM fits reproduced every test prediction to maximum absolute difference 8.881784197001252e-16. Their rho values are 0.43260968146569095 and 0.5201058167860381 respectively. E5 used the frozen cached embedding array; its file hash matches its historical sidecar. This verifies cached-feature reproduction, not the missing original model revision.
- All saved flag/drop rows join one-to-one to the historical latest/y1 test predictions on seed/row_id, with identical test targets and creator names. Thus all five saved test partitions and targets match v2. Independent seed-42 public splitting also has zero creator overlap. The source uses the frozen creator splitter for all seeds and no tuning split.
- Recomputed all 30 seed-level cells' pooled rho, centred rho, NDCG@10%, P@10%, video and creator counts from saved predictions. All match within 1e-12.
- Independently regenerated all six paired creator-cluster bootstraps using a joint correlation matrix. Unresampled pooled estimates, seed-mean differences, bootstrap means and 95% percentile bounds all match within 1e-12; no draw is undefined. Unique creators are sampled jointly across seed appearances, candidate/comparator pairing is preserved, and duration-mode rows align exactly.

| Condition | Mean rho A | B | B_E5 |
|---|---:|---:|---:|
| Flag | 0.343661 | 0.370647 | 0.418457 |
| Drop | 0.081044 | 0.209927 | 0.305992 |

| Contrast | Original pooled delta | Bootstrap mean | 95% percentile interval |
|---|---:|---:|---|
| Flag B−A | +0.028258 | +0.028081 | [−0.017107,+0.070675] |
| Flag E5−B | +0.050514 | +0.050835 | [+0.019572,+0.083188] |
| Flag E5−A | +0.078772 | +0.078917 | [+0.035272,+0.119633] |
| Flag−drop A | +0.269778 | +0.269858 | [+0.205365,+0.331890] |
| Flag−drop B | +0.160674 | +0.160784 | [+0.110988,+0.209681] |
| Flag−drop E5 | +0.114726 | +0.114808 | [+0.074434,+0.156181] |

These are exploratory within-model sensitivities. Similar qualitative patterns in two boosting implementations do not establish cross-model equality, a causal missingness mechanism or SOTA. Subtracting their contrast estimates alone does not test a model-by-feature interaction.

## Configuration, features and forbidden inputs

Both runner source and config.json specify exactly the frozen parameters: n_estimators=500, learning_rate=0.05, num_leaves=31, max_depth=6, min_child_samples=20, subsample=1.0, colsample_bytree=1.0, reg_lambda=0.0, random_state=0, n_jobs=4, verbosity=−1. Bootstrap settings are 2,000 draws, seed 42. Source calls fit(X_train,y_train) without eval_set, early-stopping callbacks or parameter search. Equal tree counts are correctly distinguished from equal compute.

Source reuses build_v2_features for A/B/B_E5 in flag/drop modes. Fold-fitted TF-IDF/SVD inputs, frozen E5 columns and metadata assembly match the historical builder by static inspection. A/B_E5 seed-42 reconstruction additionally verifies actual metadata/embedding ordering. The B cell was not independently refitted; its target, saved metrics and contrasts were independently checked.

No hook, machine annotation, creator ID, follower/creator totals, music usage, age or engagement count enters X. Age and engagement counts are used only to derive the target. Full public source tables contain excluded columns; the feature builder does not select them. The source performs no media/API work or test-dependent model selection.

## Required repairs

1. **Fix model_comparison.csv's schema.** For contrast rows, `catboost_centered_rho` / `lightgbm_centered_rho` actually hold pooled bootstrap means; `*_ndcg10` hold CI lower bounds; `*_p10` hold CI upper bounds. Those labels describe different statistics and can directly corrupt manuscript tables. Use explicit `statistic`, `diff_seed_means`, `unresampled_pooled_delta`, `bootstrap_mean_delta`, `ci_95_lower`, `ci_95_upper` columns, preferably a separate contrast-comparison table. Keep model-level performance metrics separate. Duration comparison rows also use bootstrap means in `*_mean_rho` while feature comparison rows use seed-mean deltas: remove this ambiguity. Where no historical original point estimate exists, mark it missing or compute it from predictions rather than rebrand a bootstrap mean.

2. **Make the runner preserve historical inputs on rerun.** task_b84 calls stage_d1(), which invokes log_wall_time() and appends START/END_STAGE_D1 to standard_ab_v2/run_log_v2.txt. The side effect comes from calling the loader, not merely importing b72. Coordinator reports removing those added entries. The current runner still repeats the write on every execution. Isolate/reroute loader side effects to boosting_sensitivity or use a pure loader; leave historical helpers and logs unchanged. Respect the required impact workflow before modifying existing functions. Also make --v2-dir consistent: the current argument selects embedding input, whereas comparison CSVs still use global V2_DIR.

Nonblocking reproducibility hardening: save realized matrix shapes/feature list, split/source/cache hashes and undefined-draw counts in the G3 outputs. The cache is loaded by np.load without validating its sidecar in the runner; my check verifies the current file only. Describe architecture as a possible source of performance differences, not an identified explanation.

## Existing-file status and recheck

`git diff --name-only` is empty for standard_ab_v2, aciids_lncs_draft and task_b70/task_b72. The historical run log currently ends with its October 21 entries, consistent with the coordinator's restoration. This confirms clean tracked paths relative to HEAD; it does not mean no existing file was touched during the run. The acknowledged temporary log append is a real boundary deviation, now restored; broader execution-write attribution remains UNVERIFIED without a pre/post manifest.

To clear G3, regenerate only the repaired comparison artifact(s), provide the side-effect-safe runner and show a controlled loader/smoke invocation leaves historical hashes unchanged. Preserve validated predictions, seed metrics and contrasts. Recheck should confirm semantic column names, exact agreement with validated sources and unchanged historical paths. G4 finalization remains gated pending this repair and the separate G1 repair.