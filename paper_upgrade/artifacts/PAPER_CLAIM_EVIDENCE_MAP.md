---
title: PAPER_CLAIM_EVIDENCE_MAP
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/paper-claim-evidence-map
---

# Evidence-Grounded Manuscript Claim-Evidence Map (TASK_PAPER-01-R1)

**Audit Execution Timestamp (UTC):** `2026-09-30T05:44:46.827142+00:00`  
**Task ID:** `TASK_PAPER-01-R1`  
**Repository Root:** `d:/HocTap/NCKH_2026/RIVF`  
**Authoritative Scope:** Comprehensive mapping of manuscript claims, tables, figures, and reviewer rebuttals to accepted Stage A, Stage B, and Stage C0 evidence.

---

## 1. Executive Claim Adjudication Summary

To ensure absolute scientific integrity and avoid the rejection pitfalls from CSoNet / AI-TECH, every empirical statement in the revised manuscript is adjudicated into one of four strict categories:

1. **`SUPPORTED`**: Directly substantiated by accepted, reproducible artifacts in `paper_upgrade/artifacts/`.
2. **`PARTIALLY_SUPPORTED`**: Empirically verified with modest magnitude or specific model dependence; requires strict qualification and disclosure of confidence bounds.
3. **`UNSUPPORTED / ABANDONED`**: Lacks surviving empirical code/artifacts or invalidated by data audits; strictly excised from the paper.
4. **`PROHIBITED`**: Methodologically invalid, statistically unsound under multiplicity control, or scientifically false (e.g. claiming early virality forecasting or claiming significant hook uplift under Holm correction); completely forbidden.

---

## 2. Core Methodological & Design Claims

| ID | Manuscript Claim / Section | Adjudication Status | Evidence Artifact | Empirical Finding & Required Framing |
|---|---|:---:|---|---|
| **M1** | Train/Validation/Test partitions are creator-disjoint | **SUPPORTED** | `SPLIT_MANIFEST.csv`, `task_b01_manifest.log` | **Verified:** 5 repeated creator-disjoint GroupShuffleSplit seeds (not 5-fold CV) (Seeds 42, 123, 456, 789, 1010) with 0 creator overlap across all seeds ($N=7,046$, 358 creators; 286 train creators, 72 test creators per seed, 80/20 creator split). Directly resolves Reviewer 1's primary critique. |
| **M2** | All features are observable at publication or in first 5s | **SUPPORTED** | `FEATURE_AVAILABILITY_REPORT.csv`, `.md` | **Verified:** Budget A (6 clean metadata) + Budget B (20 SVD text) are zero-second observable. Budget C (14 hook descriptors) are first-5-second observable. `hashtag_count` is retained as diagnostic-only (not a member of B or D). `music_nused` and creator follower/like counts are strictly quarantined. |
| **M3** | Video dataset deduplication & entity integrity | **SUPPORTED** | `DUPLICATE_AUDIT.csv`, `DUPLICATE_AUDIT.md`, `DATA_LINEAGE_REPORT.md` | **Verified:** Exactly 0 duplicate groups for exact `vid_id`, `vid_url`, `full_row`, and hook JSON (`hook_json_exact`, `hook_json_canonical`) (100% unique across all 7,046 rows). Normalized captions contain 36 duplicate groups (229 excess duplicate rows; 200 rows in 16 cross-creator groups). Normalized hashtags contain 476 duplicate groups (1,501 excess duplicate rows; 599 rows in 173 cross-creator groups). Caption-hashtag pairs contain 50 duplicate groups (296 excess rows; 223 rows in 9 cross-creator groups). Music ID contains 518 duplicate groups (1,702 excess rows; 1,866 rows in 380 cross-creator groups; platform audio reuse). Explicit empirical limitation: Perceptual video/audio media fingerprints are NOT_AVAILABLE. |
| **M4** | Target represents retrospective hourly engagement velocity | **SUPPORTED** | `TARGET_VALIDITY_REPORT.md`, `task_a04_target_audit.py` | **Verified:** Canonical target $y = \log(1 + \min(W, q_{99}) / \max(T_{exist}, 1.0))$ where $W = 1\cdot\text{views} + 3\cdot\text{likes} + 5\cdot\text{comments} + 7\cdot\text{shares} + 4\cdot\text{saves}$. Missing shares ($181$ rows in streaming, $0$ in training; $2.57\%$ pooled missingness) are imputed using train-only median ($16$). Weighted sum is winsorized at the train-only 99th percentile cap ($q_{99} = 6,788,146.22$; pooled descriptive p99 is $6,754,817.77$). |
| **M5** | Target measures real-time early virality / forecasting | **PROHIBITED** | `TARGET_VALIDITY_REPORT.md`, `TEMPORAL_CONFOUNDING_REPORT.md` | **Invalid:** Median video age at scrape is 596.4h pooled (990.4h stream, 543.4h train). The target is a retrospective snapshot velocity, not early-stage virality. Real-time forecasting claims are strictly prohibited. |
| **M6** | Bigrams and high-dimensional SVD improve Set B | **UNSUPPORTED / ABANDONED** | `paper_upgrade/RESEARCH_AUDIT.md`, `CLAIM_EVIDENCE_MATRIX.md` | **Abandoned:** No surviving experiment or artifact supports bigrams or $>10$-dim SVD. This leftover claim from the rejected paper must be completely deleted. |

---

## 3. Empirical Benchmark & Statistical Contrasts

| ID | Benchmark Finding / Contrast | Adjudication Status | Evidence Artifact | Exact Numerical Values & Reporting Directive |
|---|---|:---:|---|---|
| **B1** | Text features add value beyond Clean Metadata (Budget B vs A) | **PARTIALLY_SUPPORTED** | `STATISTICAL_CONTRASTS.csv` (Row 2, 6, 10) | **Model-dependent:** Ridge gains $\Delta \rho = +0.0648$ (CI: $[-0.0414, +0.1733]$, $p_{adj}=1.0$), RF gains $+0.0300$ ($p_{adj}=1.0$), CatBoost gains $+0.0094$ ($p_{adj}=1.0$). None pass Holm adjustment. |
| **B2** | Hook features add value beyond Clean Metadata (Budget C vs A) | **PARTIALLY_SUPPORTED** | `STATISTICAL_CONTRASTS.csv` (Row 3, 7, 11) | RF gains $\Delta \rho = +0.0491$ (CI: $[-0.0107, +0.1087]$, $p_{adj}=0.5196$), CatBoost gains $+0.0443$ (CI: $[-0.0082, +0.0993]$, $p_{adj}=0.4512$). Non-significant after Holm adjustment. |
| **B3** | Incremental value of Hook added to Text (Budget D vs B) | **PARTIALLY_SUPPORTED (Suggestive Only)** | `STATISTICAL_CONTRASTS.csv` (Row 4, 8, 12), `CREATOR_DISJOINT_RESULTS.csv` | **CatBoost:** Mean $\Delta \rho = +0.0444$, 95% bootstrap CI $[+0.0031, +0.0877]$, unadjusted $p=0.0536$, Holm-adjusted **$p=0.2144$ (Non-Significant)**. CatBoost mean Spearman across 5 seeds: Budget A = 0.3644 (std: 0.0528), Budget B = 0.3749 (std: 0.0206), Budget C = 0.4102 (std: 0.0367), Budget D = 0.4201 (std: 0.0262). Must be framed strictly as suggestive empirical uplift, never statistically confirmatory. |
| **B4** | Hook uplift is 'statistically significant' | **PROHIBITED** | `STATISTICAL_CONTRASTS.csv` (Col `statistically_significant`) | **Strictly False:** All 12 family-wise contrasts in `STATISTICAL_CONTRASTS.csv` have `statistically_significant = False` after Holm correction ($p_{adj} > 0.05$). Claiming significance is prohibited. |
| **B5** | Ridge gains value from Hook features | **UNSUPPORTED (Null Result)** | `STATISTICAL_CONTRASTS.csv` (Row 4) | **Null finding:** Ridge Budget D vs B $\Delta \rho = +0.0006$ (CI: $[-0.0386, +0.0408]$, $p=0.8412$). Linear models cannot exploit nonlinear hook interactions; must be reported as a negative result. |
| **B6** | Hook consistently enhances Top-10 precision | **UNSUPPORTED (Null Result)** | `CREATOR_DISJOINT_RESULTS.csv` | **Null finding:** In CatBoost Seed 42, Budget B P@Top10% ($0.2985$) exceeds Budget D ($0.2836$). Hook does not consistently improve top-tail retrieval over text. |

---

## 4. Explainability & Feature Group Attribution (SHAP)

| ID | Explainability Claim | Adjudication Status | Evidence Artifact | Empirical Finding & Required Framing |
|---|---|:---:|---|---|
| **E1** | Text and Hook are top predictive contributors in CatBoost | **SUPPORTED (Descriptive)** | `SHAP_GROUP_IMPORTANCE.csv`, `B03_EXPLAINABILITY_REPORT.md` | **Verified:** Text SVD accounts for $43.5\%$, Hook accounts for $19.0\%$, Metadata Technical $21.5\%$, Metadata Temporal $16.0\%$ of mean absolute SHAP attribution. |
| **E2** | Hook is the single dominant feature group | **PROHIBITED** | `SHAP_GROUP_IMPORTANCE.csv` | **Contradicted:** Text SVD ($43.5\%$) more than doubles Hook ($19.0\%$). Stale claims from obsolete drafts claiming Hook dominance must be excised. |
| **E3** | SHAP values prove causal impact of hook choices | **PROHIBITED** | `B03_EXPLAINABILITY_REPORT.md`, `CLAIM_EVIDENCE_MATRIX.md` | **Methodologically Invalid:** SHAP measures predictive feature attribution within a trained tree ensemble, not causal interventions. Causal claims are prohibited. |
| **E4** | Speech word count and scene transitions have highest hook SHAP | **SUPPORTED** | `SHAP_FEATURE_IMPORTANCE.csv` | **Verified:** `hook_speech_word_count` (mean $|SHAP|=0.093$) and `hook_n_scene_changes` ($0.081$) lead the multimodal hook descriptors. |

---

## 5. Chronological Stress-Test & Confounding Feasibility (Stage C0)

| ID | Chronological Claim | Adjudication Status | Evidence Artifact | Empirical Finding & Required Framing |
|---|---|:---:|---|---|
| **C1** | Clean chronological forecasting benchmark is feasible | **PROHIBITED (Classified NOT_FEASIBLE)** | `STAGE_C_FEASIBILITY_DECISION.md`, `STAGE_C_TEMPORAL_CODEX_VERDICT.md` | **Classified NOT_FEASIBLE:** Near-perfect collinearity between posting time and scrape age ($r=-0.9998$). Post-cutoff videos have truncated lifetimes (days vs months), creating an intractable observation-age confound. |
| **C2** | June 1, 2025 provides primary descriptive calendar support | **SUPPORTED** | `TEMPORAL_SUPPORT_TABLE.csv`, `TEMPORAL_SUPPORT_REPORT.md` | **Verified:** `CUTOFF_JUN01` yields 3,249 train videos (266 creators) and 1,820 test videos across 92 unseen creators (7.03% top-5 share, Gini=0.1231, 0 creator overlap). |
| **C3** | Chronological evaluation represents an exploratory stress test | **SUPPORTED** | `TEMPORAL_CONFOUNDING_REPORT.md`, `STAGE_C_FEASIBILITY_DECISION.md` | **Permissible framing:** Must be explicitly labeled as an *exploratory stress test under unequal observation windows*, not a clean causal benchmark. |
| **C4** | Pushing cutoff to late June (e.g. June 20) is viable | **PROHIBITED** | `TEMPORAL_SUPPORT_REPORT.md`, `STAGE_C_FEASIBILITY_DECISION.md` | **Invalid (Creator Depletion):** Leaves only 9 unseen creators ($N=152$) with $73.0\%$ concentration in 5 creators, violating minimum statistical support standards. |

---

## 6. Mapping of Manuscript Tables and Figures

| Display Item | Proposed Content | Underlying Artifact | Evidence Status & Mandatory Modifications |
|---|---|---|---|
| **Table 1** | Dataset Summary & Feature Budgets (A, B, C, D) | `FEATURE_AVAILABILITY_REPORT.csv`, `DATA_LINEAGE_REPORT.md` | **Accepted:** Total cohort: 7,046 videos across 358 unique creators (source raw files: 5,819 training + 1,227 streaming rows). Budgets: Budget A (6 clean metadata), Budget B (26 = A + 20 text SVD), Budget C (20 = A + 14 hook descriptors), Budget D (40 = A + 20 SVD + 14 hook). Explicitly state `hashtag_count` is diagnostic-only. |
| **Table 2** | Predictive Performance across 5 Repeated Creator-Disjoint Seeds | `CREATOR_DISJOINT_RESULTS.csv` | **Accepted:** 5 repeated creator-disjoint GroupShuffleSplit seeds (not 5-fold CV). Report Mean $\pm$ SD for Ridge, RF, CatBoost across MAE, $R^2$, Spearman $\rho$, P@Top10%, NDCG@Top10%. CatBoost mean Spearman: Budget A = 0.3644, B = 0.3749, C = 0.4102, D = 0.4201. |
| **Table 3** | Paired Statistical Contrasts & Holm Corrections | `STATISTICAL_CONTRASTS.csv` | **Accepted:** Report $\Delta \rho$, 95% bootstrap CI, raw $p$, and Holm $p_{adj}$. Explicitly footnote that all contrasts are non-significant after Holm adjustment. |
| **Table 4** | Feature Group Ablation & SHAP Attribution | `SHAP_GROUP_IMPORTANCE.csv`, `B04_ABLATION_RESULTS.csv` | **Accepted:** Report SHAP attribution percentages ($43.5\%, 21.5\%, 19.0\%, 16.0\%$) alongside retrained ablation deltas. |
| **Table 5** | Chronological Support & Confounding Audit (`JUN01`) | `TEMPORAL_SUPPORT_TABLE.csv`, `TEMPORAL_CONFOUNDING_REPORT.md` | **Accepted:** Report train/test volume, 92 unseen creators, age truncation ($1,491.2\text{h} \to 225.8\text{h}$), and state NOT_FEASIBLE verdict for clean forecasting. |
| **Figure 1** | Creator-Disjoint Experimental Workflow & Information Budgets | `SPLIT_MANIFEST.csv`, `FEATURE_AVAILABILITY_REPORT.md` | **Accepted:** Architectural diagram of zero-leakage split-local text vectorization and evaluation pipeline across 5 repeated GroupShuffleSplit seeds (not 5-fold CV). |
| **Figure 2** | Model Ranking Comparison across Budgets A–D | `CREATOR_DISJOINT_RESULTS.csv` | **Accepted:** Boxplots / error bars of Spearman $\rho$ across 5 creator-disjoint seeds illustrating Ridge, RF, CatBoost performance. |
| **Figure 3** | Top-20 SHAP Feature Importances in CatBoost | `SHAP_FEATURE_IMPORTANCE.csv` | **Accepted:** Bar plot of global mean absolute SHAP values for top individual predictors. |
| **Figure 4** | Temporal Age Distribution Truncation & Target Confounding | `TEMPORAL_SUPPORT_TABLE.csv`, `TEMPORAL_CONFOUNDING_REPORT.md` | **Accepted:** Empirical distribution plot contrasting pre-cutoff vs post-cutoff video age at scrape date. |