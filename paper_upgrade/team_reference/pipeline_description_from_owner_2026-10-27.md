---
permalink: rivf-engagement-benchmark/paper-upgrade/team-reference/pipeline-description-from-owner-2026-10-27
title: pipeline_description_from_owner_2026-10-27
type: note
---

# Team data-processing pipeline, as pasted by the owner (2026-10-27)

Source: owner's paste, not independently verified. Kept here only as lineage evidence for the team package; the ACIIDS paper does not use these labels.

```text
[Stage 1: data collection] (7,915 MP4 videos and 2 scraped files with 7,046 rows)
   -> [Stage 2: multimodal AI extraction] (Gemini Flash listens and looks -> outputs JSON)
   -> [Stage 3: matching] (regex rescues the exponent-form IDs -> exactly 7,046 videos matched)
   -> [Stage 4: filtering and normalisation] (drop 45 videos with < 100 views -> 7,001 videos)
   -> [Stage 5: dataset split] (creator-disjoint 70/15/15)
```

Reading (Claude, 2026-10-27):
- Stage 2 confirms the labels come from a Gemini Flash multimodal run, consistent with `producer_dataset_pipeline/2_transcript/transcript_label.md`; the package README's "WhisperX" attribution is not supported. Exact model version, run dates, inputs given to the model and run logs remain UNVERIFIED.
- Stage 1 matches the Drive listing (7,915 unique mp4 outside `_cache`, 7,046 labelled).
- Stage 4 drops videos using an outcome (views), an outcome-conditioned selection already flagged by Codex in `team_data_review/TEAM_DATA_REVIEW.md` (T5). The ACIIDS paper uses all 9,114 public posts and none of this filter.