---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/aciids-acceptance-revision/task6/extracted-check/readme
title: README
type: note
---

# ACIIDS V11 reproduction archive

Canonical submission preview: `paper_upgrade/aciids_lncs_draft/submission_v11.tex` and `.pdf` (15 pages). This V11 revision uses the full public ViTIED CSV corpus (9,114 posts), no generated hook features, and targets ACIIDS Track 2 on trustworthy benchmarking.

1. Run `python verify_bundle_v11.py` to check every archived byte against `MANIFEST.json`.
2. Run `python verify_saved_results.py` for the inherited frozen-result checks from the V10 archive. New V11 analyses and their saved predictions/draws are in `paper_upgrade/artifacts/aciids_acceptance_revision/`.
3. Rebuild the TeX with the bundled `llncs.cls` and a recent Tectonic engine from `paper_upgrade/aciids_lncs_draft` using `tectonic submission_v11.tex`.

The new split-mean intervals and Share/age/common-support checks are conditional on saved fits and reused creator splits. The media diagnostic directly measures 14 selected MP4s; raw media are excluded from this archive, and the four-arm media refit was not performed. The public ViTIED CSVs and local E5 cache are also excluded. Full training requires those external inputs, a compatible Python environment and the recorded E5 embedding cache; its exact upstream model revision was not retained. This archive verifies saved results and source provenance, not exact end-to-end refitting from a fresh download. V9/V10 files inherited from the previous archive are historical; V11 is the manuscript preview.