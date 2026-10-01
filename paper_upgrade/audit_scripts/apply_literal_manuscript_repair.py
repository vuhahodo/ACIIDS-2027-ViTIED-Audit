# -*- coding: utf-8 -*-
"""
LITERAL exact string replacement script for paper_upgrade/MANUSCRIPT_RECONSTRUCTED.md
Using ONLY str.replace with exact target strings, NO regex substitutions.
"""

with open('paper_upgrade/MANUSCRIPT_RECONSTRUCTED.md', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Abstract paragraph 2: fix non-significant** ({\text{adj}} and D>B, C>B, D>C>B>A
old_abs_part = "However, under family-wise Holm-Bonferroni multiplicity correction, this gain is **statistically non-significant** ({\\text{adj}} = 0.2144$), and linear models resolve no empirical benefit from hook descriptors (Ridge $\\Delta \\rho = +0.0006$, $p=0.8412$). Sensitivity audits further establish that exact caption/hashtag collision filtering (excluding ~10.5% test rows with zero test creator loss) yields non-negative cross-seed Spearman changes for 11/12 model-budget configurations (Ridge D at -0.0011), while target-construct weight sensitivity tests demonstrate that point-estimate budget orderings (D>B and C>B in 15/15 evaluations) persist across hand-specified interaction weights, though strict monotonic order D>C>B>A holds in exactly 7/15 evaluations (46.7%)."

new_abs_part = "However, under family-wise Holm-Bonferroni multiplicity correction, this gain is **statistically non-significant** ($p_{\\text{adj}} = 0.2144$), and linear models resolve no empirical benefit from hook descriptors (Ridge $\\Delta \\rho = +0.0006$, $p=0.8412$). Sensitivity audits further establish that exact caption/hashtag collision filtering (excluding ~10.5% test rows with zero test creator loss) yields non-negative cross-seed Spearman changes for 11/12 model-budget configurations (Ridge D at -0.0011), while target-construct weight sensitivity tests demonstrate that point-estimate budget orderings ($D > B$ and $C > B$ in 15/15 evaluations) persist across hand-specified interaction weights, though strict monotonic order $D > C > B > A$ holds in exactly 7/15 evaluations (46.7%)."

assert old_abs_part in text, "Abstract part not found!"
text = text.replace(old_abs_part, new_abs_part)

# 2. Contributions: fix split lines and math in contributions 3 and 4
old_c3 = """3. **Rigorous Inferential Testing and Negative Result Disclosure:** We subject all model contrasts to paired creator-cluster bootstrap resampling (1,000 iterations) and family-wise Holm-Bonferroni multiplicity adjustments. We transparently report that while CatBoost exhibits a positive point-estimate difference from 5-second multimodal hooks ($\\Delta \nho = +0.0444$), this difference is not statistically resolved after multiplicity correction under Holm adjustment ($p_{\\text{adj}} = 0.2144$), and linear models exhibit no resolved benefit ($\\Delta \nho = +0.0006$, $p=0.8412$), precluding architectural or causal inferences.
4. **Contamination and Target-Construct Sensitivity Audits:** We conduct bounded sensitivity audits showing that ranking estimates were not reduced in 11/12 cross-seed model-budget means after filtering exact normalized caption/hashtag collisions (~10.5% of test support, 0 test creators lost); however, because filtering shifts test support without retraining models on content-cluster-disjoint partitions, this sensitivity does not rule out contamination. Target sensitivity tests further show that relative point-estimate budget orderings (D>B and C>B in 15/15 evaluations) persist across three interaction-weighting formulations without establishing causal construct validity."""

new_c3 = """3. **Rigorous Inferential Testing and Negative Result Disclosure:** We subject all model contrasts to paired creator-cluster bootstrap resampling (1,000 iterations) and family-wise Holm-Bonferroni multiplicity adjustments. We transparently report that while CatBoost exhibits a positive point-estimate difference from 5-second multimodal hooks ($\\Delta \\rho = +0.0444$), this difference is not statistically resolved after multiplicity correction under Holm adjustment ($p_{\\text{adj}} = 0.2144$), and linear models exhibit no resolved benefit ($\\Delta \\rho = +0.0006$, $p=0.8412$), precluding architectural or causal inferences.
4. **Contamination and Target-Construct Sensitivity Audits:** We conduct bounded sensitivity audits showing that ranking estimates were not reduced in 11/12 cross-seed model-budget means after filtering exact normalized caption/hashtag collisions (~10.5% of test support, 0 test creators lost); however, because filtering shifts test support without retraining models on content-cluster-disjoint partitions, this sensitivity does not rule out contamination. Target sensitivity tests further show that relative point-estimate budget orderings ($D > B$ and $C > B$ in 15/15 evaluations) persist across three interaction-weighting formulations without establishing causal construct validity."""

assert old_c3 in text, "Contributions block not found!"
text = text.replace(old_c3, new_c3)

# 3. Section 5.1 line 194-195: fix split line in item 3
old_s51 = """3. **Modest Variance Explained:** Across all models, $R^2$ remains modest ($0.11$ to $0.17$), indicating that while rank ordering is moderately predictable ($\n$\\rho > 0.42$), absolute engagement velocity variance is dominated by stochastic external dynamics and algorithmic distribution factors."""

new_s51 = """3. **Modest Variance Explained:** Across all models, $R^2$ remains modest ($0.11$ to $0.17$), indicating that while rank ordering is moderately predictable ($\\rho > 0.42$), absolute engagement velocity variance is dominated by stochastic external dynamics and algorithmic distribution factors."""

assert old_s51 in text, "Section 5.1 item 3 not found!"
text = text.replace(old_s51, new_s51)

# 4. Section 5.4: TreeSHAP group attribution values
old_shap = """- **Text SVD Components (20 features; publication-observable):** **.94\\%$** of total mean absolute attribution (mean per feature: .0564$).
- **Metadata Technical (\x0bid_duration_sec, 1 feature; publication-observable):** **.85\\%$** of total attribution (mean per feature: .6739$).
- **Multimodal Hook Descriptors (14 features; early-observation):** **.49\\%$** of total attribution (mean per feature: .0367$).
- **Metadata Temporal (5 timing features; publication-observable):** **.72\\%$** of total attribution (mean per feature: .0387$)."""

new_shap = """- **Text SVD Components (20 features; publication-observable):** **44.94%** of total mean absolute attribution (mean per feature: $0.0564$).
- **Metadata Technical (`vid_duration_sec`, 1 feature; publication-observable):** **26.85%** of total attribution (mean per feature: $0.6739$).
- **Multimodal Hook Descriptors (14 features; early-observation):** **20.49%** of total attribution (mean per feature: $0.0367$).
- **Metadata Temporal (5 timing features; publication-observable):** **7.72%** of total attribution (mean per feature: $0.0387$)."""

assert old_shap in text, "TreeSHAP block not found!"
text = text.replace(old_shap, new_shap)

# 5. Section 5.5: Contamination collision support numbers
old_b05 = """- **Collision Volume:** Exact normalized caption or hashtag matching between training and test sets identifies an average of .2$ colliding test videos per seed (.50\\%$ of test observations).
- **Creator Support Preservation:** Filtering these colliding test rows results in **zero test creator loss**: all 72 test creators in every seed retain evaluated test videos (averaging ,245.2$ clean test videos per seed)."""

new_b05 = """- **Collision Volume:** Exact normalized caption or hashtag matching between training and test sets identifies an average of $146.2$ colliding test videos per seed ($10.50\\%$ of test observations).
- **Creator Support Preservation:** Filtering these colliding test rows results in **zero test creator loss**: all 72 test creators in every seed retain evaluated test videos (averaging $1,245.2$ clean test videos per seed)."""

assert old_b05 in text, "B05 block not found!"
text = text.replace(old_b05, new_b05)

# 6. Section 5.6: Target weights heading
old_s56 = """To assess whether benchmark conclusions depend artifactually on the hand-specified interaction weights 1 3 5 7 4$, we evaluated CatBoost across three preregistered targets (B06_TARGET_REPORT.md):
1. **PRIMARY:** Authoritative hand-specified weights (view:1, like:3, comment:5, share:7, save:4).
2. **EQUAL_ALL:** Unweighted sum of components (view:1, like:1, comment:1, share:1, save:1).
3. **ENGAGEMENT_ONLY:** Interactions strictly excluding view count (view:0, like:1, comment:1, share:1, save:1)."""

new_s56 = """To assess whether benchmark conclusions depend artifactually on the hand-specified interaction weights $(1, 3, 5, 7, 4)$, we evaluated CatBoost across three preregistered targets (`B06_TARGET_REPORT.md`):
1. **`PRIMARY`:** Authoritative hand-specified weights `(view:1, like:3, comment:5, share:7, save:4)`.
2. **`EQUAL_ALL`:** Unweighted sum of components `(view:1, like:1, comment:1, share:1, save:1)`.
3. **`ENGAGEMENT_ONLY`:** Interactions strictly excluding view count `(view:0, like:1, comment:1, share:1, save:1)`."""

assert old_s56 in text, "Section 5.6 block not found!"
text = text.replace(old_s56, new_s56)

with open('paper_upgrade/MANUSCRIPT_RECONSTRUCTED.md', 'w', encoding='utf-8') as f:
    f.write(text)

print("SUCCESS: paper_upgrade/MANUSCRIPT_RECONSTRUCTED.md successfully repaired using literal replacements!")
