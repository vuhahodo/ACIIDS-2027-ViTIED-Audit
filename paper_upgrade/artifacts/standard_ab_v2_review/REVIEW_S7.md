---
title: REVIEW_S7
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/standard-ab-v2-review/review-s7
---

# S7 Independent Review: Submission Manuscript vs CSVs

Scope: read-only audit of `submission_lncs.tex`, its generated tables/macros and figure, the 13-page `ACIIDS_FINAL_FOR_SUBMISSION.pdf`, the b72–b74 pipeline, and `standard_ab_v2/*.csv`. Rebuilt data and reports are staged only under this review directory. The PDF was independently text-extracted (13 pages); values were checked against source rows and b73 mappings.

## S1 — Numbers

| Manuscript numbers/location | Source and check | Result |
|---|---|---|
| Abstract; Table 1; corpus/provenance: 9,114 posts, 384 creators, 7,409/1,705 cohort posts, 348 shared creators; 4,704 zero-coded (51.6%), 383 photo URLs, 49.5% video-URL zero-coded, 1,074 repairable, 1,111 compact view counts | `audit_v2.json`, public CSV rebuild, b73 `independent_numbers()` | Match. Recomputed independently: 9,114; 4,704; 1,074; 1,111. |
| Table 1 cohort counts/creators/zero shares/ages; text age, target correlations, ICC/Gini/top-decile, median views | `audit_v2.json`; public source CSVs; b73 derived formulas | Match generated values: 372/360 cohort creators, 51.4%/52.6%, ages 543/877 h; overall median 590.0 h; rho(view/hour)=.9988; time-age rho=−.993; ICC=.756; Gini=.781; zero/positive median views 28,850/100,450. |
| Table 3, Fig. 1a and RQ1: post-random/grouped means, SDs and gaps for A/B/E5 | `e1_protocol.csv`; b74 reads these same rows | Match: .355/.346 (+.009), .572/.375 (+.196), .496/.413 (+.083). Held-out posts differ; gap is descriptive. |
| Tables 4–8, Fig. 1b, abstract/conclusion: duration means, baseline scores, pooled/centered/tail metrics and all displayed bootstrap CIs | `e2_seed_metrics.csv`, `e2_contrasts.csv`, `e3_duration.csv`, `e4_contrasts.csv`, `x1_flag_baselines.csv`, `x2_duration_keepflag.csv`; b73 table/macro selectors and b74 plotting selectors | Generated values match source rows. All table cells, prose contrasts and CIs reviewed. The E4 single exception is correctly +.075 [+.018,+.131], first-snapshot P@10% for E5−A; 17/18 other listed intervals include zero. |
| Tables 9, RQ4: G24/G48 metrics, CIs, eligibility counts | `x4_growth.csv`, `x4_contrasts.csv`; independent public-snapshot recount | Match: 9,009 and 1,889 posts; G24 B−A pooled +.192 [+.144,+.238], G48 +.072 [−.019,+.150]. |
| Fig. 1 itself | b74 plots E1 and duration rows above, with same six treatment labels | Data/labels agree; figure is vector content in PDF. |
| Selection paragraph | `selection_audit.csv` | Means/shares/counts agree: outcome 4.40 vs 4.16; Cohen d +.09885 (rounded +.10); missing captions 5.9% vs 17.7% (d −.375); zero shares 51.4% vs 52.4%; creators 358 vs 313. |

Reproducibility: clean temporary copy of the CSV/JSON input folder; b73 rerun took 37.0 s. All seven generated table fragments and `numbers_v2.tex` were exact line-for-line matches. PDF extraction confirms 13 pages and key values.

## S2 — Claims needing correction/qualification

- Conclusion: “evaluating posts of seen creators inflates scores” is stronger than E1 supports. The protocols have different held-out posts; say the post-random scores were higher in this descriptive cross-protocol comparison, not that overlap caused inflation.
- Conclusion and Discussion: “Most of the signal in publication metadata comes from whether duration is zero-coded, not its value” is not supported across B/E5. Flag-minus-drop gains are +.281 of A=.361, +.166 of B=.388, and +.109 of E5=.426. Qualify as metadata-only A, or say the indicator is informative and gains vary by set.
- “What repair removes is the recording state, not information about length” is mechanistic. The comparison shows scores change when the original flag is retained; it cannot identify what the flag represents.
- Selection paragraph is descriptive; no test establishes “significantly higher” (which appears in the old Results_V2, not this submission). Current +.10 is the correct Cohen d. Do not imply selection mechanism beyond recorded cohort differences without a documented selection audit.
- “Creator-level signature” is hedged in Results (“consistent with”, “does not prove”), but Discussion should retain that uncertainty: within-creator permutation does not identify a mechanism. The text-tercile relation also does not establish creator causality.
- E5 over TF-IDF pooled intervals exclude zero for primary and secondary outcomes, but not first snapshot; text states this correctly. G48 CIs include zero and are described as such. Current “no evidence” wording for within-creator/top-decile is appropriate, not “no effect.”

## S3 — Inputs and provenance

b72 reads the two public CSVs and checks for `hook`/`hook_*`; it reads `SPLIT_MANIFEST.csv` to identify the earlier 7,046 IDs for the selection comparison. E5 embeddings are text-derived, not video descriptors. b73 reads standard CSV/JSON outputs and public CSVs for independent support counts; b74 reads E1/E3/X2 CSVs only. No hook descriptor, Doubao feature, or `data/` media file is used as a manuscript feature. The manuscript explicitly says it uses no machine-generated video annotation.

The provenance paragraph correctly avoids claiming raw-video redistribution permission. Whether public-CSV reuse or derived-output redistribution satisfies applicable license/data-governance conditions is UNVERIFIED. The manifest establishes earlier-subset IDs, not why each record was retained; the stated link/annotation selection causes need author-source confirmation.

## S4 — Author confirmations and limits

Confirm author names, ORCIDs, affiliation and contact details; institutional ethics/privacy determination and applicable data-governance/reuse terms; and ability to provide the split definitions, scripts and CSV outputs “upon reasonable request.” The manuscript currently contains no explicit ethics approval/exemption statement. These facts are UNVERIFIED. No raw-video redistribution right is claimed.

Primary limitations remain: retrospective outcome at unequal post ages; rounded streaming counts; zero-duration cause unknown; E5 revision and Vietnamese-caption validity unverified; reused creators across seeds; no multiplicity correction; three rather than five permutation seeds; exploratory comparisons. Avoid causal, early-forecast, or descriptor-validation claims.