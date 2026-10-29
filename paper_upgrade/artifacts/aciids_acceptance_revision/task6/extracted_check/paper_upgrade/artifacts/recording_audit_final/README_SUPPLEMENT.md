---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/aciids-acceptance-revision/task6/extracted-check/paper-upgrade/artifacts/recording-audit-final/readme-supplement
title: README_SUPPLEMENT
type: note
---

# Reproduction materials for submission v7

Run `python verify_saved_results.py` from the extracted archive root (Python, numpy, pandas, scipy). This verifies saved headline split means and new original contrasts without media, raw source CSVs or model refitting.

The archive contains selected analysis code, frozen predictions and CSV outputs, manuscript source, generated table inputs and figure. Public source CSVs are NOT redistributed: obtain training_data.csv and streaming_data.csv from https://github.com/dthn-anna/ViTIED/tree/main/Dataset . Source hashes are in recording_audit_final/summary.json. The new audit script is task_b105_recording_audit.py; its loader imports task_b102_outcome_sensitivity.py. Full model refitting additionally needs the existing E5 embedding cache in standard_ab_v2/embeddings_e5.npy and the recorded environment. The cache is not included; its model revision was not retained. This archive supports saved-result verification, not a claim of standalone end-to-end refitting.

The new recording audit uses 20 creator-disjoint CatBoost fits and three 2,000-draw creator-cluster bootstraps. Controls are log age, cohort, scrape day/hour and post hour/weekday. Creator IDs enter only a separate full-corpus descriptive fixed-effect rank-residual check. These post-hoc checks are outside the original two-contrast family. Bootstrap predictions contain public-source creator identifiers; no raw media, transcripts, private data or API credentials are included.

The PDF remains subject to author/ethics/anonymity and similarity review. This local archive does not make the private GitHub repository public.