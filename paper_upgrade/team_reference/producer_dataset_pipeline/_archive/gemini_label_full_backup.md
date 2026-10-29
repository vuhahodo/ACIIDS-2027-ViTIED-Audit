---
permalink: rivf-engagement-benchmark/paper-upgrade/team-reference/producer-dataset-pipeline/archive/gemini-label-full-backup
title: gemini_label_full_backup
type: note
---

## 1. Role and Objective

You are a Senior AI Engineer, Multimodal AI Researcher, Data Engineer, and Research Software Developer.

Your task is to inspect the existing research project and implement a complete, reproducible **Gemini-based Multimodal Hook Annotation and Human Verification Pipeline** for the research paper:

**"The First Five Seconds: Assessing Multimodal Hook Features for Viral Score Prediction in TikTok Videos" (DEFI 2026).**

The existing paper analyzes 7,046 Vietnamese TikTok videos using multimodal information extracted from the first five seconds.

Currently, the research pipeline uses ByteDance Seed 2.0 Mini (`seed-2-0-mini-260428`, via the BytePlus Ark Responses API) for multimodal annotation and a rule-based codebook for classifying seven Hook Types. (Earlier drafts called this "Seedance 2.0 Mini"; the code in `run_hook_analysis.py` shows the model is Seed 2.0 Mini. Use the name found in the code and the paper.)

The major methodological limitation is that Hook Types have not been independently verified by human annotators.

We want to introduce a new workflow:

**Gemini automatically performs all initial video analysis, multimodal extraction, Hook classification, evidence generation, and quality checks. Human reviewers subsequently verify and correct Gemini's outputs.**

Do not require humans to perform initial labeling.

Human participation occurs only after Gemini has generated and saved its complete annotations.

The system must distinguish between:

- AI-generated annotations.
- AI confidence and quality checks.
- Human-reviewed annotations.
- Adjudicated annotations.
- Final verified research data.

Never present Gemini annotations as human-verified ground truth before review.

---

## 2. Mandatory Project Inspection

Before implementing anything:

1. Inspect the entire existing project structure.
2. Locate the original TikTok dataset.
3. Identify where videos are stored.
4. Inspect the current video preprocessing and multimodal extraction pipeline.
5. Find the existing Seedance 2.0 Mini implementation.
6. Identify the current Hook feature engineering logic.
7. Identify the existing rule-based Hook classification codebook.
8. Inspect existing dataset schemas and output files.
9. Identify the existing model training and evaluation pipeline.
10. Read the DEFI 2026 paper and preserve its experimental definitions.

Do not invent existing paths or configurations.

Reuse existing modules where appropriate.

Avoid breaking existing experiments.

Create a migration-compatible implementation.

Document all changes.

---

## 2A. Verified Project Layout (inspected on disk)

These paths and facts were checked in the file system. Treat them as the starting point, but re-verify before use.

### Input: source videos (read-only)

```text
D:\NCKH\TIDES-TikTok-Influencer-dataset\TikTok\data-vitied\videos\
├── beauty\               2,568 .mp4
├── fashion\              2,022 .mp4  (+1 .jsonl)
├── food\                   409 .mp4  (+1 .jsonl)
├── health\               1,175 .mp4
├── mom_and_baby\         1,367 .mp4
├── tech_and_household\     956 .mp4
├── unclassified\           166 .mp4  (+ download-retry subfolders)
├── metadata\             download_log.csv, video_index.csv, *.jsonl, *.log
└── _cache\               6 .mp4 (temporary; not part of the dataset)
```

- Total .mp4 files in category folders: 8,663 (this is NOT the 7,046 of the paper; the paper's final set must be reconstructed from the snapshot files, not from the folder listing).
- File name = TikTok video ID: `<video_id>.mp4` (e.g. `7273118308973464837.mp4`). Use this as the stable `video_id`; read it as a string, never as a number (float64 truncation was already encountered in `run_hook_analysis.py`).
- The category is the parent folder name (`resolve_category()` in `run_hook_analysis.py`).
- Never modify, move or delete anything under `videos\`. Do not write outputs into this folder.
- `videos\metadata\video_index.csv` and `download_log.csv` record download status. Use them to classify missing or failed videos.

### Existing metadata and labels

```text
D:\NCKH\DataSetNCKH\snapshot\training_data.csv      (~111 MB)
D:\NCKH\DataSetNCKH\snapshot\streaming_data.csv     (~17 MB)
D:\NCKH\TIDES-TikTok-Influencer-dataset\TikTok\data-vitied\
├── snapshot2026\ (creator_training_data.csv, creator_streaming_data.csv,
│                  training_data.csv, streaming_data.csv, videos_not_snapshotted_2026.csv)
├── hook\                 (older hook folder; contains a fallback .env)
└── transcripts\
```

- Key columns in `snapshot\training_data.csv`: `user_name`, `vid_id`, `vid_url`, `vid_duration`, `vid_nview`, `vid_nlike`, `vid_nshare`, `vid_nsave`, `topic`, `vid_duration_sec`, `vid_existtime_hrs`, `hook`.
- `vid_id` may be corrupted by float conversion. Prefer extracting the ID from `vid_url` (`.../video/<id>`) and read the CSV with `dtype=str`.
- The `hook` column holds the existing hook annotation for snapshot videos. Engagement columns (`vid_nview`, `vid_nlike`, `vid_nshare`, `vid_nsave`, `user_nfollower`, ...) must never reach the Gemini prompt.

### Existing Seed 2.0 Mini pipeline (do not modify)

```text
D:\NCKH\DataSetNCKH\run_hook_analysis.py   # batch runner (Ark API, FFmpeg 5s clip, resume by existing JSON)
D:\NCKH\DataSetNCKH\prompt_template.py     # HOOK_ANALYSIS_PROMPT (five intervals x four modalities)
```

Facts from the code:
- Clip: first `HOOK_SECONDS=5.0` s, re-encoded with FFmpeg (libx264, AAC, max height 480p, audio kept), sent to the API as base64 at `VIDEO_SAMPLE_FPS=2.0`.
- Config via environment (`.env`): `ARK_API_KEY`, `ARK_BASE_URL`, `ARK_MODEL`, `ARK_TIMEOUT`, `ARK_MAX_RETRIES`, `REQUEST_DELAY`. Mirror this style for Gemini (e.g. `GEMINI_API_KEY`, `GEMINI_MODEL`); never print or commit keys.
- CLI flags: `--category`, `--limit`, `--overwrite`, `--dry-run`. Provide the same flags in the Gemini runner.
- Existing outputs: one JSON per video at `results\<category>\<video_id>.json` with top-level keys `0-1` ... `4-5`, each containing `visual`, `on_screen_text`, `speech`, `audio` (values are written in Vietnamese). NOTE: `prompt_template.py` asks for keys such as `hinh_anh` / `loi_noi`, while stored JSON uses `visual` / `speech`. Inspect the code that converts one into the other and preserve that mapping when reading old results.

### Existing results (read-only for this task)

```text
D:\NCKH\DataSetNCKH\results\
├── beauty\ 2,230 | fashion\ 1,761 | food\ 406 | health\ 1,128
├── mom_and_baby\ 1,327 | tech_and_household\ 932 | unclassified\ 156
│   (7,940 per-video JSON files in total, named <video_id>.json)
├── outputs\   hook_labels.csv, metrics_all_models.csv, feature_importance_*.csv, shap_*.csv,
│              kfold_*.csv, segment_*.csv, run_meta.json, data_audit_report.json,
│              figures\, models\, predictions\
├── cost_usage_seed-2-0-mini-260428.jsonl   (API cost log)
└── report.md
```

- `results\outputs\hook_labels.csv` is the existing rule-based Hook label table (Method A). Confirm its columns before joining.
- `results\outputs\run_meta.json` and `data_audit_report.json` document how the paper's 7,046-video set was built. Use them to reproduce the inclusion criteria; do not invent new ones.

### Output: where Gemini and review results go

The user wants results added directly under `D:\NCKH\DataSetNCKH\results\`. To avoid breaking existing experiments, use a dedicated subfolder and never reuse the existing per-video JSON path:

```text
D:\NCKH\DataSetNCKH\results\hook_verification\
├── config\                 gemini.yaml, annotation_schema.json, hook_codebook.yaml
├── clips\                  <category>\<video_id>_5s.mp4   (optional cached 5 s clips)
├── gemini_annotations.jsonl            # one record per video, append-only
├── raw_responses\          <category>\<video_id>.raw.json.gz   (raw model output)
├── gemini_hook_features.csv
├── gemini_hook_labels.csv
├── rule_based_hook_labels.csv          # copied/derived from results\outputs\hook_labels.csv
├── annotation_quality_report.csv
├── failed_videos.csv                   # every missing / failed / excluded video with reason
├── human_review_queue.csv
├── human_annotations.csv
├── adjudicated_annotations.csv
├── annotation_agreement_report.csv
├── hook_validation_metrics.json
├── hook_validation_report.md
└── logs\
```

Rules:
- Do NOT write `<video_id>.json` into `results\<category>\`. That path belongs to the Seed 2.0 Mini results, and `run_hook_analysis.py` uses `results\**\*.json` (except the `outputs` folder) to decide which videos are already processed. Extra JSON files there would silently change its resume behaviour. Use JSONL plus `.json.gz` raw files in `hook_verification\` instead.
- New analysis tables that belong with the paper's existing tables may be copied into `results\outputs\`, but only under new file names prefixed `hook_verification_`. Never overwrite existing files there.
- Source code for the new pipeline goes in `D:\NCKH\DataSetNCKH\hook_verification\` (next to `run_hook_analysis.py`), with `tests\` inside it.
- Keep a processing manifest so the run can be resumed: skip a video only if its Gemini record exists with the same model, prompt version and codebook version.

---

## 3. Research Constraints

Preserve the original paper's research setup.

### Dataset

- Original ViTIED snapshot: 9,114 videos.
- Accessible videos after initial filtering: 7,769.
- Final ViTIED-Hook dataset: 7,046 videos.
- Number of creators: 358.
- Target segment: first 5 seconds of each video.
- Temporal resolution: five one-second intervals.

The system should support all available eligible videos, but it must not silently recreate the paper's final dataset using different criteria.

Keep a record of every included, excluded, missing, or processing-failed video.

Do not automatically remove videos from the research dataset based only on Gemini's judgment.

### Original Hook Features

Preserve the 14 existing numerical features:

**Six binary indicators:**
1. Presence of speech.
2. Presence of on-screen text.
3. Presence of background music.
4. Presence of sound effects.
5. Presence of ambient sound.
6. Presence of non-speech voice/vocalization.

**Four count features:**
7. Number of scene cuts.
8. Number of camera movements.
9. Number of speech segments.
10. Number of on-screen text segments.

**Two quantity features:**
11. Total words in speech.
12. Total characters in on-screen text.

**Two derived features:**
13. Scene-cut rate per second.
14. Average words per speech segment.

Preserve the original feature naming conventions by inspecting the source code.

Do not redefine feature semantics without documenting the change.

### Hook Taxonomy

Use the seven original Hook Types:

1. Visual Salience
2. Emotional
3. Curiosity
4. Urgency
5. Informational
6. CTA
7. Social Proof

Allow an additional review status `Unclear/None`, but do not silently treat it as an eighth original research category.

---

# PART A — GEMINI AUTOMATED ANNOTATION

## 4. Video Loading and Preprocessing

For each video:

1. Load the MP4 file.
2. Validate that it can be decoded.
3. Extract the first five seconds.
4. Preserve the audio track.
5. Detect video duration, resolution, frame rate and audio availability.
6. Identify videos shorter than five seconds.
7. Record preprocessing warnings.
8. Assign a stable unique video ID.

Use FFmpeg/FFprobe where appropriate.

Store the first-five-second clip separately or maintain an exact reference to the source clip.

Do not analyze content beyond the first five seconds for Hook annotation.

Do not use video popularity metrics, creator identity, Viral Score, likes, views or comments in the annotation prompt.

The analysis must be based on observable content only.

---

## 5. Gemini Multimodal Video Analysis

Use a currently supported Gemini model with native video understanding capability.

Inspect the project's existing Gemini integration and select the model through configuration.

Do not hardcode an unverified model name.

Gemini must analyze the first five seconds through four modalities:

### A. Visual

Extract:

- Primary subjects
- Visible objects
- Actions
- Setting and background
- Shot scale
- Camera movement
- Scene transitions
- Facial expression when visually supported
- Direct gaze or eye contact
- Product appearance
- Visually salient events

### B. Speech

Extract:

- Spoken words
- Language
- Transcript
- Speech segments
- Approximate timestamps
- Questions
- Calls to action
- Spoken emotional expressions

Do not invent inaudible words.

If speech is unclear, use an explicit uncertainty status.

### C. On-Screen Text

Extract:

- Visible text
- Text content
- Approximate appearance interval
- Promotional wording
- Questions
- Calls to action
- Numbers and claims

Preserve Vietnamese diacritics where possible.

### D. Audio

Extract:

- Background music
- Sound effects
- Ambient sound
- Non-speech vocalizations
- Sudden sound changes
- Attention-grabbing audio events

Do not infer a sound when it cannot be heard.

### Temporal Processing

Analyze these intervals:

- 0–1 seconds
- 1–2 seconds
- 2–3 seconds
- 3–4 seconds
- 4–5 seconds

Generate a structured annotation for each interval.

Also generate an overall five-second interpretation.

Do not assume that each interval corresponds to a separate camera shot.

For events crossing interval boundaries, preserve their actual temporal continuity where possible.

---

## 6. Evidence-Based Annotation

Every meaningful annotation must include evidence.

Each evidence record should contain:

- Start timestamp
- End timestamp
- Modality
- Observation
- Supporting transcript or visual description
- Source reference
- Confidence or uncertainty indicator

Example:

```json
{
  "start": 0.5,
  "end": 2.8,
  "modality": "speech",
  "observation": "The speaker asks a question.",
  "evidence": "Bạn có biết vì sao da vẫn sạm không?",
  "confidence": "high"
}
```

Confidence must be treated as Gemini's self-reported certainty, not a calibrated probability of correctness.

For unsupported fields, use `null` or `insufficient_evidence`.

Never fabricate timestamps, transcript content, visual objects, gestures, or sounds.

---

# PART B — AUTOMATED HOOK CLASSIFICATION

## 7. Generate Human-Readable Hook Definitions

Create a versioned Hook Annotation Codebook.

Each category must contain:

- Definition.
- Inclusion criteria.
- Exclusion criteria.
- Positive examples.
- Negative examples.
- Ambiguous examples.
- Differences from related Hook Types.
- Required supporting evidence.

Use the following operational guidance.

### Visual Salience

Visual appearance, movement, framing, facial expression, or an unusual visual event is the primary attention-grabbing mechanism.

### Emotional

The opening deliberately foregrounds an emotional state, expression, story, or emotionally charged situation.

### Curiosity

The opening creates an information gap, unanswered question, surprise, mystery, or anticipation of a result.

### Urgency

The opening emphasizes time pressure, scarcity, imminent consequences, or a need to act immediately.

### Informational

The opening directly presents useful information, explanations, facts, or benefits without relying primarily on another defined attention mechanism.

### CTA

The opening explicitly requests an action from the viewer.

### Social Proof

The opening uses audience reactions, testimonials, popularity, reviews, or collective endorsement to establish credibility or interest.

Do not assume that a visible product automatically means Informational Hook.

Do not assume that direct eye contact alone always establishes Visual Salience as the primary Hook.

Do not classify every question as Curiosity without considering its function.

---

## 8. Gemini Hook-Type Prediction

For every video, Gemini must independently predict:

1. Primary Hook Type.
2. Secondary Hook Types, if present.
3. Supporting evidence.
4. Timestamp of the main Hook.
5. Explanation for the primary classification.
6. Alternative plausible classification.
7. Ambiguity status.
8. Confidence level.

The primary Hook should represent the dominant attention mechanism during the first five seconds.

Multiple secondary Hook Types may be recorded.

For ambiguous cases, flag them instead of forcing a confident classification.

Keep these outputs separate:

- `gemini_primary_hook`
- `gemini_secondary_hooks`
- `gemini_hook_evidence`
- `gemini_hook_confidence`
- `gemini_hook_reasoning_summary`
- `gemini_annotation_status`

The reasoning summary must be a concise, evidence-based justification, not hidden model reasoning.

---

## 9. Preserve the Original Rule-Based Classifier

Do not replace or delete the paper's existing rule-based Hook classifier.

Run both methods:

**Method A:** Original rule-based Hook classification.

**Method B:** Gemini multimodal Hook classification.

Save both results.

Example:

```json
{
  "video_id": "video_001",
  "rule_based_hook": "Informational",
  "gemini_primary_hook": "Curiosity",
  "agreement": false
}
```

Generate disagreement indicators automatically.

Classifications must be independently reproducible.

Do not use the original rule-based label as an instruction that Gemini should imitate.

---

# PART C — QUALITY CONTROL

## 10. Automated Gemini Quality Checks

Before saving final AI annotations, validate:

- JSON schema correctness.
- Video ID consistency.
- Timestamp boundaries.
- Nonnegative count features.
- Binary feature constraints.
- Valid Hook Type values.
- Presence of evidence for major conclusions.
- Transcript and speech feature consistency.
- OCR and text feature consistency.
- Scene-cut count and rate consistency.
- Speech segment count and average word count consistency.
- Whether the first five seconds were analyzed completely.

Separate deterministic validation from model-based semantic review.

Use deterministic code for calculations and consistency constraints.

Do not let Gemini invent numerical features when they can be computed from structured annotations.

If an output fails validation, retry with bounded retry limits.

After the retry limit, mark the record as failed and preserve diagnostic information.

Never silently substitute a successful-looking annotation.

---

## 11. Produce a Human Verification Queue

Create an annotation queue containing all eligible successfully processed videos.

Prioritize records with:

1. Disagreement between Gemini and the rule-based classifier.
2. Low Gemini confidence.
3. Missing evidence.
4. Ambiguous primary Hook.
5. Unusual or rare Hook categories.
6. Conflicting modalities.
7. Potential preprocessing problems.

Also include randomly selected videos to detect systematic errors among apparently high-confidence outputs.

Use a deterministic random seed and save the sampling configuration.

Do not treat this priority-based queue as an unbiased random sample.

For research evaluation, create a separate fixed, stratified human-validation sample with documented inclusion probabilities.

---

# PART D — HUMAN REVIEW (AFTER GEMINI)

## 12. Human Review Workflow

Gemini must finish and save its initial annotations before human review begins.

Implement the human review process in two modes.

### Mode A — Independent Human Labeling

For the research reliability study:

- Show the reviewer the first-five-second clip.
- Allow replay, pause, timeline navigation, audio playback and frame inspection.
- Hide Gemini's predicted Hook label.
- Hide the rule-based Hook label.
- Hide Viral Score and engagement metrics.
- Allow the human to assign the primary Hook independently.
- Allow secondary Hook Types.
- Require evidence and timestamp.
- Record uncertainty.

This mode is necessary for evaluating annotator agreement without anchoring the human to an AI prediction.

### Mode B — Gemini-Assisted Verification

After the independent annotation is submitted:

- Show Gemini's output.
- Show the original rule-based label.
- Show extracted speech, OCR, visual and audio annotations.
- Show linked timestamps and evidence.
- Allow the human to accept, reject or correct each field.
- Preserve all corrections.
- Require a reason for significant changes.

The review interface must never overwrite the original Gemini annotation.

Save changes as separate records.

---

## 13. Multi-Annotator Support

Support at least two independent human annotators.

For the formal evaluation subset:

1. Both annotators review the same video independently.
2. Both assign primary Hook labels.
3. Their annotations remain hidden from each other until submission.
4. Disagreements are recorded.
5. A third reviewer or adjudication process resolves disagreements.
6. The adjudicated label becomes the final reference label.

Store:

- `human_annotator_1`
- `human_annotator_2`
- `human_agreement`
- `adjudicated_hook`
- `adjudication_reason`
- `final_review_status`

Also record reviewer IDs, annotation timestamps and codebook versions.

A single human approval is sufficient for an operational quality-control status, but it must not be represented as dual-annotator consensus.

---

# PART E — RESEARCH VALIDATION

## 14. Human Validation Sampling

Implement configurable research sampling.

Default proposed design:

### Pilot

Select 100 videos for codebook development and workflow testing.

Allow researchers to adjust the codebook after pilot review.

Do not use the pilot as the final frozen evaluation set.

### Main Validation

Select 500 videos using a reproducible stratified strategy.

Include:

- Videos from common categories.
- Rare predicted Hook categories.
- AI/rule-based disagreements.
- High-confidence AI predictions.
- Low-confidence predictions.
- A random sample from the full dataset.

The final sample must not consist only of difficult cases.

Document selection probabilities, sampling strata and random seed.

If estimating population-level accuracy, apply an appropriate sampling-weighted analysis.

Provide a clear distinction between weighted overall metrics and sample-level descriptive metrics.

---

## 15. Evaluation Metrics

### A. Human-Human Agreement

Calculate:

- Exact agreement rate.
- Cohen's Kappa for primary Hook.
- Per-category agreement.
- Disagreement matrix.

Calculate the agreement on independent labels before adjudication.

### B. Gemini vs Human

Using the adjudicated reference annotations, compute:

- Accuracy.
- Macro Precision.
- Macro Recall.
- Macro F1.
- Per-class Precision.
- Per-class Recall.
- Per-class F1.
- Confusion Matrix.

### C. Rule-Based vs Human

Calculate the same metrics for the existing rule-based classifier.

Compare Gemini and the original rule-based approach on the exact same validation videos.

### D. Multimodal Feature Verification

For manually verified multimodal features:

- Binary feature agreement.
- Count-feature errors.
- Speech transcript corrections.
- On-screen text extraction errors.
- Scene-cut detection discrepancies.
- Missing or hallucinated evidence.

Do not equate Hook Type classification accuracy with the correctness of all 14 numerical Hook features.

---

## 16. Hook-Type Analysis After Verification

Use human-verified data to examine whether the original exploratory conclusions remain stable.

Compare:

1. Original rule-based Hook distribution.
2. Gemini Hook distribution.
3. Human-verified Hook distribution.
4. Hook Type distributions by content topic.
5. Mean Viral Score by Hook Type.
6. Hook Type ranking within each topic.

Clearly distinguish analyses on the sampled human-reviewed videos from analyses on the complete dataset.

Do not present corrected labels from a small subset as if they had been obtained for all 7,046 videos.

Do not make causal claims about the effectiveness of particular Hook Types based on observational mean Viral Score differences.

If sufficient verified data exists, add uncertainty intervals and appropriate statistical comparisons.

Report sparse categories explicitly.

---

# PART F — DATA ARCHITECTURE

## 17. Output Structure

Adapt the following conceptual folder structure to the existing project. The concrete locations are defined in Section 2A: code in `D:\NCKH\DataSetNCKH\hook_verification\`, outputs in `D:\NCKH\DataSetNCKH\results\hook_verification\`; the folder tree below is conceptual only.

```text
hook_verification/
├── config/
│   ├── gemini.yaml
│   ├── annotation_schema.json
│   └── hook_codebook.yaml
├── preprocessing/
├── gemini_annotation/
├── feature_extraction/
├── rule_based_comparison/
├── quality_control/
├── review_queue/
├── human_review/
├── evaluation/
├── reports/
└── tests/
```

Create these core output artifacts:

```text
gemini_annotations.jsonl
gemini_hook_features.csv
rule_based_hook_labels.csv
gemini_hook_labels.csv
annotation_quality_report.csv
human_review_queue.csv
human_annotations.csv
adjudicated_annotations.csv
annotation_agreement_report.csv
hook_validation_metrics.json
hook_validation_report.md
```

Use the existing project's data layout when possible.

Each video must have a stable ID so that Gemini, rule-based and human annotations can be joined reliably.

---

## 18. Required JSON Annotation Schema

Create and enforce a structured schema similar to:

```json
{
  "video_id": "video_001",
  "source_video": "video_001.mp4",
  "analyzed_start": 0,
  "analyzed_end": 5,
  "model_metadata": {
    "provider": "Google",
    "model": "configured_gemini_model",
    "prompt_version": "1.0",
    "codebook_version": "1.0"
  },
  "temporal_segments": [
    {
      "start": 0,
      "end": 1,
      "visual": {
        "subject": null,
        "action": null,
        "setting": null,
        "shot_scale": null,
        "camera_movement": null
      },
      "speech": {
        "transcript": null,
        "language": null
      },
      "on_screen_text": [],
      "audio": {
        "music": null,
        "sound_effects": null,
        "ambient_sound": null,
        "vocalization": null
      }
    }
  ],
  "hook_features": {},
  "gemini_hook": {
    "primary_type": null,
    "secondary_types": [],
    "confidence": null,
    "evidence": [],
    "explanation": null,
    "ambiguous": false
  },
  "rule_based_hook": null,
  "quality_control": {
    "schema_valid": false,
    "evidence_valid": false,
    "review_priority": null
  },
  "human_review": {
    "status": "pending",
    "final_hook": null
  }
}
```

The actual schema must support all five one-second intervals and all 14 numerical Hook features.

Do not treat this illustrative JSON as a complete schema.

---

# PART G — HUMAN REVIEW INTERFACE

## 19. Review Dashboard

Build a lightweight review interface using the project's existing frontend stack where available.

Required capabilities:

### Video Panel

- Play five-second MP4.
- Pause and replay.
- Seek to specific timestamps.
- View keyframes.
- Toggle or adjust audio.

### Gemini Annotation Panel

Display:

- Multimodal observations.
- Transcript.
- On-screen text.
- Audio events.
- Visual descriptions.
- Primary Hook.
- Secondary Hooks.
- Evidence.
- Confidence.
- Validation warnings.

### Human Annotation Panel

Allow:

- Selecting a primary Hook.
- Selecting multiple secondary Hooks.
- Editing extracted multimodal information.
- Recording corrected transcript.
- Adding evidence.
- Setting confidence.
- Marking unclear cases.
- Submitting independent labels.
- Accepting or correcting Gemini results during assisted review.

### Progress Dashboard

Display:

- Total processed videos.
- Gemini success/failure counts.
- Number pending review.
- Number independently labeled.
- Number verified.
- Number requiring adjudication.
- Completion by Hook Type.

Never reveal AI labels during the blind independent-labeling stage.

---

# PART H — REPRODUCIBILITY

## 20. Reproducibility and Research Integrity

All outputs must record:

- Model identifier.
- Gemini configuration.
- Prompt version.
- Codebook version.
- Processing timestamp.
- Video hash or stable source identity.
- Processing status.
- Software environment.
- Annotation schema version.
- Human annotation history.

Preserve original outputs.

Never silently overwrite annotations or review decisions.

Store raw Gemini responses separately when permitted.

Keep error logs and failed-video manifests.

Support checkpointing and resuming batch annotation.

Implement rate-limit handling and bounded retries.

Avoid unnecessary repeat Gemini API calls.

Use secure API-key handling.

Do not expose sensitive credentials in logs or source code.

Provide data-access controls appropriate to research videos.

---

# PART I — TESTING AND DELIVERABLES

## 21. Tests

Implement tests for:

1. MP4 preprocessing.
2. First-five-second extraction.
3. Videos shorter than five seconds.
4. Missing audio.
5. Invalid video files.
6. JSON schema validation.
7. Invalid timestamps.
8. Feature count consistency.
9. Hook taxonomy validation.
10. Gemini API failures.
11. Resume and retry logic.
12. Independent human labeling.
13. Human corrections.
14. Annotation versioning.
15. Adjudication.
16. Agreement calculations.
17. Sampling reproducibility.
18. Research report generation.

Use mock Gemini outputs for automated tests to avoid unnecessary API costs.

---

## 22. Final Deliverables

Deliver a working system containing:

1. Gemini video annotation pipeline.
2. Validated multimodal JSON schema.
3. Four-modality extraction.
4. The original 14 Hook Features.
5. Gemini seven-category Hook classifier.
6. Original rule-based classifier comparison.
7. Automated quality checks.
8. Human review queue.
9. Independent human annotation mode.
10. Gemini-assisted human verification mode.
11. Multi-annotator disagreement resolution.
12. Agreement and classification metrics.
13. Research validation reports.
14. Run instructions.
15. Automated tests.
16. Documentation describing how to reproduce the workflow.

---

## 23. Execution Instructions

Start by inspecting the project.

Produce a concise implementation plan based on the actual repository.

Then implement the pipeline incrementally.

Use the existing programming language, backend architecture, frontend framework and storage conventions whenever possible.

Do not replace functioning modules unnecessarily.

Perform local tests after each major component.

Run a small end-to-end pilot using available videos before running the full dataset.

Do not automatically launch a paid full-dataset Gemini batch without explicit authorization and a cost estimate.

For the initial implementation, use one or more real, accessible videos to validate:

MP4 input → Gemini annotation → Structured JSON → Hook classification → Quality checks → Human review queue → Human review interface → Verified output.

If credentials, source videos or other dependencies are missing, report the blocker accurately and complete all components that can be tested with fixtures or mocks.

Do not fabricate execution results or experimental findings.

**The final objective is a reproducible research pipeline where Gemini performs all initial analytical tasks and human reviewers subsequently validate the results, creating reliable evidence for evaluating the quality of Hook annotations in the DEFI 2026 paper.**