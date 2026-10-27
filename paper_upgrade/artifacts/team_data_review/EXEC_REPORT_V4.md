---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/team-data-review/exec-report-v4
title: EXEC_REPORT_V4
type: note
---

# V4 execution report — 2026-10-27

**E1–E4 complete; ready for Claude/Gemini's independent verification. This is not a self-issued PASS or submission authorization.** Work followed `agent_bus/codex_execution_brief_v4.md` and Claude's subsequent closing-quote correction. `DEVELOPMENT_PLAN.md` was completed and reported before execution began.

Final review artifact: `paper_upgrade/aciids_lncs_draft/submission_v4.pdf`, **15 pages, 14 references, six numbered equations including the unchanged primary-target equation**. The earlier PDF hash `1f785405...` is superseded by the corrected final bytes below.

## Final hashes

| Artifact | SHA-256 |
|---|---|
| `submission_v4.pdf` | `045a6843cb566ca0b131645e2098b4df310e9b59eb7d6c181a9efd6104bbb75a` |
| `submission_v4.tex` | `74a9d977c357dd906366dee768ad151b2eacbadf20a6354c4f9e48cae955e6b5` |
| `numbers_v4.tex` | `72faee2af5dcb7eb53df7ab444c437c9103b7ddb23d8e0c2c21421127f5fa634` |
| `tables_v4/tab_main.tex` | `4ddb969edba82e08b5bb9719cf9612cb7f750ffb3f0180aff37ccd029620ccc2` |

## E1: manuscript changes from v3

| Location | Final change |
|---|---|
| Title / p.1 | “A Retrospective Audit of Duration Coding and Creator-Disjoint Reach Ranking on ViTIED.” |
| Abstract / p.1 | Primary-outcome scope added to the unresolved within-creator/top-decile statement. |
| Introduction / p.2 | Contribution shortened to evaluation unit, duration recording state and the distinction among pooled/within/tail ranking. Retrospective/exploratory/noncausal qualifications retained. |
| Related Work / p.2 | Replaced audiovisual-editing/annotation detour with informative-missingness and recording-shift context. Removed now-uncited SmartEdit and TikTok annotation references; added verified Rockenschaub et al. reference. |
| Creator variance / p.5 | Added Eq.2, an exact covariance decomposition of global midranks, with explicit distinction from raw ICC and raw-centered Spearman. |
| Methods / p.6 | Added Eq.3 for original pooled versus seed-average contrasts, Eq.4 for bootstrap center and family-adjusted percentile intervals, and Eq.5 for exact retrieval/random-reference definitions. Preserved appearance counts, creator clustering and exploratory/conditional inference. |
| RQ1 / p.7 | Preserved protocol and within-creator text permutation evidence; cut the inconclusive nearest-neighbor/embedding-anisotropy detour. |
| RQ2 / pp.7–9 | Qualified “duration matters more”; added Eq.6's ordered indicator/value contrast identity. Retained existing component intervals and the time-feature estimand discrepancy. Explicitly withheld an unsupported share interval. |
| RQ3 / pp.9–10 | Shortened repeated contrast numbers; preserved original estimates, ordinary/adjusted interval interpretation, snapshot sensitivity and all relevant tables. Primary-outcome scope clarified. Added descriptive global-rank component differences, with no separate inference/mechanistic claim. |
| Main table / p.10 | New CSV-generated `tables_v4/tab_main.tex` preserves model scores and adds random-order retrieval expectations. One-line note gives exact split-average references to four decimals. |
| LightGBM / pp.10–11 | Preserved full configuration, comparison table, duration contrasts and generality caveats; removed prose repeating the table's means/differences/feature-contrast cells. |
| Threshold evaluation / p.11 | Replaced duplicate support/metric enumeration with a short description referring to the unchanged table; explicitly retains unchanged fits and no chosen threshold. |
| Discussion / p.13 | Primary-outcome no-tail-gain scope plus explicit acknowledgement of exploratory positive variable ≥24-hour growth pooled/tail contrasts. Compressed repeat snapshot summary. |
| Conclusion / p.14 | No-within/no-tail statement now explicitly concerns primary-outcome intervals. |
| Owner comment / source | Existing owner TODO retained verbatim. No new factual author, ethics, anonymity, rights, availability or overlap declaration. The inherited “reasonable request” promise remains an owner confirmation item. |

Full text diff: `artifacts/formulas_v4/v3_to_v4.diff`. These cuts paid for the five new equations, definitions and random-reference row without shrinking fonts or margins. Existing tables other than the main table are read directly from unchanged v2/v3 files. Figure content is unchanged. The PDF remains within 15 pages.

## Reference check and Claude's correction

The Related Work sentence using `rockenschaub2024` is:

> Informative missingness can aid prediction while creating sensitivity to recording-process shifts.

This paraphrases the [paper's abstract](https://arxiv.org/abs/2406.16484): missingness can carry predictive information, and changes in the reasons for missingness can affect deployment performance. It does not claim a universally harmful effect or that this work established ViTIED's missingness mechanism. The verified reference is Patrick Rockenschaub, Zhicong Xian, Alireza Zamanian, Marta Piperno, Octavia-Andreea Ciora, Elisabeth Pachl and Narges Ahmidi, *Robust prediction under missingness shifts*, arXiv:2406.16484 (2024).

Claude's first independent visual/text check found an unclosed title quote. The v4 source and this task's creation helper were corrected. Both required Tectonic passes and the complete self-check harness were rerun, and the corrected reference on page 15 was visually reread. Final hashes above replace the pre-correction hashes. No additional reference was skipped for unverified metadata.

## E2: formulas and implementation

| Definition | Derivation / data | Test and interpretation boundary |
|---|---|---|
| Original/seed/bootstrap estimands, Eqs.3–4 | Correlate ranks on the appearance multiset versus average paired seed correlations. Jointly resample 264 unique creators with all 9,096 appearances; 2,000 draws. Bonferroni family-two tails are .0125/.9875. | Recomputed original, seed, bootstrap means and intervals match `inference_audit/contrast_estimands.csv` to 1e-12. Family remains exploratory and conditional on saved fits. |
| Duration identity, Eq.6 | Add/subtract the score for “other inputs + original indicator.” Existing X2 means and 95% intervals copied by selector into `duration_components.csv`; totals from E3. | Component bootstrap means sum to totals within 1e-12 for A/B/E5. This is ordered performance attribution, not causality or variance explained. |
| Random retrieval, Eq.5 | Uniform permutation gives E[P@k]=k/n; every rank receives mean min-shifted gain, giving the displayed expected NDCG ratio. | Exhaustive tied-target enumeration verifies expectation and variance; seeded simulations use 5,000 orders per split. Exact split-average P@10%=0.1002657415, NDCG@10%=0.5079284972. Ceiling support and argsort/tie-average conventions explicitly stated. |
| Global-rank structure, Eq.2 | Decompose global average ranks into creator means and within-creator residuals. Cross terms vanish; creator moments weighted by appearance counts. | Identity checked for A/B/E5 pooled and at every seed. E5−B components round to +0.0430 between and −0.0023 within; their sum is the original pooled gain. Components include changing normalization, are not raw-centered rho, and have no separate inference. |

New scripts: `task_b90_formula_checks.py`, `task_b91_random_baselines.py`, `task_b92_make_v4_numbers.py` and the corresponding three `test_*.py` files. All are under the authorized `benchmark_scripts/` allowlist. Additional preparation/checking helpers and evidence are confined to `artifacts/formulas_v4/`.

`task_b92` generates four new prose macros and the main table strictly from CSV selectors. Its tests mutate each selected CSV value and prove that the corresponding rendered macro changes; model-score and random-row mutations also change the table. Nonunique selectors are rejected. No new empirical headline is typed directly into the manuscript.

Skipped: no recording-state share CI, because joint per-arm duration predictions/draws were not retained; marginal X2 intervals do not identify it. No new model fitting to reconstruct them. No Breakout Score, learning-to-rank, age-aware outcome, external corpus, supplied transcript or other follow-up experiment added to P. These remain in `DEVELOPMENT_PLAN.md`. No unsound decomposition was inserted; the sound rank identity is explicitly limited to global ranks.

## E3: self-check evidence

- **16 tests succeeded**, including known-answer rank/quantile cases, paired-draw invariance, saved primary inference comparisons, duration telescoping, exhaustive tied-label random ordering, ceiling/constant-target cases, seeded simulation, and source-value mutation tests.
- **Four independently recomputed macro values match**: random references from raw saved labels and rank components from dot-product/norm calculations. `task_b92 --check` also verifies generated files and the selector manifest.
- The first manifest checker exposed doubled Windows CR characters from CSV/text serialization. Explicit CSV newlines and normalized comparison corrected this new-file issue; a manifest regression assertion was added. No result changed.
- Two final Tectonic invocations completed after the citation correction. **15 pages, no extracted `??`, maximum overfull hbox 0.83524 pt** (within 1 pt). Existing Fontconfig warning was left alone. There are underfull-box warnings, no new unresolved-reference warning.
- All 15 rendered pages were inspected for clipping/overlap; equations, figure and tables are legible. Table 6 remains compact as in v3. After the quote-only rebuild, page 15 was checked again. This is the implementing agent's visual review; owner/team reading remains required.
- SHA-256 checks confirm **207 protected existing files unchanged**, including v3 and original macro/table/experiment artifacts. No git commands, installs, data downloads, model training or project-loader calls. Python ran with `-B`.

Evidence directory: `artifacts/formulas_v4/`. Key files: `DERIVATIONS.md`, `tests.txt`, `macro_manifest.csv`, `macro_check.txt`, `independent_numeric_checks.csv`, `original_guard_check.csv`, `self_check_summary.json`, source CSVs and `pages/page_01.png` through `page_15.png`.

Recheck from repository root:

```powershell
python -B -m unittest discover -s paper_upgrade/benchmark_scripts -p 'test_task_b9*.py' -v
python -B paper_upgrade/benchmark_scripts/task_b92_make_v4_numbers.py --check
python -B paper_upgrade/artifacts/formulas_v4/self_check_v4.py
```

Generation commands and derivations are in `formulas_v4/DERIVATIONS.md`. Generators refuse pre-existing output files; use the read-only `--check` mode on this completed run. Do not call original dataset loaders to reproduce this audit.

## E4: owner-only items still open

1. Confirm all authors' approval, order, affiliations, ORCIDs and correspondence information.
2. Confirm actual ethics/data-governance status, ViTIED CSV reuse/attribution obligations and permissible derived-artifact distribution. No approval/exemption/consent statement has been invented.
3. Confirm material overlap and appropriate citation/disclosure relative to the accepted AICON paper; verify its final status/version as needed.
4. Confirm ACIIDS track-specific anonymity and submission instructions, including actual cutoff time/timezone.
5. Approve the truthful release plan and the inherited “available upon reasonable request” promise. Narrowed saved-output verification is not full standalone training reproduction; historical E5 revision remains UNVERIFIED.
6. Run/review the authorized similarity check, including self-overlap, and complete a human read of the final PDF.
7. Explicitly select and authorize the upload bytes/file, confirm EasyChair metadata and retain its receipt. `ACIIDS_FINAL_FOR_SUBMISSION.pdf` was not overwritten or synchronized; this task produced a separate v4 candidate.

All seven remain owner decisions/UNVERIFIED until confirmed. Claude/Gemini's final independent verification and the owner's submission decision are separate from this execution report.