---
title: EXPERIMENT_PLAN
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/experiment-plan
---

# Experiment Plan

No experiment below should begin until the research code change is approved. P0 establishes whether any paper is valid; P1 answers reviewer issues; P2 strengthens contribution; P3 is optional model work. Negative results are reportable findings, not failures.

## P0 — Required to establish validity

### P0.1 Data lineage, exclusions, and artifact freeze

- **Research question:** Which rows, target definition, feature definition, code version, and output support each candidate study?
- **Hypothesis:** Current artifacts contain incompatible generations and selection provenance is incomplete.
- **Required data:** All present CSVs/scripts/results; original 9,114 rows and exclusion logs if recoverable.
- **Split protocol:** None.
- **Features:** None.
- **Models:** None.
- **Metrics:** Row counts, ID hashes, schema hashes, exclusion counts/reasons, artifact dependency checks.
- **Statistical analysis:** Descriptive reconciliation only.
- **Artifact to generate:** Machine-readable manifest plus CONSORT-like data flow and one authoritative target/set dictionary.
- **Reviewer issue addressed:** Reproducibility, feature definitions, all result inconsistencies.
- **Positive interpretation:** A single auditable evidence chain can be frozen.
- **Negative interpretation:** Claims depending on missing rows/artifacts must be discarded; the retained study must be declared a new selected cohort.
- **Estimated compute cost:** Very low (<10 CPU-min; manual provenance may take longer).

### P0.2 Prediction-time availability and leakage audit

- **Research question:** Is every predictor observable at the declared prediction time?
- **Hypothesis:** `music_nused` and any profile/history fields are post-publication or scrape-time variables; content fields are publication-observable.
- **Required data:** Column dictionary, timestamps, acquisition code/metadata, creator/history implementation if recovered.
- **Split protocol:** Audit before splitting; repeat checks within every proposed fold.
- **Features:** Every raw and derived candidate feature.
- **Models:** None; optional single-feature negative-control models.
- **Metrics:** Availability classification, timestamp violations, missingness, single-feature Spearman/R².
- **Statistical analysis:** Creator-cluster bootstrap for suspicious single-feature performance.
- **Artifact to generate:** Feature availability table: publication-time / early-observation / scrape-time / unknown.
- **Reviewer issue addressed:** Leakage, creator history, early prediction.
- **Positive interpretation:** A clean publication-time information budget can be defined.
- **Negative interpretation:** Contaminated fields are excluded; if too few remain, narrow the question.
- **Estimated compute cost:** Low (<1 CPU-hour).

### P0.3 Exact and near-duplicate leakage audit

- **Research question:** Do text, video, or audio duplicates cross creator-disjoint folds and inflate performance?
- **Hypothesis:** Caption/hashtag templates and shared sounds cross splits; some near-duplicate videos may do so.
- **Required data:** IDs, captions, hashtags, hook JSON, music IDs, and preferably source video/audio or embeddings.
- **Split protocol:** Evaluate duplicate clusters globally and per proposed split; optionally enforce cluster-disjoint grouping.
- **Features:** Normalized text hashes, MinHash/semantic text similarity, perceptual video hashes, audio fingerprints/music IDs.
- **Models:** None initially; rerun leading baseline only after exclusions if needed.
- **Metrics:** Duplicate cluster counts, cross-split rate, performance delta after cluster grouping.
- **Statistical analysis:** Paired creator-cluster bootstrap for delta.
- **Artifact to generate:** Duplicate-cluster report and leakage-safe grouping file.
- **Reviewer issue addressed:** Split validity/generalization.
- **Positive interpretation:** Results survive content-family separation.
- **Negative interpretation:** The task is template/content-family recognition; report degradation and redefine scope.
- **Estimated compute cost:** Low for text/IDs (<1 hour); medium for media fingerprints (2–8 GPU/CPU-hours).

### P0.4 Target construct and target-age audit

- **Research question:** What does each candidate target measure, and is it stable across lifecycle age?
- **Hypothesis:** Per-hour weighted engagement changes systematically with age and does not create a fixed-horizon outcome.
- **Required data:** Counts, age, post/scrape times, creator/topic; longitudinal snapshots if obtainable.
- **Split protocol:** Descriptive analysis globally and within creator/topic; age bins defined before outcome comparison.
- **Features:** None beyond stratifiers.
- **Models:** GAM/quantile regression or simple robust regressions for diagnostics, not optimization.
- **Metrics:** Target distributions by age bin, rank stability, zero/ceiling rates, age–target association, within-creator patterns.
- **Statistical analysis:** Creator-cluster bootstrap intervals; spline age effects; sensitivity to winsorization and denominator.
- **Artifact to generate:** Target specification report and age-stratified figures/table.
- **Reviewer issue addressed:** Viral Score definition, target-age normalization, early-prediction mismatch.
- **Positive interpretation:** A narrow age-robust engagement-velocity estimand is defensible.
- **Negative interpretation:** Analyze separate age regimes or abandon cross-age prediction; acquire fixed-horizon data.
- **Estimated compute cost:** Low (<1 CPU-hour).

### P0.5 Confirmatory creator-disjoint information-budget benchmark

- **Research question:** Do predefined publication-time information budgets improve prediction for unseen creators?
- **Hypothesis:** Text and/or validated hook descriptors add modest rank signal beyond clean metadata, but gains vary by metric.
- **Required data:** Retained cohort after P0.1–P0.4; leakage-safe features.
- **Split protocol:** Repeated nested GroupKFold by creator, or fixed untouched creator test plus grouped inner CV. Transformations fit inside folds. Same splits for all budgets/models.
- **Features:** Budget 0 intercept/season/topic baselines; A clean technical/time metadata; B=A+text; C=A+hook; D=A+text+hook. Exclude scrape-time fields.
- **Models:** Linear/Ridge, Random Forest, CatBoost (small prespecified set; no tuning on test).
- **Metrics:** Spearman primary; MAE/R² secondary; Precision@Top10% and NDCG secondary.
- **Statistical analysis:** Paired creator-cluster bootstrap CIs for each contrast; paired permutation/randomization; effect sizes; multiplicity control across planned contrasts.
- **Artifact to generate:** Fold-level predictions, paired contrast table with CIs, calibration/error plots, frozen split IDs.
- **Reviewer issue addressed:** Creator disjointness, feature sets, CV validity, uncertainty, ablation claims.
- **Positive interpretation:** Specific budgets carry generalizable signal for random unseen creators.
- **Negative interpretation:** Richer inputs do not materially improve; the meaningful result is the limit of content-only prediction.
- **Estimated compute cost:** Medium (approximately 4–12 CPU-hours).

## P1 — Required to answer reviewer criticism

### P1.1 Chronological creator-disjoint stress test

- **Research question:** Does performance persist for later-posted videos from creators absent from training?
- **Hypothesis:** Performance declines under joint creator and time shift.
- **Required data:** Post dates, creator IDs, audited features/target; enough creators/videos on both sides of candidate cutoffs.
- **Split protocol:** Rolling-origin cutoffs. Train only on earlier posts/creators; test on later posts whose creators never occur in training. Report coverage and exclude any reverse-time information.
- **Features:** Same frozen budgets as P0.5.
- **Models:** Same prespecified models as P0.5.
- **Metrics:** Spearman, MAE, R², Top-10 precision, coverage, OOV rate, target-age distribution.
- **Statistical analysis:** Creator-cluster bootstrap; paired difference versus random creator-disjoint evaluation; sensitivity across cutoffs.
- **Artifact to generate:** Temporal split diagram, support table, cutoff-specific results and predictions.
- **Reviewer issue addressed:** Temporal leakage, target-age shift, unseen creators.
- **Positive interpretation:** Evidence for unseen-creator robustness across posting-time regimes, with stated limitations.
- **Negative interpretation:** Distribution shift is a central limitation and itself a publishable negative result.
- **Estimated compute cost:** Medium (4–12 CPU-hours after split feasibility audit).

### P1.2 TF-IDF n-gram and SVD-capacity ablation

- **Research question:** Do bigrams and higher SVD dimensions add reliable value?
- **Hypothesis:** Gains are small/unstable once evaluated leakage-safely.
- **Required data:** Captions/hashtags and P0.5 frozen splits.
- **Split protocol:** Identical nested creator-grouped folds; vectorizer/SVD fit within each training fold.
- **Features:** Unigram vs unigram+bigram; prespecified SVD dimensions (e.g., 10, 25, 50 per channel); matched vocabulary constraints.
- **Models:** Ridge and one tree model (CatBoost or RF) prespecified.
- **Metrics:** Spearman primary; MAE and Top-10 precision secondary; vocabulary/OOV and explained variance diagnostics.
- **Statistical analysis:** Paired clustered CIs; corrected comparisons; learning curves for overfitting claim.
- **Artifact to generate:** Capacity-ablation table and fold-level results.
- **Reviewer issue addressed:** Unsupported bigram/SVD conclusion and missing ablation.
- **Positive interpretation:** A specified representation improvement is reproducible.
- **Negative interpretation:** Preserve the negative result and remove the capacity claim.
- **Estimated compute cost:** Medium (4–16 CPU-hours).

### P1.3 SHAP and group-importance redesign

- **Research question:** Which feature groups matter within a fixed estimator, and do attribution rankings agree with predictive removal effects?
- **Hypothesis:** Raw summed SHAP overstates large correlated groups; permutation/removal gives a more conservative ordering.
- **Required data:** P0.5 out-of-fold models/predictions and frozen budgets.
- **Split protocol:** Held-out creator folds only; identical estimator/background per comparison.
- **Features:** Frozen groups; report sum-|SHAP|, mean-|SHAP| per feature, group permutation, and group removal.
- **Models:** One predeclared estimator selected without using final test outcomes.
- **Metrics:** Normalized within-model SHAP shares; performance drop under permutation/removal; rank stability.
- **Statistical analysis:** Creator-cluster bootstrap intervals; correlation/agreement among importance measures.
- **Artifact to generate:** Within-model attribution table with uncertainty and ablation triangulation.
- **Reviewer issue addressed:** Invalid cross-estimator/grouped SHAP comparison.
- **Positive interpretation:** A group is important across attribution and predictive perturbation.
- **Negative interpretation:** Importance is method-dependent; report that instability rather than a dominance claim.
- **Estimated compute cost:** Low–medium (1–6 CPU-hours).

### P1.4 Model/fold-specific uncertainty and reporting

- **Research question:** Are apparent model and feature-set differences larger than sampling variability?
- **Hypothesis:** Several rankings are statistically indistinguishable.
- **Required data:** Stored out-of-fold/test predictions from P0.5/P1.1.
- **Split protocol:** No new split; reuse paired predictions.
- **Features:** All frozen budgets.
- **Models:** All confirmatory models.
- **Metrics:** Differences in Spearman, MAE, R², Precision@Top10%, NDCG.
- **Statistical analysis:** Paired creator-cluster bootstrap CIs, randomization tests, Holm correction; report practical thresholds.
- **Artifact to generate:** Contrast matrix and confidence-interval plot by model (never pooled across models).
- **Reviewer issue addressed:** Point estimates, invalid pooled CV table, significance/effect size.
- **Positive interpretation:** Some gains are both statistically and practically credible.
- **Negative interpretation:** Models/sets are equivalent within resolution; simplify conclusions.
- **Estimated compute cost:** Low (<1 CPU-hour once predictions exist).

## P2 — Likely to strengthen scientific contribution

### P2.1 Human validation of hook annotations and taxonomy

- **Research question:** Are machine hook fields and rule-based hook types reliable enough for scientific analysis?
- **Hypothesis:** Basic presence/count fields are moderately reliable; seven-way taxonomy reliability is low without revision.
- **Required data:** Stratified sample across topics, predicted classes, ages, and annotation confidence; source five-second clips; two or more trained human annotators.
- **Split protocol:** Blind double annotation; hold a portion for codebook refinement and a final untouched validation portion.
- **Features:** Field-level audio/visual/text labels and multi-label hook categories.
- **Models:** None initially; optional classifier calibration after gold labels.
- **Metrics:** Cohen/Fleiss kappa or Krippendorff alpha, prevalence-adjusted agreement, precision/recall/F1 per field/class.
- **Statistical analysis:** Bootstrap CIs; prevalence/bias indices; adjudication analysis.
- **Artifact to generate:** Codebook, labeled validation set, agreement report, confusion matrices.
- **Reviewer issue addressed:** Scientific novelty and credibility of hook contribution.
- **Positive interpretation:** Validated hook measurements can anchor a measurement/dataset contribution.
- **Negative interpretation:** Restrict to reliable fields and discard prescriptive taxonomy claims.
- **Estimated compute cost:** Low computationally; high human effort (roughly 20–60 annotator-hours).

### P2.2 Age-stratified information-budget generalization

- **Research question:** Do content budgets behave differently for newer versus mature videos?
- **Hypothesis:** Performance and feature value vary materially by lifecycle age.
- **Required data:** Current counts/age and P0-valid features; ideally longitudinal snapshots.
- **Split protocol:** Creator-disjoint evaluation within preregistered age strata; matched/resampled sensitivity to equalize creator/topic composition.
- **Features:** Frozen A/B/C/D budgets.
- **Models:** Same confirmatory subset.
- **Metrics:** Spearman, MAE, Top-10 precision per age stratum; interaction contrasts.
- **Statistical analysis:** Creator-cluster bootstrap and model×budget×age interaction tests with correction.
- **Artifact to generate:** Age-stratified performance/contrast figure.
- **Reviewer issue addressed:** Target-age distribution and information budget framing.
- **Positive interpretation:** The useful information budget depends on lifecycle maturity.
- **Negative interpretation:** Budget effects are stable across observed (still mature) ages; this still does not prove early forecasting.
- **Estimated compute cost:** Medium (3–10 CPU-hours).

### P2.3 Baselines separating creator/topic/time signal

- **Research question:** How much value exceeds simple population, topic, season, and creator-prior baselines under each deployment task?
- **Hypothesis:** Simple baselines explain a meaningful share; creator history helps only in known-creator deployment.
- **Required data:** Audited topic/time fields; leakage-safe histories if recovered.
- **Split protocol:** Two explicitly separate tasks: known-creator future-video and unseen-creator. Histories reconstructed within cutoff/fold.
- **Features:** Intercept, topic/time, creator prior, clean content budgets.
- **Models:** Median/mean baselines, hierarchical/mixed model, Ridge/CatBoost.
- **Metrics:** Spearman, MAE, R², uplift over baseline.
- **Statistical analysis:** Paired clustered CIs; task interaction.
- **Artifact to generate:** Task-by-baseline comparison table.
- **Reviewer issue addressed:** Whether models learn creator patterns versus video content; contribution clarity.
- **Positive interpretation:** Content adds value beyond appropriate operational baselines.
- **Negative interpretation:** Prediction is largely creator/topic prior; frame that limit honestly.
- **Estimated compute cost:** Medium (2–8 CPU-hours).

## P3 — Optional/model-upgrade experiments

### P3.1 Stronger text representations

- **Research question:** Do frozen Vietnamese/multilingual sentence embeddings outperform TF-IDF/SVD under unseen-creator splits?
- **Hypothesis:** Embeddings offer modest gains, especially under vocabulary shift.
- **Required data:** Caption/hashtag text and frozen splits.
- **Split protocol:** Same nested creator-disjoint and chronological tests; no test-tuned representation selection.
- **Features:** TF-IDF/SVD versus fixed pretrained embeddings.
- **Models:** Ridge and CatBoost/small MLP.
- **Metrics:** Same primary/secondary metrics plus runtime.
- **Statistical analysis:** Paired creator-cluster CIs and corrected comparisons.
- **Artifact to generate:** Representation comparison and efficiency table.
- **Reviewer issue addressed:** Optional strengthening, not required validity.
- **Positive interpretation:** Semantic representation improves cross-creator robustness.
- **Negative interpretation:** Simple sparse text is sufficient and preferable.
- **Estimated compute cost:** Medium (2–12 GPU-hours or CPU equivalent).

### P3.2 Validated multimodal embeddings

- **Research question:** Do raw visual/audio embeddings add signal beyond text and audited hook descriptors?
- **Hypothesis:** They add modest rank signal but may be redundant with hook annotations.
- **Required data:** Source clips with lawful/reproducible access.
- **Split protocol:** Same frozen splits plus duplicate-cluster control.
- **Features:** Fixed video/audio embeddings, alone and combined with budgets.
- **Models:** Ridge/CatBoost or shallow fusion model.
- **Metrics:** Spearman primary, retrieval and runtime secondary.
- **Statistical analysis:** Paired clustered CIs; modality removal effects.
- **Artifact to generate:** Multimodal ablation table and embedding provenance record.
- **Reviewer issue addressed:** Optional contribution strengthening.
- **Positive interpretation:** Content modality adds generalizable information.
- **Negative interpretation:** Structured/text signals capture available information; preserve result.
- **Estimated compute cost:** High (10–50 GPU-hours depending on media access).

## Execution order and stop rules

1. P0.1–P0.4 before any modeling.
2. P0.5 only after the estimand and allowable features are frozen.
3. P1.1 and P1.4 determine whether the recommended or alternative direction survives.
4. P1.2/P1.3 answer explicit reviewer claims.
5. P2 only if the underlying measurement remains viable; P3 only after evidence freeze.

Stop and narrow the paper if publication-time availability cannot be established, target behavior is irreparably age-dependent, or chronological creator-disjoint support is inadequate. These are scientifically meaningful outcomes.