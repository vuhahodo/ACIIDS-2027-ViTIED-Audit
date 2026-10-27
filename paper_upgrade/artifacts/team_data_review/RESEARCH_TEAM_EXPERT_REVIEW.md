---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/team-data-review/research-team-expert-review
title: RESEARCH_TEAM_EXPERT_REVIEW
type: note
---

﻿# Review of the team's 11-part expert-review compilation (2026-10-27)

Scope: read-only review of `Bao_Cao_Phan_Bien_text.md`, v5 manuscript, and queued G11-G17 task specs. This is an internal triage, not provenance authentication. No hook/team feature data were read. The compilation's claimed panel identities, dates and provenance are UNVERIFIED; Part I's status as verbatim reviews is also UNVERIFIED from these files alone.

## Part-by-part classification

| Part | Classification and disposition |
|---|---|
| I | **Actionable for ACIIDS now as an internal checklist.** The v5 draft specifies creator-disjoint splits, target formula, intervals, features/hyperparameters, and retrospective framing; do not repeat claims about the earlier submission being fixed unless comparing versions. The alleged review text and conference decision are UNVERIFIED. |
| II | **Actionable now only as a general rationale; most scenarios out of scope.** Shared-creator evaluation can measure a different generalization task, but claims of a “fatal” leak, identity recognition, or platform outcomes are not established by this study. v5 uses creator-disjoint splits and excludes creator IDs/counts; biometric face/voice features are not inputs. |
| III | **Partly actionable / partly out of scope.** The displayed 10-view example correctly gives 20% vs 4.5% for the stated unweighted rate; small denominators can make a secondary like/view ratio noisy. It does not describe v5's primary views-dominated per-hour target. Proposed action weights, duration bonus and duration buckets are hypotheses, not platform ranking rules; the “>60%” watch-time weight and 300-view behavior are UNVERIFIED. |
| IV | **Actionable only if SHAP is used later; otherwise out of scope.** Correlated features and attribution semantics deserve care, but TreeSHAP does not “break axioms”: the result depends on the chosen conditional/interventional feature-value game, and marginal masking can create unrealistic combinations. The examples and claimed correlations are UNVERIFIED and irrelevant to v5, which reports no SHAP. |
| V | **Out of scope.** Sales funnel examples and CTA conversion counts are illustrative, unsupported, and require conversion/retention data absent from ViTIED. The causal and business conclusions are UNVERIFIED. |
| VI | **Out of scope.** The three adversarial scenarios are hypothetical and the claimed scores/outcomes are UNVERIFIED. They motivate possible future robustness work, not findings about this dataset. |
| VII | **Partly actionable for a future secondary like/view analysis; technical corrections required.** Binomial variance formula is correct under its stated conditional model. The gradient example is arithmetically inconsistent: 3/10=0.30 and 5,000/100,000=0.05 (or 30 and 5 when multiplied by 100), so the displayed 30 vs 3 and ratio 135 do not follow. Beta-binomial shrinkage form is a standard posterior mean for fixed prior mean C and concentration m, but the proposed moment estimator needs a precisely defined sampling/heterogeneity model and can be inadmissible (e.g., nonpositive numerator/denominator); the tail-adaptive m_i is an unvalidated proposal. Blom INT is monotone and therefore preserves rank metrics absent ties changes, but “perfect Gaussian” is false: finite sample transformed ranks are a normal-score grid, not an exactly Gaussian sample. For M=7,046 its minimum is about -3.75, not a universal bound; the bound depends on M. |
| VIII | **Out of scope; quantitative claims UNVERIFIED.** No audio/video hook features are in the current hook-free paper. WER, CLIP degradation and signal-processing impacts need task-specific evidence; the stated percentages and proposed protocol are not supported here. |
| IX | **Out of scope; contains serious overclaims.** SHAP is not causal attribution. A conditional expectation is not generally Pearl's interventional expectation; the displayed expression needs identification assumptions and a valid causal graph. “SHAP on content-only model measures exactly 100% intrinsic virality” is unsupported and generally false: it attributes a fitted predictive model under a chosen background/game, not an intrinsic causal property. |
| X | **Actionable only for the broad within-creator metric question; table must stay internal.** Macro within-creator metrics can complement v5's pooled creator-centred rho. The purported “NeurIPS mandatory” checklist and every numerical baseline cell are UNVERIFIED/placeholders; do not cite or reuse them. P@10%/NDCG@5 are not universally mandatory metrics. |
| XI | **Future work / mostly out of scope.** A past-only creator-relative outcome is a different estimand and conflicts with cold-start evaluation when creator history is unavailable. The proposed creator-disjoint constraint does not itself supply each test creator's past history. The three RQs invoke hook, causal demotion and early windows absent from this audit; all claimed premises are UNVERIFIED. |

## Triage against Claude's notes

Agree with the main disposition: Part I is a useful private checklist; Parts II/X motivate complementary within-creator reporting but overstate necessity; III's raw-ratio criticism applies to a secondary interaction-rate outcome, not y1; IV supports caution about SHAP but its axiomatic critique is overstated; V/VI/IX/XI are not current-paper evidence; VII needs correction; VIII's numeric claims are unverified. Add that Part I itself must not be presented as authenticated peer-review evidence without the original decision/reviews. Add that Part X's “mandatory” claim and benchmark table are unsupported. Current v5 already reports pooled, raw-value-centered within-creator pooled rho and top-decile metrics; this is not the same as macro within-creator Spearman.

## At most four additions to queued work, ranked by value / 3-day cost

1. **G16 already covers same-dimension E5 controls; no duplicate proposed.** Keep its train-only PCA/RP fits and creator-cluster intervals. This directly addresses the dimension confound; verify outcome contrasts before any interpretation.
2. **Add macro within-creator Spearman to G14/G16 only if output budget allows (medium-high value, low-medium cost).** For each outer test seed, compute each eligible creator's Spearman between held-out y1 and predictions for creators with >=5 test posts and nonconstant values, then average equally across creators; primary estimand is paired candidate-minus-comparator difference in this macro mean, bootstrap resampling creators jointly across seed appearances. Report eligible creator counts. Kendall and all-pairs accuracy can be secondary only; three-day value is lower and pair counts/tie conventions add complexity. This is a metric complement, not a fix to creator-disjoint cold-start.
3. **Add a compact target sensitivity to an existing task (medium value, low cost):** refit the frozen CatBoost pipeline on train-fold rank-normal scores of y1 (average ranks with a fixed normal-score transform) and evaluate original held-out pooled Spearman; report paired D/B-style input contrasts under existing creator bootstrap. This tests training-loss sensitivity while leaving the evaluation metric and split fixed. The current hook-free A/B/E5 design needs explicit fit reuse/transform definition; do not claim new outcome construct.
4. **Do not add duration-bucketed target or Bayesian-smoothed like/view outcome to this 3-day queue (low value/high interpretation cost).** Bucketing changes the estimand and cut points create sparse groups; smoothing needs a justified prior and creator-aware fitting. If pursued later, preregister independently with train-only bucket/prior estimation, no use of held-out labels, and clearly secondary interpretation.

These are recommendations, not authorization to modify task specs. G17 already covers recording-state shifts; G12 includes secondary like/view, so avoid duplicate experiments.

## Reuse and citation boundary

Nothing in the compilation is suitable as a manuscript citation or as evidence for TikTok behavior, reviewer requirements, baseline scores, WER/CLIP rates, causal effects, commercial outcomes, or the identity/provenance of the named panels. Keep the document internal. The general methodological reminders (match split to estimand; distinguish pooled from within-creator ranking; avoid causal interpretation of SHAP; inspect small-denominator rates) may inform the team's own analysis after independently grounding them in primary methods sources. Do not cite this compilation for those principles.

## Verification limits

I did not authenticate the Part I reviews against an original venue record, verify the external papers/platform assertions, or execute experiments. All such statements remain UNVERIFIED. No manuscript edits or data analysis were made.