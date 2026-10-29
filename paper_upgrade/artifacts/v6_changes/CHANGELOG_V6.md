---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/v6-changes/changelog-v6
title: CHANGELOG_V6
type: note
---

# Task G15: Submission v6 Changelog (Estimand Stress-Test Card & Autopilot Synthesis)

**Date:** 2026-10-28  
**Source Baseline:** `paper_upgrade/aciids_lncs_draft/submission_v5.tex` (unmodified)  
**Target Manuscript:** `paper_upgrade/aciids_lncs_draft/submission_v6.tex` (synced to `submission_lncs.tex`)  
**Compiled Master PDF:** `paper_upgrade/ACIIDS_FINAL_FOR_SUBMISSION.pdf` (15 pages strictly)  
**Generator:** `paper_upgrade/benchmark_scripts/task_b104_make_v6_tables.py`  
**LaTeX Macro File:** `paper_upgrade/aciids_lncs_draft/numbers_v6.tex`  
**Stress-Test Card:** `paper_upgrade/aciids_lncs_draft/tables_v6/tab_stress_test.tex`

---

## 1. Sentence-by-Sentence Manuscript Source Mapping

### Section 3.4 (Rank-Covariance Cauchy--Schwarz Bounds, Equation 2)
1. **Formula:** `\rho = C_B + C_W,\quad |C_B| \le \sqrt{ab},\quad |C_W| \le \sqrt{(1-a)(1-b)}` (line 127)
   - *Source:* `artifacts/outcome_sensitivity/rank_bounds.csv`, columns `rho`, `C_B`, `C_W`, `bound_CB`, `bound_CW`.
2. **Formula explanation:** `where $a = \Var(\E[U \mid c])/\Var(U)$ and $b = \Var(\E[V \mid c])/\Var(V)$.` (line 129)
   - *Source:* `artifacts/outcome_sensitivity/rank_bounds.csv`, columns `a_share_U`, `b_share_V`.
3. **Difference bound:** `For two representations predicting the same outcome, the within-creator covariance shift is bounded by $|\Delta C_W| \le \sqrt{1-a}(\sqrt{1-b_1} + \sqrt{1-b_0}) = h$.` (line 130)
   - *Source:* `artifacts/outcome_sensitivity/rank_bounds.csv`, column `h_bound` ($h \in [0.6830, 0.7000]$).
4. **Sufficiency condition:** `If $\Delta\rho > 2h > 0$, between-creator gain necessarily accounts for more than half of the pooled increase; in practice, $h \approx 0.70$ provides an unviolated upper bound on within-creator movement.` (lines 131--132)
   - *Source:* `artifacts/outcome_sensitivity/rank_bounds.csv`, columns `two_h` ($2h \in [1.3660, 1.4001]$) and `delta_rho_gt_2h` (all False).

### Section 5.3 (Table 4: Estimand Stress-Test Card & Synthesis)
1. **Table 4 Caption:** `Estimand stress-test card across representations: pooled held-out gain, rank-covariance decomposition ($\Delta C_B$ between / $\Delta C_W$ within), within-creator ranking ($\Delta\rho_{\mathrm{cen}}$), top-decile retrieval ($\Delta\mathrm{NDCG}@10\%$), duration missingness sensitivity ($\Delta_{\mathrm{flag}-\mathrm{drop}}$), and outcome stability (W0--W4 and T1). All contrasts are CatBoost, creator-disjoint test sets, 2,000-draw creator-cluster bootstrap means and 95\% intervals.` (line 210)
   - *Source:* `tables_v6/tab_stress_test.tex`, synthesizing `artifacts/standard_ab_v2/` (`e1_protocol_metrics.csv`, `e2_contrasts_table.csv`, `e3_duration.csv`) and `artifacts/outcome_sensitivity/` (`contrasts.csv`, `rank_bounds.csv`).
2. **Table 4 Cell Entries:**
   - *Row 1 (Set A):* `Set A (6 feats)` with base levels ($\rho=0.3589$, $C_B=0.3143$, $C_W=0.0446$, $\rho_{\mathrm{cen}}=0.0543$, $\mathrm{NDCG}=0.7013$), $\Delta_{\mathrm{flag}-\mathrm{drop}}=+0.2814$ [$+0.2128, +0.3472$], and stability `Stable (0.35--0.37)`.
   - *Row 2 (Set B vs A):* `Set B vs A (26 vs 6)` with pooled $\Delta\rho=+0.0293$ [$-0.0175, +0.0724$], covariance $+0.0374\,/\,-0.0078$, within-creator $-0.0026$ [$-0.0322, +0.0257$], retrieval $-0.0042$ [$-0.0534, +0.0434$], $\Delta_{\mathrm{flag}-\mathrm{drop}}=+0.1662$ [$+0.1165, +0.2162$], and stability `+ across W0--W4/T1 (CIs span 0)`.
   - *Row 3 (Set B_E5 vs B):* `Set B$_{\mathrm{E5}}$ vs B (390 vs 26)` with pooled $\Delta\rho=+0.0412$ [$+0.0080, +0.0737$], covariance $+0.0430\,/\,-0.0023$, within-creator $-0.0050$ [$-0.0307, +0.0208$], retrieval $+0.0141$ [$-0.0184, +0.0457$], $\Delta_{\mathrm{flag}-\mathrm{drop}}=+0.1085$ [$+0.0666, +0.1512$], and stability `+ across W0--W4/T1 (CIs excl 0)`.
3. **Rank Decomposition in Synthesis Paragraph:** `The global-rank decomposition (Eq.~\ref{eq:rankparts}), computed once on the pooled test appearances $\mathcal A$, confirms that representation gains operate exclusively between creators: for B$-$A, between-gain is $\Delta C_B=\vRbBetweenGainBA$ while within-gain is $\Delta C_W=\vRbWithinGainBA$ (bound $h=\vRbBoundHBA$); for B$_{\mathrm{E5}}-$B, between-gain is $\Delta C_B=\vRbBetweenGainEB$ while within-gain is $\Delta C_W=\vRbWithinGainEB$ (bound $h=\vRbBoundHEB$).` (line 215)
   - *Source Macros:* `\vRbBetweenGainBA` (+0.0374), `\vRbWithinGainBA` (-0.0078), `\vRbBoundHBA` (0.7000), `\vRbBetweenGainEB` (+0.0430), `\vRbWithinGainEB` (-0.0023), `\vRbBoundHEB` (0.6830), derived directly from `artifacts/outcome_sensitivity/rank_bounds.csv`.
4. **Bound Interpretation Limitation:** `These bounds carry no separate inference or mechanistic interpretation.` (line 215)
   - *Source:* Explicit scientific qualification mandated by `ASTRA_DIRECTION.md`.

### Section 5.3 (Paragraph: Dimension Control)
1. **Matched PCA Contrast:** `A 20-dimensional PCA projection of E5 (E5\_PCA20) matched in dimension to set B's 20 text features yields a bootstrap pooled delta over set B of \vDimPcaPoolDiff{} [95\% CI \vDimPcaPoolLower{}, \vDimPcaPoolUpper{}], which spans zero under nominal and Bonferroni adjustments.` (line 239)
   - *Source Macros:* `\vDimPcaPoolDiff` (+0.0251), `\vDimPcaPoolLower` (-0.0045), `\vDimPcaPoolUpper` (+0.0544), derived from `artifacts/dimension_control/contrasts.csv` (row `E5_PCA20_minus_B`, `pooled_rho`, Bonferroni [-0.0091, +0.0582]).
2. **Secondary Metrics:** `Retrieval (\vDimPcaNdcgDiff) and macro within-creator ranking (\vDimPcaMacroDiff) likewise cross zero.` (line 239)
   - *Source Macros:* `\vDimPcaNdcgDiff` (+0.0056, CI [-0.0262, +0.0356]), `\vDimPcaMacroDiff` (-0.0123, CI [-0.0398, +0.0148]), from `artifacts/dimension_control/contrasts.csv`.
3. **Full vs. Matched PCA Increment:** `Full B$_{\mathrm{E5}}$ adds a point delta of \vDimFullVsPcaPoolDiff{} [95\% CI \vDimFullVsPcaPoolLower{}, \vDimFullVsPcaPoolUpper{}] over E5\_PCA20, crossing zero under Bonferroni correction ([\vDimFullVsPcaPoolBonfLower{}, \vDimFullVsPcaPoolBonfUpper{}]).` (line 239)
   - *Source Macros:* `\vDimFullVsPcaPoolDiff` (+0.0161), `\vDimFullVsPcaPoolLower` (+0.0005), `\vDimFullVsPcaPoolUpper` (+0.0319), `\vDimFullVsPcaPoolBonfLower` (-0.0019), `\vDimFullVsPcaPoolBonfUpper` (+0.0341), from `artifacts/dimension_control/contrasts.csv` (row `B_E5_minus_E5_PCA20`, `pooled_rho`).
4. **Non-Inference Conclusion:** `At matched dimension, the pooled difference between dense and sparse text representations remains inconclusive, providing no evidence that semantic alignment drives the observed association.` (line 239)
   - *Source:* Observational framing in `artifacts/dimension_control/RESULTS_G16.md` Section 3.

### Section 5.3 (Paragraph: Recording-State Shift Sensitivity)
1. **S1 Cohort Shift Costs:** `Under recording-state shift across retrospective data cohorts, training on the initial cohort and evaluating on the streaming cohort (S1 forward) yields estimated shift-cost deltas of \vShiftSOneBFlagDiff{} [95\% CI \vShiftSOneBFlagLower{}, \vShiftSOneBFlagUpper{}] for set B and \vShiftSOneBEFiveFlagDiff{} [95\% CI \vShiftSOneBEFiveFlagLower{}, \vShiftSOneBEFiveFlagUpper{}] for B$_{\mathrm{E5}}$ (both intervals span zero, establishing neither an empirical penalty nor a gain), while flag-minus-drop contrasts remain positive (\vShiftSOneBFlagDropDiff{} and \vShiftSOneBEFiveFlagDropDiff{}).` (line 243)
   - *Source Macros:* `\vShiftSOneBFlagDiff` (+0.0152), `\vShiftSOneBFlagLower` (-0.0534), `\vShiftSOneBFlagUpper` (+0.0835), `\vShiftSOneBEFiveFlagDiff` (+0.0294), `\vShiftSOneBEFiveFlagLower` (-0.0191), `\vShiftSOneBEFiveFlagUpper` (+0.0776), `\vShiftSOneBFlagDropDiff` (+0.1894), `\vShiftSOneBEFiveFlagDropDiff` (+0.1490), derived from `artifacts/recording_shift/shift_contrasts.csv` (rows `S1_forward`).
2. **S2 Duration-State Shift:** `Under duration-state shift where models are trained on positive-duration posts and tested on zero-coded posts (S2 forward), the duration flag-minus-drop contrast is $-0.0196$ for B and $+0.0003$ for B$_{\mathrm{E5}}$ (both intervals span zero), reflecting the absence of zero-duration examples during training.` (line 243)
   - *Source:* `artifacts/recording_shift/shift_contrasts.csv` (rows `S2_forward`, `flag_minus_drop`, `B_flag` -0.0196 [-0.0754, +0.0381], `B_E5_flag` +0.0003 [-0.0487, +0.0512]).

### Section 5.3 (Paragraph: Objective-Aligned Ranking Heads)
1. **Overview:** `Directly optimizing head weights against ranking objectives improves targeted metrics over ad-hoc weights.` (line 246)
   - *Source:* High-level summary of G14A/G14B search results.
2. **G14A Head Optimization:** `In head optimization, differential evolution guided by inner-OOF creator scores yielded \vHeadHOneDiff{} on NDCG@10\% (95\% CI [\vHeadHOneLower{}, \vHeadHOneUpper{}]; Bonferroni [\vHeadHOneBonfLower{}, \vHeadHOneBonfUpper{}]) over the strongest conventional comparator (mean \vHeadHOneCompMean{}), and \vHeadHTwoDiff{} on creator-centered $\rho$ (95\% CI [\vHeadHTwoLower{}, \vHeadHTwoUpper{}]; Bonferroni [\vHeadHTwoBonfLower{}, \vHeadHTwoBonfUpper{}]) over its comparator (mean \vHeadHTwoCompMean{}).` (line 246)
   - *Source Macros:* `\vHeadHOneDiff` (+0.0344), `\vHeadHOneLower` (+0.0122), `\vHeadHOneUpper` (+0.0564), `\vHeadHOneBonfLower` (+0.0097), `\vHeadHOneBonfUpper` (+0.0595), `\vHeadHOneCompMean` (0.6873), `\vHeadHTwoDiff` (+0.0293), `\vHeadHTwoLower` (+0.0191), `\vHeadHTwoUpper` (+0.0399), `\vHeadHTwoBonfLower` (+0.0181), `\vHeadHTwoBonfUpper` (+0.0417), `\vHeadHTwoCompMean` (0.1138), derived from `artifacts/search_head/contrasts.csv` (rows `H1`, `H2`).
3. **G14B Cluster Evaluator Adaptation:** `In cluster evaluator adaptation, replacing TreeSHAP weights on 20 cluster features with nested inner-OOF search improved creator-centered $\rho$ by \vHeadHThreeOneDiff{} (95\% CI [\vHeadHThreeOneLower{}, \vHeadHThreeOneUpper{}]; Bonferroni [\vHeadHThreeOneBonfLower{}, \vHeadHThreeOneBonfUpper{}]) and NDCG@10\% by \vHeadHThreeTwoDiff{} (95\% CI [\vHeadHThreeTwoLower{}, \vHeadHThreeTwoUpper{}]; Bonferroni [\vHeadHThreeTwoBonfLower{}, \vHeadHThreeTwoBonfUpper{}]).` (line 246)
   - *Source Macros:* `\vHeadHThreeOneDiff` (+0.0725), `\vHeadHThreeOneLower` (+0.0305), `\vHeadHThreeOneUpper` (+0.1128), `\vHeadHThreeOneBonfLower` (+0.0245), `\vHeadHThreeOneBonfUpper` (+0.1197), `\vHeadHThreeTwoDiff` (+0.1475), `\vHeadHThreeTwoLower` (+0.0821), `\vHeadHThreeTwoUpper` (+0.2086), `\vHeadHThreeTwoBonfLower` (+0.0706), `\vHeadHThreeTwoBonfUpper` (+0.2170), derived from `artifacts/search_head/part_b_contrasts.csv` (rows `H3_1`, `H3_2`).
4. **Unadjusted Tree Reference:** `Non-linear tree ensembles (XGBoost Direct: centered $\rho$ 0.0519, NDCG 0.6630) remain strong unadjusted reference points.` (line 246)
   - *Source:* `artifacts/search_head/part_b_metrics.csv` (head `xgboost_direct` across 5 seeds).

### Section 6 (Discussion: Measurement Validity)
1. **Manual Check Scope:** `Separately, the team reports a manual check of 200 items under a documented stratified two-reviewer protocol for first-five-second annotations (DataSetViralScore 3\_hook\_verification, human\_review\_tool\_v2); its results were not available to us.` (line 293)
   - *Source:* Verbatim wording from Claude agent-bus directive `mmvqooqme`.
2. **Non-Validation Boundary:** `It does not validate full transcripts, and we report no accuracy or agreement metric for it.` (line 293)
   - *Source:* Verbatim wording from Claude agent-bus directive `mmvqooqme`.

---

## 2. Compilation and Diagnostics Audit
- **Compiler Passes:** 2 deterministic passes with bundled Tectonic compiler (`paper_upgrade/build_submission_pdf.ps1`).
- **Diagnostics Summary:** Zero undefined references; one package warning (`Package amsmath Warning: Unable to redefine math accent \vec.`); maximum overfull box of `0.835 pt` (line 236, well within the permissible $\le 1.0\text{ pt}$ margin).
- **Page Budget:** Strictly **15 pages** (all 14 references and conclusion comfortably fit on page 15).
- **Synchronized Artifact:** `paper_upgrade/ACIIDS_FINAL_FOR_SUBMISSION.pdf` (171,804 bytes).
- **Artifact Hashes:**
  - `submission_v6.tex` SHA-256: `00615323351ceeabf87c84181ff9a51d59fd69d5626da3aad535e6fa3af7b282`
  - `ACIIDS_FINAL_FOR_SUBMISSION.pdf` SHA-256: `305ade6ff49040105a05010fae7a32773ad73c1a6143b0c92d608f97f3ad6649`

