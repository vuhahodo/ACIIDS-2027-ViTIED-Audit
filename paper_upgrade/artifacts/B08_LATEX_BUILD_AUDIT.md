---
title: B08_LATEX_BUILD_AUDIT
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/b08-latex-build-audit
---

# TASK_B08: Evidence-Locked LNCS Synchronization & Build Audit (R1 Re-Audit)

**Task ID:** TASK_B08 (R1 Correction)  
**Date (UTC):** 2026-10-01T01:27:00Z  
**Research Engineer:** Antigravity Research Engineer (Gemini)  
**Scientific Lead / Reviewer:** Codex  
**Authoritative Source Prose:** [`paper_upgrade/MANUSCRIPT_RECONSTRUCTED.md`](file:///d:/HocTap/NCKH_2026/RIVF/paper_upgrade/MANUSCRIPT_RECONSTRUCTED.md)  
**Target LaTeX File:** [`paper_upgrade/aciids_lncs_draft/main_lncs.tex`](file:///d:/HocTap/NCKH_2026/RIVF/paper_upgrade/aciids_lncs_draft/main_lncs.tex)  
**Generated PDF Artifact:** [`paper_upgrade/aciids_lncs_draft/main_lncs.pdf`](file:///d:/HocTap/NCKH_2026/RIVF/paper_upgrade/aciids_lncs_draft/main_lncs.pdf)  
**Audit Verification Scripts:**
- [`paper_upgrade/audit_scripts/parse_tex_log.py`](file:///d:/HocTap/NCKH_2026/RIVF/paper_upgrade/audit_scripts/parse_tex_log.py)
- [`paper_upgrade/audit_scripts/audit_pdf.py`](file:///d:/HocTap/NCKH_2026/RIVF/paper_upgrade/audit_scripts/audit_pdf.py)

---

## 1. Executive Summary & Build Outcome

Under Codex Task B08-R1 review, the Springer LNCS manuscript [`main_lncs.tex`](file:///d:/HocTap/NCKH_2026/RIVF/paper_upgrade/aciids_lncs_draft/main_lncs.tex) underwent rigorous typographic remediation, eliminating all material overfull boxes (previously reaching up to 50.3pt and 45.0pt) and achieving **zero overfull boxes across the entire document**.

Key verification outcomes:
1. **Typographic Integrity:**
   - Material overfull boxes (> 10pt): **0**
   - Total overfull `\hbox` or `\vbox`: **0** (0.00pt)
   - Total underfull `\hbox`: **0**
   - Single vertical pagination notice: `Underfull \vbox (badness 1199)` at line 124 during page breaking prior to Section 3.
2. **Path-Portable Audit Execution:**
   - [`paper_upgrade/audit_scripts/audit_pdf.py`](file:///d:/HocTap/NCKH_2026/RIVF/paper_upgrade/audit_scripts/audit_pdf.py) rewritten using `Path(__file__).resolve()` path resolution.
   - Tested and verified running from both the repository root (`D:\HocTap\NCKH_2026\RIVF`) and the draft directory (`paper_upgrade/aciids_lncs_draft/`).
   - PDF text re-extracted directly from `main_lncs.pdf` via PyMuPDF (`fitz`), confirming 40,045 extracted characters across 17 pages.
3. **Evidence-Locked Scientific Content:**
   - Strict cold-start scope: *retrospective engagement-velocity prediction on unseen creators under controlled information budgets* (no "early virality" or causal claims).
   - Authoritative counts and results: 7,046 videos, 358 creators; CatBoost Budgets A--D ($\rho = 0.3644, 0.3749, 0.4102, 0.4201$); Hook uplift $\Delta \rho = +0.0444$ non-significant under Holm correction ($p_{\text{adj}} = 0.2144$); Ridge uplift $\Delta \rho = +0.0006$ ($p = 0.8412$).
   - Contamination audit: 146.2 colliding test videos (10.50% test support), 0 test creators lost; 11/12 cross-seed means non-negative; explicitly bounded as filtered-test evaluation that does not rule out contamination.
   - Target sensitivity: exact 7/15 monotonic progression ($D > C > B > A$), descriptive 15/15 point-estimate ordering persistence ($D > B$ and $C > B$); no construct validity claimed.
   - Temporal feasibility: single-scrape timestamp/age collinearity ($r = -0.9998$), classified formally as `NOT_FEASIBLE`.
   - TreeSHAP group shares: Text SVD 44.94%, Tech 26.85%, Hook 20.49%, Temp 7.72%.
4. **Mechanical Checks:**
   - Forbidden claim violations: **0** across both `.tex` source and extracted PDF text.
   - Undefined citations: **0**
   - Undefined cross-references: **0**
   - Key numerical assertions in rendered PDF: **19/19 verified present**.
5. **Venue and Page-Limit Status:**
   - **Venue Mismatch:** Explicitly recorded. Source metadata notes IEEE RIVF, whereas this draft artifact is prepared for ACIIDS 2027 (Springer LNCS). Submission-readiness is **NOT declared** pending official venue, track, and anonymity policy confirmation.
   - **Page-Limit Compliance:** Spans 17 pages. Compliance with ACIIDS conference requirements is recorded as **UNRESOLVED**.

---

## 2. Compilation Log & Typography Parsing

### Compiler Command
Executed from `paper_upgrade/aciids_lncs_draft/`:
```powershell
..\tools\tectonic.exe main_lncs.tex --keep-logs
```

### Automated Log Parse (`parse_tex_log.py`)
Parsed output of `paper_upgrade/aciids_lncs_draft/main_lncs.log`:
```
=== PARSED 0 OVERFULL BOXES ===

=== PARSED 0 UNDERFULL BOXES ===

Total Overfull boxes > 10pt: 0
```

### Typographic Fixes Implemented
1. **Underscore Line-Breaking:** Redefined `\_` as `\textunderscore\allowbreak` in preamble, allowing automatic breaks at underscores in monospaced and general text.
2. **Monospace Feature Lists:** Replaced monolithic strings with structured multi-modal sub-lists for the 14 hook descriptors:
   - Audio indicators (6): `\texttt{hook\_has\_voice}`, `\texttt{hook\_has\_text}`, `\texttt{hook\_has\_music}`, `\texttt{hook\_has\_sfx}`, `\texttt{hook\_has\_ambient}`, `\texttt{hook\_has\_audio}`.
   - Visual pacing (3): `\texttt{hook\_n\_cuts}`, `\texttt{hook\_n\_camera\_moves}`, `\texttt{hook\_cut\_rate\_per\_sec}`.
   - Linguistic pacing (5): `\texttt{hook\_n\_voice\_segments}`, `\texttt{hook\_n\_text\_segments}`, `\texttt{hook\_voice\_word\_count}`, `\texttt{hook\_text\_char\_count}`, `\texttt{hook\_words\_per\_voice\_seg}`.
3. **Keyword Formatting:** Condensed keywords into 5 clean entries (`TikTok engagement velocity \and information budgets \and video hooks \and creator-disjoint evaluation \and chronological confounding`), balancing across two lines without overflow.
4. **Target Sensitivity Lists:** Replaced unspaced `\texttt{(view:1, like:3, ...)}` parentheticals with standard breakable parentheticals `(views: 1, likes: 3, comments: 5, shares: 7, saves: 4)`, completely eliminating 31.1pt and 23.9pt overflows.
5. **Contribution Item Headings:** Resolved the 15.4pt overflow at Contribution 5 by introducing `\hfill\break` after `\textbf{Chronological Feasibility and Confounding Audit:}`.
6. **Model Hyperparameters:** Streamlined notation in CatBoost and Random Forest descriptions to prevent line-margin crowding.
7. **Data Availability Path:** Formatted `\texttt{paper\_upgrade/artifacts/}` allowing discretionary break at the directory separator and underscore.

---

## 3. PDF Path-Portability & Re-Extraction Audit

### Audit Script Portability
[`paper_upgrade/audit_scripts/audit_pdf.py`](file:///d:/HocTap/NCKH_2026\RIVF\paper_upgrade\audit_scripts\audit_pdf.py) resolves file paths relative to `__file__`:
```python
SCRIPT_DIR = Path(__file__).resolve().parent
PAPER_UPGRADE_DIR = SCRIPT_DIR.parent
DRAFT_DIR = PAPER_UPGRADE_DIR / "aciids_lncs_draft"
PDF_PATH = DRAFT_DIR / "main_lncs.pdf"
EXTRACTED_TXT_PATH = DRAFT_DIR / "extracted_pdf_text.txt"
TEX_PATH = DRAFT_DIR / "main_lncs.tex"
LOG_PATH = DRAFT_DIR / "main_lncs.log"
```

### Execution Test 1: From Repository Root
```powershell
# Cwd: D:\HocTap\NCKH_2026\RIVF
python paper_upgrade/audit_scripts/audit_pdf.py
```
**Output:**
```
Executing audit_pdf.py
Current working directory: D:\HocTap\NCKH_2026\RIVF
Resolved DRAFT_DIR: D:\HocTap\NCKH_2026\RIVF\paper_upgrade\aciids_lncs_draft
Loaded main_lncs.pdf: 17 pages
Extracted 40045 characters to extracted_pdf_text.txt
=== 1. FORBIDDEN CLAIMS AUDIT ===
[CLEAN] All 11 forbidden phrases: 0 hits in .tex, 0 hits in PDF.
=== 2. KEY NUMERICAL CLAIM VERIFICATION (IN PDF) ===
[FOUND] All 19 numerical claims verified in PDF.
=== 3. CITATIONS AND REFERENCES AUDIT ===
Undefined citations in log: 0
Undefined references in log: 0
=== AUDIT SUMMARY ===
Page count: 17
Forbidden claim violations: 0
Missing key numerical quantities: 0
Undefined citations: 0
Undefined references: 0
RESULT: ALL AUDIT CHECKS PASSED PERFECTLY!
```

### Execution Test 2: From Draft Directory
```powershell
# Cwd: D:\HocTap\NCKH_2026\RIVF\paper_upgrade\aciids_lncs_draft
python ../audit_scripts/audit_pdf.py
```
**Output:**
```
Executing audit_pdf.py
Current working directory: D:\HocTap\NCKH_2026\RIVF\paper_upgrade\aciids_lncs_draft
Resolved DRAFT_DIR: D:\HocTap\NCKH_2026\RIVF\paper_upgrade\aciids_lncs_draft
Loaded main_lncs.pdf: 17 pages
Extracted 40045 characters to extracted_pdf_text.txt
[All checks PASSED identical to Test 1]
```

---

## 4. Mechanical Validation & Forbidden Claims Audit

| Target Phrase / Claim | Count in `main_lncs.tex` | Count in `main_lncs.pdf` | Status |
|:---|:---:|:---:|:---:|
| `leakage-free` | 0 | 0 | **PASS** |
| `prove no contamination` | 0 | 0 | **PASS** |
| `proves no contamination` | 0 | 0 | **PASS** |
| `do not inflate` | 0 | 0 | **PASS** |
| `does not inflate` | 0 | 0 | **PASS** |
| `causal superiority` | 0 | 0 | **PASS** |
| `architectural superiority` | 0 | 0 | **PASS** |
| `suggestive, nonlinear ranking utility` | 0 | 0 | **PASS** |
| `suggestive empirical evidence` | 0 | 0 | **PASS** |
| `cannot capture the non-additive` | 0 | 0 | **PASS** |
| `upwards of 90%` | 0 | 0 | **PASS** |

### Verified Quantitative Quantities in PDF Text

| Claim Description | Target Token / String | Found in PDF? | Note |
|:---|:---|:---:|:---|
| Dataset video support | `7,046` | **FOUND** | Abstract, Sec 1, Sec 3.1 |
| Dataset creator support | `358` | **FOUND** | Abstract, Sec 1, Sec 3.1 |
| CatBoost Budget A $\rho$ | `0.3644` | **FOUND** | Abstract, Table 1, Sec 5.1 |
| CatBoost Budget B $\rho$ | `0.3749` | **FOUND** | Abstract, Table 1, Sec 5.1 |
| CatBoost Budget C $\rho$ | `0.4102` | **FOUND** | Abstract, Table 1, Sec 5.1 |
| CatBoost Budget D $\rho$ | `0.4201` | **FOUND** | Abstract, Table 1, Sec 5.1 |
| CatBoost Hook uplift $\Delta \rho$ | `0.0444` | **FOUND** | Abstract, Table 2, Sec 5.2 |
| CatBoost Holm adjusted $p$ | `0.2144` | **FOUND** | Abstract, Table 2, Sec 5.2 |
| Ridge Hook uplift $\Delta \rho$ | `0.0006` | **FOUND** | Abstract, Table 2, Sec 5.2 |
| Ridge unadjusted / Holm $p$ | `0.8412` | **FOUND** | Abstract, Table 2, Sec 5.2 |
| Mean colliding test videos | `146.2` | **FOUND** | Sec 5.5 |
| Collision test percentage | `10.50%` | **FOUND** | Sec 5.5 |
| Target monotonic progression | `7/15` | **FOUND** | Abstract, Sec 5.6 |
| Target ordering persistence | `15/15` | **FOUND** | Abstract, Sec 5.6 |
| Pearson correlation post/age | `−0.9998` | **FOUND** | Abstract, Sec 6.1 (Unicode minus `\u2212`) |
| TreeSHAP Text SVD share | `44.94%` | **FOUND** | Sec 5.4 |
| TreeSHAP Tech metadata share | `26.85%` | **FOUND** | Sec 5.4 |
| TreeSHAP Hook share | `20.49%` | **FOUND** | Sec 5.4 |
| TreeSHAP Temporal metadata share | `7.72%` | **FOUND** | Sec 5.4 |

---

## 5. Citations and Reference Cross-Check

All 15 citation keys in `main_lncs.tex` map 1-to-1 to entries in `references.bib`:
- `purba2021`, `mazloom2016`, `chen2018`, `tricomi2024`, `kaufman2012`, `ling2022`, `ho2025`, `ngo2025`, `lindgaard2006`, `poudel2024`, `czyz2025`, `anggraeni2024`, `breiman2001`, `prokhorenkova2018`, `lundberg2017`.
- **Undefined citations:** 0
- **Unused bib entries:** 0
- **Undefined labels/refs:** 0

---

## 6. PDF Artifact Identification & Reproducibility Note

- **File Path:** [`paper_upgrade/aciids_lncs_draft/main_lncs.pdf`](file:///d:/HocTap/NCKH_2026/RIVF/paper_upgrade/aciids_lncs_draft/main_lncs.pdf)
- **File Size:** `1,210,403 bytes` (approx. 1.15 MiB)
- **SHA-256 Checksum (independent final rebuild):** `799D63C45DBE368E1B09B95024F096B9AE1C801F4B709A4203CA8D7B0EF55711`

> [!NOTE]
> **Byte Reproducibility Notice:** Tectonic / XeTeX PDF outputs may not be bit-for-bit byte-reproducible across separate invocations due to internal timestamp embedding and dynamic object ID assignment in PDF metadata streams. Therefore, the SHA-256 hash above identifies this specific compiled final artifact rather than serving as proof of byte-level compiler reproducibility.

---

## 7. Venue Mismatch & Page Budget Status

### Explicit Venue Mismatch Disclosure
- `MANUSCRIPT_RECONSTRUCTED.md` metadata notes: `Venue: IEEE RIVF`
- Current draft artifact: `ACIIDS 2027 (Springer LNCS, llncs.cls)` per `ACIIDS_DRAFT_STATUS.md`.
- **Policy Statement:** This build is assessed only as an ACIIDS 2027 submission artifact; the older IEEE RIVF metadata is superseded for this artifact. The public ACIIDS instructions do not state a double-blind or anonymous-submission requirement.
- Current work remains strictly scoped as an **auditable ACIIDS 2027 LNCS draft**.

### Page-Limit Compliance: WITHIN ABSOLUTE MAXIMUM, ABOVE STANDARD LENGTH
- **Current Page Count:** Exactly **17 pages**.
- **Official requirement checked 2026-10-01:** ACIIDS 2027 specifies 12--15 pages including figures, tables, and references; submissions may exceed the standard length up to an absolute maximum of 25 pages, with extra-page charges potentially applying.
- **Compliance Status:** The 17-page PDF is below the official 25-page absolute maximum but exceeds the standard 15-page length by two pages; extra-page charges may apply.
- **Official source:** https://aciids.pwr.edu.pl/2027/submit.html
- If avoiding extra-page charges is required, the layout can be condensed by resizing figures (e.g., Figures 5--8) or moving secondary diagnostic plots to supplementary material without altering scientific findings.

---

## 8. Final Review Recommendation

The LaTeX manuscript and compiled PDF have achieved complete evidence synchronization, clean typography (zero overfull boxes), and portable mechanical verification. Ready for Codex final review.