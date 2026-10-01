# -*- coding: utf-8 -*-
"""
Clean, raw-string-only repair script for MANUSCRIPT_RECONSTRUCTED.md.
Every LaTeX backslash is preserved with raw strings.
"""

import re

with open('paper_upgrade/MANUSCRIPT_RECONSTRUCTED.md', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Fix line breaks caused by \r in \rho in earlier edits:
# e.g. "from 5-second multimodal \nhooks (\nho = +0.0444$)" -> "from 5-second multimodal hooks ($\Delta \rho = +0.0444$)"
# e.g. "exhibit no resolved benefit (\nho = +0.0006$, $p=0.8412$)" -> "exhibit no resolved benefit ($\Delta \rho = +0.0006$, $p=0.8412$)"
# e.g. "predictable ($ho > 0.42$)" -> "predictable ($\rho > 0.42$)"
# e.g. "non-significant** ({\text{adj}} = 0.2144$)" -> "non-significant** ($p_{\text{adj}} = 0.2144$)"

text = re.sub(r'hooks\s*\(\s*ho\s*=\s*\+0\.0444\$\)', r'hooks ($\Delta \\rho = +0.0444$)', text)
text = re.sub(r'benefit\s*\(\s*ho\s*=\s*\+0\.0006\$,\s*\$p=0\.8412\$\)', r'benefit ($\Delta \\rho = +0.0006$, $p=0.8412$)', text)
text = text.replace(r'non-significant** ({\text{adj}} = 0.2144$)', r'non-significant** ($p_{\text{adj}} = 0.2144$)')
text = text.replace(r'non-significant** (${\text{adj}} = 0.2144$)', r'non-significant** ($p_{\text{adj}} = 0.2144$)')

# Fix ho > 0.42
text = re.sub(r'\(\s*ho\s*>\s*0\.42\$\)', r'($\\rho > 0.42$)', text)
text = re.sub(r'ho\s*>\s*0\.42\$\)', r'$\\rho > 0.42$)', text)

# Fix Abstract paragraph 2:
abs_p2 = r"""We evaluate three model families (Ridge Regression, Random Forest, and CatBoost) under a strictly **creator-disjoint protocol across 5 repeated GroupShuffleSplit seeds (not 5-fold CV)** with zero creator overlap between training and testing partitions. Tree ensembles outperform linear baselines, with CatBoost yielding mean Spearman rank correlations of $\rho = 0.3644$ (Budget A), $0.3749$ (Budget B), $0.4102$ (Budget C), and $\mathbf{0.4201}$ (Budget D). Paired creator-cluster bootstrap tests indicate a positive empirical uplift when incorporating multimodal hook descriptors over text alone in CatBoost (Budget D vs. B: mean $\Delta \rho = +0.0444$, 95% bootstrap CI $[+0.0031, +0.0877]$, unadjusted $p = 0.0536$). However, under family-wise Holm-Bonferroni multiplicity correction, this gain is **statistically non-significant** ($p_{\text{adj}} = 0.2144$), and linear models resolve no empirical benefit from hook descriptors (Ridge $\Delta \rho = +0.0006$, $p=0.8412$). Sensitivity audits further establish that exact caption/hashtag collision filtering (excluding ~10.5% test rows with zero test creator loss) yields non-negative cross-seed Spearman changes for 11/12 model-budget configurations (Ridge D at -0.0011), while target-construct weight sensitivity tests demonstrate that point-estimate budget orderings (D>B and C>B in 15/15 evaluations) persist across hand-specified interaction weights, though strict monotonic order D>C>B>A holds in exactly 7/15 evaluations (46.7%). Furthermore, an extensive chronological confounding audit demonstrates that single-scrape datasets exhibit near-perfect collinearity between posting date and video lifetime ($r = -0.9998$), demonstrating that clean chronological forecasting is structurally not feasible without longitudinal snapshot tracking. Our findings caution against premature claims of early virality forecasting: positive CatBoost point-estimate differences from multimodal hook descriptors are not statistically resolved after multiplicity correction, warranting descriptive interpretation without architectural or causal inferences."""

s_abs = text.find('We evaluate three model families (Ridge Regression')
e_abs = text.find('**Keywords:** TikTok engagement velocity')
assert s_abs != -1 and e_abs != -1
text = text[:s_abs] + abs_p2 + '\n\n' + text[e_abs:]

# Fix Contributions:
contrib_block = r"""### Contributions
To address these methodological deficiencies, this study presents a fully auditable, leakage-controlled empirical investigation grounded in the **VN-ViTIED-Hook** dataset. Our contributions are fivefold:

1. **Taxonomic Information Budgets with Strict Timing Quarantine:** We establish four frozen feature budgets spanning 6 to 40 features, rigorously classifying Budgets A and B as publication-observable (zero-second metadata and seed-local text SVD) and Budgets C and D as incorporating first-five-second early-observation multimodal hook descriptors. We strictly quarantine scrape-time platform statistics (`music_nused`) and creator identity/profile metrics (`user_nfollower`, `user_total_likes`), isolating content predictability without lookahead leakage.
2. **Strictly Creator-Disjoint Evaluation Protocol:** We implement an auditable evaluation protocol across **5 repeated creator-disjoint GroupShuffleSplit seeds (not 5-fold CV)** ensuring exactly 0% creator overlap between training and test sets ($N=7,046$, 358 creators; 286 train and 72 test creators per seed), evaluating content-based generalizability.
3. **Rigorous Inferential Testing and Negative Result Disclosure:** We subject all model contrasts to paired creator-cluster bootstrap resampling (1,000 iterations) and family-wise Holm-Bonferroni multiplicity adjustments. We transparently report that while CatBoost exhibits a positive point-estimate difference from 5-second multimodal hooks ($\Delta \rho = +0.0444$), this difference is not statistically resolved after multiplicity correction under Holm adjustment ($p_{\text{adj}} = 0.2144$), and linear models exhibit no resolved benefit ($\Delta \rho = +0.0006$, $p=0.8412$), precluding architectural or causal inferences.
4. **Contamination and Target-Construct Sensitivity Audits:** We conduct bounded sensitivity audits showing that ranking estimates were not reduced in 11/12 cross-seed model-budget means after filtering exact normalized caption/hashtag collisions (~10.5% of test support, 0 test creators lost); however, because filtering shifts test support without retraining models on content-cluster-disjoint partitions, this sensitivity does not rule out contamination. Target sensitivity tests further show that relative point-estimate budget orderings (D>B and C>B in 15/15 evaluations) persist across three interaction-weighting formulations without establishing causal construct validity.
5. **Chronological Feasibility and Confounding Audit:** We conduct a calendar-driven support audit evaluating candidate temporal cutoffs, providing empirical evidence demonstrating that single-scrape datasets fundamentally confound posting date with video maturity ($r = -0.9998$). We formally classify clean chronological forecasting as `NOT_FEASIBLE` on single-scrape data, defining explicit methodological requirements for prospective tracking benchmarks."""

s_c = text.find('### Contributions')
e_c = text.find('## 2. Related Work')
assert s_c != -1 and e_c != -1
text = text[:s_c] + contrib_block + '\n\n---\n\n' + text[e_c:]

# Fix Section 5.1 line 191 area:
text = text.replace(r'is moderately predictable ($ho > 0.42$)', r'is moderately predictable ($\rho > 0.42$)')
text = text.replace(r'is moderately predictable ($\rho > 0.42$)', r'is moderately predictable ($\rho > 0.42$)')

# Fix Section 5.3:
s53_block = r"""### 5.3 Critical Negative & Inconclusive Findings
Transparent reporting requires highlighting where empirical evidence fails to support conventional assumptions:
1. **Holm Multiplicity Renders Hook Uplift Statistically Inconclusive:** Although CatBoost displays a positive point estimate and a strictly positive 95% bootstrap CI ($[+0.0031, +0.0877]$) for Budget D over B, the unadjusted $p$-value ($0.0536$) is marginal, and the Holm-adjusted $p$-value is **$0.2144$**. Under rigorous hypothesis testing standards, the claim that multimodal hooks provide statistically significant incremental value over text is **unsupported**. This positive point-estimate difference is not statistically resolved after multiplicity correction, requiring strict descriptive framing without architectural or causal inferences.
2. **No Resolved Benefit for Ridge Regression:** In Ridge regression, adding multimodal hook descriptors to text yields a negligible change in rank correlation point estimate ($\Delta \rho = +0.0006$, 95% bootstrap CI $[-0.0386, +0.0408]$, unadjusted $p=0.8412$, Holm $p_{\text{adj}} = 0.8412$), resolving no empirical benefit under this linear specification. We report only this empirical absence of resolved benefit; non-significance under multiplicity correction across all models prevents inferring architectural claims or causal inability to capture interactions.
3. **Hook Features Do Not Improve Top-Tail Precision:** In CatBoost Seed 42, Budget B achieves higher Precision@Top-10% ($0.2985$) than Budget D ($0.2836$), indicating that hook descriptors do not consistently refine high-engagement tail retrieval over lexical signals alone."""

s_53 = text.find('### 5.3 Critical Negative & Inconclusive Findings')
e_53 = text.find('### 5.4 Descriptive Feature Attribution via TreeSHAP')
assert s_53 != -1 and e_53 != -1
text = text[:s_53] + s53_block + '\n\n' + text[e_53:]

# Fix Section 5.6:
s56_block = r"""### 5.6 Target-Construct Weight Sensitivity Audit
To assess whether benchmark conclusions depend artifactually on the hand-specified interaction weights $(1, 3, 5, 7, 4)$, we evaluated CatBoost across three preregistered targets (`B06_TARGET_REPORT.md`):
1. **`PRIMARY`:** Authoritative hand-specified weights `(view:1, like:3, comment:5, share:7, save:4)`.
2. **`EQUAL_ALL`:** Unweighted sum of components `(view:1, like:1, comment:1, share:1, save:1)`.
3. **`ENGAGEMENT_ONLY`:** Interactions strictly excluding view count `(view:0, like:1, comment:1, share:1, save:1)`.

Key findings across identical split test rows:
- **High Inter-Target Correlation:** `PRIMARY` and `EQUAL_ALL` exhibit near-perfect rank correlation ($\text{mean } \rho = 0.9996$), while `PRIMARY` and `ENGAGEMENT_ONLY` correlate strongly ($\text{mean } \rho = 0.9583$).
- **Descriptive Performance Shifts:** Under `EQUAL_ALL`, CatBoost cross-seed means ($0.3622$ for A, $0.3708$ for B, $0.4078$ for C, $0.4193$ for D) show small negative shifts versus `PRIMARY` in 14 of 20 evaluations (cross-seed mean $\Delta \rho \in [-0.0042, -0.0009]$). Under `ENGAGEMENT_ONLY` ($0.3870$ for A, $0.4073$ for B, $0.4340$ for C, $0.4330$ for D), point estimates shift slightly positive (cross-seed mean $\Delta \rho \in [+0.0129, +0.0324]$). These higher correlations do not select a 'better' target.
- **Ordering Persistence vs. Strict Monotonicity:** Point-estimate orderings $D > B$ (multimodal hook additivity) and $C > B$ (standalone hooks vs text) persist in **15 out of 15 seed-target evaluations (100%)**. However, strict monotonic progression $D > C > B > A$ holds in exactly **7 out of 15 evaluations (46.7%)**, failing where Budget A exceeds Budget B (Seeds 42, 789, 1010) or Budget C exceeds Budget D (Seeds 789, 1010).
- **Methodological Limitations:** Weight sensitivity establishes numerical and ordering stability across heuristic weighting schemes, but **does not establish construct validity**. Neither target measures intrinsic 'virality,' and all three remain retrospective engagement-velocity proxies normalized by scrape age and subject to temporal confounding."""

s_56 = text.find('### 5.6 Target-Construct Weight Sensitivity Audit')
e_56 = text.find('## 6. Chronological Stress-Test')
assert s_56 != -1 and e_56 != -1
text = text[:s_56] + s56_block + '\n\n---\n\n' + text[e_56:]

with open('paper_upgrade/MANUSCRIPT_RECONSTRUCTED.md', 'w', encoding='utf-8') as f:
    f.write(text)

print("Cleaned MANUSCRIPT_RECONSTRUCTED.md successfully!")
