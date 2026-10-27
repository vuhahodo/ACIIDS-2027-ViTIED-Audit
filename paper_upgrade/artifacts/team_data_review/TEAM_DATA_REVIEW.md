---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/team-data-review/team-data-review
title: TEAM_DATA_REVIEW
type: note
---

# Team data review

Read-only review, 2026-10-27. No package code, pipeline, model pickle, or API was executed. New audit scripts and outputs are confined to this directory. Recommendation: retain the full-public hook-free benchmark; consider a separately labelled exploratory ASR robustness section only after provenance gates below pass.

## T1 — Provenance

URL-extracted IDs confirm 7,046 distinct videos / 358 creators, all inside the public 9,114-video / 384-creator universe. Public files contain 34,750 snapshots. Joining to each video's latest public snapshot, parsing K/M count suffixes and duration strings, gives:

| Field | Mismatched videos |
|---|---:|
| Views, likes, comments, saves | 0 each |
| Post time, scrape time, duration | 0 each |
| Shares | 181 |

The share discrepancies are package zero versus public `Share`/missing. Use public outcomes and train-median share imputation, never package targets. `normalized_provenance_FINAL.csv` and its examples are authoritative; preliminary `provenance.csv` and `snapshot_aligned.csv` used inadequate mixed-type comparisons and must not support claims.

The package training CSV really has 5,819 URL IDs but only 2,222 stored IDs. Public streaming IDs differ from URL IDs on 5,114 snapshot rows; nevertheless the public ID–URL mapping is bijective across all 9,114 videos (`id_bijection.csv`). Current public-pipeline grouping therefore shows no collapse. Exact external joins must use URL IDs plus the saved bijection; do not join restored package IDs directly to streaming `vid_id`. Alleged historical data loss and Excel as its cause remain **UNVERIFIED**.

## T2 — Feature admissibility

There are 27 appended columns after `hook`, including `post_day_int` and `category`; only 25 begin at `duration_s`. All content semantics can proxy creator style, language, branding or campaign membership; creator-disjoint evaluation does not remove these associations. Classification below covers every appended column. “Conditional” requires extraction lineage and outcome-blind inputs to be established first; currently **UNVERIFIED**. README calls `isAd` an AI annotation, supported by transcript/frame basis fields; this does not verify the actual generator or rule out platform/context inputs.

| Columns | Classification / disposition |
|---|---|
| `post_day_int` | Publication metadata; derive afresh from public post time, not M. |
| `category`, `also_in_categories` | Topic/domain and strong creator proxies; forbidden. |
| `duration_s` | Potential media duration; provenance unverified; exclude from primary M to preserve frozen duration handling. |
| `transcript_full` | Conditional media ASR candidate; primary M text; inspect for usernames, captions, hallucinations and copied hook speech. |
| `has_transcript` | Candidate availability flag; derive from actual retained nonempty transcript, not supplied flag. |
| `has_voice`, `has_background_music`, `script_type`, `language`, `audio_nature`, `is_lyrics_only` | Conditional media annotations; machine accuracy unvalidated; exclude from primary, eligible only for separately frozen sensitivity. |
| `on_screen_text`, `video_pacing`, `has_visual_transition`, `words_per_second` | Could be media-derived or hook-derived; lineage unresolved. Exclude pending independent extraction evidence. |
| `isAd_transcript`, `isAd_frames`, `isAd`, `ad_sentiment`, `num_commercial_cues`, `first_ad_cue_time_ratio` | Conditional commercial-content annotations, creator/campaign proxies; possible context/platform contamination unverified. Exclude primary. |
| `ad_basis`, `ad_confidence`, `needs_review`, `data_quality_flag`, `num_frames_extracted` | Annotation/process metadata; audit or stratify only, not model inputs. |

Of 5,357 nonempty on-screen texts, 419 exactly equal an old-hook segment and 2,027 have substring overlap. These are overlap diagnostics, **not proof of copying**. Hook speech/5 matches supplied words/second on 1,155 rows, including zeros; transition agreement with “any hook change” is only 0.183. Pacing lineage is **UNVERIFIED**; there is no supplied extraction implementation to establish independence.

Quality counts: CLEAN 4,143; NEEDS_REVIEW 2,493; LYRICS_NOISE_MASKED 410. Across creators, review-rate mean/SD is 0.375/0.315; lyrics-rate 0.063/0.099. The ten highest-count creators hold 9.27% of review cases and 19.76% of masked-lyrics cases. Using a descriptive package-based composite with a global cap **only for audit**, bottom/top target-decile review rates are 42.70%/44.26%, lyrics rates 9.79%/10.92%; correlations near zero conceal this U-shaped concentration. These are not frozen-target benchmark estimates. See `creator_quality.csv`, `quality_target_deciles.csv`, `summary.csv`.

## T3 — Replacement and validation

This package adds potentially useful ASR, but does not resolve the objection to unvalidated machine measurements. It retains the old selected cohort and excludes 2,068 public videos. The existing selection audit records caption missingness 5.86% versus 17.75%, target means 4.400 versus 4.161, and target standardized difference 0.09885 (`selection_audit.csv`, read alongside RESULTS_V2.md). Attrition reasons in DATASET_EXPLANATION remain **UNVERIFIED** without attempt logs. Transcripts are missing for 1,458 retained videos; dropping them introduces further selection.

The independent-labeling script reads media without old-hook inputs, a useful independence measure, but sends entire videos and only prompts for the opening interval. It retains successful calls only, defaults missing schema fields to negative/zero, lacks a frozen representative sampling design, and does not fix generation settings/revision. The kappa script measures machine–machine agreement, not human accuracy; it lacks unique-ID merge validation, failure/missing-label accounting and creator-cluster intervals. Use actual clipped media, blinded human raters, a preregistered rubric and sampling, prevalence/confusion tables, confidence intervals and adjudication. Matched-drive JSON establishes a mapping, not media authenticity or representativeness; those remain **UNVERIFIED**. No labeling/API calls were run.

## T4 — Proposed SPEC_V3

**Status:** frozen proposal for Gemini; design only. Entire extension is exploratory because cohort, outcomes and package diagnostics were inspected. Stop and report deviations; never silently substitute.

**Inputs/gates:** public latest-snapshot rows matched by URL to all 7,046 package IDs; assert one-to-one joins and zero creator overlap. Public data supplies all metadata, text and outcomes. Do not filter on views, transcript success or quality. Before primary M, require ASR generator/version/settings, media hashes, extraction logs and confirmation that neither hook JSON nor outcomes were inputs; otherwise report BLOCKED. Keep hook access confined to this review's provenance diagnostic.

**Target/model:** frozen y1: log1p(min(W,q99_train)/max(age_hours,1)), original weights; missing shares use outer-train median. CatBoost: 500 iterations, learning rate .05, depth 6, RMSE, random_seed 0, threads 4, no test tuning. GroupShuffleSplit test_size .2, outer seeds 42/123/456/789/1010. Freeze row ordering and save manifests. Flag duration: nonpositive/missing duration to NaN plus missingness flag.

**Arms:** rerun A, B, B_E5 on this matched subset using v2 transformations; M is frozen multilingual E5-small ASR embedding plus one nonempty-transcript flag; also A+M and B_E5+M. Empty transcripts get zero vectors and flag zero; retain every row. Record model revision/hash, text hashes, pooling, prefix, truncation and normalization; use identical E5 implementation/settings across text sources. No supplied categorical flags enter primary M. Forbidden: follower/like totals, music_*, topic/category, creator IDs, hook, age and scrape time as inputs.

**Controls:** permute complete M rows within creator separately in outer train/test, ten permutation seeds 0–9, retraining each time. Report aligned-minus-permuted contrasts; permutations/seeds are not independent sample units. Evaluate primary fits on CLEAN and NEEDS_REVIEW held-out strata, and separately LYRICS_NOISE_MASKED; additionally refit on each quality stratum using unchanged creator assignments, matching all comparator rows and reporting attrition. These are selection sensitivities, not accuracy validation.

**Metrics/inference:** pooled Spearman; creator-centred pooled rho after separately centring prediction/target for creators with at least two rows; frozen v2 NDCG@top-10% and P@top-10%, including its gain/tie conventions. Primary family: pooled-rho {A+M minus A, B_E5+M minus B_E5}. Report original paired estimates and 2,000-draw creator-cluster percentile intervals, resampling unique creators jointly across seed appearances. For family interpretation also report Bonferroni 97.5% intervals; no claim based on unadjusted intervals alone. Centre again inside each bootstrap sample; keep creator copies distinct. Other arms/metrics/quality/permutation contrasts are secondary exploratory. Save predictions, manifests, bootstrap draws, counts and exact commands; no SOTA, causal, human-validity or fixed-horizon claim.

## T5 — Code, claims and ranked improvements

1. **Fix information budgets and targets first.** `train.py` globally computes capped/min-max interactions/views, unlike y1; Set A already includes scrape-time creator totals and music usage. Set C/D compound these exclusions. Creator-disjoint folds do not repair time leakage.
2. **Remove global preprocessing/selection.** Stage 01 filters views below 100 (45 removed), globally winsorizes features, rank-normalizes outcomes and computes creator outcome summaries. These are outcome-conditioned selection and test-dependent transformations; the smoothed/normalized and main-entrypoint targets also differ.
3. **Repair fusion and attribution.** Stage 03 trains fusion on in-sample stage-one predictions; use creator-grouped out-of-fold predictions. Its “script” SVD uses captions, not ASR. Content-only SHAP neither establishes zero collinearity nor causal/intrinsic contribution; grouping choices and correlated features affect attribution. Saved joblib files omit the separately fitted text-transform bundle, obstructing raw-input inference.
4. **Report matched increments and uncertainty.** Saved predictions reproduce macro rho 0.026563, creator SD 0.281678, P@10% 0.134615, on 1,041 videos / 54 test creators; only 53 creators enter macro rho. This is absolute performance, not a +0.0266 improvement. Supplied splits have zero creator overlap. No matched incremental comparison supports README's “breakthrough.” Main CLI and staged pipeline report different protocols/targets; metrics round prematurely, fallback ranks mishandle ties, undefined correlations become zero, and NDCG advertised in metrics.py is not implemented there.
5. **Replace unsupported narratives.** DATASET_EXPLANATION's “perfect” filtering, infinite-variance rhetoric and specific attrition causes lack supporting evidence. Document attempts, model lineage, validation and governance instead.

Evidence: `code_evidence.csv`, `recomputed_saved_predictions.csv`, `split_counts.csv`, `split_overlap.csv`. Full hook-free v2 remains the main result. A successful matched extension may support retrospective cross-creator association for ASR-derived inputs; it cannot establish virality prediction, causal content effects or validated descriptors.