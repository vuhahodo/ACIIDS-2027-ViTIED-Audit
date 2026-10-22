---
title: PEER_REVIEW_ROUND
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/review-round-old-vs-new/peer-review-round
---

# Simulated ACIIDS Peer Review: OLD vs NEW

Scores follow the venue criteria in the review brief. They assess the supplied papers, not actual reviewer votes. Later workspace audits flag known risks; unverified items are labeled.

## R1 — OLD paper

**Summary (3 sentences).** The paper benchmarks four information budgets on 7,046 Vietnamese TikTok videos from 358 creators, including 14 machine-generated first-five-second descriptors. Across five creator-disjoint splits, three model families and Holm correction over 12 contrasts, it reports a CatBoost D−B gain of +.0452, but no resolved Ridge gain and no top-tail NDCG improvement. It frames the result as estimator-dependent retrospective association, not early-virality prediction.

**Strengths.** Distinctive hook-feature question; explicit A–D budgets and leakage quarantine; substantial controls including creator-cluster inference, multiplicity correction, ablation, collision and target sensitivity, and a chronological feasibility audit. The paper states important negatives and limitations.

**Weaknesses.** Its central contribution depends on hook descriptors without human accuracy validation; exact prompt/model provenance is UNVERIFIED. Later source-panel audit found 3,621 zero-coded durations, 919 recoverable at another scrape, and a post-hoc D−B reduction from about +.0466 to +.0285 after repair, making duration handling material. The selected 7,046-video cohort lacks per-record drop logs. Many exploratory analyses risk diluting the confirmatory result, while “intrinsic attributes” and age-control language sometimes exceed what a retrospective target can support. Figures/tables are dense.

**Questions.** Can you provide descriptor prompts/model settings and blinded human agreement? What explains zero durations, and how robust is the primary contrast to a justified treatment? Can cohort selection and reuse rights be documented? Were the age and follower analyses pre-specified?

| Score | Originality | Soundness | Experiments | Clarity | Significance |
|---|---:|---:|---:|---:|---:|
| /5 | 4 | 2 | 4 | 3 | 3 |

**Recommendation: Weak reject. Confidence: 4/5.** Ambitious experiments, but the main contribution rests on unvalidated measurements and selected data with unresolved duration provenance.

## R1 — NEW paper

**Summary (3 sentences).** The paper expands to all 9,114 posts from 384 creators in the two public ViTIED CSVs and excludes machine-generated video descriptors. It audits creator-disjoint versus post-random evaluation, zero-coded duration, sparse/pretrained text, within-creator and top-decile metrics, and growth between scrapes. It presents an auditable measurement study of retrospective ranking, not a new predictor or causal/early-forecast claim.

**Strengths.** Full released corpus; clear feature/outcome definitions; candid statement that the E1 protocols have different held-out posts; detailed duration audit that treats zero as unknown; paired creator intervals and multiple ranking views. “No evidence” language is mostly appropriate. The measurement-audit contribution does not require SOTA.

**Weaknesses.** E1 is descriptive, not an estimate that creator overlap caused the score gap. Five reused creator splits and exploratory intervals constrain inference. The zero flag’s meaning is unknown, text permutation does not identify a creator mechanism, and E5 revision/validity for Vietnamese captions is unverified. One corpus and no external replication limit reach. Ethics, data governance and promised output availability need author confirmation (UNVERIFIED).

**Questions.** Can you release an executable reproduction package? Can zero-duration provenance or a blinded label audit be supplied? Were primary contrasts truly pre-specified? What ethics/data-use terms apply, and can derived CSVs be shared? What practical conclusion follows without equating pooled rank with content quality?

| Score | Originality | Soundness | Experiments | Clarity | Significance |
|---|---:|---:|---:|---:|---:|
| /5 | 3 | 3 | 3 | 4 | 3 |

**Recommendation: Weak accept / borderline. Confidence: 3/5.** A reasonable applied benchmark paper if claims and reproducibility remain precise; fit depends on reviewer appetite for evaluation audits over new algorithms.

## R2 — Comparison and recommendation

**Trade-off.** NEW gains 2,068 posts, removes unvalidated hook inputs, adds duration and between-scrape growth audits, and improves construct/claim discipline. It loses OLD’s distinctive hook hypothesis, four-budget multimodal comparison, three model families and extensive attribution/age analyses. OLD’s significant D−B hook result, low-follower concentration, and descriptor-value interpretation are not current findings and should not carry over; NEW does not prove hook descriptors lack value.

**Publishable without SOTA?** Yes, plausibly: evaluation unit, outcome horizon and corrupted metadata change what retrospective ranking scores mean. Three likely objections: (1) novelty may look corpus-specific/descriptive (strong); foreground a reusable audit protocol and artifact. (2) E1 held-out sets differ, and flag/text may proxy creator/domain composition (strong); keep the gap descriptive and mechanisms unresolved. (3) single-country corpus, no human duration validation, E5 revision absent, governance unconfirmed (moderate–strong); verify what can be verified and disclose the rest.

**Ranked revisions for nine days:**

1. **Writing only:** Frame as a measurement/protocol audit. Keep “descriptive cross-protocol gap,” “zero-coded,” and “no evidence.” Do not claim leakage magnitude, causal content effects, a creator mechanism, fixed-horizon forecasting, or a universal duration explanation.
2. **Packaging/writing; author rights check:** Release scripts, environment, split IDs, outputs and checksums with a one-command rebuild. Clarify which public and derived data may legally be shared.
3. **New human pilot if media access/permissions allow:** Two blinded coders on the 35 matched videos (23 zero-coded) can establish feasibility and pilot agreement only. Selection and small n preclude validating all 4,704 records or explaining the flag.
4. **New CPU experiment:** Add one LightGBM or XGBoost baseline on identical creator splits, train-only preprocessing and target; report paired creator intervals and runtime. This tests model specificity, not SOTA.
5. **Conditional new experiment:** Only if claiming a method contribution, preregister a simple two-part duration representation on fresh creator splits with a primary contrast. Otherwise leave it as future work.

PhoBERT and ranking-loss comparisons are low-return within nine days and add tuning/provenance work without addressing the core audit; skip unless already reproducible and pre-specified. Do not claim SOTA or that post-random overlap caused the whole E1 gap.

**Decision.** Submit **NEW plus targeted revisions**, not OLD or a replacement-method framing. Prioritize claim precision, reproducibility and author-confirmed data/ethics statements; add one baseline only if it does not displace them. A no-SOTA submission is defensible because its contribution is clarifying how data measurement and evaluation choices reshape retrospective ranking evidence. If reuse rights or the promised release cannot be confirmed, correct those statements before submission (UNVERIFIED).