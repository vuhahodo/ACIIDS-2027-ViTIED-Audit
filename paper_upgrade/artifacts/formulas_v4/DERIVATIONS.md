---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/formulas-v4/derivations
title: DERIVATIONS
type: note
---

# V4 formula and generation notes

Scope: saved predictions/CSVs only; no model fitting, downloads or changes to original artifacts. Equations formalize the audit, not a new learning algorithm.

## Estimands and uncertainty (manuscript Eqs. 3–4)

An appearance is `(seed, video)`. Pooling preserves all appearances and their fold-specific target values. Spearman is Pearson correlation of average ranks. Thus pooling first and correlating is generally different from averaging five correlations. The original contrast is the difference of two correlations on the full appearance multiset; the seed summary averages paired per-seed differences.

For each bootstrap draw, unique creators are sampled with replacement and every occurrence contributes all of that creator's saved appearances. Both candidates receive identical indices. The mean of these 2,000 differences is a bootstrap diagnostic. For a family of m contrasts and family error level alpha, equal two-sided Bonferroni tails have probability alpha/(2m), hence quantiles .0125/.9875 when alpha=.05 and m=2. This does not account for the broader exploratory search or refitting uncertainty.

`task_b90_formula_checks.py` regenerates both primary contrast distributions. `estimands.csv` matches the previously saved inference audit; `primary_bootstrap_draws.csv` retains joint draws for these two contrasts.

## Recording state (Eq. 6)

Hold other inputs X and model recipe fixed. D=X; I=X plus the original zero-duration indicator; F=I plus the recorded duration value. For any common score functional R, adding and subtracting R(I) yields R(F)-R(D)=[R(I)-R(D)]+[R(F)-R(I)]. It is an ordered contrast of refitted configurations, not an additive decomposition of causal effects or explained variance. Means of identically defined draws also telescope by linearity.

`duration_components.csv` copies existing X2 indicator/value bootstrap means and marginal 95% creator-bootstrap intervals, plus E3 totals. Their sums agree within 1e-12. The manuscript uses the unchanged X2 macros. The corresponding per-arm predictions and joint duration draws were not retained in standard_ab_v2, so no new share or share CI is reported. Marginal interval endpoints cannot reconstruct a ratio interval or its dependence structure.

## Creator structure (Eq. 2)

Let U,V be global average ranks over the same evaluated appearances. Partition by creator; write U=mean_c(U)+U', V=mean_c(V)+V'. Each within-creator residual sums to zero, so the cross covariances vanish. The covariance is the sum of covariance between creator means and the appearance-weighted average within-creator covariance. Divide both by the global rank standard deviations to obtain the manuscript identity.

Use population moments consistently, with creator weights n_c/N. The identity accommodates rank ties and repeated appearances. It is not an ICC identity for the raw outcome, nor a formula relating the displayed raw-centered Spearman to pooled Spearman. Its components change when either model's rank variance changes. The empirical E5−B component differences are descriptive, carry no separate intervals, and do not establish mechanisms.

`rank_components.csv` checks all three models' input sets at pooled and per-seed levels. `rank_contrasts.csv` supplies the two prose macros. The independent harness computes equivalent components using dot products and norms rather than the production covariance implementation.

## Random references (Eq. 5)

For fixed labels and k=ceil(.1n), the target top-k set contains exactly k entries, including boundary ties chosen by NumPy argsort. A uniform random predicted order includes each target entry with probability k/n, giving expected overlap k²/n and expected precision k/n.

Gains are linear in the min-shifted target: g=y-min(y), not exponentiated gains. Conditional ideal DCG is fixed. Every random rank position receives mean gain, so expected NDCG is mean(g) times the sum of logarithmic discounts divided by ideal DCG. If all gains are zero, use the implementation's NDCG=0 convention.

Precision variance follows the hypergeometric law. For NDCG, each sampled gain has population variance sigma² and distinct positions have covariance -sigma²/(n-1); expansion of the weighted-sum variance gives sigma²[n sum(w²)-(sum w)²]/[(n-1) IDCG²]. These variances are checked by exhaustive enumeration in tests; they are not reported as model-score confidence intervals.

NDCG averages tied predicted scores; a constant-score NDCG equals the random expectation. Precision for a constant prediction follows deterministic argsort ties and must not be called random. Constant-score Spearman is undefined. The manuscript random row therefore leaves both correlation columns blank.

`task_b91_random_baselines.py` computes exact split references and 5,000 random orders per split (RNG seed 20261027 + outer seed). Mean exact P@10%=0.10026574150038421; NDCG@10%=0.5079284972412974. Simulation means are 0.1001442120474273 and 0.5078451688765243. Seed-level simulation deviations are within five Monte Carlo standard errors. The table uses exact expectations, not the simulated sample averages.

## Generation and checking

`task_b92_make_v4_numbers.py` reads CSVs using unique row selectors. It generates four macros, the main table's saved metric summaries plus random row, and a selector manifest. All new data-dependent numbers in v4 come through these generated files. Negative tests alter each selected input value and verify changed rendered output; missing/nonunique selectors fail. Main-table model and random-reference mutations are also checked.

The first manifest recheck exposed doubled CR characters caused by pandas CSV serialization followed by Windows text newline translation. Explicit CSV newline serialization and newline-normalized checking fixed it; a manifest regression assertion was added. This involved only newly created files and changed no numerical value.

The preparation helper's raw single-quoted reference string originally swallowed the closing TeX quote through Python literal concatenation. Claude identified the rendered reference issue. The helper now uses a double-quoted raw string, and v4 contains the closing quote. Two fresh build passes and the full harness followed that correction.

Commands, run from repository root after creating these new files (generation refuses existing outputs):

```powershell
python -B paper_upgrade/benchmark_scripts/task_b90_formula_checks.py
python -B paper_upgrade/benchmark_scripts/task_b91_random_baselines.py
python -B paper_upgrade/benchmark_scripts/task_b92_make_v4_numbers.py
python -B -m unittest discover -s paper_upgrade/benchmark_scripts -p 'test_task_b9*.py' -v
python -B paper_upgrade/benchmark_scripts/task_b92_make_v4_numbers.py --check
python -B paper_upgrade/artifacts/formulas_v4/self_check_v4.py
```

Build command, run twice from `paper_upgrade/aciids_lncs_draft`:

```powershell
../tools/tectonic.exe submission_v4.tex --keep-logs
```

Evidence: `tests.txt`, `independent_numeric_checks.csv`, `macro_check.txt`, `original_guard_check.csv`, `self_check_summary.json`, `v3_to_v4.diff`, and `pages/`. These are self-checks, not the independent team verdict.