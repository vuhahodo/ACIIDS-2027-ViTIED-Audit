# -*- coding: utf-8 -*-
"""
Path-portable PDF & TeX Audit Script.
Resolves all paths relative to __file__ so it can execute correctly from
any working directory (including repository root and aciids_lncs_draft).
Re-extracts PDF text from main_lncs.pdf, verifies page count, checks forbidden
claims, citation integrity, undefined references, and key numerical quantities.
"""

import sys
import re
from pathlib import Path

# Path-portable directory resolution
SCRIPT_DIR = Path(__file__).resolve().parent
PAPER_UPGRADE_DIR = SCRIPT_DIR.parent
DRAFT_DIR = PAPER_UPGRADE_DIR / "aciids_lncs_draft"
PDF_PATH = DRAFT_DIR / "main_lncs.pdf"
EXTRACTED_TXT_PATH = DRAFT_DIR / "extracted_pdf_text.txt"
TEX_PATH = DRAFT_DIR / "main_lncs.tex"
LOG_PATH = DRAFT_DIR / "main_lncs.log"

print(f"Executing audit_pdf.py")
print(f"Current working directory: {Path.cwd()}")
print(f"Resolved DRAFT_DIR: {DRAFT_DIR}")

# 1. Re-extract PDF text and verify page count
import fitz
if not PDF_PATH.exists():
    print(f"ERROR: PDF not found at {PDF_PATH}")
    sys.exit(1)

doc = fitz.open(str(PDF_PATH))
page_count = len(doc)
print(f"Loaded {PDF_PATH.name}: {page_count} pages")

pages_text = []
for idx, page in enumerate(doc):
    pages_text.append(f"--- PAGE {idx + 1} ---")
    pages_text.append(page.get_text())
pdf_extracted = "\n".join(pages_text)

with open(EXTRACTED_TXT_PATH, "w", encoding="utf-8") as f:
    f.write(pdf_extracted)
print(f"Extracted {len(pdf_extracted)} characters to {EXTRACTED_TXT_PATH.name}")

pdf_text_lower = pdf_extracted.lower()

with open(TEX_PATH, "r", encoding="utf-8") as f:
    tex_text = f.read()
tex_text_lower = tex_text.lower()

# 2. Forbidden claims check
forbidden = [
    'leakage-free',
    'prove no contamination',
    'proves no contamination',
    'do not inflate',
    'does not inflate',
    'causal superiority',
    'architectural superiority',
    'suggestive, nonlinear ranking utility',
    'suggestive empirical evidence',
    'cannot capture the non-additive',
    'upwards of 90%'
]

print("\n=== 1. FORBIDDEN CLAIMS AUDIT ===")
forbidden_errors = 0
for c in forbidden:
    c_pdf = pdf_text_lower.count(c)
    c_tex = tex_text_lower.count(c)
    status = "CLEAN" if (c_pdf == 0 and c_tex == 0) else "FOUND"
    print(f"[{status}] '{c}' -> in .tex: {c_tex}, in PDF: {c_pdf}")
    if c_pdf > 0 or c_tex > 0:
        forbidden_errors += (c_pdf + c_tex)

# 3. Key numerical quantities check
numbers = [
    ('7,046', '7,046 videos'),
    ('358', '358 creators'),
    ('0.3644', 'CatBoost Budget A rho'),
    ('0.3749', 'CatBoost Budget B rho'),
    ('0.4102', 'CatBoost Budget C rho'),
    ('0.4201', 'CatBoost Budget D rho'),
    ('0.0444', 'CatBoost Hook delta rho'),
    ('0.2144', 'CatBoost Holm padj'),
    ('0.0006', 'Ridge Hook delta rho'),
    ('0.8412', 'Ridge unadj p / padj'),
    ('146.2', 'Colliding test videos'),
    ('10.50%', 'Collision test pct'),
    ('7/15', 'Monotonic progression count'),
    ('15/15', 'Point estimate ordering persistence'),
    ('-0.9998', 'Pearson r temporal confounding'),
    ('44.94%', 'Text SVD TreeSHAP'),
    ('26.85%', 'Tech metadata TreeSHAP'),
    ('20.49%', 'Hook TreeSHAP'),
    ('7.72%', 'Temporal metadata TreeSHAP')
]

print("\n=== 2. KEY NUMERICAL CLAIM VERIFICATION (IN PDF) ===")
missing_numbers = 0
for num, desc in numbers:
    variants = [num.lower()]
    if num.startswith('-'):
        variants.append('\u2212' + num[1:].lower())
    in_pdf = any(v in pdf_text_lower for v in variants)
    status = "FOUND" if in_pdf else "MISSING"
    print(f"[{status}] {desc} ({num})")
    if not in_pdf:
        missing_numbers += 1

# 4. Citation and reference integrity
print("\n=== 3. CITATIONS AND REFERENCES AUDIT ===")
with open(LOG_PATH, "r", encoding="utf-8", errors="ignore") as f:
    log_content = f.read()

undef_cites = re.findall(r"Citation `([^']+)' on page \d+ undefined", log_content)
undef_refs = re.findall(r"Reference `([^']+)' on page \d+ undefined", log_content)

print(f"Undefined citations in log: {len(undef_cites)} {undef_cites if undef_cites else ''}")
print(f"Undefined references in log: {len(undef_refs)} {undef_refs if undef_refs else ''}")

# 5. Summary
print("\n=== AUDIT SUMMARY ===")
print(f"Page count: {page_count}")
print(f"Forbidden claim violations: {forbidden_errors}")
print(f"Missing key numerical quantities: {missing_numbers}")
print(f"Undefined citations: {len(undef_cites)}")
print(f"Undefined references: {len(undef_refs)}")

if forbidden_errors == 0 and missing_numbers == 0 and len(undef_cites) == 0 and len(undef_refs) == 0:
    print("RESULT: ALL AUDIT CHECKS PASSED PERFECTLY!")
    sys.exit(0)
else:
    print("RESULT: AUDIT FAILED DUE TO DISCREPANCIES.")
    sys.exit(1)
