---
title: ACIIDS_UPGRADE_REVIEW_2026-10-19
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/aciids-upgrade-review-2026-10-19
---

# ACIIDS 2027 upgrade audit — 2026-10-19

## Current paper status

The manuscript now leads with the evaluation-protocol gap and treats the descriptor result as a modest pooled association whose interpretation depends on creator and duration composition. The duration audit found 3,621 of 7,046 records coded as `00:00` / 0 seconds; the remaining 3,425 have positive durations of at least five seconds. The source data do not establish what zero means, so the paper no longer calls those records videos shorter than five seconds.

The row-level `vid_scrapeTime` field has 6,977 distinct timestamps from 2025-06-25 through 2025-07-01. `vid_existtime_hrs` matches `(vid_scrapeTime - vid_postTime)` exactly. The manuscript now describes a one-wave crawl with a separate observation timestamp per post, not a common-time scrape. A frozen-prediction diagnostic by calendar crawl date finds mean CatBoost D--B contrasts from `-0.0224` to `+0.0901` over the six dates with at least 20 test posts in each seed; support ranges 21--464 posts and 7--28 creators per seed. The 2025-06-25 date has only 32 cohort rows and is omitted. These are overlapping seed-day cells and purely descriptive. Artifacts: `ROUND6_SCRAPE_DATE_DIAGNOSTIC.csv` and `_SEED.csv`; code: `task_b25_scrape_date_diagnostic.py`.

The primary target is explicitly identified as an author-defined proxy, not a platform-provided label. Its hand-specified weights are not externally construct-validated; views dominate numerically. Missing shares are train-median imputed (16); implementation handling of missing saves/comments is also disclosed. The 14 opening-segment variables are explicitly identified as zero-shot model-generated features without human gold-standard validation.

CatBoost's same-five-fold-count protocol diagnostic is mean Spearman 0.596 under video-random KFold and 0.428 under creator-grouped GroupKFold. This is described as a cross-protocol optimism diagnostic, not a causal estimate of creator leakage. The primary pooled D--B contrast remains +0.0466. A refit on creator-centered training targets gives +0.0095 (10,000 creator-cluster bootstrap, 95% CI [-0.0120, +0.0315]); the rough 80%-power MDE is about 0.031. The paper states that this is unresolved and under-sensitive to smaller effects, not evidence of no within-creator effect.

Duration subgroup refits give D--B +0.1021 for zero-coded rows and +0.0203 for positive-duration rows. The paired subgroup difference is +0.0819 (95% CI [+0.0216, +0.1386], 241 creators, 10,000 resamples). These analyses are exploratory and outside both the 12-test and 36-test families. Centered within-creator scoring in each duration group remains unresolved. The large duration ablation is no longer presented as proof that true video duration dominates because the field's zero values are ambiguous.

## Additional analysis recorded in the manuscript

- Duration encoding checks: zero/positive indicator, log duration with unknown indicator, and duration-status bins; five existing creator-disjoint splits.
- Known-duration test subsets by duration bins and creator support are retained in `ROUND6_DURATION_VALIDITY_SEED_RESULTS.csv`.
- Exploratory spline Ridge, interaction-rate target, and log-views target are reported with their five-seed estimates and creator bootstrap intervals where available. They remain outside the primary multiplicity families.
- Top-decile retrieval intervals include zero for all three estimators; the text says there is no evidence of improvement, not proof of no effect.
- Discussion now emphasizes protocol sensitivity, modest descriptor increment, unresolved within-creator effect, and no practical advice to alter an opening segment to increase engagement.

## External replication candidates

| Dataset | What is supported by source | Missing / access issue | Use in this study |
|---|---|---|---|
| [SMPD-Video](https://smp-challenge.com/dataset.html), [download page](https://smp-challenge.com/download_video.html), [license card](https://huggingface.co/datasets/smpchallenge/SMP-Video) | TikTok short-video subset; official page lists user ID, duration, video path, and post time; metadata is small. | Video list/access is gated; community license acceptance and contact submission required; successful download and current license terms were not verified. | Strongest possible creator-disjoint replication, but not a promised 10-day result until access and media extraction work end-to-end. |
| [SnapUGC paper](https://arxiv.org/abs/2410.00289), [dataset README](https://github.com/dasongli1/SnapUGC_Engagement/tree/main/dataset) | 90k Snapchat UGC videos; targets include normalized average watch percentage and engagement continuation rate; download instructions are provided. | Creator ID, upload timestamp, snapshot time, and license were not established from accessible documentation. | Useful supplementary test of descriptors against retention-oriented targets if raw videos are accessible; not a creator-composition test without IDs. |
| [MicroLens repository](https://github.com/westlake-repl/MicroLens), [data portal](https://recsys.westlake.edu.cn/) | 1M short videos with multimodal materials and engagement/recommendation data; smaller subsets listed. | Author IDs and usable timestamps not established in inspected schema; redistribution restrictions apply; no standard open license confirmed. | Not suitable as a fast, rights-cleared replication on current evidence. |
| [Tsinghua ShortVideo dataset](https://github.com/tsinghua-fib-lab/ShortVideo_dataset) | Video files, hashed author IDs, watch-time and interaction signals are described. | Upload timestamp, fixed scrape time, and license compatibility for this use are unclear. | Candidate for user-response analysis, after access/terms and target construction are verified. |
| [SMTPD paper](https://openaccess.thecvf.com/content/CVPR2025/html/Xu_SMTPD_A_New_Benchmark_for_Temporal_Prediction_of_Social_Media_CVPR_2025_paper.html), [repository](https://github.com/zhuwei321/SMTPD) | More than 282k YouTube posts with temporal popularity labels. | Raw video availability and creator identifiers were not confirmed in accessible materials. | Do not claim short-video descriptor replication until both are verified. |
| [KuaiRand repository](https://github.com/chongminggao/KuaiRand) | Author ID, upload time, and month-scale engagement summaries are documented. | Standard release does not include source videos suitable for descriptor extraction. | Useful protocol context, not a descriptor replication. |

No external dataset was verified as a complete, rights-cleared replication that can be completed within ten days. Avoid making external replication a submission blocker unless gated SMPD video access is granted immediately.

## Recommended next checks

1. **Duration sensitivity:** preserve the current full-cohort alternative encodings and refit the primary B/D comparison separately in zero-coded and positive-duration groups. Report test rows and distinct test creators per split. For the positive-duration set, report 5--19, 20--39, and 40+ second bins; the 5--9 second bin has too little support for a stable primary comparison. Do not describe zero-coded records as short videos. Add descriptor-duration rank correlations only as descriptive diagnostics, and label them as conditional on the positive-duration subset. Do not claim the zero/positive subgroup contrast identifies the source of the field error.

2. **Descriptor validation:** sample 240 videos by first stratifying duration status and creator (target roughly 30 creators with up to eight videos each), then ensure low/middle/high automated values for each selected descriptor are represented. Two annotators independently label binary presence variables; report raw agreement and Cohen's kappa with confidence intervals, plus positive/negative agreement when prevalence is highly imbalanced. For counts such as scene changes, report two-way absolute-agreement ICC and median absolute error; use a third annotator to adjudicate disagreements. Run one fast independent signal per construct: PySceneDetect for cuts, Whisper/VAD for speech activity and transcript-derived counts, and OCR for visible text. These tools validate related observable signals, not every semantic judgment from the multimodal model. Keep a record of model/tool versions and sampling decisions.

3. **Within-creator precision:** adding split repetitions does not add independent creators. With the existing 358 creators, prespecify a minimum held-out video count (for example, 5 or 10) and report how many creators remain in each split; use equal creator weighting for pairwise ordering accuracy and bootstrap creators. A mixed-effects model with creator random intercept can separate between- and within-creator associations if the feature/outcome model is specified carefully. These choices can improve estimand alignment or reduce dominance by prolific creators; they cannot manufacture independent creator information or guarantee a smaller MDE. Report creator-level support and uncertainty, not only video-level N.

## Venue, page count, and author-confirmation items

The official [ACIIDS 2027 submission guideline](https://aciids.pwr.edu.pl/2027/submit.html) states a standard length of 12--15 LNCS pages including references, with a maximum of 25 pages potentially subject to extra-page charges. The current rebuilt PDF is 25 pages, at that maximum. The guideline and deadline should be checked again before submission; the listed deadline is 31 October 2026.

Before submission, authors still need to confirm the exact venue/template, double-blind and author-metadata requirements, repository anonymization, platform/data-use basis, IRB or exemption status, creator-ID treatment, and whether prompts/raw model outputs are actually archived. These facts are not inferred in the manuscript.

## Build

`paper_upgrade/build_and_sync_pdf.ps1` completed two Tectonic passes and synced `paper_upgrade/TEAM_REVISION.pdf`. The final build has 25 pages, no fatal TeX errors, unresolved citations/references, or overfull boxes. Underfull box warnings and a Fontconfig warning remain.
