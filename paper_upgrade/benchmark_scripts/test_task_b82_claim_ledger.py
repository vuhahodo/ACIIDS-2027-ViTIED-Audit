#!/usr/bin/env python3
"""
Unit tests for Task B82: Claim Ledger (G1 Repaired)
"""

from pathlib import Path
import sys
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from paper_upgrade.benchmark_scripts.task_b82_claim_ledger import (
    parse_numbers_v2,
    build_macro_provenance_map,
    generate_claim_ledger,
    write_claim_issues_markdown,
    OUT_DIR
)


def test_parse_numbers_v2():
    macros = parse_numbers_v2()
    assert len(macros) >= 150
    assert "nVid" in macros
    assert "rhocbB" in macros
    assert "gapB" in macros


def test_macro_provenance_map():
    prov = build_macro_provenance_map()
    assert len(prov) >= 50
    assert prov["nVid"]["val"] == "9114"
    assert prov["nCre"]["val"] == "384"
    assert "audit_v2.json" in prov["nVid"]["file"]


def test_generate_claim_ledger():
    df_ledger = generate_claim_ledger()
    required_cols = [
        "tex_line", "claim_text", "statistic_name",
        "csv_file_row_column", "value_in_csv", "value_in_tex",
        "match_yes_no", "issue_type", "match_numeric", "provenance_status"
    ]
    assert all(c in df_ledger.columns for c in required_cols)
    assert len(df_ledger) >= 200


def test_flagged_issues_present():
    df_ledger = generate_claim_ledger()
    issue_types = set(df_ledger["issue_type"])

    expected_issues = [
        "PUBLICATION_TIME_AVAILABILITY_UNVERIFIED",
        "AD_HOC_NOISE_THRESHOLD",
        "FEATURE_DIMENSION_MISMATCH",
        "BOOTSTRAP_MEAN_VS_SPLIT_MEAN_DISCREPANCY",
        "MISSING_E5_REVISION"
    ]
    for issue in expected_issues:
        assert issue in issue_types, f"Expected issue type {issue} not found in ledger!"
    assert ("TARGET_WEIGHT_ATTRIBUTION_UNSUPPORTED" in issue_types or "TARGET_WEIGHT_ATTRIBUTION_ERRONEOUS" in issue_types)


def test_claim_issues_word_count():
    df_ledger = generate_claim_ledger()
    content = write_claim_issues_markdown(df_ledger)
    words = len(content.split())
    assert words <= 400, f"claim_issues.md exceeded 400 words: {words} words"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
