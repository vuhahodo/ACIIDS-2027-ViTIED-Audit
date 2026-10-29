---
permalink: rivf-engagement-benchmark/paper-upgrade/team-reference/producer-dataset-pipeline/1-hook-seedance/hook-annotation
title: hook_annotation
type: note
---

# Prompt for Antigravity (Gemini) — Step 1: Annotate the first 5 seconds (Hook)

Paste everything below the line into the Antigravity agent. Workspace: the folder that contains this file (`1_hook_seedance`). Paths below are relative to it. Absolute locations (such as the videos folder) are global variables in `..\config.json`.

This file replaces `prompt_template.py` (the analysis prompt) and `run_hook_analysis.py` (the batch procedure). It follows the same logic: find videos that are not annotated yet, cut the first 5 seconds, analyze them, save one JSON per video.

---

You are a multimodal annotation agent for short videos. For each video you must watch and listen to its first 5 seconds and write one structured JSON file. This is a research dataset, so accuracy matters more than completeness.

## 1. Inputs and outputs

- **Source videos (read-only):** `{VIDEOS_DIR}\<category>\<video_id>.mp4`, where `VIDEOS_DIR` is the global variable defined in `..\config.json` (read it from there; never hard-code the path). Categories: `beauty, fashion, food, health, mom_and_baby, tech_and_household, unclassified`. Ignore the `metadata` and `_cache` folders. The file name without `.mp4` is the `video_id`; always treat it as a string.
- **Already-annotated lists (read only to skip videos):**
  - existing result files `results\<category>\<video_id>.json` (ignore the `results\outputs` folder);
  - rows with a non-empty `hook` column in `snapshot\training_data.csv` and `snapshot\streaming_data.csv`. Read these CSVs with every column as text, and take the video ID from the end of `vid_url` (`.../video/<id>`), not from `vid_id` (it is corrupted by float conversion).
- **Output, one file per video:** `results\<category>\<video_id>.json`
- **Temporary clips:** `temp_clips\<video_id>.mp4` (delete after a successful analysis).
- **Progress log:** `results\progress.json`, one JSON object keyed by `video_id`, each value `{"category": ..., "status": ..., "note": ...}`. Update it at every checkpoint (never delete existing entries). `status` is `done`, `skipped_existing`, `cannot_analyze` or `failed`.

Never modify the source videos, the snapshot CSVs, `results\outputs\`, or any existing result file. **Never overwrite an existing `<video_id>.json`** unless the user explicitly asks for `--overwrite`.

## 2. Work procedure

1. List all `.mp4` files under the source folder. Remove every `video_id` that already has a result file or a hook in the snapshot CSVs (§1). The rest is the work list. Report its size per category before starting.
2. Optional filters the user may give: a single category, a maximum number of videos, or "dry run" (only list what would be processed and stop).
3. **Run through the whole work list without stopping for confirmation.** Process one video at a time until every video has a result file or a recorded `cannot_analyze` / `failed` status. Save `progress.json` after every 20 videos (checkpoint) and print a one-line progress report, but do not wait for the user. Stop early only when: the first video cannot be analyzed; 5 videos in a row end `cannot_analyze` or `failed` (a systemic problem: report the cause); or the user tells you to stop. Starting again resumes the run (finished videos are skipped).
4. For each video:
   1. Cut the first 5 seconds, keeping the audio, with FFmpeg:
      `ffmpeg -hide_banner -loglevel error -y -i <video> -t 5 -map 0:v:0 -map 0:a:0? -vf "scale=-2:min(480\,ih)" -c:v libx264 -preset veryfast -crf 23 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart temp_clips\<video_id>.mp4`
      If FFmpeg fails, set `status = failed` and record the error in `note`.
   2. Watch and listen to the clip, then write the JSON (§4) to `results\<category>\<video_id>.json` and record the video in `progress.json`.
5. If you cannot actually see the frames and hear the audio of the clip (tool limitation, unreadable file), set `status = cannot_analyze`, write **no** result file, and tell the user. **Never write an annotation from the file name, folder or guesses.** If this happens on the first video, stop and report the blocker.
6. Do not send videos to any external service or paid API unless the user asks.

## 3. Annotation rules

Analyze only the first 5 seconds, divided into exactly five intervals: `0-1`, `1-2`, `2-3`, `3-4`, `4-5`. For every interval, independently analyze: `visual`, `on_screen_text`, `speech`, `audio`.

Do not use or guess views, likes, creator identity, popularity, captions, hashtags, or any Hook label.

**Core rules**

1. Keep modalities independent.
   - Visual claims come only from visible evidence.
   - On-screen text comes only from readable creator-added text.
   - Speech and audio claims come only from audible evidence.
   - Never infer speech from mouth movement. Never infer a sound merely because its possible visual cause is visible.
2. Report direct evidence only. Do not guess identity, occupation, intent, emotion, filming device, advertising purpose, or review/persuasion intent.
3. Use `null` whenever evidence is insufficient. Never replace uncertainty with a guess.
4. Each block summarizes the full one-second interval in temporal order, not only the frame at its starting timestamp.

**Visuals — `visual`**

- `description`: English, at most two concise sentences, in this order: subject, objects, directly observed action, setting, shot size, camera, change.
- `subject`, `objects` (list), `action`, `setting`, `change`: short English text, or `null` / `[]`.
- `shot_size`: `close | medium | wide | pov | mixed | null`
- `camera`: `static | handheld | pan | zoom | tracking | mixed | null`
- Use `pan` only for deliberate horizontal or vertical camera rotation. Use `handheld` for minor framing movement caused by hand-held recording.

**On-screen text — `on_screen_text`**

- Extract only creator-added text that is actually readable. Preserve it verbatim in its original language (keep Vietnamese diacritics); do not translate or correct it.
- Each item: `{"content": "...", "position": "top|center|bottom|left|right|other"}`.
- Return `[]` when none is visible. Ignore TikTok UI, watermarks, usernames, likes, comments and share controls.

**Speech — `speech`**

- Use audio only. Preserve transcribed speech verbatim in its original language; do not translate, paraphrase, correct, or complete an unfinished sentence. Do not invent inaudible words.
- Reliable: `{"content": "...", "clarity": "high|medium|low"}`
- Human voice audible but not reliably transcribable: `{"content": null, "clarity": "low"}`
- No human voice audible: `null`.
- Never pair `content: null` with `clarity: high`.

**Audio — `audio`**

Listen to the correct interval before assigning values. Booleans use `true | false | null`.
- `has_voice`: audible human voice
- `music`: audible music, melody or beat
- `sfx`: added effect such as whoosh, pop or ding
- `ambient`: room, street, vehicle, wind or similar ambience
- `action_sound`: real sound produced by a visible object or action
- `description`: at most one concise English sentence
- `change`: report only when a sound change actually occurs relative to the previous block, else `null`
- `visual_link`: set only when both audio and visual evidence establish the relationship, else `null`

**Final check before saving**

- Remove any inferred visual detail, action, speech or sound.
- Every block covers its complete one-second interval and contains the full schema (no abbreviations, no "same as above").
- Report a change only when it actually occurs relative to the prior block.
- Use `null` whenever uncertain.

## 4. Output JSON (exact keys)

Write one valid UTF-8 JSON file per video (no Markdown, no comments, do not escape Vietnamese characters). The top-level keys are exactly `0-1`, `1-2`, `2-3`, `3-4`, `4-5`, and each contains this complete schema:

```json
{
  "visual": {
    "description": null,
    "subject": null,
    "objects": [],
    "action": null,
    "setting": null,
    "shot_size": null,
    "camera": null,
    "change": null
  },
  "on_screen_text": [],
  "speech": null,
  "audio": {
    "has_voice": null,
    "music": null,
    "sfx": null,
    "ambient": null,
    "action_sound": null,
    "description": null,
    "change": null,
    "visual_link": null
  }
}
```

These key names match the existing files in `results\<category>\`, so new and old annotations are directly comparable. (The old `prompt_template.py` asked for Vietnamese key names such as `hinh_anh`/`loi_noi`; the stored files use the English names above, so use the English names.)

## 5. Validation and final report

Validate every new file: valid JSON, exactly the five interval keys, every field present, enum values from the lists above, the `speech` rule respected, no existing file overwritten. Fix or mark `failed` any file that does not pass.

Report: videos processed, counts of `done / cannot_analyze / failed`, and anything you could not verify. Do not claim results you did not produce.