---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/literature-candidates/results-g13
title: RESULTS_G13
type: note
---

# Results G13: Literature Candidates for Benchmark and Baseline Justification (Repaired)

**Artifact:** `paper_upgrade/artifacts/literature_candidates/candidates.csv` (16 entries across 4 themes).
**Status:** Audit corrections applied following Codex review (`VERIFY_G13.md`). Verification status is scoped strictly: entries where bibliographic metadata (title, authors, year, DOI/URL, pages) was confirmed via publisher/Crossref deposits are marked `METADATA_CONFIRMED`. Substantive method, split protocol, and indexing claims remain `UNVERIFIED` unless accompanied by section-level citations. Quarantined entries (`QUARANTINED`) and conflicting metadata (`UNVERIFIED`) are isolated.

### Theme Breakdown and Methodological Context:

1. **Short-Video / Social Media Popularity Prediction Pipelines (Theme 1, 4 candidates):**
   - **Zhu et al. (IEEE TMM 2021, DOI: 10.1109/TMM.2021.3120537):** Multimodal variational encoder-decoder learning stochastic representations for micro-video popularity. [METADATA_CONFIRMED via arXiv:2003.12724 / IEEE; creator separation and split protocol UNVERIFIED].
   - **Chen et al. (ACM MM 2016, DOI: 10.1145/2964284.2964312):** Transductive multimodal model with graph regularization where unlabeled test items are available during propagation. [METADATA_CONFIRMED via ACM DL; transductive setting confirmed].
   - **Wu et al. (Discover AI 2026, DOI: 10.1007/s44163-026-02322-9):** TimePop posting-time-aware architecture on 2,200 TikTok records (80:10:10 partition). Correct authors: Di Wu, Yanfei Zhou, Hailong Li, Dou Li. [METADATA_CONFIRMED via Springer; creator overlap UNVERIFIED].
   - **Wu et al. (ACM MM 2023, DOI: 10.1145/3581783.3613853):** SMP Challenge overview of multimedia popularity benchmarks. Corrected pagination: pp. 9651–9655; erroneous arXiv ID removed. [METADATA_CONFIRMED via Crossref; user/creator overlap across partitions UNVERIFIED].

2. **Evolutionary / Swarm Optimization in Ranking (Theme 2, 4 candidates):**
   - **Fan et al. (JMIS 2005, DOI: 10.1080/07421222.2005.11045828):** Genetic programming discovering ranking functions for web search queries. [METADATA_CONFIRMED via Crossref].
   - **Trotman (Information Retrieval 2005, DOI: 10.1007/s10791-005-6991-7):** Genetic programming evolving term-weighting functions from training queries. [METADATA_CONFIRMED via Springer; full-text method claims UNVERIFIED].
   - **Bollegala et al. (ACM GECCO 2011, DOI: 10.1145/2001576.2001814):** RankDE optimizing ranking weights on non-smooth metrics via Differential Evolution. [UNVERIFIED; pagination 1763–1770 conflicts with discovery metadata].
   - **Yeh et al. (ACM SIGIR LR4IR 2007):** RankGP expression trees for learning-to-rank. [QUARANTINED; supplied DOI 10.1145/1277741.1277943 suspect; quarantined until resolved from primary proceedings].

3. **Direct Optimization of Ranking Metrics and Tree Baselines (Theme 3, 4 candidates):**
   - **Ke et al. (NeurIPS 2017, proceedings.neurips.cc):** LightGBM GOSS and EFB algorithms with listwise ranking support. LightGBM supplies a tree baseline; the ranking objective, query grouping, and creator-disjoint outer split are separate benchmark design choices. [METADATA_CONFIRMED].
   - **Blondel et al. (ICML 2020, proceedings.mlr.press/v119/blondel20a.html):** Fast differentiable sorting and ranking via projections onto the permutahedron, reducing computation to isotonic optimization (pp. 950–959). [METADATA_CONFIRMED; PMLR record confirmed].
   - **Wu et al. (Information Retrieval 2010, DOI: 10.1007/s10791-009-9112-1):** LambdaMART defining implicit gradient step lengths to directly optimize NDCG on query groups. [METADATA_CONFIRMED via Springer].
   - **Wang et al. (ACM CIKM 2018, DOI: 10.1145/3269206.3271784):** The LambdaLoss framework formalizing metric-driven probabilistic loss functions. [METADATA_CONFIRMED via ACM DL].

4. **Grouped Cross-Validation, Data Leakage, and Negative Results (Theme 4, 4 candidates):**
   - **Kapoor & Narayanan (Patterns / Cell Press 2023, DOI: 10.1016/j.patter.2023.100804):** Systematic taxonomy of data leakage and reproducibility failures in ML-based science. [METADATA_CONFIRMED via Cell Press].
   - **Roberts et al. (Ecography 2017, DOI: 10.1111/ecog.02881):** Block cross-validation strategies for structured, hierarchical, and dependent data. [METADATA_CONFIRMED via Wiley].
   - **Ji et al. (ACM TOIS 2023, DOI: 10.1145/3569930):** Critical empirical analysis of temporal and interaction data leakage in recommender evaluation. [METADATA_CONFIRMED via ACM TOIS].
   - **Salganik et al. (PNAS 2020, DOI: 10.1073/pnas.1915006117):** Scientific mass collaboration demonstrating minimal incremental predictability from complex ML over simple linear baselines on noisy social outcomes. [METADATA_CONFIRMED via PNAS].

**Release Gate Notice:** Entry into v6 references requires a **verified identifier AND source-supported claim**. Bibliographic metadata confirmation alone does not authenticate prior-work split protocols, absence of creator separation, or methodological limitation claims. Quarantined or unverified citations will not be imported into manuscript text.