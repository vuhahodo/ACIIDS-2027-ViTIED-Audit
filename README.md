---
permalink: rivf-engagement-benchmark/readme
title: README
type: note
---

# Duration Missingness and Evaluation Unit in Retrospective Reach Ranking on ViTIED

Official research repository and reproducibility package for the **ACIIDS 2027** submission (Springer LNCS format, Track 02: *Trustworthy and Responsible AI*).

---

## 📌 Quick Access Deliverables

| Deliverable | Description | Format / Link |
| :--- | :--- | :--- |
| **English Camera-Ready Draft** | Full 15-page LNCS manuscript for submission | [📄 `ACIIDS_FINAL_FOR_SUBMISSION.pdf`](paper_upgrade/ACIIDS_FINAL_FOR_SUBMISSION.pdf) |
| **LaTeX Sources** | Complete compilable LaTeX source code & macros | [📁 `paper_upgrade/aciids_lncs_draft/`](paper_upgrade/aciids_lncs_draft/) |
| **Vietnamese Manuscript** | Detailed Vietnamese version for advisor review | [📝 `Bai_Bao_Tieng_Viet_ACIIDS_2027.docx`](paper_upgrade/Bai_Bao_Tieng_Viet_ACIIDS_2027.docx) |
| **Audit & Reproduction** | Verification ledger, data integrity checks & claims | [📊 `paper_upgrade/artifacts/`](paper_upgrade/artifacts/) |
| **Benchmark Scripts** | Python scripts for data pipeline, modeling & bootstrap | [💻 `paper_upgrade/benchmark_scripts/`](paper_upgrade/benchmark_scripts/) |

---

## 👥 Authors & Affiliation

1. **Nga Le-Thi-Thu** (ORCID: [0000-0003-3709-1076](https://orcid.org/0000-0003-3709-1076))
2. **Ha Do-Phuc-Vu** (ORCID: [0009-0004-8291-3563](https://orcid.org/0009-0004-8291-3563))
3. **Thanh Truong-Cong-Hoang** (ORCID: [0009-0005-4436-3799](https://orcid.org/0009-0005-4436-3799))
4. **Minh Vo-Le-Quang** (ORCID: [0009-0007-5744-6790](https://orcid.org/0009-0007-5744-6790))

*Vietnam–Korea University of Information and Communications Technology (VKU), The University of Danang, Viet Nam.*  
Emails: `{lttnga, hadpv.23ai, thanhtch.22git, minhvlq.26itb}@vku.udn.vn`

---

## 🔬 Abstract

Reach-ranking benchmarks can reward recording artifacts and differences between creators rather than information that orders posts within a creator. We audit these possibilities using all 9,114 posts from 384 creators in the public Vietnamese ViTIED corpus. We compare post-random and creator-disjoint evaluation, seven duration treatments, and sparse and pretrained dense text representations, with paired uncertainty estimates obtained by resampling creators. 

Three findings emerge:
1. **Evaluation Unit Effect:** Separating creators substantially lowers ranking scores when text is used, and this gap persists after text rows are permuted within creators (indicating text features carry creator identity rather than post-level content ranking).
2. **Duration Missingness:** Duration is zero-coded for 51.6% of posts, and its recording state carries much of the apparent metadata signal ($\rho = 0.316$ from the indicator alone). Direct container header examination of 7 zero-coded video posts reveals positive lengths (15.8–69.5 seconds), verifying zero-coding represents scraper missingness.
3. **Text Representations:** Pretrained dense text (multilingual-E5) exceeds sparse text by +0.038 split-mean Spearman on the primary reach outcome; however, matched-dimension and snapshot controls leave its interpretation unresolved, with no evidence of within-creator or top-decile gains.

---

## ⚙️ Compilation & Reproduction

### Build English PDF
Requires [Tectonic](https://tectonic-typesetting.github.io/):
```powershell
cd paper_upgrade/aciids_lncs_draft
..\tools\tectonic.exe submission_v11.tex --keep-logs
```

### Build Vietnamese Word Document
```powershell
python paper_upgrade/artifacts/aciids_vietnamese/build_vietnamese_v11.py
```