---
title: ROUND13_NESTED_MIXTURE_IMPLEMENTATION
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/round13-nested-mixture-implementation
---

# Round 13: nested mixture implementation — 2026-10-20

## Verified completed work

- Added `task_b64_nested_mixture.py`: five creator-grouped inner folds, five
  creator-OOF head folds within each inner training set, frozen E5 or train-fit
  TF-IDF, explicit duration missingness, global/adaptive softmax mixtures,
  fixed M7, train-ICC mixture, CatBoost/PairLogit/tail/YetiRank comparators,
  validation-only selection with comparator fallback, row-level outputs,
  strata diagnostics and paired creator-cluster inference.
- Added `task_b65_mixture_suite.py`: three core conditions, 20 regression-only
  B/D sensitivity jobs, full 10,000-draw inference, Markdown and standalone
  research PDF generation. Three workers use four CatBoost threads each;
  NumPy/SciPy BLAS is limited to one thread per worker.
- Added `task_b66_reconcile_mixture_table.py`: corrected absolute M0/M3/M4/M7/M8
  means and 1,000-draw creator intervals from retained train-ECDF predictions.
  M0 pooled mean is 0.345603; M7 0.363584; creator-centered means 0.097376 and
  0.120109. Existing paired contrasts/intervals remain authoritative.
- Added `task_b67_mixture_completion.py`: checks all 23 declared jobs and
  inference outputs, records failure/completion, and regenerates the research
  report/PDF after completion. It does not select models or rewrite submission.
- Twelve protocol tests pass, including creator isolation, outcome/prediction
  ties, cluster multiplicity, drop-all missingness ablation, gate learning,
  fallback, constant labels, regression-anchored comparator selection,
  full bootstrap guard outputs and single-video batch invariance.
- Downloaded E5 locally, independently encoded all 7,046 texts to 384 dimensions,
  retained model/text hashes. No fine-tuning or test-fitted reduction.

## Locked study and interpretation

`mixture_method/STUDY_REGISTRY.json` identifies E5/missing-duration/D on ViTIED
as primary, TF-IDF as representation sensitivity and Tsinghua as a different-
outcome transfer check. This was recorded before scoring the new outer
selections; the underlying cohorts have already been explored, so this is not
external preregistration or independent confirmation. No SOTA claim follows.

New-study ViTIED outcome: uncapped `log1p(views/max(age_hours,1))`.
Primary metric: equal-creator mean non-tied pair concordance, averaged over
the five seeds. Acceptance requires primary two-sided 95% CI lower >0 and
one-sided lower bounds >-0.01 pooled rho and >-0.02 P@10%. Secondary comparisons
are descriptive; the frozen 12/36-test families are not reused.

Head ECDF references use in-sample head-training scores. The gate's inputs
are creator-OOF, with transforms and ECDFs excluding the held-out creator at
every nesting level. Do not call the references themselves OOF calibrators.
The missingness gate input is zeroed in the drop-all ablation; the recovered
variant uses remaining missingness, while reported strata retain original
zero-coded status. No creator prototype or test-batch statistics enters scores.

No matched independent reach cohort was verified. The public cosmetics TikTok
repository documents 82 creators and interactions/view, not an established
same-horizon reach label with these descriptors. Tsinghua uses exposure-
conditioned effective-view rate. Human validation remains deferred.

## Submission manuscript and PDF

Corrected unsupported ICC/causal/loss-optimality statements, selected-mixture
claims and unmeasured latency. Explained original versus repaired-duration
baseline discrepancy; removed the claim that the method resolves all three
objectives. Reconciled the mixture table, and added four directly relevant
references (multi-objective ranking, MMoE, PLE, model-selection bias).

`submission_lncs.tex` builds to **14 pages**, with **19 cited bibliography
entries**, **16 resolved labels**, no undefined citations/references or overfull
boxes. Remaining compiler messages are underfull boxes and local Fontconfig.
Pages 1, 10 and 14 were rendered and inspected. The synced upload PDF is
`paper_upgrade/ACIIDS_FINAL_FOR_SUBMISSION.pdf`, SHA256:
`e4014cab1945a0eb737affa4fdffc6eb7cb2f32ab31679f7171322b27cb1fb68`.
The 25-page research master was not rebuilt or replaced.

## Execution status: inspect live files, do not assume completion

The full 500-tree, five-inner-fold CPU suite was launched and was **still
computing when this handoff was written**. No new full-condition performance
conclusion has been made. Check:

- `mixture_method/EXECUTION_STATUS.json`: COMPUTING, FAILED or COMPLETE.
- `mixture_method/logs/`: per-job output and exit-state JSON.
- `mixture_method/RESULTS.md` and `RESEARCH_RESULTS.pdf`: only completed
  conditions carry conclusions; incomplete runs are explicitly identified.
- Per-condition selection JSON, row predictions and bootstrap files.

The durable hidden suite PID is 9904; completion-monitor PID is 26160.
These are also recorded in `mixture_method/RUNTIME_PROCESSES.json`.
The monitor renders the final report automatically after all computations,
including sensitivity inference, complete. A COMPUTING status is not a result.
Do not upload the research PDF as the ACIIDS submission.

The initial implementation pass used source snapshot
`mixture_method/execution_sources/c00ed374f2e0f33dff3ac74df7529686fa7176d617a8f1ebc207f8a06a41f626.py.txt`.
After an initial secondary pass selected an unconstrained pure ranker,
comparator selection was corrected to protect regression first, and outer
guard intervals now protect both regression and the selected comparator.
This correction preceded all primary E5 outer scoring. The current suite was
restarted with the current source and all selections rerun; no initial selected
score is retained as a new result. Matching head caches were migrated explicitly
(45 TF-IDF, 6 E5, 43 Tsinghua files), with duplicate arrays verified numerically.
Head fitting, matrices, labels and split keys were unchanged; see
`mixture_method/CACHE_COMPATIBILITY_MIGRATION.json` for lineage. Frozen original benchmark scripts,
primary predictions, splits and adjusted-test artifacts were not modified.

GitNexus impact on the reused original `features` function reported MEDIUM,
6 direct callers / 11 upstream symbols; that function was not edited. New
scripts are not yet indexed, so their impact lookups returned UNKNOWN, not
proof of zero effects. `detect_changes(scope=all)` reported low tracked risk
and no affected indexed symbols; it does not cover all untracked new code.

## Resume and review

### Completion update (2026-10-20, 18:58 ICT)

The suite finished all 23 jobs with zero job failures. All three paired
creator-cluster bootstrap analyses used 10,000 draws, and all ten matched
duration/text sensitivity intervals were written. `EXECUTION_STATUS.json` is
`COMPLETE`; `RESULTS.md` and the two-page `RESEARCH_RESULTS.pdf` were verified.
The first suite process failed only while rendering the PDF because a Windows
path separator entered a LaTeX section title. `build_research_pdf` now uses a
POSIX display path; the report-only rerun compiled successfully. The completion
marker records this recovery. No model training or inference was repeated.

The registered primary ViTIED/E5/missing-duration/D condition selected the
validation-best comparator in every outer seed. Selected-minus-comparator
macro pair concordance is `0.00000`, 95% creator bootstrap CI `[0, 0]`;
therefore the method does **not** meet the predefined acceptance criterion.
The pooled-rho guard versus regression also fails (delta `-0.00807`, one-sided
95% lower bound `-0.01644`, below the `-0.01` threshold). TF-IDF sensitivity
macro-pair delta is `-0.00040`, CI `[-0.00186, +0.00097]`; the Tsinghua transfer
check also selected its comparator. No SOTA or independent confirmation claim
is supported.

For the separate exploratory D--B feature-budget sensitivity, E5 with a
duration-missing flag has pooled Spearman delta `+0.02821`, CI
`[+0.00897, +0.04757]`; removing both duration and its flag yields `+0.01458`,
CI `[-0.00748, +0.03562]`. Repairing the 919 available durations yields
`+0.02395`, CI `[+0.00595, +0.04257]`. These checks do not establish a
video-level or causal hook effect; see the full ten-row CSV and report.

The 14-page ACIIDS submission PDF remains the corrected frozen-benchmark
draft. The separate research PDF is an audit artifact, not the submission.

See `mixture_method/README.md` for full commands. A fresh suite run can use:

```powershell
python -u paper_upgrade/benchmark_scripts/task_b65_mixture_suite.py --phase all --workers 3
```

Do not start a duplicate full suite while the current one is active. After a
failed job, inspect its log before resuming. Future manuscript adoption needs
the actual primary result and the stated go/no-go criteria; favorable reused-
cohort results still do not establish independent superiority or novelty.
