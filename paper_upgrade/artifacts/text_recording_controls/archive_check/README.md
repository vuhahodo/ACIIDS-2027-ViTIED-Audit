---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/text-recording-controls/archive-check/readme
title: README
type: note
---

# Reproduction materials ? submission v8

Canonical paper: paper_upgrade/aciids_lncs_draft/submission_v8.pdf and .tex.

Install numpy, pandas and scipy, then run `python verify_saved_results.py` from this archive root. This recomputes frozen headline means, 30 new split scores, 13 original contrasts and paired gain changes, and 2,000-draw percentile intervals from saved bootstrap draws. No raw CSV, model fitting, torch, or E5 cache is needed for saved-result verification.

New audit code: paper_upgrade/benchmark_scripts/task_b106_text_recording_controls.py . Methods, exact outputs and interpretation are in paper_upgrade/artifacts/text_recording_controls/REVISION_V8.md and DESIGN.json. Earlier recording diagnostics are under recording_audit_final/. New checks are post hoc, nominal and outside the original two-primary-contrast family.

Full refitting needs the public source CSVs from https://github.com/dthn-anna/ViTIED/tree/main/Dataset and the pre-existing E5 embedding cache (not included). Source hashes and environment are recorded under recording_audit_final/. The exact E5 revision was not retained. This archive is a saved-result verification package, not a standalone end-to-end refitting distribution. It contains no raw videos, transcripts, private annotations or credentials. Prediction identifiers originate in the public dataset.

The source paper describes this accompanying archive. Attach it as supplementary material or finalize an accessible persistent link before submission. The private GitHub repository was not made public.