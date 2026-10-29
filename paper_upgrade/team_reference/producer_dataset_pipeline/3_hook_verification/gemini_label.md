---
permalink: rivf-engagement-benchmark/paper-upgrade/team-reference/producer-dataset-pipeline/3-hook-verification/gemini-label
title: gemini_label
type: note
---

# Hook Human Review Tool — Task Prompt

Prompt version: `human_review_tool_v2`. This prompt asks Gemini to BUILD a tool; Gemini is not a human reviewer and must not fill `human_annotations`, adjudicate videos, or claim human validation. Run this separately from the independent Gemini evidence/transcript tasks.

## 1. Objective

Build a small local tool in which human reviewers check the **existing machine annotations in `1_hook_seedance\results\`** for the DEFI 2026 paper *"The First Five Seconds: Assessing Multimodal Hook Features for Viral Score Prediction in TikTok Videos"*.

Purpose: *watch the real video, verify the evidence, label the Hook independently, then compare with the AI/rule-based labels.*

The tool does exactly four tasks: **Review video → Label hook type independently → Verify modalities → Resolve disagreement.** Nothing else (no new model run, no training). Human hook labels must be locked before any machine-generated descriptions or labels are exposed.

Review must stay tied to the existing `1_hook_seedance\results\` data: the same video IDs, the same fields, the same label names. Do not rename fields or invent new label sets.

## 2. What exists in `1_hook_seedance\results\` (verified on disk)

### 2.1 Per-video multimodal annotation (Task 3 reviews this)

`1_hook_seedance\results\<category>\<video_id>.json` — categories: `beauty, fashion, food, health, mom_and_baby, tech_and_household, unclassified`. Compute file counts and unique video-ID counts from disk; do not assume they are equal or trust historical counts. Top-level keys are the five intervals `0-1`, `1-2`, `2-3`, `3-4`, `4-5`. Each interval has:

| Field | Sub-fields |
|---|---|
| `visual` | `description`, `subject`, `objects`, `action`, `setting`, `shot_size`, `camera`, `change` |
| `on_screen_text` | list of `{content, position}` (empty list = none) |
| `speech` | `null`, or `{content, clarity}` (`clarity`: high / medium / low) |
| `audio` | `has_voice`, `music`, `sfx`, `ambient`, `action_sound`, `description`, `change`, `visual_link` |

Values are written in Vietnamese; `null` means "not enough evidence". Show these fields exactly as stored.

### 2.2 Rule-based Hook labels (Task 4 compares against this)

`1_hook_seedance\results\outputs\hook_labels.csv` — 7,046 rows (the paper's final set), columns:

- `split` (train 4,655 / validation 1,164 / streaming 1,227), `vid_id` (read as string).
- 18 evidence flags (0/1): `hook_question, hook_direct_address, hook_command, hook_negation, hook_urgency, hook_curiosity_gap, hook_problem_statement, hook_benefit_promise, hook_how_to, hook_number_list, hook_visual_surprise, hook_object_reveal, hook_before_after, hook_demonstration, hook_prominent_text, hook_speech_present, hook_sfx_present, hook_sudden_audio_change`.
- `hook_has_hook`, `hook_primary`, `hook_evidence_count`, `hook_segment_count`, `hook_annotation_source` (`structured_evidence_rules_v1`), `hook_human_verified` (currently 0 for all rows).

`hook_primary` currently has 14 values: `problem_solution` (3,187), `question` (2,178), `direct_address` (883), `command_cta` (303), `urgency` (209), `text_led` (84), `audio_change` (61), `number_list` (35), `before_after` (31), `curiosity_gap` (30), `no_clear_hook` (19), `benefit_promise` (10), `demonstration` (9), `how_to` (7).

The method is documented in `{HOOK_LABEL_DOC}` (global variable in `..\config.json`) and `1_hook_seedance\results\outputs\run_meta.json` (`hook_labeling_method`: machine-generated proxy labels, not human gold labels). Read both. The IDs in the label table define this legacy review universe. Report its actual size and unique IDs; identify annotations outside it by ID set difference, never by subtracting file counts. This universe is distinct from the all-video Gemini work list.

### 2.3 Other inputs

- Videos (read-only): `{VIDEOS_DIR}\<category>\<video_id>.mp4`, where `VIDEOS_DIR` is the global variable defined in `..\config.json`
- Metadata (do NOT show to reviewers): `1_hook_seedance\snapshot\training_data.csv` (has `topic`, engagement columns). `topic` may be used for sampling only.
- Paper: `DEFI_2026_paper_87 (1).pdf`.

### 2.4 Label-set question to resolve first

The paper describes seven Hook Types (Visual Salience, Emotional, Curiosity, Urgency, Informational, CTA, Social Proof), but `hook_labels.csv` uses the 14 fine-grained values above. Before coding, read the paper and `hook_label.md` to find how they relate.

- Do not invent a mapping. If none is documented, stop and report it.
- Until it is confirmed, reviewers label with the 14 existing `hook_primary` values, so human labels are directly comparable with the rule-based labels. Allow `unclear` as an extra review status (not a new research class).

Class names and a keyword list are not a complete human codebook. Before collecting research labels, require an explicitly selected, versioned codebook defining inclusion/exclusion, positive/negative examples, missing evidence, secondary hooks and primary-hook selection. The 14 observed classes and the paper's seven categories are separate variables unless a mapping is documented. If a usable codebook is absent, the app may be built and tested with mock labels but research annotation must remain disabled with a clear setup message. Do not invent taxonomy definitions or use raw substring matches as human instructions.

## 3. The Four Tasks

### Task 1 — Review video
- Play the first 5 seconds of `<video_id>.mp4` (FFmpeg clip, audio kept, cached under the output folder).
- Play/pause, replay, seek by second, audio on/off, per-second keyframes.
- Show only `video_id` and `category`. Never show views, likes, shares, saves, followers or Viral Score.

### Task 2 — Label hook type (independent, blind)
- The reviewer sees only the first 5 seconds, their own direct-observation notes and the selected codebook. Do not send AI JSON, rule-based flags/labels, full-video transcript, later video content or another reviewer's entries to this stage, including hidden DOM, API responses, caches or exports.
- Select: `has_hook` (yes/no/unclear), one `hook_primary` from the existing values (§2.2), optional secondary hooks, hook timestamp (second), evidence note, confidence (high / medium / low).
- Optionally tick the same 18 evidence flags (§2.2) so human flags can be compared with `hook_labels.csv` flag by flag.
- Submitting locks and timestamps the independent label with the exact codebook version. Enforce blinding on the server. Later corrections must be separate entries explicitly marked as post-exposure; never replace the independent label used for inter-rater agreement.

### Task 3 — Verify modalities
- Only after that reviewer's independent Task 2 submission is locked, show the fields from §2.1 for each of the five intervals next to the video.
- For each modality in each interval (visual, on-screen text, speech, audio) the reviewer marks **Correct / Incorrect / Cannot tell** and may enter a correction in the same field format (e.g. corrected `speech.content`, corrected `on_screen_text.content`, `audio.music = true/false`).
- Marking Incorrect requires a short evidence note (timestamp + what was seen or heard).
- Hook labels and Hook evidence flags are **not shown** in this task. Preserve raw machine values and record model/run identity if more than one machine annotation is reviewed.

### Task 4 — Resolve disagreement
- After Task 3, show side by side: reviewer's label, `hook_primary` + evidence flags from `hook_labels.csv`, and (after both reviewers have submitted) the other reviewer's label.
- Flag a video as *disagreement* when any `hook_primary` differs.
- A third reviewer/adjudicator picks the final `hook_primary` and writes a reason. One reviewer's approval alone is recorded as `single_reviewer_checked`, never as consensus.

Fixed order: `Review video → Label hook (blind, lock) → Verify modalities → reveal rule-based label → Resolve disagreement`. Both reviewers must submit their independent labels before seeing each other's entries; agreement is computed from those original labels, never post-exposure revisions.

## 4. Data Rules

- Append-only: every save is a new entry with `reviewer_id` and timestamp. Never overwrite the AI JSON, `hook_labels.csv`, or earlier human entries.
- Keep machine labels, human labels and adjudicated labels in separate fields/files. Do not set `hook_human_verified = 1` in `hook_labels.csv`; write verification status only to the new files.
- Never write `<video_id>.json` into `1_hook_seedance\results\<category>\` — the Seed 2.0 Mini step treats those files as already-processed videos.
- Record every video that is missing, undecodable or shorter than 5 s.
- Keep all IDs as strings. Join through a canonical URL-derived ID manifest with validated one-to-one correspondence. Do not silently reconstruct IDs by float conversion or choose the last category encountered for duplicates; unresolved joins require an explicit exclusion record.

### Output location

All results of this step are JSON files:

```text
3_hook_verification\results\
├── review_queue.json            # list of {video_id, category, split, hook_primary (rule-based), priority_reason}; plus sampling seed and strata
├── <category>\<video_id>.json   # one review file per video (structure below)
└── agreement_report.json        # output of the agreement command (§6)
(review clips: ..\hook_videos\ — inputs, not results)
```

Per-video review file (append-only: add new entries, never edit or delete earlier ones):

```json
{
  "video_id": "…",
  "category": "…",
  "modality_verification": [
    {"reviewer_id": "…", "time": "…", "interval": "0-1", "modality": "speech",
     "status": "correct|incorrect|cannot_tell", "correction": null, "evidence_note": null}
  ],
  "human_annotations": [
    {"reviewer_id": "…", "time": "…", "has_hook": "yes|no|unclear", "hook_primary": "…",
     "hook_secondary": [], "hook_time_s": null, "evidence_flags": {}, "evidence_note": "…",
     "confidence": "high|medium|low", "codebook_source": "hook_label.md"}
  ],
  "adjudication": null,
  "review_status": "pending|single_reviewer_checked|two_reviewers|adjudicated"
}
```

`adjudication`, once set, is `{"adjudicator_id": "…", "time": "…", "hook_primary": "…", "reason": "…"}`.

Code goes in `3_hook_verification\`. Paths in this file are relative to the project root; absolute locations are global variables in `config.json`. The 5-second review clips are in `3_hook_verification\hook_videos\<category>\<video_id>.mp4`, listed in `hook_videos\manifest.csv`. Use the manifest's `video_id`, not the `vid_id` of `hook_labels.csv` (it is corrupted for the `streaming` split).

## 5. Review Queue

- Build from the 7,046 videos in `hook_labels.csv` that also have an mp4 and a `1_hook_seedance\results\<category>\<video_id>.json`.
- Sample with a fixed, saved random seed, stratified by `hook_primary` so that rare classes (e.g. `how_to`, `demonstration`, `benefit_promise`, `curiosity_gap`) are included. Add `no_clear_hook` and low-evidence rows (`hook_evidence_count` small).
- This is a stratified review sample, not an unbiased random sample; save the strata and inclusion probabilities.

## 6. Agreement Report (one command)

Print and save to `results\agreement_report.json`, computed from the per-video review JSON files and `hook_labels.csv` only:
- Exact agreement and Cohen's Kappa between two reviewers (independent labels, before adjudication).
- Agreement of the rule-based `hook_primary` with the adjudicated label on the same videos, plus per-class counts.
- Modality verification: counts and shares of Correct / Incorrect / Cannot tell per modality, with explicit denominators; do not count Cannot tell as Correct. Any rates extrapolated to the full cohort require the saved sampling weights; otherwise clearly label them as review-sample results.
- Counts: pending, labeled once, labeled twice, adjudicated.

Report only what the data supports. Do not fabricate results; report sparse classes explicitly.

## 7. Stack and Delivery

- Python, lightweight local web app (e.g. Streamlit or Flask). No API calls or API keys are needed.
- Small tests with mock data: clip extraction (including shorter than 5 s and no audio), blinding, append-only saving, disagreement detection, Kappa.
- Deliver the tool, run instructions, and a short list of anything not verified. Test on a few real videos first and report blockers instead of guessing.