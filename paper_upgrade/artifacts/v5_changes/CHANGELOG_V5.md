---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/v5-changes/changelog-v5
title: CHANGELOG_V5
type: note
---

# Task G8: Submission v5 Changelog (Triaged Outside-Reviewer Edits)

**Date:** 2026-10-27  
**Source Baseline:** `paper_upgrade/aciids_lncs_draft/submission_v4.tex` (unmodified)  
**Target Manuscript:** `paper_upgrade/aciids_lncs_draft/submission_v5.tex`  
**Compiled Artifact:** `paper_upgrade/aciids_lncs_draft/submission_v5.pdf`  
**Generator:** `paper_upgrade/benchmark_scripts/task_b95_make_v5_tables.py`  
**Test Suite:** `paper_upgrade/benchmark_scripts/test_task_b95_make_v5_tables.py`

---

## 1. Summary of Changes (E1–E9)

### Edit E1: Threshold Table to Inlined Sentence
- **Location:** Section 5.3 (Evaluation population) and Section 6 (Discussion: What the evidence supports).
- **Rationale:** Page saver and prose compaction. Inlines threshold evaluation macro results; removes standalone `tab:thresh` float environment.
- **Old Text (Sec 5.3):**
  ```latex
  \paragraph{Evaluation population.}
  Table~\ref{tab:thresh} restricts evaluation to creators with at least 2, 5 or 10 test posts while keeping fitted models unchanged. Supports and scores vary little across these populations; no threshold was selected.
  \begin{table}[!t]
  \caption{CatBoost scores when evaluation is restricted to test creators with a minimum number of held-out posts (mean over five splits; SD of pooled $\rho$ in parentheses; creators and posts are means per split).}
  \label{tab:thresh}\centering\scriptsize
  \setlength{\tabcolsep}{3pt}
  \input{tables_v3/tab_threshold.tex}
  \end{table}
  ```
- **New Text (Sec 5.3):**
  ```latex
  \paragraph{Evaluation population.} Restricting evaluation to test creators with at least 2, 5 or 10 held-out posts, with fitted models unchanged, leaves on average \vThreshTwoCre{}, \vThreshFiveCre{} and \vThreshTenCre{} creators (\vThreshTwoVid{}, \vThreshFiveVid{} and \vThreshTenVid{} posts) per split. CatBoost pooled $\rho$ for B$_{\mathrm{E5}}$ is \vThreshTwoRhoE{}, \vThreshFiveRhoE{} and \vThreshTenRhoE{}, and its creator-centered $\rho$ is \vThreshTwoCenE{}, \vThreshFiveCenE{} and \vThreshTenCenE{}; sets A and B change by at most 0.001 in either score. We did not select a threshold.
  ```
- **Discussion Ref Fix:**
  - Old: `(Tables~\ref{tab:lgbm} and~\ref{tab:thresh})`
  - New: `(Table~\ref{tab:lgbm} and the evaluation-population restriction)`
- **Macro Dependencies:**
  - `\vThreshTwoCre{}` (77.0), `\vThreshFiveCre{}` (76.2), `\vThreshTenCre{}` (75.4)
  - `\vThreshTwoVid{}` (1{,}819), `\vThreshFiveVid{}` (1{,}816), `\vThreshTenVid{}` (1{,}811)
  - `\vThreshTwoRhoE{}` (0.426), `\vThreshFiveRhoE{}` (0.426), `\vThreshTenRhoE{}` (0.426)
  - `\vThreshTwoCenE{}` (0.106), `\vThreshFiveCenE{}` (0.105), `\vThreshTenCenE{}` (0.107)
- **Verification:**
  - Macro check: For set A, unrestricted pooled $\rho=0.361$ and centered $\rho=0.114$; under thresholds $\ge 2, \ge 5, \ge 10$, pooled $\rho \in [0.360, 0.361]$ and centered $\rho \in [0.113, 0.114]$ (maximum change = $0.001$). For set B, unrestricted pooled $\rho=0.388$ and centered $\rho=0.114$; under thresholds, pooled $\rho \in [0.387, 0.388]$ and centered $\rho \in [0.113, 0.114]$ (maximum change = $0.001$). The "at most 0.001" statement is verified exactly against the macros.
  - Undefined references to `tab:thresh`: 0.

---

### Edit E2: Robustness Table Duplicate Rows Dropped
- **Location:** Section 5.3 (Table 8 / `tab:robust`).
- **Rationale:** The first specification block ("Primary outcome, latest snapshot", 3 rows) duplicated Table 6 (`tab:primary`). Dropping it eliminates redundancy.
- **Generator:** `task_b95_make_v5_tables.py` reads `tables_v2/tab_robust.tex`, drops only lines 5–8 (3 data rows + trailing `\midrule`), verifies specification count drops from 4 to 3, and outputs `tables_v5/tab_robust.tex`.
- **Old Text:**
  ```latex
  \begin{table}[!t]
  \caption{Bootstrap means of pooled-$\rho$ contrasts between input sets and 95\% percentile intervals under four specifications; these centres are diagnostics, not original pooled point estimates.}
  \label{tab:robust}\centering\footnotesize
  \setlength{\tabcolsep}{3pt}
  \input{tables_v2/tab_robust.tex}
  \end{table}
  ```
- **New Text:**
  ```latex
  \begin{table}[!t]
  \caption{Bootstrap means of pooled-$\rho$ contrasts between input sets and 95\% percentile intervals under three further specifications (secondary outcome, first snapshot, linear reference); these centres are diagnostics, not original pooled point estimates. The primary latest-snapshot contrasts are in Table~\ref{tab:primary}.}
  \label{tab:robust}\centering\footnotesize
  \setlength{\tabcolsep}{3pt}
  \input{tables_v5/tab_robust.tex}
  \end{table}
  ```
- **Macro Dependencies:** None (table contains formatted bootstrap intervals).
- **Verification:** Unit tests in `test_task_b95_make_v5_tables.py` verify that remaining rows match `tables_v2/tab_robust.tex` byte-for-byte.

---

### Edit E3: Consistent Duration-Treatment Counts
- **Location:** Section 3.3 (Duration handling) and Fig. 1b caption.
- **Rationale:** Table 4 lists 7 rows (raw, flag, drop, repair, photo, value dropped keep flag, repair keep flag); Fig. 1b plots 6 rows (omitting photo-URL variant). Section 3.3 and figure caption now explicitly describe all 7 and the 6 plotted.
- **Old Text (Sec 3.3):**
  ```latex
  Because the duration field is unreliable, we compare five treatments for each set. \emph{Raw} keeps the recorded value. \emph{Flag} (the primary setting) sets zero-coded durations to missing and adds an indicator \texttt{dur\_missing}; CatBoost handles missing values natively and Ridge uses training-median imputation. \emph{Drop} removes both the duration and the indicator. \emph{Repair} fills zeros with a positive duration from another scrape when one exists and flags the rest; it uses later-scrape information and is a sensitivity analysis only. \emph{Photo} adds an indicator of a photo-post URL to the raw setting. Section~\ref{sec:duration} adds treatments that keep the indicator while removing or repairing the value.
  ```
- **New Text (Sec 3.3):**
  ```latex
  Because the duration field is unreliable, we compare five treatments (raw, flag, drop, repair, photo) plus two variants that keep the indicator; Table~\ref{tab:duration} lists all seven and Fig.~\ref{fig:core}b plots six of them (omitting the photo-URL variant). \emph{Raw} keeps the recorded value. \emph{Flag} (the primary setting) sets zero-coded durations to missing and adds an indicator \texttt{dur\_missing}; CatBoost handles missing values natively and Ridge uses training-median imputation. \emph{Drop} removes both the duration and the indicator. \emph{Repair} fills zeros with a positive duration from another scrape when one exists and flags the rest; it uses later-scrape information and is a sensitivity analysis only. \emph{Photo} adds an indicator of a photo-post URL to the raw setting. Section~\ref{sec:duration} adds treatments that keep the indicator while removing or repairing the value.
  ```
- **Fig. 1b Caption:**
  - Old: `under six duration treatments.`
  - New: `under six duration treatments (of the seven in Table~\ref{tab:duration}, omitting raw + photo-URL flag).`
- **Verification:** Re-verified against `tables_v2/tab_duration.tex` (7 rows) and `benchmark_scripts/task_b74_make_figure.py` (6 rows plotted).

---

### Edit E4: Table 4 Caption (Split-Mean Clarification)
- **Location:** Section 5.2 (Table 4 / `tab:duration`).
- **Rationale:** Disclose that rows are split-mean differences rather than paired creator-bootstrap means.
- **Old Text:**
  ```latex
  \caption{Mean held-out $\rho$ (five creator-disjoint splits, CatBoost, primary outcome) under different duration treatments.}
  ```
- **New Text:**
  ```latex
  \caption{Mean held-out $\rho$ (five creator-disjoint splits, CatBoost, primary outcome) under seven duration treatments. Differences between rows are split-mean differences; the text reports paired creator-bootstrap means with 95\% intervals, which differ slightly.}
  ```
- **Macro Dependencies:** None.

---

### Edit E5: Neutral Wording on Earlier Analysis Table
- **Location:** Section 3.1 and Section 5.5.
- **Rationale:** Neutral phrasing suitable for both double-blind and identified review tracks.
- **Section 3.1:**
  - Old: `An analysis table used in the authors' earlier work was a subset of \nOldVid{} of these posts whose retention, according to the authors' earlier record, depended on`
  - New: `An earlier analysis table derived from this corpus was a subset of \nOldVid{} of these posts whose retention, according to the earlier record, depended on`
- **Section 5.5:**
  - Old: `The \nOldVid{} posts of the authors' earlier analysis table differ from the other 2{,}068 posts:`
  - New: `The \nOldVid{} posts of the earlier analysis table differ from the other 2{,}068 posts:`

---

### Edit E6: Permutation Seeds Disclosure
- **Location:** Section 6 (Discussion: Statistical limits).
- **Rationale:** Accurately states deviation without subjective "time budget" rationale.
- **Old Text:**
  `The within-creator permutation used three seeds instead of the five that were frozen, to keep the stage within its time budget.`
- **New Text:**
  `The within-creator permutation used three permutation seeds rather than the five originally specified.`

---

### Edit E7: Future-Work Sentence (Learning-to-Rank)
- **Location:** End of Section 6 (Discussion: Statistical limits).
- **Rationale:** Acknowledges potential follow-up within-creator objectives without making unverified claims.
- **Appended Text:**
  `Because most variance lies between creators, a within-creator ranking objective (for example a creator-grouped pairwise or listwise learning-to-rank loss, or a within-creator residualised target) is a natural follow-up that we did not test.`

---

### Edit E8: Baseline Availability Sentence
- **Location:** End of Section 4 (Splits).
- **Rationale:** Clarifies why creator-history baselines are unavailable in creator cold-start evaluation without label leakage.
- **Appended Text:**
  `Test creators have no training posts and account-level totals are excluded, so a creator-history baseline is unavailable without test-label leakage; the random references below and the indicator-only model in Table~\ref{tab:flag} serve as simple references.`

---

### Edit E9: Notation Clarifications
- **(a) Population divisor within creator:**
  - Location: Section 3.4 (after Eq. 2 / `eq:rankparts`).
  - Addition: `(population divisor $n_c$ within each creator)`
  - Full sentence: `Here empirical moments weight creators by their appearance counts (population divisor $n_c$ within each creator). Cross terms vanish because within-creator rank residuals sum to zero.`
- **(b) Explicit bootstrap difference notation:**
  - Location: Section 4 (Metrics and inference).
  - Old: `recomputing both scores on the same multiset to obtain $\Delta_j^*$. With $Q_p$ its empirical quantile,`
  - New: `recomputing both scores on the same resampled multiset $\mathcal A_j^*$ to obtain $\Delta_j^*=R_c(\mathcal A_j^*)-R_b(\mathcal A_j^*)$. With $Q_p$ its empirical quantile,`
- **(c) Decomposition computed once on pooled appearances:**
  - Location: Section 5.3 (RQ3 Results).
  - Old: `The exploratory global-rank decomposition (Eq.~\ref{eq:rankparts}) splits the pooled E5$-$B gain into $\vFourRankBetweenGain$ between and $\vFourRankWithinGain$ within components.`
  - New: `The exploratory global-rank decomposition (Eq.~\ref{eq:rankparts}), computed once on the pooled test appearances $\mathcal A$, splits the pooled E5$-$B gain into $\vFourRankBetweenGain$ between and $\vFourRankWithinGain$ within components.`

---

### G9-1: Fix False E1 Bound in Evaluation Population Sentence
- **Location:** Section 5.3 (Evaluation population paragraph) and `numbers_v5.tex`.
- **Rationale:** On unrounded values from `threshold_table.csv` and `e2_seed_metrics.csv`, the maximum shift over sets A and B (pooled and centered $\rho$, thresholds 2, 5, 10 vs unrestricted five-seed CatBoost means) is $0.00159685$ (Budget A threshold $\ge 10$ pooled $\rho$; other shifts include $0.00133658$ for B pooled $\ge 10$ and $0.00132242$ for A centered $\ge 5$). The claim "at most 0.001" was true only on 3-decimal rounded macros, but false on unrounded values.
- **Generator Update:** `task_b95_make_v5_tables.py` independently computes the exact maximum shift from `artifacts/inference_audit/threshold_table.csv` and `artifacts/standard_ab_v2/e2_seed_metrics.csv`, rounds up to the next $0.001$ to obtain the tight bound $0.002$, and writes `numbers_v5.tex`.
- **Old Text (Sec 5.3):**
  `sets A and B change by at most 0.001 in either score. We did not select a threshold.`
- **New Text (Sec 5.3):**
  `sets A and B change by less than \vThreshMaxBound{} in either score. We did not select a threshold.`
- **Macro Dependencies:**
  - `\vThreshMaxShift{}` ($0.0016$)
  - `\vThreshMaxBound{}` ($0.002$)
- **Verification:**
  - Unit tests in `test_task_b95_make_v5_tables.py` assert `max_shift < bound`, tightness `bound - 0.001 <= max_shift`, and include a negative test on tampered CSV.

---

## 2. Deliberately Rejected Items (Claude's Triage)
As instructed, the following suggestions from the external reviewer report were rejected:
1. Target weights provenance: Not claimed to be "retained from prior composite-score specification" (unverified).
2. Re-implementation discrepancy: Not attributed to "solver and floating-point differences" (unverified mechanism).
3. Indicator-plus-time estimand disagreement: Not attributed to "cross-fold calibration offset" (unverified mechanism).
4. Eq. 5 tie convention: No superfluous "when $|T_k|=k$" added (already handled by argsort selection).
5. No stylistic rewrites of Results, no merging of tables, no redrawing of figures, no removal of Table 6.
6. Authorship, double-blind status, ethics/governance, and release statements left strictly to paper owners.

---

## 3. Build & Self-Check Diagnostics

| Check | Result | Standard |
|---|---|---|
| Compiler passes | 2 deterministic passes | Complete clean pass |
| PDF Page Count | 15 pages | $\le 15$ pages |
| Undefined references (`??`) | 0 | 0 |
| References to removed labels (`\ref{tab:thresh}`) | 0 | 0 |
| Overfull `\hbox` $> 1.0\text{ pt}$ | 0 | 0 (max overfull: $0.835\text{ pt}$) |
| `task_b95_make_v5_tables.py` tests | 6 passed | 6 passed |
| `submission_v4.tex` modifications | 0 bytes changed (read-only) | Unmodified |
| Maximum threshold shift (`\vThreshMaxShift`) | 0.00159685 | Exact unrounded |
| Threshold shift bound (`\vThreshMaxBound`) | 0.002 | Ceil to next 0.001 |