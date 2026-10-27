#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_task_b94_build_argon_package.py

Unit and integration tests for Task G7/G7R / G9-2 review package for Argon (v5).
Verifies:
  - All components exist and are non-empty for v5.
  - MANIFEST.csv accurately records SHA-256 hashes and file sizes.
  - No stale references.bib in source or manifest.
  - No broken '9{,' in 04_formulas_explained_vi.md; correctly formatted '9.096'.
  - No internal jargon (no agent names, no bus IDs, no task codes).
  - No hook references or raw data leaks in any review package markdown file.
  - Current v5 equation and table references are used throughout.
  - Toy examples in formulas_explained compute to exact mathematical identities.
  - Macro numbers in summary_vi match macro source files.
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from task_b94_build_argon_package import (
    build_package,
    build_toy_random_reference,
    build_toy_rank_decomposition,
    compute_sha256,
    parse_tex_macros,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
PACKAGE_DIR = REPO_ROOT / "paper_upgrade" / "review_package_for_argon"


@pytest.fixture(scope="module")
def built_package():
    res = build_package(repo_root=REPO_ROOT, out_dir=PACKAGE_DIR)
    return res


def test_package_components_exist(built_package):
    required_files = [
        "00_README_Argon.md",
        "01_paper/submission_v5.pdf",
        "01_paper/source/submission_v5.tex",
        "01_paper/source/numbers_v2.tex",
        "01_paper/source/numbers_v4.tex",
        "01_paper/source/numbers_v5.tex",
        "01_paper/source/tables_v4/tab_main.tex",
        "01_paper/source/tables_v5/tab_robust.tex",
        "02_summary_vi.md",
        "03_claims_and_evidence.md",
        "04_formulas_explained_vi.md",
        "05_changes_since_first_draft.md",
        "06_questions_for_Argon.md",
        "07_limitations_and_open_items.md",
        "MANIFEST.csv",
    ]

    for rel_path in required_files:
        fp = PACKAGE_DIR / rel_path
        assert fp.exists(), f"Missing required file: {rel_path}"
        assert fp.stat().st_size > 0, f"File is empty: {rel_path}"

    # Ensure stale references.bib is NOT present
    stale_bib = PACKAGE_DIR / "01_paper" / "source" / "references.bib"
    assert not stale_bib.exists(), "stale references.bib must not be present in review package"


def test_manifest_integrity(built_package):
    manifest_path = PACKAGE_DIR / "MANIFEST.csv"
    assert manifest_path.exists()

    with open(manifest_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    assert len(rows) > 0

    for r in rows:
        assert "references.bib" not in r["relative_path"], "references.bib must not appear in manifest"
        fp = PACKAGE_DIR / r["relative_path"]
        assert fp.exists(), f"File in manifest does not exist: {r['relative_path']}"
        actual_bytes = fp.stat().st_size
        assert actual_bytes == int(r["bytes"]), f"Byte mismatch for {r['relative_path']}"
        actual_sha = compute_sha256(fp)
        assert actual_sha == r["sha256"], f"SHA-256 mismatch for {r['relative_path']}"


def test_formulas_appearance_count_format(built_package):
    formulas_text = (PACKAGE_DIR / "04_formulas_explained_vi.md").read_text(encoding="utf-8")
    assert "9.096" in formulas_text, "Expected '9.096' appearance count in 04_formulas_explained_vi.md"
    assert "9{," not in formulas_text, "Found broken '9{,' in 04_formulas_explained_vi.md"
    assert "{," not in formulas_text, "Found TeX '{,' remnant in 04_formulas_explained_vi.md"


def test_no_internal_jargon_or_agent_names(built_package):
    """Ensure no agent names or internal task codes leak into Argon markdown documents."""
    prohibited_terms = [
        "Codex",
        "Gemini",
        "Claude",
        "task_b",
        "agent_bus",
        "TASK G",
        "G6",
        "G7",
        "G8",
        "G9",
    ]

    md_files = [
        "00_README_Argon.md",
        "02_summary_vi.md",
        "03_claims_and_evidence.md",
        "04_formulas_explained_vi.md",
        "05_changes_since_first_draft.md",
        "06_questions_for_Argon.md",
        "07_limitations_and_open_items.md",
    ]

    for rel_path in md_files:
        content = (PACKAGE_DIR / rel_path).read_text(encoding="utf-8")
        for term in prohibited_terms:
            assert term not in content, f"Prohibited internal term '{term}' found in {rel_path}"
        assert "hook" not in content.lower(), f"Prohibited word 'hook' found in {rel_path}"
        assert "{," not in content, f"Prohibited TeX remnant '{{,' found in {rel_path}"
        assert "??" not in content, f"Undefined reference '??' found in {rel_path}"


def test_no_hook_files_or_raw_data_leak(built_package):
    """Ensure no hook files, raw data, or drive files exist in package."""
    prohibited_substrings = ["hook", "precomputed_hook", "training_data.csv", "streaming_data.csv"]
    for fp in PACKAGE_DIR.rglob("*"):
        name_lower = fp.name.lower()
        for sub in prohibited_substrings:
            assert sub not in name_lower, f"Prohibited file found in package: {fp}"


def test_v5_equation_and_table_numbering(built_package):
    """Verify that current v5 equation and table numbers are used."""
    formulas_text = (PACKAGE_DIR / "04_formulas_explained_vi.md").read_text(encoding="utf-8")
    assert "submission_v5.tex" in formulas_text
    assert "Equations 3 & 4" in formulas_text or "Equations 3" in formulas_text
    assert "Equation 5" in formulas_text
    assert "Equation 6" in formulas_text
    assert "Equation 2" in formulas_text

    claims_text = (PACKAGE_DIR / "03_claims_and_evidence.md").read_text(encoding="utf-8")
    assert "Table 7" in claims_text
    assert "Table 6" in claims_text
    assert "Table 3" in claims_text
    assert "Tables 4–5" in claims_text or "Tables 4-5" in claims_text
    assert "Eq. 6" in claims_text
    assert "Table 9" in claims_text
    assert "Eq. 2" in claims_text
    assert "đối với kết quả chính" in claims_text


def test_toy_math_models():
    """Verify toy calculations adhere strictly to mathematical identities."""
    toy_rank = build_toy_rank_decomposition()
    assert abs(toy_rank["c_between"] + toy_rank["c_within"] - toy_rank["rho"]) < 1e-12

    toy_rand = build_toy_random_reference()
    assert toy_rand["exp_p"] == 0.20
    assert toy_rand["exp_ndcg"] == 0.50


def test_summary_numbers_consistency():
    """Check that numbers cited in 02_summary_vi.md match macro definitions."""
    draft_dir = REPO_ROOT / "paper_upgrade" / "aciids_lncs_draft"
    macros_v2 = parse_tex_macros(draft_dir / "numbers_v2.tex")
    macros_v4 = parse_tex_macros(draft_dir / "numbers_v4.tex")

    summary_text = (PACKAGE_DIR / "02_summary_vi.md").read_text(encoding="utf-8")

    assert "9.114" in summary_text
    assert "384" in summary_text
    assert "7.409" in summary_text
    assert "1.705" in summary_text
    assert "4.704" in summary_text
    assert "51,6%" in summary_text
    assert macros_v2["rhocbB"] in summary_text
    assert macros_v2["rhocbE"] in summary_text
    assert macros_v4["vFourRandomP"] in summary_text
    assert macros_v4["vFourRandomN"] in summary_text
