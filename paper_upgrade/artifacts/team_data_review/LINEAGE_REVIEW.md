---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/team-data-review/lineage-review
title: LINEAGE_REVIEW
type: note
---

# Lineage review — L1–L4

Producer files were read as text; no producer script, model or API was run. Source excerpts/line numbers: `lineage_source_evidence.csv`. Package checks: `lineage_domains.csv`, `lineage_schema_checks.csv`. The repo documents a proposed workflow, not proof it generated the delivered parquet.

## L1 — Column map

`lineage_column_map.csv` maps all 27 appended columns plus `hook`, with file/section references. Abbreviations below: T = `2_transcript/transcript_label.md`; H = both `1_hook_*/hook_annotation.md`.

| Columns | Identified source / limitation |
|---|---|
| `hook` | H output schemas; legacy aliases in `_archive/prompt_template.py`; actual run **UNVERIFIED**. |
| `post_day_int` | No producer; weekday derivation possible. |
| `category`, `also_in_categories` | Work-list fields, including `2_transcript/video_list.csv`; category echoed by T §6. Additional memberships need not originate from hook outputs. |
| `duration_s` | T §§3,6: ffprobe duration. |
| `has_transcript`, `has_voice`, `script_type`, `has_background_music`, `language`, `transcript_full` | T §§4,6 direct fields. |
| `isAd_transcript`, `isAd_frames`, `isAd`, `ad_basis`, `ad_confidence`, `needs_review` | T §§5–6 direct fields. |
| `is_lyrics_only`, `words_per_second` | Potential derivations from script type or transcript/duration; implementation **UNVERIFIED**. |
| `num_frames_extracted`, `num_commercial_cues`, `first_ad_cue_time_ratio` | Potential T §§5.2,6 frame-count/cue/time derivations; implementation **UNVERIFIED**. |
| `on_screen_text`, `has_visual_transition` | H text/change fields could supply evidence; no identified flattening/aggregation producer; not T outputs. |
| `video_pacing`, `ad_sentiment`, `audio_nature`, `data_quality_flag` | No identified producer or corresponding enum, including archives. |

Observed script_type/ad_basis/ad_confidence domains fit T enums. However, 81 has_transcript flags disagree with nonempty transcript text; 1,406 language values are literal `none` rather than T's no-transcript null. Three null-transcript/false-frame rows have high confidence, exceeding §5.3's ceiling. Lyrics-only flag exactly matches script_type=lyrics, consistent with derivation but not proof. Pacing/sentiment/audio-nature enums cannot be direct T output; hook shot-size `medium` does not establish pacing. Thus the parquet is not an unchanged conforming v2 export; its normalization/merge history remains **UNVERIFIED**.

## L2 — Independence and defects

T §2 forbids earlier transcripts/hooks, captions, hashtags, creator names and engagement metadata. Gemini-hook §§2–4 similarly forbids these; Seed-hook §1 and archived runner read snapshots/hooks for skipping, exposing existing outputs and metadata to the process despite prompt restrictions. `_archive/prompt_antigravity_gemini.md` forbids prior labels. The full-backup prompt instead inspects the whole project and later compares prior rule labels; its workflow requires stage isolation, not blanket independence. Human-review §3 properly locks blind labels before exposing machines, but implementation is absent. The clip script uses float-based ID recovery and last-folder-wins category mapping, contrary to stronger manifest requirements.

T improves promotion-versus-sponsorship distinctions and preserves uncertainty. Remaining risks: category-bearing paths expose domain; pitch examples can anchor domain judgments; sparse frames miss cues; self-confidence is uncalibrated; null-to-false coercion biases negatives. Quality/lyrics fields suggest postprocessing, not necessarily hook merging. No current prompt proves historical execution isolation.

## L3 — Revised gate

**Current wording:** “Supplied full-video text, described by the producer as Gemini transcription; prompt-level lineage partly documented, execution and merge lineage unverified.” Do not call it WhisperX, verified ASR, or hook-independent text. Actual model provenance is **UNVERIFIED**.

Request the generating run's `run_meta.json`, matching prompt/work-list versions, `audit/<category>/*.json`, `results/progress.json`, raw `results/<category>/*.json`, and exact parquet-building/cleaning code with hashes. Request 30 proposed stratified spot-check videos with source media and matching artifacts, including empty, lyrics, review and schema-conflict cases; sample independently of outcomes. This proposed sample audits linkage, not population accuracy.

**Pass:** reconcile all modelled rows and transformations, source/run hashes and isolation records; spot-check without unresolved contradictions. Claim “separately generated under documented isolation,” not demonstrated absence of contamination. **Conditional-pass:** owner explicitly approves internal exploratory supplied-text benchmarking with unverified-lineage labels, no media-independence claim. **Stop:** failed joins, outcome-dependent text, mixed unidentified sources, or unapproved substitution. Missing lineage blocks publication as an independent media budget.

## L4 — Plan amendments

Amendments are recorded here; PLAN_REVIEW.md remains unchanged. Rename M “supplied-transcript E5”; keep derived availability-only control. Exclude promotion flags, pacing, sentiment, audio-nature, hook and process fields; promotion/domain proxies remain unresolved. P0 resolves evidence or records owner-approved conditional scope; verification precedes manuscript drafting. Option (b) is acceptable only for explicitly approved internal exploration, not an automatic downgrade that clears the earlier publication gate. New verified transcription requires a separately authorized run; this review authorizes none. Config's TIDES-named path does not establish local TIDES availability.