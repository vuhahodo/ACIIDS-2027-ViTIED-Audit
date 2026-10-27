---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/team-data-review/verify-v3
title: VERIFY_V3
type: note
---

# VERIFY V3 — PASS after final wording/PDF recheck

**Latest verdict supersedes the historical FAIL below.** All five requested wording corrections are resolved in the rebuilt submission_v3.tex/PDF: snapshot sensitivity is stated correctly; legacy centres are explicitly bootstrap means; blanket pre-specification language is removed and all contrasts remain exploratory; the LightGBM settings/differences are accurate; and the two growth populations are no longer interpreted as an isolated horizon effect. The fixed-weights wording no longer asserts historical priority, and “smaller ... by up to 0.003” explicitly refers to original estimates.

The independent numerical verifier was rerun: **135 checks, zero failures**, saved separately as VERIFY_V3_final_numeric_checks.csv. Original-estimate/seed-average/bootstrap distinctions, feature dimensions and the source-backed adjusted intervals remain correct. No new scientific or statistical wording correction is required for this gate.

The final rebuilt PDF has **15 pages**, not the earlier 14, and no unresolved `??` markers. Visual spot checks of the abstract (page 1), primary-family/main tables and edited paragraph (page 9), and LightGBM/threshold tables and text (page 11) show no clipped/overlapping content. Tables remain compact; this is a spot check, not a page-by-page typography certification. Renderings are V3_final_page_1.png, V3_final_page_9.png and V3_final_page_11.png. Final source/PDF/macro hashes are recorded in VERIFY_V3_final_artifact_hashes.json. PDF SHA-256: `d9291e95abf4af3789c4e43a9158d53969309a4c13153a49c59eba50e1dfb329`.

G3 final PASS and V3 PASS now clear the scientific prerequisites for G4. This does not certify G4 itself or authorize submission/commit. Owner confirmation of authorship, governance/reuse, promised artifact availability, anonymity and overlap with the accepted AICON paper remains outstanding/UNVERIFIED. Historical review findings below are retained for traceability and refer to the pre-correction 14-page build.

## Historical initial review (all required wording corrections resolved)

The new numerical additions pass. The manuscript needs a short consistency pass because retained v2 prose still reports bootstrap means as gains after defining a different original estimate. One retained sensitivity sentence is substantively false. No new experiment, table rebuild or model fitting is needed to address these findings.

Reviewed submission_v3.tex against submission_lncs.tex, its new macro file and included tables, task_b81 source, and the inference/boosting/v2 CSVs. Independent evidence: `verify_v3_numbers.py` and `VERIFY_V3_numeric_checks.csv`: **135 checks, zero failures**. The script checks 123 distinct new numeric macros plus primary/threshold table rows. The remaining new macros are unavailable Bonferroni entries or support-range counters; they are not used for a scientific gain claim. Table 10's numeric cells use the checked macros.

PDF inspection through extracted text confirms **14 pages**, no `??` reference markers, and Table 10 on page 11. This is not a full visual-layout sign-off. I changed no manuscript, generated table, PDF or experiment output.

## Changed-sentence review

Line references below refer to the version reviewed, before further edits.

| Location / changed assertion | Verdict and evidence |
|---|---|
| 35, abstract: public-scrape attributes replace publication-time availability; no demonstrated deployable cold-start prediction | PASS. Appropriate limitation; zero-coding's cause is not asserted. Retained duration contrast still needs the legacy-statistic clarification below. |
| 44, introduction: attributes describe the post but were observed at scrape time; publication-time availability unestablished | PASS. Does not claim discovery of a platform artifact mechanism. |
| 79/85, target: fixed heuristic weights replace dataset-author attribution | PASS for fixed weights and removal of unsupported attribution. “Chosen before the experiments” should mean fixed for these runs; historical priority outside this specification remains UNVERIFIED. Safer: “The same fixed heuristic weights are used throughout; they are not learned from viewers.” |
| 88–101, feature paragraph and budget caption/rows: nominal 6/26/390 versus flag 7/27/391 | PASS against actual feature matrices verified in final G3 recheck. Caption clearly distinguishes nominal from effective dimensions. |
| 114, reproduction discrepancy is not a statistical noise threshold | PASS. Removes the unsupported inference. Exact implementation equality is not asserted. |
| 116, original pooled contrast versus seed average, joint creator bootstrap, conditional saved fits | PASS in definition. Counts 9,096 appearances / 6,218 distinct videos / 264 creators independently match saved predictions. Creator resampling and 2,000 draws match verified G2. |
| 116, no p-values; Bonferroni family of two | PASS for the declared CatBoost/latest/y1/flag family. No obsolete blanket “no multiplicity adjustments” sentence remains. Blanket pre-run specification of every other contrast is unsupported; use replacement below. |
| 148, photo flag read from URL rather than claimed available at publication | PASS. Source derivation is correct. Mechanism remains explicitly unresolved. |
| 151, original B−A/E5−B and both interval families | PASS. Unrounded original deltas are +0.029585773/+0.040771471; both B−A intervals include zero and both E5−B intervals exclude zero. |
| 151, bootstrap means differ from originals by less than 0.001 | PASS. Absolute differences are 0.000323710 and 0.000456532. |
| 151, split-average deltas smaller by up to 0.003 | PASS **relative to the original pooled estimates**, differences 0.002850832 and 0.002778274. This is not a comparison against bootstrap means, where one difference is 0.003234806. Add “than the original estimates” to remove ambiguity. |
| 153, primary table caption | PASS. E5−A is visibly outside the adjusted two-contrast family. |
| 179, fixed LightGBM, same inputs/splits/target, no tuning/early stopping | PASS against source and independent G3 refits. “Other settings at their defaults” is inaccurate: random_state=0, n_jobs=4 and verbosity=−1 were explicitly fixed. |
| 179, LightGBM flag levels, differences, original feature contrasts and 95% intervals | PASS numerically. Levels round to 0.344/0.371/0.418; deltas round to +0.028/+0.051. The printed model-difference range runs backwards (−0.008 to −0.018); fix ordering. |
| 179, duration removal contrasts and same qualitative pattern | Positive-duration contrast pattern is supported. The supplied macros are bootstrap means, not original estimates; label them accordingly. These checks do not establish equality or model-independent mechanisms. |
| 181–195, hand-built Table 10 and caption | PASS. All model means/SDs and feature original pooled estimates/CI endpoints match the checked source macros. Neither SDs nor endpoints are repurposed as another metric. |
| 199–204, thresholds and unchanged fits | PASS. Mean supports 77.0/76.2/75.4 creators and about 1819/1816/1811 posts; E5 pooled rho rounds to 0.426 throughout and centred rho to 0.106/0.105/0.107. No threshold is chosen. |
| 222, qualitative agreement of second model/population restrictions without model/corpus independence | Supported as a descriptive statement about displayed scores. Threshold table has no threshold-specific gain intervals; do not extend it to a claim of statistically unchanged increments. Retained first-snapshot wording needs correction below. |
| 231, all contrasts exploratory and conditional, two adjusted contrasts, limited model generality | PASS. Clear caveats, no causal/SOTA claim. |
| 233–237, owner TODO and unchanged availability statement | TODO correctly leaves author decisions unresolved. “Available upon reasonable request” still requires owner confirmation; it is not proved by generated files. Governance, anonymity and accepted-paper overlap remain author checks, not verified declarations. |
| 240, conclusion uses recorded attributes rather than publication-time readiness | PASS for scope. No causal, SOTA, fixed-horizon or guaranteed-deployment claim is introduced. |

## Tables, macros and provenance

`tab_primary_family.tex`: all three original pooled deltas, seed means, bootstrap means, 95% intervals and applicable adjusted intervals match contrast_estimands.csv to the displayed precision.

`tab_threshold.tex`: all nine condition rows match threshold_table.csv, including means/SDs and rounded supports. The table labels correctly say means per split rather than counts of unique creators across the experiment.

The unused `vBonfCiLGBMBA` and `vBonfCiLGBMEB` macros **now have verified sources**, not guessed endpoints: model_contrast_comparison.csv contains lightgbm_bonf_ci_lower/upper, populated by 1.25/98.75 percentiles. I independently recomputed these from the G3 verifier's saved draws:

- B−A: [−0.024615361,+0.077060358] → [−0.025,+0.077].
- E5−B: [+0.015375314,+0.085413309] → [+0.015,+0.085].

E5−A has no adjusted interval, appropriately `--`. These unused LightGBM sensitivity intervals do not enlarge or redefine the manuscript's declared CatBoost primary family.

The full generated tab_boosting_sensitivity.tex is not included in the manuscript; its header should explicitly say “bootstrap mean” where it displays bootstrap-centred contrast summaries if used later. The current hand-built Table 10 uses original pooled deltas correctly.

## Required exact wording corrections

**1. Fix the false first-snapshot equivalence at line 151.** Latest B−A includes zero but first-snapshot B−A excludes zero; latest E5−B excludes zero but first-snapshot E5−B includes zero. Replace “as does the first-snapshot table ...” with:

> The secondary outcome retains this interval pattern. In the first-snapshot sensitivity, the unadjusted B−A interval excludes zero, whereas the E5−B interval includes zero; these are exploratory sensitivities to snapshot choice.

Existing macros may accompany those intervals, explicitly labelled bootstrap means if their centres are retained. The limitation paragraph at line 222 already distinguishes the first-snapshot result correctly.

**2. Reconcile retained contrast prose with the new definition.** The opening abstract/line 135 “lowers rho by fdabs*”, line 135 X1/X2 summaries, line 151 initial `cicbo*` / alternate-specification summaries, line 165 “mean difference” caption and line 208 growth “B−A is gTfBApool” still use bootstrap means as direct effect estimates. This conflicts with “the bootstrap mean is a diagnostic, not the estimate.” Preserve numerical legacy outputs but name them honestly. For example:

> For duration and growth sensitivities, the legacy contrast summaries below report bootstrap means with percentile intervals, not original pooled point estimates; this convention is stated explicitly wherever a centre is shown.

Then change local “lowers ... by” to “the bootstrap-mean flag-minus-drop contrast is”, “is worth” to “has a bootstrap-mean contrast of”, and the robustness caption to:

> Bootstrap means of pooled-rho contrasts and 95% percentile intervals under four specifications; these centres are diagnostics, not original pooled point estimates.

For the primary latest-snapshot paragraph, avoid two competing centres in adjacent sentences. Lead directly with Table primary's original estimates, retain split averages separately, and call any `cicbo*` centre a bootstrap mean. Line 171's existing bootstrap-column caption is already explicit and can remain.

**3. Scope the pre-specification claim at line 116.** Replace its final clause with:

> All contrasts remain exploratory. Other sensitivities use unadjusted intervals; the primary-family adjustment does not make the reused-data analyses confirmatory.

This avoids asserting that every later audit/threshold/second-model contrast was frozen before the original v2 run. Individual frozen follow-up specifications may be described separately.

**4. Correct LightGBM methods and range at line 179.** Replace its configuration parenthesis with:

> (500 trees, learning rate 0.05, at most 31 leaves and depth 6, minimum 20 samples per leaf, seed 0, four threads, no tuning or early stopping)

Use “about −0.018 to −0.008 relative to CatBoost” for the level difference, or simply list the per-budget differences. Replace the duration sentence's lead with “The bootstrap-mean flag-minus-drop contrasts are ...” rather than presenting those centres as original estimates.

**5. Avoid a horizon comparison not isolated by the growth analysis.** Line 208 says the increment appears “at the longer horizon”, but the variable ≥24h population and near-48h population differ. Replace with:

> The text increment is resolved in pooled and top-decile metrics in the variable ≥24h condition, but not within creators; it remains inconclusive in the near-48h condition. These conditions differ in support and initial age, so this is not an isolated horizon effect.

The existing disclaimer that G24 is variable rather than fixed-lag is otherwise correct.

## Gate status

G3 now PASS after its final metadata correction (updated VERIFY_G3b.md); this review leaves **V3 FAIL pending the wording corrections above**. Most numerical additions and the new timing caveat are sound. Recheck the edited paragraphs and rebuilt PDF; no further experiment is needed. Owner-only governance/release/identity decisions must still be confirmed before submission, independently of the scientific text gate.
