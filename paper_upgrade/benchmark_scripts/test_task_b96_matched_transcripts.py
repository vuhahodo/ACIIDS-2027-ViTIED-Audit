#!/usr/bin/env python3
"""
test_task_b96_matched_transcripts.py — Unit and regression tests for task b96.
"""

import sys
import unittest
import pandas as pd
import numpy as np
from pathlib import Path

# Add script directory to sys.path
SCRIPT_DIR = Path(__file__).resolve().parent
ROOT = SCRIPT_DIR.parent.parent
sys.path.insert(0, str(SCRIPT_DIR))

from task_b96_matched_transcripts import (
    WHITELISTED_PARQUET_COLUMNS,
    read_whitelisted_parquet,
    build_matched_transcripts,
    DEFAULT_PARQUET_PATH,
    DEFAULT_PUBLIC_SRC_DIR,
    DEFAULT_BIJECTION_PATH,
    DEFAULT_OUT_DIR,
)


class TestTaskB96MatchedTranscripts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Run pipeline if output does not exist
        if not (DEFAULT_OUT_DIR / "matched_table.csv").exists():
            build_matched_transcripts()

    def test_parquet_column_whitelist_enforcement(self):
        """Assert requesting any non-whitelisted column raises ValueError."""
        forbidden_cols = ["hook", "category", "vid_nview", "isAd", "words_per_second"]
        for col in forbidden_cols:
            with self.assertRaises(ValueError):
                read_whitelisted_parquet(DEFAULT_PARQUET_PATH, requested_cols=[col])

        # Allowed subset should succeed
        df_sub = read_whitelisted_parquet(
            DEFAULT_PARQUET_PATH, requested_cols=["vid_url", "transcript_full"]
        )
        self.assertEqual(list(df_sub.columns), ["vid_url", "transcript_full"])
        self.assertEqual(len(df_sub), 7046)

    def test_matched_table_structure_and_gates(self):
        """Assert matched_table.csv has exact expected shape, unique keys, and creator count."""
        table_path = DEFAULT_OUT_DIR / "matched_table.csv"
        self.assertTrue(table_path.exists())

        df = pd.read_csv(table_path, dtype=str)
        self.assertEqual(len(df), 7046)

        expected_cols = [
            "post_key",
            "url_id",
            "creator",
            "transcript_text",
            "nonempty_transcript",
            "supplied_has_transcript",
            "quality_flag",
        ]
        self.assertEqual(list(df.columns), expected_cols)

        # Unique keys
        self.assertEqual(df["post_key"].nunique(), 7046)
        self.assertEqual(df["url_id"].nunique(), 7046)
        self.assertEqual(df["creator"].nunique(), 358)

    def test_transcript_counts_and_disagreements(self):
        """Assert exact counts of non-empty, empty, supplied flags, and disagreements."""
        table_path = DEFAULT_OUT_DIR / "matched_table.csv"
        df = pd.read_csv(table_path)

        nonempty = df["nonempty_transcript"].astype(bool)
        supplied = df["supplied_has_transcript"].astype(bool)

        self.assertEqual(int(nonempty.sum()), 5588)
        self.assertEqual(int((~nonempty).sum()), 1458)
        self.assertEqual(int(supplied.sum()), 5669)
        self.assertEqual(int((~supplied).sum()), 1377)

        # Disagreements
        disagree = supplied != nonempty
        self.assertEqual(int(disagree.sum()), 81)
        self.assertEqual(int((supplied & ~nonempty).sum()), 81)
        self.assertEqual(int((~supplied & nonempty).sum()), 0)

        # Quality flags
        q_counts = df["quality_flag"].value_counts().to_dict()
        self.assertEqual(q_counts.get("CLEAN"), 4143)
        self.assertEqual(q_counts.get("NEEDS_REVIEW"), 2493)
        self.assertEqual(q_counts.get("LYRICS_NOISE_MASKED"), 410)

    def test_summary_and_selection_audit_csvs(self):
        """Assert matched_table_summary.csv and selection_audit.csv are properly populated."""
        sum_path = DEFAULT_OUT_DIR / "matched_table_summary.csv"
        self.assertTrue(sum_path.exists())
        df_sum = pd.read_csv(sum_path).set_index("metric")

        self.assertEqual(int(df_sum.loc["total_rows", "value"]), 7046)
        self.assertEqual(int(df_sum.loc["matched_creators", "value"]), 358)
        self.assertEqual(int(df_sum.loc["unmatched_creators", "value"]), 313)
        self.assertEqual(int(df_sum.loc["creator_overlap", "value"]), 287)
        self.assertEqual(int(df_sum.loc["flag_disagreement_count", "value"]), 81)

        audit_path = DEFAULT_OUT_DIR / "selection_audit.csv"
        self.assertTrue(audit_path.exists())
        df_audit = pd.read_csv(audit_path).set_index("feature")

        self.assertAlmostEqual(float(df_audit.loc["primary_target_y1", "old_7046_mean"]), 4.3995, places=3)
        self.assertAlmostEqual(float(df_audit.loc["primary_target_y1", "other_2068_mean"]), 4.1613, places=3)
        self.assertEqual(float(df_audit.loc["unique_creators", "old_7046_mean"]), 358.0)
        self.assertEqual(float(df_audit.loc["unique_creators", "other_2068_mean"]), 313.0)

    def test_transcript_diagnostics_content(self):
        """Assert transcript_diagnostics.csv contains length distributions and hygiene checks."""
        diag_path = DEFAULT_OUT_DIR / "transcript_diagnostics.csv"
        self.assertTrue(diag_path.exists())
        df_diag = pd.read_csv(diag_path).set_index("diagnostic")

        # Non-empty char and token counts
        self.assertEqual(int(df_diag.loc["char_length", "count"]), 5588)
        self.assertEqual(int(df_diag.loc["token_length", "count"]), 5588)
        self.assertAlmostEqual(float(df_diag.loc["char_length", "mean"]), 837.57, places=1)
        self.assertAlmostEqual(float(df_diag.loc["token_length", "mean"]), 193.47, places=1)

        # Check caption containment and duplicate text counts
        self.assertEqual(int(df_diag.loc["contains_post_caption", "count"]), 39)
        self.assertEqual(int(df_diag.loc["duplicated_across_creators", "count"]), 21)
        self.assertEqual(int(df_diag.loc["gt_50pct_non_letter_chars", "count"]), 6)

    def test_negative_tampered_id_mapping(self):
        """Assert pipeline raises AssertionError if bijection mapping is tampered."""
        # Create a tampered mapping file in temporary/scratch
        tampered_path = ROOT / "paper_upgrade" / "artifacts" / "matched_transcripts" / "tampered_map_test.csv"
        df_map = pd.read_csv(DEFAULT_BIJECTION_PATH, dtype=str)
        # Drop one row so that it cannot match all 7,046
        df_map_tampered = df_map.iloc[100:].copy()
        df_map_tampered.to_csv(tampered_path, index=False)

        tampered_dir = ROOT / "paper_upgrade" / "artifacts" / "matched_transcripts" / "tampered_out"
        try:
            with self.assertRaises(AssertionError):
                build_matched_transcripts(
                    bijection_path=tampered_path,
                    out_dir=tampered_dir,
                )
        finally:
            if tampered_path.exists():
                tampered_path.unlink()
            if tampered_dir.exists():
                tampered_dir.rmdir()


if __name__ == "__main__":
    unittest.main()
