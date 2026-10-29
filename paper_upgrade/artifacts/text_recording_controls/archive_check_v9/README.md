---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/text-recording-controls/archive-check-v9/readme
title: README
type: note
---

# Supplementary reproduction archive ? final v9

Canonical manuscript: paper_upgrade/aciids_lncs_draft/submission_v9.pdf and .tex.

ATTACH THIS ZIP AS SUPPLEMENTARY MATERIAL when uploading the paper, or establish an accessible persistent link. The manuscript refers to this archive. Creating a local ZIP does not itself make it available to reviewers. The GitHub repository remains private.

Install numpy, pandas, scipy and run `python verify_saved_results.py` from the extracted archive root. It verifies frozen headline means, all 30 saved v8 split scores, 13 original contrasts/paired gain changes and their saved 2,000-draw intervals. V9 is an editorial and rendering revision: no new fits, target changes or bootstrap draws.

Methods and new experiment code are task_b106_text_recording_controls.py and text_recording_controls/DESIGN.json. Final editorial changes are in text_recording_controls/REVISION_V9.md. The caption-flag and control intervals remain nominal and post hoc. V9 does not establish stability or rule out meaningful attenuation.

Full refitting additionally needs public CSVs from https://github.com/dthn-anna/ViTIED/tree/main/Dataset and the existing E5 cache, not included. Source hashes/software environment are under recording_audit_final/. The exact E5 revision was not retained. This archive supports saved-result verification; it is not a standalone end-to-end refitting distribution. No raw media, transcripts, private labels or credentials are included. Prediction identifiers originate in the public dataset.