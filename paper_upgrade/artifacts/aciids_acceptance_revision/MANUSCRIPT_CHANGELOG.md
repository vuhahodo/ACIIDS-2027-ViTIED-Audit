---
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/aciids-acceptance-revision/manuscript-changelog
title: MANUSCRIPT_CHANGELOG
type: note
---

# V11 manuscript changes from frozen V10

- Kept the full public ViTIED corpus (9,114 posts, 384 creators), creator-disjoint benchmark and hook-free input sets. Baseline `submission_v10.tex` and upload PDF were not overwritten.
- Made the mean of five within-split Spearman differences the primary contrast estimand. This revision followed inspection of the earlier pooled analysis and is explicitly disclosed as post-hoc, not preregistered. The old concatenated-appearance estimate is now a separately labeled diagnostic. Recomputed paired 2,000-draw creator-bootstrap 95% and two-contrast Bonferroni 97.5% intervals from saved primary predictions; both primary conclusions keep the same qualitative pattern.
- Corrected URL-ID audit to include photo posts; clarified local UTC+07:00 publication calendar features and UTC post-age differences; disclosed 258 latest `Share` strings and the missing-versus-zero sensitivity.
- Added direct selected-media check: 7 zero-coded video MP4s are 15.883–69.567 seconds; 7 positive-duration controls agree within 0.938 second. Explicitly stated selection limits and that the proposed media-duration four-arm refit was not done.
- Added matched age-control ablation and same-support indicator-only versus E5 within-creator comparison. Neither a causal mechanism nor superiority of one within-creator arm is asserted.
- Added Track 2 wording to keywords. Kept 15 pages by moving the snapshot-sensitivity table and scrape-day plot out of the main manuscript; their source files and numerical evidence remain in the reproducibility package and Results text.
- Built `ACIIDS_V11_PREVIEW.pdf` from `submission_v11.tex`; translated all 48 narrative blocks into a new Vietnamese Word version with nine tables, one figure, 20 references and editable equations. Word's native PDF export hung in this environment; the included 21-page PDF preview uses a separate Pandoc/Tectonic conversion and may differ from Word pagination.
