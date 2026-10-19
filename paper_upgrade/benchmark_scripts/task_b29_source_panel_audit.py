#!/usr/bin/env python3
"""Audit public ViTIED repeated snapshots against the frozen 7,046-video cohort.

This script does not alter the primary target or split manifest. Public source:
https://github.com/dthn-anna/ViTIED/tree/main/Dataset
"""
from pathlib import Path
import json
import re
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "paper_upgrade" / "artifacts"
SRC = ART / "vitied_public_source"


def parse_compact(value):
    if pd.isna(value):
        return np.nan
    value = str(value).strip().replace(",", "")
    match = re.fullmatch(r"([0-9]+(?:\.[0-9]+)?)\s*([KMB]?)", value, re.I)
    if not match:
        return np.nan
    return float(match.group(1)) * {"": 1, "K": 1e3, "M": 1e6, "B": 1e9}[match.group(2).upper()]


def parse_duration(value):
    if pd.isna(value):
        return np.nan
    value = str(value).strip()
    parts = value.split(":")
    try:
        if len(parts) == 2:
            return 60 * int(parts[0]) + int(parts[1])
        if len(parts) == 3:
            return 3600 * int(parts[0]) + 60 * int(parts[1]) + int(parts[2])
        return float(value)
    except ValueError:
        return np.nan


def main():
    candidate = pd.concat([pd.read_csv(ROOT / "data" / f)
                           for f in ("training_data.csv", "streaming_data.csv")], ignore_index=True)
    candidate["row_id"] = np.arange(len(candidate))
    source = pd.concat([pd.read_csv(SRC / f, low_memory=False)
                        for f in ("training_data.csv", "streaming_data.csv")], ignore_index=True)
    source_total = len(source)
    source = source[source.vid_id.isin(candidate.vid_id)].copy()
    source["timestamp"] = pd.to_datetime(source.vid_scrapeTime, utc=True, errors="coerce")
    source["post_timestamp"] = pd.to_datetime(source.vid_postTime, utc=True, errors="coerce")
    source["views"] = source.vid_nview.map(parse_compact)
    source["duration_parsed"] = source.vid_duration.map(parse_duration)
    source.sort_values(["vid_id", "timestamp"], inplace=True)
    candidate_ids = set(candidate.vid_id)
    grouped = source.groupby("vid_id", sort=False)
    rows = []
    for vid_id, group in grouped:
        group = group.dropna(subset=["timestamp", "views"])
        if group.empty:
            continue
        first = group.iloc[0]
        last = group.iloc[-1]
        elapsed = (last.timestamp - first.timestamp).total_seconds() / 3600
        delta = last.views - first.views
        duration_values = sorted(set(group.duration_parsed.dropna().astype(float)))
        positive_duration_values = [x for x in duration_values if x > 0]
        # Nearest observation to a 48-hour follow-up, after the first scrape.
        later = group.iloc[1:].copy()
        follow_48 = None
        if not later.empty:
            later["hours_from_first"] = (later.timestamp - first.timestamp).dt.total_seconds() / 3600
            near = later.iloc[(later.hours_from_first - 48).abs().argmin()]
            if 42 <= near.hours_from_first <= 54:
                follow_48 = near
        rows.append({
            "vid_id": int(vid_id), "snapshot_count": len(group),
            "elapsed_first_last_h": elapsed, "views_first": first.views,
            "views_last": last.views, "delta_views_first_last": delta,
            "rate_views_per_h": delta / elapsed if elapsed > 0 else np.nan,
            "n_distinct_positive_durations": len(positive_duration_values),
            "recovered_positive_duration": positive_duration_values[0] if positive_duration_values else np.nan,
            "has_zero_duration_snapshot": 0 in duration_values,
            "has_48h_followup": follow_48 is not None,
            "followup_48h_actual_h": follow_48.hours_from_first if follow_48 is not None else np.nan,
            "delta_views_48h": follow_48.views - first.views if follow_48 is not None else np.nan,
            "n_distinct_creator_ids": group.user_name.astype(str).nunique(),
            "n_distinct_post_times": group.vid_postTime.astype(str).nunique(),
            "post_time_span_seconds": (group.post_timestamp.max() - group.post_timestamp.min()).total_seconds(),
        })
    panel = pd.DataFrame(rows).merge(candidate[["vid_id", "row_id", "user_name", "vid_duration_sec", "vid_nview"]],
                                     on="vid_id", how="right", validate="one_to_one")
    assert len(panel) == len(candidate) == 7046
    assert set(panel.vid_id) == candidate_ids
    panel.sort_values("row_id", inplace=True)
    panel.to_csv(ART / "ROUND8_SOURCE_PANEL_VIDEO_LEVEL.csv", index=False)
    zero = panel.vid_duration_sec.eq(0)
    supported = panel.has_48h_followup.fillna(False)
    summary = {
        "public_source_rows_total": source_total,
        "candidate_video_count": len(panel),
        "candidate_source_snapshot_rows": len(source),
        "snapshot_count_distribution": panel.snapshot_count.value_counts().sort_index().to_dict(),
        "unique_creators": int(panel.user_name.nunique()),
        "zero_duration_candidate_videos": int(zero.sum()),
        "zero_duration_recovered_positive": int((zero & panel.recovered_positive_duration.notna()).sum()),
        "positive_duration_with_zero_snapshot": int((~zero & panel.has_zero_duration_snapshot).sum()),
        "videos_with_conflicting_positive_durations": int(panel.n_distinct_positive_durations.gt(1).sum()),
        "videos_with_inconsistent_creator_ids": int(panel.n_distinct_creator_ids.gt(1).sum()),
        "videos_with_inconsistent_post_times": int(panel.n_distinct_post_times.gt(1).sum()),
        "max_post_time_discrepancy_seconds": float(panel.post_time_span_seconds.max()),
        "elapsed_first_last_h_quantiles": panel.elapsed_first_last_h.quantile([0,.1,.25,.5,.75,.9,1]).to_dict(),
        "first_last_negative_view_deltas": int(panel.delta_views_first_last.lt(0).sum()),
        "first_last_zero_view_deltas": int(panel.delta_views_first_last.eq(0).sum()),
        "first_last_positive_view_deltas": int(panel.delta_views_first_last.gt(0).sum()),
        "48h_followup_42_to_54h_count": int(supported.sum()),
        "48h_followup_creator_count": int(panel.loc[supported, "user_name"].nunique()),
        "48h_negative_view_deltas": int(panel.loc[supported, "delta_views_48h"].lt(0).sum()),
        "48h_zero_view_deltas": int(panel.loc[supported, "delta_views_48h"].eq(0).sum()),
        "48h_positive_view_deltas": int(panel.loc[supported, "delta_views_48h"].gt(0).sum()),
        "48h_actual_h_quantiles": panel.loc[supported, "followup_48h_actual_h"].quantile([0,.25,.5,.75,1]).to_dict(),
    }
    (ART / "ROUND8_SOURCE_PANEL_AUDIT.json").write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")
    print(json.dumps(summary, indent=2, default=str))


if __name__ == "__main__":
    main()
