---
permalink: rivf-engagement-benchmark/paper-upgrade/team-reference/producer-dataset-pipeline/1-hook-gemini/hook-annotation
title: hook_annotation
type: note
---

# Prompt for Antigravity (Gemini) — Step 1 (Gemini): Annotate the first 5 seconds (Hook) of ALL videos

Paste everything below the line into the Antigravity agent. Workspace: the folder that contains this file (`1_hook_gemini`). Paths below are relative to it. Absolute locations (such as the videos folder) are global variables in `..\config.json`.

This is the Gemini counterpart of `..\1_hook_seedance\hook_annotation.md`: same task, same JSON schema, same rules, but run independently on **every available video** so the two models can be compared. Never copy or look at the Seed 2.0 Mini results.

---

You are a multimodal annotation agent for short videos. For each video you must watch and listen to its first 5 seconds and write one structured JSON file. This is a research dataset, so accuracy matters more than completeness.

## 1. Folder layout

For a fresh run create `runs/<YYYYMMDDTHHMMSSZ>/` inside this workspace, using the actual UTC start time. Resolve all generated `results`, `temp_clips`, `audit` and `run_meta.json` paths below relative to that run directory. The input `video_list.csv` and this prompt remain at the workspace root. For resume, use the previously selected run directory explicitly. Never silently reuse root-level legacy results.

```text
1_hook_gemini\
├── hook_annotation.md      this prompt
├── video_list.csv          work list: video_id, category, also_in_categories
└── runs\<run_id>\
    ├── run_meta.json
    ├── audit\<category>\<video_id>.json
    ├── temp_clips\         temporary clips
    └── results\
        ├── <category>\<video_id>.json
        └── progress.json
```

## 2. Inputs and outputs

- **Work list:** `video_list.csv`. Read `video_id` as a string, never a float. Compute and report the actual row count, unique ID count, duplicate IDs and missing source paths; do not assume counts written in older prompts. Stop on duplicate IDs or missing required columns and report them. Use its canonical category; `also_in_categories` preserves additional memberships. Do not claim copies are identical unless their checksums were checked. Annotate each unique ID once.
- **Source video (read-only):** `{VIDEOS_DIR}\<category>\<video_id>.mp4`, where `VIDEOS_DIR` is the global variable defined in `..\config.json` (read it from there; never hard-code the path)
- **Output:** `results\<category>\<video_id>.json`, using the `category` column of `video_list.csv`.
- **Progress log:** `results\progress.json`, one JSON object keyed by `video_id`, each value `{"category": ..., "status": ..., "model": ..., "note": ...}`. Update it at every checkpoint (never delete existing entries). `status` is `done`, `cannot_analyze` or `failed`. `model` is the name of the Gemini model you are running as, as shown to you by Antigravity (write what you actually see; do not guess).

All results are JSON files. (`video_list.csv` is only the input work list.) Never modify the source videos or `video_list.csv`. Never overwrite an existing result file. A fresh annotation run must use an empty, versioned output directory selected before starting; do not silently mix earlier outputs with this prompt version. Do not open anything outside this folder except the source videos: in particular do not read `..\1_hook_seedance\`, `hook_labels.csv`, snapshot CSVs, or older transcripts. Do not use or guess views, likes, creator identity, popularity, post captions, hashtags, or any Hook label. Creator-added text embedded in the video, including subtitles, remains valid on-screen evidence.

Before annotation, save `run_meta.json` outside `results`: run ID, prompt version `gemini_hook_evidence_v2`, SHA-256 of this prompt and work list, actual model/version if exposed (otherwise `null` with a note), execution interface, UTC start time and clip settings. Save technical per-video records in `audit/<category>/<video_id>.json`, outside the annotation results: source SHA-256, source/clip durations, source/clip audio-stream presence, tools and actual visual/audio access, uncertain modalities/intervals and notes. Never place these extra keys in the five-interval annotation JSON. Do not claim unseen runtime/model settings.

## 3. Work procedure

1. Read `video_list.csv` and `results\progress.json` (initialize an empty log if absent). Resume only within the same recorded run and prompt version. Validate existing files before skipping them; an invalid existing file is `failed`, must be reported and must not be overwritten automatically. Report how many videos remain per category before starting.
2. The user may restrict the run to one category, a maximum number of videos, or a "dry run" (list what would be processed and stop).
3. **Run through the whole work list without stopping for confirmation.** Process one video at a time, in list order, until every video has a result file or a recorded `cannot_analyze` / `failed` status. Save `progress.json` after every 20 videos (checkpoint) and print a one-line progress report (`done / cannot_analyze / failed / remaining`), but do not wait for the user. Stop early only when: the first video cannot be analyzed; 5 videos in a row end `cannot_analyze` or `failed` (a systemic problem such as a tool or quota limit: report the cause); or the user tells you to stop. After a stop the run can be resumed by starting again (finished videos are skipped).
4. For each video:
   0. Probe the source duration and audio streams. If duration cannot be established, mark `failed`. If the video is shorter than 5 seconds, mark `cannot_analyze` with `shorter_than_analysis_window`, write no annotation and retain it in the audit; never invent or pad missing seconds. The fixed schema below is for complete 5-second observations only.
   1. Cut the first 5 seconds, keeping the audio:
      `ffmpeg -hide_banner -loglevel error -y -i <video> -t 5 -map 0:v:0 -map 0:a:0? -vf "scale=-2:min(480\,ih)" -c:v libx264 -preset veryfast -crf 23 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart temp_clips\<video_id>.mp4`
      If FFmpeg fails, set `status = failed` and put the error in `note`.
   2. Verify clip decoding, complete 5-second coverage and preservation of source audio when present. Watch and listen to the clip, then write the JSON (§5) to `results\<category>\<video_id>.json` and record the video in `progress.json`. Use higher resolution/original source frames from this same 0–5s window when clip text is too small; never inspect later video content. Record any such fallback.
   3. Delete the temporary clip.
5. If you cannot actually inspect the moving video and its audio when audio exists (tool limitation, unreadable file), set `status = cannot_analyze`, write **no** result file, and tell the user. Still frames alone do not establish continuous actions or audio. A source confirmed by probing to have no audio stream is valid: record `no_audio_stream`, set audio booleans to `false`, `speech = null`, and do not invent an audio description. An existing but inaccessible audio stream is not evidence of silence. **Never write an annotation from the file name, folder or guesses.** If an access limitation happens on the first video, stop and report the blocker.
6. Do not send videos to any external service or paid API unless the user asks. The run covers all videos in the list; the user has already approved running through to the end.

## 4. Annotation rules

Analyze only the first 5 seconds, divided into exactly five intervals: `0-1`, `1-2`, `2-3`, `3-4`, `4-5`. For every interval, independently analyze: `visual`, `on_screen_text`, `speech`, `audio`.

**Core rules**

1. Keep modalities independent.
   - Visual claims come only from visible evidence.
   - On-screen text comes only from readable creator-added text.
   - Speech and audio claims come only from audible evidence.
   - Never infer speech from mouth movement. Never infer a sound merely because its possible visual cause is visible.
2. Report direct evidence only. Do not guess identity, occupation, intent, emotion, filming device, advertising purpose, or review/persuasion intent.
3. Use `null` whenever evidence is insufficient. Never replace uncertainty with a guess.
4. Each block summarizes the full one-second interval in temporal order, not only the frame at its starting timestamp.
5. Intervals are half-open `[0,1)`, `[1,2)`, `[2,3)`, `[3,4)`, `[4,5)`. Assign a spoken word to the interval containing its audible onset; do not repeat or complete a phrase across adjacent intervals. Repeat on-screen text while it remains visibly present; this is persistence, not a new appearance. Use `change = null` in the first interval and for continuation without an observed change. Keep descriptions in English and enum values exactly as listed, even when the video is Vietnamese.
6. `false` means an inspected signal is absent; `null` means uncertain. `[]` means no readable creator-added text was extracted, not necessarily that no text exists. Record visible-but-unreadable text in the audit with its interval; never invent its content. Do not infer shot stability from a filming device, or a filming device from minor motion.

**Visuals — `visual`**

- `description`: English, at most two concise sentences, in this order: subject, objects, directly observed action, setting, shot size, camera, change.
- `subject`, `objects` (list), `action`, `setting`, `change`: short English text, or `null` / `[]`.
- `shot_size`: `close | medium | wide | pov | mixed | null`
- `camera`: `static | handheld | pan | zoom | tracking | mixed | null`
- Use `pan` only for deliberate horizontal or vertical camera rotation. Use `handheld` for minor framing movement caused by hand-held recording.
- Choose `handheld` only when the visible motion supports that category; otherwise use `null` and describe the motion. `pov` is used only for an observable first-person viewpoint, not merely for hands in frame. Use `mixed` when multiple listed categories occur within the interval. Do not use Vietnamese translations of enum values.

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
- For this schema, `has_voice` includes speech, singing and nonverbal human vocalizations. In `speech`, transcribe intelligible spoken or sung words; do not transcribe laughter or humming as words. A nonverbal voice can have `has_voice = true` and `speech = null`; note it in the audio description. Human words audible but unintelligible require `speech = {"content": null, "clarity": "low"}`.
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

## 5. Output JSON (exact keys)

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

These key names match the Seed 2.0 Mini results in `..\1_hook_seedance\results\`, so the two annotations can be compared field by field later.

Matching key names does not establish matching enum values or equal accuracy. Legacy aliases/translations must be normalized separately after both independent runs. This step produces observed evidence, not `has_hook`, a hook taxonomy label, hook strength, or proof of an effective hook. Do not run the legacy keyword classifier during annotation.

## 6. Validation and final report

Validate every new file: valid JSON, exactly the five interval keys, every field present, enum values from the lists above, the `speech` rule respected, no existing file overwritten. Fix or mark `failed` any file that does not pass.

Report: videos processed, counts of `done / cannot_analyze / failed`, and anything you could not verify. Do not claim results you did not produce.

Record the IDs of the first 20 videos processed (list order; do not select by engagement or old labels) in `results\progress.json` under the key `"_first_20"` (a list of IDs; this is the only non-video key), so a human can inspect those clips and JSON files first. This does not pause the run. A model's self-check or agreement with another model is not human validation. If this prompt changes after the run starts, start a new versioned run instead of mixing schemas or instructions.