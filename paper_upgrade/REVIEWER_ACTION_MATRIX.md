---
title: REVIEWER_ACTION_MATRIX
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/reviewer-action-matrix
---

# Reviewer Action Matrix

Status refers to the evidence in `TEAM_REVISION.pdf` and current repository, not merely changed prose.

| ID | Reviewer criticism | Existing revision | Classification | Audit basis / action required |
|---|---|---|---|---|
| R1.1 / R2.3 / R3.1 | Split disjointness unspecified; creator-history leakage; unseen-creator test essential | Replaces original split with GroupShuffleSplit by creator and GroupKFold internally; removes creator features | **PARTIALLY_RESOLVED** | Zero creator overlap is implemented for the 7,046-row revised sample. It does not repair/reproduce the rejected study, test temporal generalization, or control shared content/audio. Repeated splits need paired creator-level inference. |
| R1.2 / R2.9 | Bigram/higher-dimensional TF-IDF/SVD conclusion has no experiment | Teammate PDF drops that exact rejected claim and specifies unigram/default TF-IDF with 10+10 SVD components | **PARTIALLY_RESOLVED** | Unsupported claim is removed, but no capacity/ngram ablation exists. The current source and PDF disagree about Set C/D. Do not revive the claim without a new experiment. |
| R1.3 | Typo: “grouped SHAP importanc” | Absent in teammate text | **RESOLVED** | Editorial only. |
| R1.4 | Vietnamese “và” left in English equation text | Teammate manuscript is Vietnamese and replaces the target | **RESOLVED** | The literal language error no longer applies; this provides no scientific evidence. |
| R2.1 / R3.3 | Novelty and contribution insufficient relative to ViTIED/prior work | Reframes around VN-ViTIED-Hook, creator-disjoint evaluation, hook features/taxonomy | **INTRODUCED_NEW_PROBLEM** | It creates a potentially novel study but claims a new dataset and strategic hook contribution without auditable exclusions, validated annotations, construct validity, or causal evidence. |
| R2.2a | Set A/B/C definitions too general | Gives counts and feature names; separates caption and hashtag TF-IDF/SVD | **PARTIALLY_RESOLVED** | More reproducible, but PDF, source, script 08, and outputs use incompatible C/D definitions. Freeze one definition and lineage. |
| R2.2b | Model configurations missing | Reports principal hyperparameters for all five models | **RESOLVED** | Configurations match later scripts closely. Also report library versions, seeds, preprocessing, and selection protocol in final methods. |
| R2.4 | Viral Score terminology/equations misrepresent construct | Replaces ratio target with weighted interactions per age hour and log transform; adds weight sensitivity | **INTRODUCED_NEW_PROBLEM** | The new target is a manually weighted retrospective average velocity, not validated virality. Age division imposes an unsupported lifecycle assumption; sensitivity does not validate weights. |
| R2.5 | Target-age normalization transformation unspecified | Replaces the rejected normalization with division by lifetime age inside a new target | **TEXT_ONLY_FIX_WITHOUT_EVIDENCE** | Formula is explicit, but scientific validity is unestablished and the estimand changed. Required: age-stratified diagnostics and fixed-horizon data for early forecasting. |
| R2.6 | Set comparisons use point estimates without uncertainty/significance | Reports mean±SD over five random creator splits | **PARTIALLY_RESOLVED** | SD over overlapping splits is stability, not inferential uncertainty. Need paired creator-cluster bootstrap/permutation intervals and effect sizes. |
| R2.7 | CV Table 4 pools algorithms, obscuring fold variability | Reports each model/configuration separately with GroupKFold and multi-seed summaries | **PARTIALLY_RESOLVED** | Aggregation flaw is removed. Fold-level results and valid paired inference are still absent; random splits reuse creators. |
| R2.8 | SHAP magnitudes compared across LightGBM and Random Forest | Uses CatBoost Set C only and normalizes group totals within that model across seeds | **PARTIALLY_RESOLVED** | Cross-estimator comparison is avoided. Summed SHAP favors larger/correlated groups and cannot prove incremental value. Add held-out group permutation/removal and creator bootstrap. |
| R2.9b | Feature and capacity ablations claimed but not reported | Adds A/B/C and sometimes D comparisons; reports weight sensitivity | **PARTIALLY_RESOLVED** | Nested feature contrasts exist, but definitions conflict and no bigram/SVD-capacity ablation exists. “Ablation” claims require paired estimates. |
| R2.10 | Claims ranking order unchanged after age normalization, but order changes | That table/claim is removed in teammate paper | **RESOLVED** | The false claim is gone. This does not validate the replacement target normalization. |
| R3.2 | “Before or shortly after publication” conflicts with median ages of weeks | Teammate prose de-emphasizes that exact phrase but calls features early/content-observable and divides target by age | **NOT_RESOLVED** | Retained videos are 30.8–22,403.6 h old; none are under 24 h. No fixed early-horizon outcomes exist. Early prediction is unsupported. |
| R3.4 | Methodological innovation limited; conventional feature engineering/models | Adds hook annotation/taxonomy and creator-disjoint evaluation | **PARTIALLY_RESOLVED** | Better evaluation and a potentially useful measurement resource are contributions, but taxonomy validity and selection provenance are missing. Algorithmic novelty remains limited and need not be overstated. |

## Net assessment

The teammate revision genuinely fixes model-configuration reporting, the literal editorial errors, and creator overlap for its newly defined sample. It partially fixes feature transparency, CV grouping, uncertainty presentation, and SHAP comparability. It does not resolve early-prediction validity, construct validity, temporal generalization, or inferential uncertainty, and it introduces a new unaudited dataset/annotation/selection problem.