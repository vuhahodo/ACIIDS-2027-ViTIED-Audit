---
title: ROUND8_SOURCE_PANEL_AND_REPAIR
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/round8-source-panel-and-repair
---

# Round 8: public-source panel, duration repair, and descriptor integrity

Date: 2026-10-19. This is a post-hoc sensitivity audit; the frozen primary target,
creator split manifest, and 12/36-test multiplicity families were not changed.

## Source and provenance

Public source: https://github.com/dthn-anna/ViTIED/tree/main/Dataset . Its README
describes repeated collection of recent posts. Downloaded source CSVs are retained
under `paper_upgrade/artifacts/vitied_public_source/`.

| File | SHA-256 |
| --- | --- |
| `training_data.csv` | `370234D0358B7103E7574DD7718054E82F53CE5092A6024E1EC5ED288B8B0C10` |
| `streaming_data.csv` | `FA9FE04C9144050F34375B2CC3CFB4E9EDC3A0B15B7F36AF7C9476E33E8D21DA` |

The two files have 34,750 rows. All 7,046 videos in the analysis table match
26,957 source rows: 5,819 videos have four snapshots and 1,227 have three.
The selected analysis row is the last snapshot for every video (its views match
the source's last views exactly). Creator ID is stable across snapshots. For
1,179 videos, the source post timestamp changes by up to 59 seconds, apparently
from minute versus second precision; this is not a different publication day.

## Duration audit and repair

- Of 3,621 selected zero-duration videos, 919 have a positive duration at
  another scrape; 2,702 remain zero. Of 3,425 positive selected durations, 492
  have a zero at another scrape. Only one video has more than one distinct
  positive duration.
- The recovered-duration sensitivity replaces only the 919 recoverable zeros
  in both training and held-out rows. All other inputs, splits, and CatBoost
  settings stay fixed. Video duration is intrinsic, but this post-hoc replacement
  is not claimed to be a publication-time collection protocol.
- Original CatBoost D--B: `+0.046587`; recovered duration: `+0.028531`,
  2,000-draw creator bootstrap CI `[+0.0031,+0.0525]`.
- Paired recovered-minus-original gain: `-0.018057`, CI
  `[-0.035832,-0.001062]` on the same 241 held-out creators across five seeds.
  Do not describe this as a causal decomposition of the gain.

## Repeated-snapshot growth outcome

First-to-last elapsed time has median 72.70 hours. View counts increase for
5,017 videos, stay unchanged for 1,935, and decrease for 94. Compact `K`/`M`
display values and genuine platform corrections may cause count noise; their
respective contributions have not been determined.

The main exploratory panel target is `log1p(min((last_views-first_views)/
elapsed_hours, training_99th_percentile))`, retaining at least 24 hours of
follow-up and nonnegative view changes. This leaves 6,949 videos and all 358
creators. CatBoost D--B is `+0.018411`, creator bootstrap CI
`[+0.003664,+0.033521]` (2,000 draws; 241 creators appear in held-out sets).
The first scrape occurs at unequal post-publication ages, so this measures
later interval view growth, not early virality or a fixed-age horizon.

The narrower check takes a follow-up nearest 48 hours after first scrape only
if it falls between 42 and 54 hours. Support is 1,593 videos, 235 creators;
excluding 15 decreasing counts leaves 1,578 videos, 234 creators. CatBoost
D--B is `+0.023620`, CI `[-0.017288,+0.060697]` (159 creators appear in the
held-out sets). The interval includes zero. Neither panel target validates the
author-defined engagement weights, retention, or viewer satisfaction.

Source captions differ between snapshots for 2,083 of the selected videos at
the raw-string level, frequently through obvious UTF-8 mojibake in the first
snapshot. The panel sensitivity reuses the frozen analysis-table text features
from the selected last row; it is therefore an observational sensitivity, not
a strict feature-at-first-scrape forecast. A future prospective study should
freeze features at the first observation and verify their availability.

## Descriptor integrity and what it cannot establish

All 7,046 retained machine JSON objects parse; 7,045 contain all five expected
one-second segment dictionaries. Re-extracting the 14 deterministic features
matches all 7,046 stored rows, and all canonical JSON hashes are distinct.
This checks parsing and feature reproducibility only. It gives no estimate of
machine-versus-human accuracy, inter-annotator agreement, or actual video
length. Human coding remains deferred by the author.

## Artifacts and rerun

- `task_b28_fetch_vitied_source.py`: fetch public source CSVs.
- `task_b29_source_panel_audit.py`: panel and duration audit.
- `task_b30_panel_sensitivities.py`: creator-disjoint CatBoost B/D refits.
- `task_b31_descriptor_internal_audit.py`: JSON and feature integrity.
- `task_b32_duration_repair_comparison.py`: paired creator bootstrap of repair effect.
- `ROUND8_SOURCE_PANEL_AUDIT.json`, `ROUND8_SOURCE_PANEL_VIDEO_LEVEL.csv`.
- `ROUND8_PANEL_SENSITIVITY_PREDICTIONS.csv`, `ROUND8_PANEL_SENSITIVITY_SEEDS.csv`,
  `ROUND8_PANEL_SENSITIVITY_INFERENCE.csv`.
- `ROUND8_DURATION_REPAIR_COMPARISON.csv`, `ROUND8_DESCRIPTOR_INTERNAL_AUDIT.json`.

Run the scripts in numeric order with `python paper_upgrade/benchmark_scripts/<name>.py`.
The submission source is `paper_upgrade/aciids_lncs_draft/submission_lncs.tex`;
the synced 13-page PDF is `paper_upgrade/ACIIDS_SUBMISSION_DRAFT.pdf`.

## Remaining limits requiring external facts or new collection

1. Human agreement/accuracy for the 14 descriptors and the exact original LLM
   prompt/request settings are unavailable. Internal JSON integrity is not a
   substitute.
2. The cause of 2,702 persistent zero durations and candidate-level exclusion
   logs remains unknown.
3. A common post-publication horizon, watch-retention outcome, and causal
   effect of editing an opening segment need new observations or interventions.
4. Reusing the published ViTIED CSVs for academic secondary analysis is
   documented in the source repository and is not an unresolved IRB task.
   Only claims about the authors' own institutional approval, unrestricted
   redistribution of derived media/JSON, or venue-specific declarations would
   need confirmation; do not invent those claims.
5. Tree hyperparameters remain fixed, and richer language/multimodal baselines
   and domain/campaign adjustment were not newly run in this round.
