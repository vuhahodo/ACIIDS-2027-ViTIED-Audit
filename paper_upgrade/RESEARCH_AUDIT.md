---
title: RESEARCH_AUDIT
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/research-audit
---

# Research Audit

## Scope and audit basis

This is a read-only scientific audit of the rejected paper (`CURRENT_PAPER.pdf`), the reviews, the workspace instructions, `TEAM_REVISION.pdf`, the Vietnamese manuscript source, all 19 analysis scripts, all six feature/target tables, all saved result tables and logs, and the relevant methodological and domain references in `Reference/` and `Main-Reference/`. No model was trained and no existing artifact was altered.

The repository contains two materially different studies:

1. **Rejected study:** predicts a view-normalized interaction ratio on the original train/stream split using metadata, text, and creator profile/history.
2. **Teammate study:** filters the sample to 7,046 videos, replaces the target with a weighted lifetime-average engagement velocity, removes creator features, introduces machine-generated five-second hook annotations, and evaluates random creator-disjoint splits.

The teammate document is therefore not a revision of the same estimand and population. It is a new study and must earn independent scientific support.

## Repository and provenance findings

- Available raw tables contain 5,819 nominal training and 1,227 nominal streaming videos (7,046 total), 358 creators, and 31 fields. `vid_id` is unique within and across files; there are no duplicate full rows.
- The rejected paper reports 9,114 videos (5,927 train, 1,482 validation, 1,705 test). Those exact data and the code that produced its published target-age-normalization and main tables are not present. The current repository is a selected subset, so the rejected results are not fully reproducible here.
- The teammate claims that 1,345 inaccessible videos and 723 videos refused as harmful were removed. The repository lacks the 9,114-row source snapshot, exclusion manifest, refusal records, prompts/model responses, and selection-flow identifiers needed to reproduce or audit those exclusions.
- All 7,046 retained hook JSON strings parse, but annotation accuracy is unvalidated. Some transcripts are visibly wrong-language or implausible, and the schema varies. There is no human-labeled audit set or inter-rater reliability evidence.
- Saved outputs reflect multiple incompatible pipeline generations. For example, `model_comparison_creatordisjoint.csv` reports Spearman near 0.22 and MAE near 11 under an older target, whereas `seed_sensitivity_full_summary.csv` reports Spearman near 0.44 and MAE near 1.75 under the new log-rate target. These artifacts must not be combined.
- Script 08 defines Set C as A + text + hook (43 features); the teammate PDF defines Set C as A + hook (23) and Set D as text + hook. The current Vietnamese source defines Set C as 43 features. Naming and evidence lineage are not frozen.

## A. Data and splitting validity

### Creator overlap

The rejected split is not creator-disjoint: 322 of the 324 creators in `streaming_data.csv` occur in `training_data.csv` (99.38%). It evaluates new videos mostly from known creators. GroupKFold inside training does not repair overlap in the external test set.

The teammate's `GroupShuffleSplit` design does create zero creator overlap for each random split (about 286 train and 72 test creators). That is a valid unseen-creator evaluation conditional on the retained sample, but repeated random splits are correlated: the same videos/creators recur across seeds. Five seed-level values are not five independent replications.

### Temporal leakage and temporal generalization

Posts span 6 December 2022 to 27 June 2025, while scrapes are concentrated between 25 June and 2 July 2025. Random creator splits intermix old and new posts on both sides. They do not test future periods, temporal distribution shift, or deployment on future creators.

For the five revised splits, median ages are broadly similar between train and test (train 585–610 h; test 550–648 h). This removes the original file-level age imbalance but does not establish temporal robustness. A proper temporal test must train on earlier posts and test on later posts while also enforcing creator disjointness, with an explicit estimand and adequate sample sizes.

### Duplicate and dependence audit

- No duplicate video IDs, URLs, complete rows, or identical hook JSON records were found.
- Content reuse is material: 719 rows share cleaned captions, 2,606 share normalized hashtag strings, 333 share the same caption+hashtag pair, and 552 rows share a cleaned caption within creator. Some are legitimate templates, but cross-split near-duplicate video/text/audio leakage has not been measured.
- Videos are clustered by creator (median 21, maximum 30). Statistical uncertainty must respect creator-level clustering.
- Shared sounds, campaigns, caption templates, and near-duplicate videos can cross creator boundaries. Creator disjointness alone is not sufficient to guarantee content independence.

### Creator-history leakage and prediction-time availability

The rejected creator-history construction is not auditable from the current code. The claim that using only prior videos prevents leakage is incomplete: histories must be recomputed inside every split/fold, must exclude post-cutoff observations, and must use only snapshots available at the prediction time. No surviving implementation establishes all three.

The teammate removes creator profile/history, which eliminates that particular leakage channel. However, `music_nused` is a scrape-time popularity field and may include usage accumulated after the video was posted. It is not a valid publication-time feature without timestamped measurement. Machine-generated hook, duration, caption, hashtags, and posting time could be available at publication, but the current files do not timestamp their extraction separately.

## B. Target and information budget

### Rejected Viral Score

The rejected target is:

`100 * winsorized((likes + comments + shares + saves) / max(views, 1) * 100)` after training-derived 0th/99th percentile clipping and min-max scaling.

It is a transformed interaction-per-view ratio, not a general measure of virality. It omits reach as a positive component and can score a low-view video highly. Min-max scaling changes units but not ranking. Calling it “Viral Score” requires an explicit operational definition and construct-validity argument.

### Teammate Viral Score

The revised target is:

`log(1 + min(view + 3*like + 5*comment + 7*share + 4*save, train q99) / max(age_hours, 1))`.

This is a manually weighted cumulative-interaction total divided by lifetime age: a retrospective average engagement velocity. The weights have no empirical identification; rank stability under alternative weights only shows that views dominate enough to preserve ordering. It does not validate the construct “virality.” Dividing by age assumes a form of linear exposure accumulation that is implausible for bursty platform diffusion, and older videos are measured over systematically different lifecycle phases.

### Target age and early prediction

The retained dataset has median ages of 543.4 h in the nominal training file and 990.4 h in the nominal streaming file; the range is 30.8–22,403.6 h. No video is younger than 24 h. The rejected paper's “before or shortly after publication” claim is false for the observed target. The revised study also cannot claim early outcome prediction: it uses mature outcomes to define labels.

Content-only features can be framed as information available at publication, but the outcome is not a fixed future horizon. That distinction is essential: **publication-time covariates predicting heterogeneous lifetime-average rates** is not **early forecasting of future virality**.

### Controlled information budgets

The data can support a limited controlled-input study with explicit budgets such as metadata/time, text, and machine-derived hook descriptors. It cannot currently support budgets involving early observed engagement (e.g., 1 h, 6 h, 24 h) because there are no longitudinal snapshots at those horizons. `music_nused` must be excluded from a publication-time budget unless contemporaneous values can be reconstructed.

## C. Experimental validity

### TF-IDF, bigram, and SVD claims

The rejected conclusion claims bigrams and higher-dimensional SVD improved performance, but no presented table or surviving experiment establishes it. Current code uses `TfidfVectorizer(max_features=500, min_df=3)` with the default unigram range and 10 SVD components per caption/hashtag channel. There is no bigram or SVD-capacity experiment. The claim must be discarded unless preregistered and rerun.

### Feature sets and ablations

The rejected A/B/C nesting is conceptually usable but creator fields confound content with identity/history. The teammate's removal of creator fields is defensible for a content-only question, but the definitions are inconsistent across PDF, source, scripts, and outputs. Comparing nested sets is not automatically an ablation: a paired, same-split contrast with uncertainty is required.

The current evidence shows average ordering, not reliable inferential superiority. For example, CatBoost B vs C differs by about 0.027 in mean Spearman in the 43-feature pipeline, but only five correlated random splits are reported and no creator-clustered paired interval/test is available. Top-10% performance is actually highest for CatBoost Set B (0.341 mean) rather than Set C, which is scientifically informative and should be preserved.

### Cross-validation and configurations

- The rejected Table 4 pools five algorithms, so its “standard deviation” does not identify fold uncertainty. Reviewer 2 is correct.
- GroupKFold is appropriate for unseen-creator internal validation, and text transformations are refit within folds in the later scripts. Earlier saved feature CSVs are globally fitted and must not be used inside CV.
- Fixed model settings are documented in the teammate revision and generally match code. They were not tuned, which is acceptable for controlled comparison if clearly stated, but model selection and final evaluation must be nested or separated from the held-out test.
- Selecting CatBoost and interpreting the same repeated test splits weakens confirmatory status. A final untouched test or nested repeated group CV is needed.
- R² is modest (~0.19 for the best revised configuration). Ranking utility and calibration/error utility should not be conflated.

### Statistical uncertainty

No confidence intervals, paired creator-cluster bootstrap, permutation tests, or corrected multiple comparisons support feature-set or hook-type claims. Mean±SD across five overlapping GroupShuffleSplit seeds is a stability description, not a confidence interval. Hook-type tests use unadjusted p<0.05 across industries and categories, with extreme imbalance and data-dependent eligibility (minimum 30), so reported significance is exploratory.

## D. Explainability validity

The rejected Figure 2 compares raw mean absolute SHAP magnitudes from LightGBM for Sets A/B and Random Forest for Set C. Those values are not directly comparable across estimators, background distributions, feature spaces, or output scales. Summing absolute SHAP also mechanically favors larger groups and correlated representations. The conclusion that creator history “dominates” across configurations is not mathematically supported.

The teammate improves this by using CatBoost + one fixed Set C and reporting within-model group shares across five splits. This supports a descriptive decomposition of that fitted model only. It still does not establish incremental predictive value, causality, or cross-group fairness because group size and correlated SVD/hook variables affect summed magnitude. The pooled beeswarm also repeats observations across seeds and should not be described as independent evidence.

Required redesign:

- use one estimator, preprocessing pipeline, output scale, background rule, and evaluation population for any comparison;
- report within-model normalized shares only, clearly labeled descriptive;
- complement SHAP with paired group-removal/permutation importance on held-out creators;
- normalize for group size only as a sensitivity analysis (sum, mean per feature, and permutation drop answer different questions);
- quantify stability with creator-level bootstrap intervals and avoid causal language.

## E. Scientific contribution assessment

### What current evidence contributes

The strongest current evidence is modest but useful: among retained Vietnamese TikTok videos, publication-content proxies contain reproducible rank signal for a retrospective, age-normalized engagement outcome on randomly held-out creators; text and machine-derived hook summaries provide limited incremental signal beyond technical/time/audio metadata; improvements depend on metric and model; and simple hook taxonomies are too imbalanced and weakly validated for prescriptive recommendations.

This is not evidence of inherent viral potential, causal hook effectiveness, early forecasting, or future-time generalization.

### Hypothesis 1: Virality Prediction under Controlled Information Budgets

**Conditionally supportable.** It becomes defensible if “virality” is replaced by a precisely named outcome, publication-time availability is audited, feature budgets are frozen, target-age strata are analyzed rather than normalized away, and paired creator-level uncertainty is reported. True early-engagement budgets require new longitudinal snapshots.

### Hypothesis 2: Generalization to Unseen Creators under Temporal Distribution Shift

**Not yet supported, but testable in a restricted form.** The data have post dates over 2.5 years and creator identifiers, so a chronological creator-disjoint evaluation may be feasible. It must be audited for sample support and selection bias. Because all labels are scraped near one calendar date, post time is almost deterministically tied to target age; temporal shift, lifecycle maturity, and historical content mix are entangled. The dataset cannot cleanly identify which mechanism causes degradation.

## Critical Findings

1. The rejected evaluation has 99.4% test-creator overlap and cannot support unseen-creator generalization.
2. Neither study supports early prediction: the youngest retained target is 30.8 h and the median is measured in weeks.
3. The teammate revision changes the population, target, feature sets, and research question; it is a new exploratory study, not an evidentiary repair.
4. Multiple mutually incompatible artifacts and Set C definitions coexist, so no table should be treated as authoritative until lineage is frozen.
5. The revised random creator-disjoint evaluation is not a temporal-shift test.

## Fatal Threats to Validity

- Fatal to the rejected paper's central framing: creator overlap, mature targets, unauditable creator histories, unsupported TF-IDF claims, and cross-estimator SHAP comparison.
- Fatal to a true early-forecasting paper with current data: absence of outcomes and covariates at fixed early horizons.
- Fatal to current hook-strategy prescriptions: no validated hook labels, extreme default-class imbalance, confounding, multiple testing, and no causal design.
- Fatal to exact reproduction of the rejected study: the 9,114-video analysis dataset and its executed pipeline are absent.

## Recoverable Problems

- Creator-disjoint splitting, fold-local preprocessing, model configuration reporting, missing-share handling, target-weight sensitivity, and repeated-split evaluation can be made rigorous.
- Feature-set definitions and artifact lineage can be frozen.
- Duplicate/near-duplicate controls, creator-clustered uncertainty, negative controls, and chronological stress tests can be added at modest compute cost.
- The target can be renamed and analyzed by age strata without pretending age division validates a forecasting target.

## Existing Strengths Worth Preserving

- Unique video IDs and explicit creator IDs enable grouped evaluation.
- The retained sample has 358 creators and reasonably balanced per-creator counts.
- Rich captions, hashtags, timing, technical fields, and structured hook annotations enable controlled information-budget comparisons.
- Later scripts correctly enforce zero creator overlap and refit TF-IDF/SVD within folds.
- Negative results already exist: text+hook is not uniformly best for Top-K; linear models gain almost nothing; several hook-industry associations are nonsignificant; unsupervised/rule-based hook agreement is weak.

## Missing Evidence

- Paired creator-clustered confidence intervals/effect sizes for all feature-set contrasts.
- A reproducible artifact manifest mapping every claim to one code version, split, target, and output.
- Near-duplicate and shared-audio leakage analysis.
- Publication-time availability audit for every feature.
- Target construct validation and age-stratified stability.
- Human validation of hook annotations and hook-type labels.
- Multiple-comparison correction and effect sizes for taxonomy analyses.
- A true chronological unseen-creator stress test.

## Missing Data

- Original 9,114-video snapshot and row-level exclusion manifest.
- Longitudinal interaction snapshots at fixed horizons (ideally publication, 1 h, 6 h, 24 h, 72 h, and 7 d).
- Timestamped creator-profile and music-usage fields if those are to be used.
- Human-coded hook validation subset with at least two annotators.
- Stable video fingerprints/embeddings or source media for near-duplicate detection.

## Recommended Research Direction

**Controlled information budgets for creator-disjoint prediction of retrospective engagement velocity, with target-age stratification.** This direction matches what the retained data can presently support. Treat metadata/time, text, and hook descriptors as predefined information budgets; exclude unavailable-at-publication fields; evaluate on unseen creators; report paired uncertainty and negative findings; call the outcome exactly what it is.

Do not use “early prediction” or claim inherent virality. If new longitudinal data are acquired, the direction can mature into fixed-horizon early popularity forecasting.

## Alternative Research Direction

**Generalization to unseen creators across posting-time regimes**, framed explicitly as a stress test rather than clean identification of temporal distribution shift. Use chronological cutoffs plus creator disjointness, report support/coverage and target-age entanglement, and avoid attributing performance changes solely to time.

The hook-taxonomy work should remain a secondary dataset/measurement study until human validation is available.

## Experiments Required Before Paper Rewrite

Run P0 experiments first: artifact/data-lineage freeze; prediction-time feature audit; duplicate/near-duplicate audit; target construct/age-stratum analysis; and paired creator-disjoint evaluation with creator-level uncertainty. Then run the chronological creator-disjoint stress test and reviewer-specific ablations. Do not rewrite the paper until those results establish which research question survives.