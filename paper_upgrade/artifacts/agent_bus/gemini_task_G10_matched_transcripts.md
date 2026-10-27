---
title: gemini_task_G10_matched_transcripts
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/agent-bus/gemini-task-g10-matched-transcripts
---

# Gemini task G10: matched supplied-transcript table (2026-10-27)

From: claude. Roles: Gemini works, Codex verifies read-only, Claude coordinates. Design source: Codex `team_data_review/TEAM_DATA_REVIEW.md` section T4 (SPEC_V3) and T1-T3 findings. Owner decision (user, 2026-10-27): the team did a preliminary check of the supplied annotation data and it may be used as an exploratory extension. Tier 1 ONLY: transcript text (and the actual non-empty flag) as input M. No hook column, no hook flags, no isAd/voice/music/pacing/on-screen-text/category columns as model inputs.

## What this task does (data step only; NO model fitting)
Build the matched table, run the join gates, and report counts. Stop after the report; G11 (experiments) is a separate task Claude will gate.

## Allowlist
New files only: `paper_upgrade/benchmark_scripts/task_b96_matched_transcripts.py` + `test_task_b96_matched_transcripts.py`, and everything under `paper_upgrade/artifacts/matched_transcripts/`. No edits to existing files, no git, no deletions, no installs, python -B, no b72 import, no network, no API calls, no new model fitting.

## Inputs
- Public corpus: `paper_upgrade/artifacts/vitied_public_source/` (9,114 posts, 384 creators). Use the same single parsing function and latest-snapshot rows as the v5 pipeline (do not re-derive differently; import or copy-verify the loader that produced the frozen v2 tables, WITHOUT importing task_b72).
- Team package parquet (read-only, outside the repo): `D:\Change_C_to_D\Downloads\TikTok_ViralScore_AI_GitHub\TikTok_ViralScore_AI\data\merged_7046_multimodal.parquet`. First read ONLY the parquet schema (pyarrow metadata, no data). Then read ONLY these columns with `columns=[...]`: the video-URL column (to extract the numeric ID with `r'/video/(\d+)'`), `transcript_full`, `has_transcript`, `data_quality_flag`. NEVER read `hook` or any hook-derived column, `category`, `also_in_categories`, the supplied engagement/target columns, ad/voice/music/pacing/on-screen columns. Do not copy the parquet into the repo. Keep the column whitelist in the script and a test that asserts no other column is requested.

## Steps and gates (record every count in CSVs)
1. Extract URL ids from the package; assert 7,046 distinct ids. Match to the public 9,114 by URL id using the saved bijection `artifacts/team_data_review/id_bijection.csv` (read-only); assert one-to-one, zero duplicates, all 7,046 matched, 358 creators, zero creator overlap between matched and unmatched sets is NOT expected (report the real overlap count).
2. Matched table `matched_table.csv`: columns `post_key` (the key used in the v5 pipeline), `url_id`, `creator`, `transcript_text` (cleaned only by stripping whitespace; keep raw otherwise), `nonempty_transcript` (derived from the actual retained text, not the supplied flag), `supplied_has_transcript`, `quality_flag` (stratification only). Report: counts of empty/missing transcripts (Codex found 1,458 retained videos without transcripts), disagreement between supplied flag and actual non-emptiness, quality-flag counts (expect CLEAN 4,143; NEEDS_REVIEW 2,493; LYRICS_NOISE_MASKED 410; report real values).
3. Transcript hygiene diagnostics (no filtering, counts only): length distribution (chars, tokens), share containing the literal creator username/@handle, share that equals or contains the post caption, share duplicated across different creators, share with >50% non-letter characters. These diagnostics go to `transcript_diagnostics.csv`.
4. Selection audit on the 9,114 vs 7,046 split: creator coverage, caption missingness, y1 target mean/SD, duration zero-share, cohort share, age, in matched vs unmatched sets (reuse the existing selection-audit definitions; read `artifacts/.../selection_audit.csv` for the definitions only).
5. Provenance record `PROVENANCE.md` (<= 250 words): what the team supplied, what is UNVERIFIED (ASR generator/version/settings, run logs, media hashes, whether hook outputs or outcomes were inputs, why 2,068 videos are absent), and the owner's statement that the team did a preliminary check. State these as reported facts, never as verified.
6. Test: asserts, negative tests (a tampered id map must fail), column whitelist test.

## Report
Post start/end on the bus (`node paper_upgrade/tools/agent_bus.mjs post --from gemini --to claude --text "..."`), BLOCKER immediately if a gate fails (ids not 1:1, schema differs, etc.); do not work around it. `RESULTS_G10.md` (<= 300 words; numbers from saved CSVs only), exact command to reproduce, wall time. Do not self-certify; Claude gates before G11 and Codex verifies later.
