---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/matched-transcripts/provenance
title: PROVENANCE
type: note
---

# Provenance Record — Matched Supplied Transcripts

**Source Package:** The team supplied `merged_7046_multimodal.parquet` (7,046 rows, 60 columns) stored externally to this repository. Only four whitelisted columns (`vid_url`, `transcript_full`, `has_transcript`, `data_quality_flag`) were ingested; all hook annotations, categorical proxies, and package targets were quarantined.

**Authorization:** On 2026-10-27, the project owner stated that the team conducted a preliminary check of the supplied annotation data and approved its use for an exploratory matched evaluation restricted to Tier 1 inputs (transcript text and non-empty availability flag).

**Status of Unverified Items (UNVERIFIED):**
1. **ASR Lineage:** Model architecture, checkpoint version, decoding hyperparameters, and execution logs remain UNVERIFIED.
2. **Media Authenticity:** Video hashes, clip alignment, and audio sampling integrity remain UNVERIFIED.
3. **Independence:** Whether downstream engagement outcomes or hook JSON conditioned the transcription process remains UNVERIFIED.
4. **Cohort Attrition:** Why 2,068 public ViTIED videos are absent from the 7,046 package remains UNVERIFIED without extraction attempt logs.

All benchmark metadata, publication timestamps, and velocity targets are joined strictly from the public ViTIED source snapshots.