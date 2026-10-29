---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/aciids-acceptance-revision/task3/coverage-and-selection-1
title: coverage_and_selection
type: note
---

# Media verification, 2026-10-28

The owner-provided Drive folder contains `metadata/video_index.csv` and MP4 files. The index has 9,742 topic-file rows, 8,947 distinct IDs and 4,614 `success` rows. After joining the CSV's `vid_id` to the public post URL ID, 8,876 of 9,114 posts occur in the index; 4,348 have at least one successful download. These counts describe the index, not a proof that every file is complete and correctly labeled. All 383 photo-URL posts are zero-coded in the latest public snapshot; none has a successful MP4 in this index. Among video-URL posts, 858 latest zero-coded and 3,490 latest positive-duration posts have a successful index entry. The zero-coded media subset is only 18.2% of the 4,704 zero-coded posts and is strongly selected.

`media_duration_manifest.csv` records a **convenience diagnostic sample**, selected as one zero-coded and one positive-duration video-URL post from each of seven topic folders among the first 1,000 files returned per folder and under 12 MB. The positive controls prevent a parser that merely emits plausible numbers for all files from going unnoticed. Each Drive file name was matched exactly to the public URL ID. The connector returned original MP4 bytes; an in-memory ISO Base Media parser read `moov/mvhd` timescale and duration. All 14 parses succeeded. No file was stored locally, so a local cryptographic file hash and ffprobe cross-check were not generated. The Drive file ID, filename and size are preserved for a later independent check.

All seven zero-coded sampled MP4s have nonzero container durations, 15.883–69.567 seconds. The seven positive controls differ from recorded integer seconds by at most 0.938 seconds, consistent with integer display rounding. This directly refutes the proposition that `00:00` always means a physically zero-length post, but does not establish the proportion of affected videos in the full corpus, the reason for zero coding, or that each MP4 is an uncut original. Container structure and sample sizes make a five-second clip unlikely in these 14 cases, but content-level completeness was not independently inspected.

The planned four-arm matched model experiment has **not** been run: container duration is measured for 14 posts, far below the 4,348 indexed successful videos and the 9,114-post benchmark. A 14-row refit would not estimate the same generalization question. The manuscript may report the direct measurement check as a limited diagnostic and must continue to describe duration repair/model attribution as unresolved.