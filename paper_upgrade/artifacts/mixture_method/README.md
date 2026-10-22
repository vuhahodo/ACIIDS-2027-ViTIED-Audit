---
title: README
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/mixture-method/readme
---

# Nested creator-cold-start mixture study

This implements the 2026-10-20 research plan. It is a separate exploratory
study, not a replacement for the frozen A--D primary benchmark. Existing
outer creators have been investigated before; changing the selection procedure
does not make them independent confirmation data.

The locked primary condition is **ViTIED / E5 / missing-duration / D**.
TF-IDF is a representation sensitivity; Tsinghua is a different-outcome
transfer check. `STUDY_REGISTRY.json` records this distinction before new
outer scoring. Positive intervals from secondary conditions cannot replace
an unfavorable primary result. This is a local protocol freeze, not a claim
of external preregistration.

## Run

From the repository root:

```powershell
python -m unittest paper_upgrade.benchmark_scripts.test_task_b64_nested_mixture -v
python -u paper_upgrade/benchmark_scripts/task_b65_mixture_suite.py --phase all --workers 3
```

The suite uses 500 trees, depth 6, learning rate .05, five creator-disjoint
inner folds, and five further creator-disjoint OOF folds inside each inner
training set. It runs ViTIED TF-IDF and E5 D models, a Tsinghua B transfer
study, and B/D text/duration sensitivity regressions. Up to 12 CatBoost CPU
threads are used. The full nested suite is computationally substantial;
`--phase core`, `sensitivity`, `inference`, and `report` are resumable stages.
Completed heads are cached using source/data/configuration hashes. Model
outputs are not reused across changed source hashes.

E5 must be downloaded first (the current workspace retains a local copy):

```powershell
python -c "from huggingface_hub import snapshot_download; snapshot_download('intfloat/multilingual-e5-small',local_dir='paper_upgrade/artifacts/mixture_method/e5_model',allow_patterns=['config.json','model.safetensors','tokenizer.json','tokenizer_config.json','sentencepiece.bpe.model','special_tokens_map.json'])"
```

No model fine-tuning uses test texts. Frozen E5 embeddings may be cached for
all texts because each text is independently encoded. Text hashes and model
file hashes are stored beside each embedding array. Train-only TF-IDF/SVD is
recomputed at every nesting level. E5 inputs use `query: `, masked mean pooling,
L2 normalization and a 512-token limit, as documented by the model authors.

## Contract and outputs

`task_b64_nested_mixture.py` accepts dataset, text, duration treatment, budget,
seeds, head iterations, inner folds, threads, and bootstrap draw count. Its
defaults reproduce the TF-IDF D primary method experiment. Reduced trees/folds
are diagnostic runs and must not be mixed with the full protocol. Baseline-only
outputs live in a distinct subdirectory and cannot replace nested selections.

Each condition retains `protocol.json`, per-seed inner selection audits,
OOF gate parameters, row-level predictions, inner/outer/stratum metrics,
bootstrap draws, confidence intervals, and `decision.json`. `RESULTS.md`
reports completed conditions; incomplete conditions carry no conclusion.

The selected method is compared with the validation-best feasible comparator among
regression, PairLogit, tail classifier, YetiRank, fixed M7, train-ICC mixing,
and globally learned mixtures. Adaptive and global gates share four L2
regularizations (0.001, 0.01, 0.1, 1), equal-creator pair logistic loss at
temperature 0.1, and a 200-step L-BFGS-B maximum. Ineligible outcome ties are
excluded, prediction ties receive half credit. Validation selection maximizes
macro concordance under pooled-rho loss <= .01 and P@10% loss <= .02. Both
comparator and adaptive candidate must protect same-condition regression;
the candidate additionally protects the chosen comparator. Outer guard
intervals are computed against both references. No
feasible adaptive improvement means fallback to the comparator. Other
candidate results are descriptive, not independent hypothesis tests.

An initial secondary-condition implementation pass selected a pure ranker
without first checking its pooled performance against regression. This was
corrected before any primary E5 outer score; all selections were rerun.
Head training/matrices/labels were unchanged. `CACHE_COMPATIBILITY_MIGRATION.json`
records explicit reuse of those matching head caches, with duplicate arrays
checked numerically. No previous selected score was retained as a new result.

Head ECDFs use in-sample training outputs, not OOF reference values. Gate
training inputs are OOF by creator; every head, text transform and ECDF used
for those inputs excludes the held-out creator. No test-batch normalization,
test creator mean, or outcome enters scoring. The gate's score can be computed
for one video without other videos from its creator. Creator centering is an
evaluation diagnostic only.

The primary macro metric gives each eligible creator equal weight within each
seed, then averages seeds. Bootstrap samples each unique creator once as a
cluster across all seeds, preserving its multiplicity in macro and pooled
statistics. Continuous-relevance NDCG uses `y - min(y)` on each scored sample;
P@10% shares label-boundary ties and averages predicted-score ties. These are
not Tsinghua's earlier binary-relevance NDCG numbers. Intervals condition on
the fitted models; they do not resample the complete training procedure.

## Source and validity decisions

- ViTIED new-study outcome: uncapped `log1p(views/max(age_hours,1))`.
- Tsinghua: Beta(1,1) effective-view rate, >=20 observed exposures; this is a
  different conditional outcome and post-distribution cohort selection.
- Missing duration: nonpositive/NaN duration is imputed from train and flagged.
  Sensitivities retain raw zeros, drop duration retaining the flag, drop both,
  or repair from public snapshots and flag remaining missing values. The
  reported original-missing stratum is preserved for provenance comparisons.
- Repaired duration is retrospective sensitivity, not evidence of publication-
  time availability. Human descriptor validation remains deferred.
- The official cosmetics TikTok repository exposes post-level creator IDs and
  text, but the documented target is interactions/view and scrape age is not
  established in its published schema. It is not a matched fresh reach cohort:
  https://github.com/UngHoangLong/A-Two-Tiered-Vietnamese-Benchmark-Dataset-for-TikTok-Engagement-Prediction-in-the-Cosmetics-Sector
- SnapUGC evaluates watch behavior, not this reach proxy:
  https://arxiv.org/abs/2410.00289 . No independent same-task confirmation cohort
  has been verified. Therefore no SOTA or causal claim is authorized by a
  favorable reused-cohort result.
