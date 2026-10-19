---
title: FINAL_CLAIM_CITATION_AUDIT
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/final-claim-citation-audit
---

# Final Claim and Citation Audit (Phase 3 Deliverable)

**Target Manuscript:** `paper_upgrade/aciids_lncs_draft/main_lncs.tex` and `paper_upgrade/MANUSCRIPT_RECONSTRUCTED.md`  
**Governing Lead:** Lead Research Engineer & Scientific Editor  
**Date (UTC):** 2026-10-01  
**Audit Protocol:** Every citation in Introduction, Related Work, and Methodology is audited against its substantive claims, repository markdown transcripts, and verified literature review surveys. Unsupported quantitative or overgeneralized claims are narrowed or removed.

---

## 1. Citation & Literature Claim Audit Table

| Claim | Location | Citation | Supported? | Problem | Action taken |
|:---|:---|:---|:---:|:---|:---|
| Multi-attribute social media popularity prediction using timing, metadata, and content features | Intro (line 45, 47), Related Work (line 69) | Purba et al. (2021) \cite{purba2021} | **Supported** | Original draft implied cross-platform generalization from Instagram to all short video. | Narrowed to state early social media works utilized post timing, caption length, and hashtag counts on Instagram/Twitter. |
| Multimodal popularity prediction of social media content combining visual and textual features | Intro (line 45, 47), Related Work (line 69) | Mazloom et al. (2016) \cite{mazloom2016} | **Supported** | Studied brand-related posts on social media; not short-form video. | Accurately cited as foundational multimodal popularity prediction work on social media posts. |
| Deep multimodal modeling for video attractiveness / engagement prediction | Intro (line 45, 47), Related Work (line 69) | Chen et al. (2018) \cite{chen2018} | **Supported** | Chen et al. trained deep multimodal models on large video corpora; our work uses machine-derived tabular descriptors. | Clarified in Related Work that prior deep multimodal methods differ from our controlled tabular information budgets. |
| Creator influence tiers dominate content signals on TikTok; creator shortcuts inflate metrics | Intro (line 45, 49, 50), Related Work (line 69) | Tricomi et al. (2024) \cite{tricomi2024} | **Supported** | Wording could be read as claiming TikTok recommendation algorithm was reverse-engineered. | Narrowed claim to Tricomi et al.'s empirical finding that creator follower tiers dominate content attributes in observational data. |
| Data leakage formulation, group/cluster leakage across partitions, and lookahead bias | Intro (line 49, 50), Related Work (line 69, 75) | Kaufman et al. (2012) \cite{kaufman2012} | **Supported** | Wording in early draft claimed creator-disjoint partitioning was an "indispensable methodological prerequisite" universally. | De-escalated claim to: creator-disjoint evaluation is necessary when the intended evaluation setting requires generalization to unseen creators. |
| Virality indicators and acoustic/visual signals in TikTok short videos | Intro (line 47), Related Work (line 69) | Ling et al. (2022) \cite{ling2022} | **Supported** | Ling et al. examined observational correlations, not causal virality drivers. | Strictly cited for empirical analysis of acoustic and visual attributes without causal claims. |
| ViTIED dataset source and framework for Vietnamese TikTok influencer engagement | Intro (line 51), Dataset (line 101) | Ho et al. (2025) \cite{ho2025} | **Supported** | Ho et al. claimed "early virality prediction" despite retrospective single-scrape collection. | Explicitly highlighted this distinction: cited as data lineage source while explaining why single-scrape targets are retrospective velocity, not early virality. |
| Enduring implicit impressions formed in the opening seconds / images | Related Work (line 72) | Ngo et al. (2025) \cite{ngo2025} | **Supported** | Studied implicit first impression on product images, not video completion algorithms. | Contextualized strictly within consumer behavior and first-impression literature. |
| 50-millisecond threshold for visual first impression formation | Related Work (line 72) | Lindgaard et al. (2006) \cite{lindgaard2006} | **Supported** | Classic web page visual aesthetics study (50 ms); not video streaming. | Cited as foundational psychological evidence for rapid initial appraisal by human viewers. |
| YouTube thumbnail design shapes initial viewer interaction and recommendation clicks | Related Work (line 72) | Poudel et al. (2024) \cite{poudel2024} | **Supported** | Poudel et al. studied long-form YouTube thumbnails, not TikTok 5-second video hooks. | Explicitly contrasted: thumbnail research in long-form video vs. opening dynamic video segments in short video. |
| Visual design in video thumbnails influences user engagement | Related Work (line 72) | Czyz & Zguda (2025) \cite{czyz2025} | **Supported** | Chapter focuses on YouTube thumbnails in organizational communication. | Cited strictly for thumbnail first impressions in video platforms. |
| First 3-second impression as critical engagement window on TikTok marketing | Related Work (line 72) | Anggraeni & Rofiah (2024) \cite{anggraeni2024} | **Supported** | Marketing survey and descriptive analysis of consumer attention on TikTok. | Narrowed to support practitioner and marketing consensus on opening-second attention windows. |
| Random Forests ensemble architecture | Methods (line 174) | Breiman (2001) \cite{breiman2001} | **Supported** | Standard algorithmic reference. | Verified hyperparameters ($n_{\text{trees}}=200$, $\text{max\_depth}=12$, $\text{min\_leaf}=5$). |
| CatBoost gradient boosted decision trees with categorical/ordered boosting | Methods (line 175) | Prokhorenkova et al. (2018) \cite{prokhorenkova2018} | **Supported** | Standard algorithmic reference. | Verified hyperparameters ($n_{\text{iter}}=500$, $\text{learning\_rate}=0.05$, $\text{depth}=6$). |
| TreeSHAP game-theoretic feature attribution for tree ensembles | Methods (line 298) | Lundberg & Lee (2017) \cite{lundberg2017} | **Supported** | Attribution values were previously over-interpreted as causal importance or feature dominance. | Added explicit caveats: internal model attribution only, sensitive to feature correlation and group size, non-causal, non-transferable across architectures. |

---

## 2. Claim Calibration & De-escalation Log

1. **Creator-Disjoint Evaluation Scope:**
   - *Old wording:* "Enforcing creator-disjoint partitioning is therefore an indispensable methodological prerequisite."
   - *Calibrated wording:* "Creator-disjoint evaluation is necessary when the intended evaluation setting requires generalization to previously unseen creators."
2. **Model Comparison Language:**
   - *Old heading:* "Tree Ensembles Outperform Linear Baselines"
   - *Calibrated heading:* "Tree Ensembles Achieve Higher Mean Ranking Correlations Than Linear Baselines"
   - *Text:* Descriptive comparison of rank correlations ($\rho = 0.4201$ vs $0.3677$), explicitly noting that formal confirmatory hypothesis tests were designed for information-budget contrasts within models rather than cross-model superiority tests.
3. **Multimodal Descriptor Inputs vs. Multimodal Architectures:**
   - *De-escalated:* The paper does not propose or evaluate end-to-end multimodal neural networks (e.g. CLIP, Video-LLaMA). Inputs for Budgets C and D are 14 machine-derived first-five-second descriptors.
   - *Title calibration:* Changed title to "Auditable Information-Budget Benchmarking for Short-Video Engagement under Creator Cold-Start Constraints" to accurately reflect tabular descriptor inputs and avoid implying a deep multimodal neural architecture.
4. **Target Sensitivity vs. Construct Validity:**
   - *De-escalated:* Sensitivity across `PRIMARY`, `EQUAL_ALL`, and `ENGAGEMENT_ONLY` shows descriptive stability of budget rank orderings (15/15 evaluations for $D > B$ and $C > B$), but does not establish construct validity or select a "better" target.
5. **Contamination Sensitivity vs. Absence of Contamination:**
   - *De-escalated:* Removing caption/hashtag collisions shifted test support without reducing mean performance in 11/12 configurations, but did not retrain on content-cluster-disjoint partitions. Perceptual audio/video near-duplicates remain unaudited.