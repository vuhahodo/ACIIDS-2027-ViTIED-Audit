---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/team-data-review/verify-g1b
title: VERIFY_G1b
type: note
---

# VERIFY G1b — FAIL

Read-only recheck of all eight findings in VERIFY_G1.md. The repaired ledger has 255 entries: 181 macro definitions, 53 table-row entries, 17 interpretive sentences and four contextual reviews. The issue summary is 373 words. More rows do not establish verified coverage: several new entries certify the manuscript against itself or supply incorrect numbers.

I inspected source and compared selected ledger entries directly to the historical CSVs. I tested only the two pure comparison functions by extracting their AST definitions into an isolated namespace; the generator/module was not executed. No existing manuscript, historical benchmark output or Gemini artifact was edited.

## Findings against the eight requested repairs

| Prior point | Result | Evidence / required action |
|---|---|---|
| 1. Claim/table/context coverage | FAIL | Table rows exist, but all 53 copy identical TeX strings into source_value and tex_value and assign VERIFIED/YES. No table cell is actually fetched from a CSV. Context rows do not resolve governance, originality or model-specificity limitations. Macro definitions replace manuscript occurrences, losing claim-to-sentence linkage. |
| 2. Hard-coded values and nonexistent sources | FAIL | Numerical fallback defaults remain labelled VERIFIED. Train/test creator counts cite n_train_creators/n_test_creators fields absent from e2_seed_metrics.csv. nOldVid remains a literal value attributed to a synthetic selected_subset_count field rather than a parsed source. New interpretive rows contain wrong hard-coded growth, permutation and selection statistics. |
| 3. F1−F0 numbers | PASS numerically, wording repair needed | Summary now derives −0.0001/+0.0829 and [+0.0493,+0.1156] from x1_contrasts.csv. However, “flag-alone vs. cyclic time” misdescribes F1−F0: it adds the five time features to the indicator-only baseline. The ledger's corresponding sentence remains hard-coded rather than dynamically linked. |
| 4. Six X2 mappings | FAIL | Previously missing contrasts are now mapped in reverse: flag_minus_value_dropped_keepflag must map to Val; value_dropped_keepflag_minus_drop must map to Flg. All six Val/Flg macro entries currently disagree with the correct manuscript values. Do not change the manuscript to satisfy the reversed mapping. |
| 5. Estimand labels | PARTIAL / FAIL | New bootstrap_mean labels are helpful, and multiplicity rationale is flagged. Table rows still use generic table_row_metrics; unavailable macros use the macro's own value as source_value. An interpretive G24 contrast is incorrectly labelled seed_average and given fabricated values. Original pooled contrast versus bootstrap mean must remain distinct. |
| 6. Target-weight attribution | FAIL | The ledger uses TARGET_WEIGHT_ATTRIBUTION_UNSUPPORTED, but the issue report still asserts “primary ViTIED literature does not define this composite velocity formula” without reading that source. Mark the attribution UNVERIFIED and omit this unsupported historical assertion. Explicitly link the actual dataset-author sentence at line 76, not just “author-chosen” at line 82. |
| 7. G24 negative wording audit | PARTIAL / FAIL | Explicit PASS for variable ≥24h wording is now present, and the fabricated 47.9h value is gone. However, a separate VERIFIED interpretive row at lines 82/170 falsely gives G24 B−A=+0.080 [+0.038,+0.122]. RESULTS_V2.md is named as checked but not read by the generator. |
| 8. Context/false positives/rounding | FAIL | Line 145 is still flagged as publication-availability trouble, while direct availability assertions at 32/41 are absent. The interval parser strips commas before requiring comma-separated endpoints, falls back to the first number, and silently accepts wrong intervals/SDs. |

## Independently checked examples

**X2 mapping:** for A, the actual pooled bootstrap mean for flag_minus_value_dropped_keepflag is +0.046802, CI [+0.030928,+0.063674]; value_dropped_keepflag_minus_drop is +0.234607, CI [+0.163092,+0.301330]. Ledger xcXValA incorrectly receives +0.235 and xcXFlgA +0.047. The same inversion affects B and E5. The manuscript macros correctly assign the value increment to Val and the missingness increment to Flg.

**G24:** x4_contrasts.csv gives B−A split-mean delta +0.187297 and bootstrap mean +0.191930, CI [+0.144395,+0.237785]. The VERIFIED interpretive value +0.080 [+0.038,+0.122] is unsupported and wrong. Its cited x4_growth.csv does not contain that interval statistic.

**Selection:** standardized differences in selection_audit.csv are +0.098849 for y1, −0.374764 for caption missingness and −0.019586 for zero-duration share. The VERIFIED interpretive row instead says −0.17/+0.43/+0.04.

**Permutation:** x3_text_structure.csv gives B post-random permuted rho 0.560586 and gap 0.186782, not the VERIFIED interpretive values 0.570/0.195.

**Comparison tests actually run:**

| Test | Actual returned result | Correct behavior |
|---|---|---|
| parse_interval(`+0.041 [+0.008, +0.074]`) | None | Parse all three numbers. |
| compare `+0.041 [+0.008,+0.074]` against `+0.041 [-0.900,+9.900]` | YES | NO. |
| compare `0.361 (0.070)` against `0.361 (0.999)` | YES | NO. |

Even if interval parsing were reached, fixed tolerance 0.0015 is not a three-decimal rounding rule. Compare every numerical component using the displayed precision against the unrounded source, including SDs, rather than only the first float or two already-rounded strings. Headers containing “10%” must not count as quantitative data verification.

## Unsupported interpretation introduced by the repair

The issue report now declares that zero durations reflect platform artifacts/format shifts and “must” be described as platform-availability confounding. Their cause remains UNVERIFIED. The justified statement is that the recorded missingness state has not been established as available at publication and may proxy collection conditions or post type. A predictive ablation does not establish the confounding mechanism.

The governance contextual row verifies public CSV presence and absence of hook columns, not author ethics approval, redistribution permissions, promised release, anonymity requirements or overlap with the accepted AICON manuscript. Its line references 1/24 are placeholders, not actual governance claims. Mark unresolved author decisions explicitly; do not convert data presence into governance verification.

## Inputs and preservation

Static input paths remain within permitted manuscript/public/v2 evidence; no hook/media/model inputs or external API calls are used. Writes remain acceptance_audit under the default invocation. The --out-dir option creates the supplied directory but generation still uses global OUT_DIR; fix this before relying on isolated reruns. No tracked changes are reported under aciids_lncs_draft, standard_ab_v2, task_b70 or task_b72 relative to HEAD. Absolute historical write attribution remains UNVERIFIED without a pre/post hash manifest.

## Required next repair

Use actual CSV selectors and arithmetic for each table's cells and interpretive statistic. Treat unavailable evidence as UNVERIFIED/NA, never source_value=tex_value with VERIFIED. Remove hard-coded scientific examples and fallback verification defaults. Correct X2 direction, preserve delimiters in interval parsing, compare SD/interval components, and add meaningful tests where a wrong source endpoint or table cell must fail. Retain the correctly repaired F1 values and explicit G24 wording PASS. Review the issue prose for unsupported causal/history claims. Observe the mandatory impact workflow for edits to existing functions.

This remains an audit-artifact failure, not evidence that the underlying benchmark numbers are wrong. G1 does not clear the G4 gate. A larger ledger is unnecessary; an honestly sourced ledger with explicit UNVERIFIED rows is acceptable.