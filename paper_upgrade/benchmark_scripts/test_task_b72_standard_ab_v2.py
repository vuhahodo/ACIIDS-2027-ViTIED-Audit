#!/usr/bin/env python3
"""
Unit tests for Task B72: Standard ViTIED A/B(+E5) V2 Benchmark Pipeline
"""

import numpy as np
import pandas as pd
import pytest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from paper_upgrade.benchmark_scripts.task_b72_standard_ab_v2 import (
    parse_duration_to_sec,
    parse_tags,
    clean_caption_text,
    extract_time_features,
    derive_raw_features,
    parse_compact_number
)


def test_parse_compact_number():
    assert parse_compact_number("103.3K") == 103300.0
    assert parse_compact_number("1.2M") == 1200000.0
    assert parse_compact_number("532") == 532.0
    assert parse_compact_number(123) == 123.0
    assert parse_compact_number(45.6) == 45.6
    assert np.isnan(parse_compact_number("Share"))
    assert np.isnan(parse_compact_number(np.nan))


def test_parse_duration_to_sec():
    assert parse_duration_to_sec("00:57") == 57.0
    assert parse_duration_to_sec("01:00") == 60.0
    assert parse_duration_to_sec("01:02:03") == 3723.0
    assert parse_duration_to_sec("00:00") == 0.0
    assert parse_duration_to_sec("0:00") == 0.0
    # In training_data.csv, plain 0 was stored as NaN in vid_duration_sec
    assert np.isnan(parse_duration_to_sec("0"))
    assert np.isnan(parse_duration_to_sec(None))
    assert np.isnan(parse_duration_to_sec(np.nan))
    assert np.isnan(parse_duration_to_sec("invalid"))


def test_parse_tags():
    norm, cnt = parse_tags("bsihue, hudaskinlab")
    assert norm == "['bsihue', 'hudaskinlab']"
    assert cnt == 2

    norm_empty, cnt_empty = parse_tags(np.nan)
    assert norm_empty == "[]"
    assert cnt_empty == 0

    norm_spaces, cnt_spaces = parse_tags("  Food , travel  ,  Vlog  ")
    assert norm_spaces == "['food', 'travel', 'vlog']"
    assert cnt_spaces == 3


def test_clean_caption_text():
    raw = "Check this out https://tiktok.com/@user @friend great video! \U0001f337"
    cleaned = clean_caption_text(raw)
    assert "https" not in cleaned
    assert "@user" not in cleaned
    assert "@friend" not in cleaned
    assert len(cleaned) > 0

    assert clean_caption_text(np.nan) == ""
    assert clean_caption_text("") == ""


def test_extract_time_features():
    df = pd.DataFrame({
        "post_hour": [3, 18, 0],
        "post_day": ["Wednesday", "Wednesday", "Sunday"]
    })
    meta = extract_time_features(df)
    assert meta.shape == (3, 5)
    assert list(meta.columns) == ["post_hour", "post_hour_sin", "post_hour_cos", "post_day_num", "is_weekend"]
    assert meta.iloc[0]["post_day_num"] == 2.0  # Wednesday
    assert meta.iloc[0]["is_weekend"] == 0.0
    assert meta.iloc[2]["post_day_num"] == 6.0  # Sunday
    assert meta.iloc[2]["is_weekend"] == 1.0


def test_derive_raw_features():
    df_raw = pd.DataFrame({
        "vid_duration": ["00:30", "0", "00:00"],
        "vid_caption": ["Hello world", np.nan, "Testing 123"],
        "vid_hashtags": ["fun, viral", np.nan, "dance"],
        "vid_postTime": [
            "2023-09-27 03:09:04+07:00",
            "2023-09-27 18:10:52+07:00",
            "2023-09-24 00:07:40+07:00"
        ]
    })
    derived = derive_raw_features(df_raw)
    assert derived["vid_duration_sec"].iloc[0] == 30.0
    assert np.isnan(derived["vid_duration_sec"].iloc[1])
    assert derived["vid_duration_sec"].iloc[2] == 0.0
    assert derived["hashtag_count"].tolist() == [2, 0, 1]
    assert derived["post_hour"].tolist() == [3, 18, 0]
    assert derived["post_day"].tolist() == ["Wednesday", "Wednesday", "Sunday"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
