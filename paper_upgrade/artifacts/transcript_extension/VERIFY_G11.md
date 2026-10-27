---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/transcript-extension/verify-g11
title: VERIFY_G11
type: note
---

# VERIFY G11 — 2026-10-27

## Final bounded verdict — bus mmvqlek31

**VERDICT: PASS for the reviewed saved-result analysis and repaired reporting.** Verified the final permutation-seed wording in both repair_g11_reports.py and regenerated RESULTS_G11.md: ten permutation seeds, each spanning five outer splits. The last wording condition is resolved. This supersedes earlier CONDITIONAL verdicts within the stated review scope; no further model rerun or review cycle is requested.

Retain all disclosed limits: actual pipeline cache-rejection testing is UNVERIFIED/deferred; historical encoder revision, cumulative cold-start runtime, complete fit execution and stratum provenance were not independently authenticated. PASS is not certification of those items or transcript accuracy. The team reports a manual spot-check of 200 items; design/results are not available to us. Reporting reproduction and primary saved-prediction inference were verified as documented below.

## Reporting reproduction recheck — buses mmvqlaj16 / mmvqlbold

**Computational reporting PASS for the current saved artifacts; overall CONDITIONAL on one wording correction.** Executed `run_repairs()` with all writes intercepted in memory. Generated embedding_record.json, DESIGN.md and RESULTS_G11.md match saved text exactly; generated arm_metrics.csv and selection_effect.csv match saved values within numerical tolerance. The report has 333 words. b99 calls the repair generator and no longer accesses the removed selection_delta column. The revised test describes static consistency; actual pipeline rejection testing is explicitly UNVERIFIED/deferred. Historical encoder revision and cumulative runtime remain qualified.

Remaining exact correction in repair generator and regenerated RESULTS: replace **“descriptive across 10 outer seeds”** with **“descriptive across 10 permutation seeds, each spanning five outer splits.”** There are five outer seeds, not ten. No further numerical rerun is needed.

Reporting-only command: `python -B paper_upgrade/benchmark_scripts/repair_g11_reports.py`. This review executed its logic without modifying artifacts or fitting models. Scope is current saved inputs: the repair script contains fixed historical input hashes and conditionally includes an existing macro CSV, so it is not proof of generic cache validation or a complete fresh-run macro workflow. Historical fit execution and stratum provenance remain UNVERIFIED independently as previously disclosed.

## Follow-up submission — bus mmvql3i4c

**CONDITIONAL remains; new generator regression found by source inspection.** b99 now computes random NDCG dynamically and derives matching seed means from the frozen seed CSV, resolving those two source-level arithmetic issues. However, selection output was renamed to `cohort_diff` while report generation still accesses `df_sel_check.set_index("arm")["selection_delta"]` (current line 1134). The advertised reproduction command will therefore raise KeyError at report generation. Update the consumer to the new schema and verify reporting from saved artifacts without refitting. The generated DESIGN still contains old “5 cyclic” and caption-only descriptions; the current report still says “identical outer folds.” The ninth test remains local assertions rather than an actual loader call. G13's remaining verification-scope issues are unchanged. These are additional observations, not a model rerun or approval of the updated generator.

## Narrow recheck — bus mmvql0lto

**VERDICT remains CONDITIONAL; bounded fixes are not yet complete.** Nine existing tests pass. Independently checked all five added local encoder/tokenizer SHA-256 values: all match the actual files. Revised selection CSV agrees with source five-seed means and arithmetic within 1e-9; revised random NDCG agrees with the independently computed 0.5090489568235205 within 2.4e-11. Feature descriptions, cautious macro wording, manual-spot-check disclosure, historical-revision qualification and resumed-timing qualification are improved. No model rerun is needed for the remaining corrections.

Remaining release conditions:

1. **Make the corrections reproducible.** The advertised b99 reproduction command still hardcodes random NDCG 0.5080 (line 699), hardcodes full-cohort means and subtracts matched pooled scores (around lines 1022–1036), and rewrites DESIGN/results with the old labels. A cold run restores the wrong random reference; even a cached run overwrites the corrected selection CSV and report. No saved repair generator is present in the task folder. Supply an authorised deterministic reporting/repair script plus the complete reproduction command, or correct the generator through the authorised impact-analysis workflow. Compute values from source artifacts; do not merely paste this review's decimals. Preserve macro additions and provenance disclosures when regenerating.
2. **Remove “across identical outer folds.”** Same seed values and split algorithm on different creator universes do not establish identical train/test membership. Use “using the same five seed values and split procedure on different cohorts.” The subset has 358 creators; the full cohort has 384.
3. **The ninth test is not a loader rejection test.** `test_cache_manifest_key_binding_rejection` never invokes the cache loader; it constructs failing assertions locally. It demonstrates current text-hash consistency and elementary inequality, not pipeline rejection of a corrupted cache/key order. Exercise actual validation using isolated temporary fixtures and prohibit fallback model loading/writes outside those fixtures; or explicitly mark the requested pipeline rejection test UNVERIFIED/deferred and stop describing it as implemented. Current text/file hashes remain useful evidence for this cache.

Minor: the revised report is 429 whitespace-separated words including frontmatter, above its 400-word spec; shorten when regenerating. “Retrained separately in train and test” should read “rows permuted separately in train/test; models fitted on training data.” Full historical offline execution and stratum refit provenance remain UNVERIFIED independently, as in the original review.

The earlier findings below are retained as the audit trail; corrected items above supersede their original status.

**VERDICT: CONDITIONAL.** Primary saved-prediction arithmetic passes. Correct the reporting and provenance issues below before manuscript integration. This bounded review did not rerun 160 model fits or regenerate embeddings; those execution claims remain UNVERIFIED independently. No experiment/source/manuscript files were edited.

## Verified evidence

- Independently reconstructed all five GroupShuffleSplit test memberships from matched_table.csv: exact post-key agreement, zero train/test creator overlap. Saved predictions contain 6,954 test appearances, 4,732 unique posts and 241 unique creators, from the 7,046-post/358-creator input cohort.
- All six pooled Spearman scores reproduce to numerical precision. Independently reran 2,000 paired creator-cluster draws using seed 42, preserving each creator's appearances across seeds. Both primary 95% and 97.5% interval endpoints reproduce exactly: A+M minus A 95% [0.0210263445, 0.0834031763], adjusted [0.0174654687, 0.0894190462]; B_E5+M minus B_E5 95% [0.0037092589, 0.0378360878], adjusted [0.0019611909, 0.0407083218]. These intervals condition on the saved fitted models, not full retraining uncertainty.
- Independent macro point estimates reproduce: +0.0040132225 and -0.0039359262. Inspected common paired eligibility and joint creator bootstrap implementation; macro interval endpoints were not independently rerun.
- Independent rank decomposition reproduces B_E5 between/within 0.3864609254/0.0336603578 and B_E5+M 0.4083298870/0.0323892857. The descriptive changes are +0.0218689615 and -0.0012710722.
- Checkpoint has all 100 permutation/outer-seed/arm groups. Recomputed permutation means, sample SDs and ranges exactly; B_E5+M mean 0.4303560245, SD 0.0018060386. Inspected separate train/test within-creator complete-row shuffling.
- Transcript text and embedding file hashes match embedding_record.json. Existing eight tests pass with `python -B paper_upgrade/benchmark_scripts/test_task_b99_transcript_extension.py`.
- Source inspection: train-only target cap/share median and TF-IDF/SVD; fixed CatBoost settings; quality flags used for strata rather than model features. No forbidden hook feature observed.

## Required corrections

1. **Selection comparison mixes estimands.** Hardcoded full-cohort values are five-seed means from e2_seed_metrics.csv; matched values are correlations pooled over appearances. Use seed means on both sides (matched 0.3590513970/0.3731489833/0.4183463610 versus full 0.3613609996/0.3880959409/0.4260891379), or pool both from saved predictions. Call this a descriptive cross-cohort/protocol comparison, not an isolated causal selection effect. Regenerate CSV/report from source results, not rounded constants.
2. **Random NDCG is hardcoded incorrectly.** arm_metrics.csv uses 0.508. For the actual pooled y and current shifted-linear-gain convention, the exact random expectation is 0.5090489568: mean relevance times sum of discounts divided by ideal DCG. Compute the appropriate expectation for each reported population.
3. **Correct feature descriptions.** The reused public E5 cache embeds caption **plus normalized hashtags** (b72 source), not caption alone. The five time features are hour, sine/cosine hour, numeric weekday, weekend indicator—not five cyclic features. Correct DESIGN/report labels without changing the frozen experiment.
4. **Qualify interpretation.** Replace “confirming ... driven by ... rather than within-creator ranking gains” with “the descriptive covariance increment is between creators; these intervals provide no evidence of a macro within-creator improvement.” Neither analysis proves a mechanism or zero video-level signal. The permutation drop is descriptive, not 100 independent inferential units.
5. **Provenance and timing.** embedding_record lacks the required encoder revision/model-file hash; add hashes of the actual local encoder/tokenizer files and state historical revision remains UNVERIFIED unless recoverable. Cache branches reuse existing results without full manifest validation, so 930.94 seconds is a resumed invocation time, not established cumulative time for all fits. Record reuse and actual available logs; do not invent timing.
6. **Alignment test limitation.** The negative test only compares shuffled keys against original keys; it does not exercise an embedding-key binding. Add a real cache/manifest rejection test through the authorised implementation workflow. Current text/file hashes support present cache consistency but the test does not demonstrate the advertised pipeline protection.

Stratum refit values/attrition and complete training provenance remain UNVERIFIED in this narrow pass. Preserve them as exploratory and distinguish test appearances from unique videos. Primary pooled inference need not be refitted merely to fix the reporting issues above.

Required wording: **the team reports a manual spot-check of 200 items; design/results are not available to us.** This is not independent descriptor/transcript validation.
