---
permalink: rivf-engagement-benchmark/paper-upgrade/team-reference/producer-dataset-pipeline/readme
title: README
type: note
---

# DataSetViralScore

Pipeline for labeling the first five seconds (Hook) of Vietnamese TikTok videos, in three steps:

```text
1_hook_seedance/       Step 1a  Hook annotation prompt (Seed 2.0 Mini results already produced)
1_hook_gemini/         Step 1b  Hook annotation prompt for Gemini (Antigravity) + video_list.csv
2_transcript/          Step 2   Full-video transcript + isAd label prompt + video_list.csv
3_hook_verification/   Step 3   Human hook review prompt + cut_hook_videos.py
_archive/              Original scripts and earlier prompt drafts
```

Each step has its own `results/` folder (JSON files). Videos, results, snapshots and clips are not tracked in this repository (see `.gitignore`).