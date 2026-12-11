---
permalink: aciids/paper-upgrade/artifacts/acceptance-audit/claim-issues
title: claim_issues
type: note
---

# Ranked Scientific and Statistical Claim Issues

**Audit Target:** `aciids_lncs_draft/submission_lncs.tex`, `numbers_v2.tex`, `tables_v2/`  
**Audit Scope:** Auditable ViTIED benchmark claims against `standard_ab_v2/` CSV rows.

---

### 1. Publication-Time Availability of Duration Missingness
- **Finding:** A zero-coded duration occurs in 51.6% of corpus posts (4,704 / 9,114). The duration missingness indicator alone accounts for pooled $\rho = 0.316$; dropping duration reduces CatBoost $\rho$ from 0.361 to 0.087 (flag-minus-drop $= +0.281$ $[+0.213, +0.347]$).
- **Issue:** Duration zero-coding reflects scrape-time platform artifacts (e.g., photo carousel URLs, format shifts) rather than an authoring-time feature available at post publication. Prose must describe this as platform-availability confounding rather than video content signal.

### 2. Feature Dimension Mismatch (Nominal vs. Flag-Mode)
- **Finding:** Manuscript text states input dimensions 6 (Set A), 26 (Set B), and 390 (Set B_E5).
- **Issue:** In native flag handling, the duration missingness indicator adds an explicit column, yielding 7, 27, and 391 features respectively. Text should clarify nominal versus effective flag-mode dimensionality.

### 3. Heuristic Target Weight Attribution
- **Finding:** Target weights $W = V + 3L + 5C + 7S + 4F$ are described as "author-chosen, not learned from viewers."
- **Issue:** Attribution unsupported by audited inputs: primary ViTIED literature does not define this composite velocity formula. Text should clarify whether chosen by dataset creators or current study authors.

### 4. Estimand Labeling & Bootstrap-Mean Discrepancies
- **Finding:** For contrast $F_1 - F_0$ (flag-alone vs. cyclic time), the split-mean difference is -0.0001, whereas the bootstrap mean is +0.0829 (95% CI [+0.0493, +0.1156]).
- **Issue:** Contrast sentences report 2,000 creator-cluster bootstrap means as point estimates. Bootstrap resamples the pooled creator cluster across seed appearances, estimating the pooled unresampled contrast rather than averaging per-split differences. Contrast reporting should explicitly label estimand types.

### 5. Multiplicity Rationale & Noise Thresholds
- **Finding:** Repeated cross-validation splits are cited as justification for bypassing formal familywise error corrections; text also cites an ad-hoc $\pm 0.005$ difference threshold as "noise".
- **Issue:** Conditioning on repeated splits does not control familywise error rates; arbitrary noise thresholds lack permutation baselines. Contrasts should be stated as descriptive sensitivities.

### 6. Missing E5 Revision Hash
- **Finding:** The specific git commit hash of `intfloat/multilingual-e5-small` at extraction time was unrecorded (`UNVERIFIED`). Text and embedding SHA-256 hashes are frozen.