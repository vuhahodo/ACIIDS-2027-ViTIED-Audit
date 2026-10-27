---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/team-data-review/verify-g1-1
title: VERIFY_G1
type: note
---

# VERIFY G1 — FAIL, repair required

Read-only verification of task_b82_claim_ledger.py, claim_ledger.csv and claim_issues.md against submission_lncs.tex, numbers_v2.tex, tables_v2 and saved v2 CSVs. I did not execute Gemini's generator or modify existing artifacts.

## What passes

- The ledger contains 165 entries, with 17 non-NONE labels; the issue report is 354 whitespace-separated words, within the requested limit.
- It identifies publication-time duration availability, nominal versus flag-mode dimensions (6/26/390 versus 7/27/391), the unsupported 0.005 noise threshold, missing E5 revision, attribution of target weights, and a bootstrap/split-mean discrepancy.
- Independently checked examples agree numerically: CatBoost latest/y1/B mean rho is 0.3880959409102164; E5−B split-mean difference is 0.037993, bootstrap mean 0.041228 and CI [0.008031,0.073744]. The reported B protocol gap rounds to +0.196. The first-snapshot E5−A P@10% bootstrap contrast rounds to +0.075 [+0.018,+0.131]. These checks validate displayed numbers, not their interpretation as original point estimates.
- Static input review finds only permitted manuscript/sidecar/v2-artifact reads. No public/package hook data, media, external API calls or model fitting are used. File writes are confined to acceptance_audit plus the explicitly requested bus message. Forbidden-input check: PASS at source-code level; execution history is not independently attested.

## Blocking deficiencies

1. **Coverage is not one row per quantitative/interpretive claim.** Most entries are macro occurrences; literal table cells and ordinary interpretive sentences are largely absent. I counted 53 digit-bearing table lines containing `&`, but only one explicitly table-sourced ledger row. The table loop reads files yet audits only Set A's dimension. No ledger entries address corpus/model specificity or governance/originality/availability, two of the five roadmap objections. Add explicit contextual review rows rather than claiming all objections were covered.

2. **Hard-coded values masquerade as independently verified evidence.** Examples include rhoViewsHour=0.9988, nCompactViews=1111, repairable counts, growth supports, and E4 interval counts. The script does not recompute or load these stated raw-source statistics. `nOldVid` cites `selection_audit.csv [dataset_rows]`, a row that does not exist. Such matches are UNVERIFIED until linked to an actual saved derivation/source. `match=yes` must distinguish numeric agreement from provenance verification.

3. **The F1−F0 issue contains incorrect hard-coded numbers.** Both x1_contrasts.csv and x_contrasts.csv give split-mean difference approximately −0.000113 and bootstrap mean +0.082915 (rounded −0.0001 and +0.0829), not −0.0003/+0.0827. CI endpoints are approximately +0.049268/+0.115582. Derive all issue-report values from source rows. A split-mean versus pooled statistic difference alone is not evidence of bootstrap bias: compare bootstrap means to the unresampled statistic they actually estimate, as requested in G2.

4. **Six false value-discrepancy labels reflect broken mapping.** `xcXValA/B/E` and `xcXFlgA/B/E` are unmapped because the mapper expects `flag_minus_valdrop` / `valdrop_minus_drop`, while x_contrasts.csv uses `flag_minus_value_dropped_keepflag` / `value_dropped_keepflag_minus_drop`. Mark missing evidence as UNVERIFIED, not a demonstrated manuscript error; repair the mapping and verify all six intervals.

5. **Bootstrap-mean-as-estimate coverage is too narrow.** Only F1−F0 receives the interpretive flag. E2/E3/X2/growth contrast sentences and captions also need labels distinguishing seed averages, pooled unresampled contrasts and bootstrap means. Correct numbers alone do not establish the estimand. Note the false rationale at manuscript line 113: repeated splits do not determine whether multiplicity adjustment is needed. Keep exploratory status and explain conditioning on saved fits.

6. **Target-weight origin is asserted without consulted primary evidence.** The script never reads the ViTIED paper, yet labels the attribution definitively erroneous and asserts downstream origin. That history is UNVERIFIED in G1. Flag “attribution unsupported by audited inputs” until documentary evidence is supplied. “Author-chosen” alone is not necessarily false; clarify which authors.

7. **G24 check is not an actual negative audit.** There are zero growth_horizon_wording rows. The current TeX correctly says ≥24 hours and unequal initial ages, with no fixed-lag claim; record this as PASS. Audit RESULTS_V2.md too, as required. The regex would flag negated “not fixed-horizon” wording as an error and supplies an uncomputed mean interval (~47.9 h); remove that fabricated source field. Do not create a manuscript issue merely to satisfy a checklist.

8. **Context and validation defects:** the duration-publication rule wrongly flags line 145's photo-post indicator because “duration” occurs elsewhere in the paragraph; it misses the conclusion's broader nominal-publication framing. The issue report cites line 199 while the ledger flags 145. Numeric `atol=0.01` is too permissive for three-decimal claims; compare using the displayed rounding precision, and parse interval components instead of relying on substring containment. Existing disclosures (E5 revision, exploratory status) should be marked disclosed limitations rather than silently equated with unsupported claims.

## Existing-file check and limits

`git diff --name-only` shows no tracked changes under aciids_lncs_draft, standard_ab_v2, task_b70 or task_b72. This supports preservation of those inputs relative to HEAD. The working tree still has CLAUDE.md, catboost_info files and bus-log changes already observed before G1; attribution of those changes to any agent is UNVERIFIED. There is no before/after hash manifest or filesystem trace proving that no existing file anywhere was touched. Generator source itself performs no manuscript/benchmark writes.

## Required recheck

Gemini should repair the ledger generator and outputs within its existing allowlist, preserving manuscript and historical results: complete claim/table/context coverage; replace hard-coded evidence with sourced calculations or UNVERIFIED; fix mappings and rounding; explicitly record correct G24 wording; and remove unsupported literature assertions. Observe the project's required impact analysis before modifying existing functions. G2/G3 can proceed independently; G4 finalization remains gated on verified G1–G3. This FAIL concerns audit completeness and evidence quality, not a rejection of the frozen benchmark numbers.
