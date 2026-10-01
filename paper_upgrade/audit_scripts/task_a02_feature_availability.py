#!/usr/bin/env python3
"""TASK_A02: read-only prediction-time feature availability audit.

This is a provenance audit, not a modeling script.  A feature is classified
only from the surviving raw schemas, preprocessing code, and documentation;
missing timestamp/provenance evidence is recorded as unknown.
"""
from __future__ import annotations

import csv
import hashlib
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "paper_upgrade" / "artifacts"
OUT.mkdir(parents=True, exist_ok=True)
CSV_OUT = OUT / "FEATURE_AVAILABILITY_REPORT.csv"
MD_OUT = OUT / "FEATURE_AVAILABILITY_REPORT.md"


# The frozen Stage B budgets. Historical Set C labels are intentionally not
# used here: current C means A+validated hook and D means A+text+hook.
FEATURES = [
    ("vid_duration_sec", "A;B;C;D", "publication-observable", "vid_duration_sec/vid_duration", "Video duration is intrinsic to the uploaded video and appears as raw upload metadata; no post-outcome interaction is involved."),
    ("music_nused", "A;B;C;D", "scrape-time", "music_nused", "02_feature_engineering.py explicitly describes this as a snapshot at scrape time; no publication-time timestamp/provenance is present."),
    ("log_music_nused", "A;B;C;D", "scrape-time", "music_nused -> log1p", "Deterministic transform of scrape-time music_nused; it cannot become publication-time merely by transformation."),
    ("music_originality", "A;B;C;D", "unknown", "music_originality", "The field is present and used, but surviving files do not establish when the platform value was measured or whether it was fixed at posting."),
    ("post_hour", "A;B;C;D", "publication-observable", "vid_postTime -> post_hour", "Derived from the video's posting timestamp; the source row contains vid_postTime and the preprocessing derives the hour."),
    ("post_day_num", "A;B;C;D", "publication-observable", "vid_postTime -> post_day", "Derived from posting time; day-of-week is fixed once vid_postTime is known."),
    ("is_weekend", "A;B;C;D", "publication-observable", "post_day_num -> is_weekend", "Deterministic transform of the publication day."),
    ("post_hour_sin", "A;B;C;D", "publication-observable", "post_hour -> sin", "Deterministic cyclic transform of publication hour."),
    ("post_hour_cos", "A;B;C;D", "publication-observable", "post_hour -> cos", "Deterministic cyclic transform of publication hour."),
    ("caption_text", "B;D", "publication-observable", "vid_caption/vid_desc_clean", "Caption is part of the post; cleaning preserves publication content. The available files do not provide an edit-history audit."),
    ("hashtag_text", "B;D", "publication-observable", "vid_hashtags/vid_hashtags_normalized", "Hashtags are attached to the post and normalized from the raw hashtag field."),
    ("hashtag_count", "B;D", "publication-observable", "vid_hashtags -> hashtag_count", "Deterministic count of publication hashtags."),
    ("caption_tfidf_svd", "B;D", "publication-observable", "vid_desc_clean -> fold-local TF-IDF/SVD", "Content originates in the post; learned vocabulary/SVD must be fit only on the training fold, as source comments specify."),
    ("hashtag_tfidf_svd", "B;D", "publication-observable", "vid_hashtags_normalized -> fold-local TF-IDF/SVD", "Content originates in the post; learned vocabulary/SVD must be fit only on the training fold."),
    ("hook_has_speech", "C;D", "early-observation", "hook JSON, first 0-5 seconds", "Rule-based descriptor is extracted from the first five seconds; it requires observing/processing the video after publication and is not a zero-second publication feature."),
    ("hook_has_onscreen_text", "C;D", "early-observation", "hook JSON, first 0-5 seconds", "First-five-second visual/text observation; timing of annotation is not separately documented."),
    ("hook_has_music", "C;D", "early-observation", "hook JSON, first 0-5 seconds", "First-five-second audio observation; distinct from scrape-time music_nused."),
    ("hook_has_sfx", "C;D", "early-observation", "hook JSON, first 0-5 seconds", "First-five-second audio observation."),
    ("hook_has_ambient", "C;D", "early-observation", "hook JSON, first 0-5 seconds", "First-five-second audio observation."),
    ("hook_has_voice", "C;D", "early-observation", "hook JSON, first 0-5 seconds", "First-five-second audio observation."),
    ("hook_n_scene_changes", "C;D", "early-observation", "hook JSON, first 0-5 seconds", "Aggregates first-five-second visual transitions."),
    ("hook_n_camera_moves", "C;D", "early-observation", "hook JSON, first 0-5 seconds", "Aggregates first-five-second camera movement descriptors."),
    ("hook_n_speech_segments", "C;D", "early-observation", "hook JSON, first 0-5 seconds", "Aggregates speech segments observed in the first five seconds."),
    ("hook_n_text_segments", "C;D", "early-observation", "hook JSON, first 0-5 seconds", "Aggregates on-screen text segments observed in the first five seconds."),
    ("hook_speech_word_count", "C;D", "early-observation", "hook JSON, first 0-5 seconds", "Aggregates transcribed speech in the first five seconds; annotation/provenance is not human-validated."),
    ("hook_text_char_count", "C;D", "early-observation", "hook JSON, first 0-5 seconds", "Aggregates first-five-second on-screen text."),
    ("hook_scene_change_rate", "C;D", "early-observation", "hook_n_scene_changes -> /5", "Deterministic transform of first-five-second scene changes."),
    ("hook_avg_words_per_speech_seg", "C;D", "early-observation", "hook speech counts -> ratio", "Deterministic transform of first-five-second speech descriptors."),
    ("topic", "none", "unknown", "topic", "Topic is present in raw tables and used in taxonomy analyses, but its labeling source and timing are not documented; do not assume publication availability."),
    ("music_id", "none", "unknown", "music_id", "Platform music identifier is present, but timing/availability at posting is not established."),
    ("music_title", "none", "unknown", "music_title", "Platform music metadata is present, but timing/availability at posting is not established."),
    ("music_authorName", "none", "unknown", "music_authorName", "Platform music metadata is present, but timing/availability at posting is not established."),
    ("user_nfollower", "none", "scrape-time", "user_nfollower", "Creator profile count is a snapshot field; no historical timestamp proves it was available at publication."),
    ("user_total_likes", "none", "scrape-time", "user_total_likes", "Creator profile count is a snapshot field; no historical timestamp proves it was available at publication."),
    ("user_nvideo", "none", "scrape-time", "user_nvideo", "Creator profile count is a snapshot field; no historical timestamp proves it was available at publication."),
    ("profile_url", "none", "unknown", "profile_url", "Identifier/URL has no documented prediction-time provenance and is excluded from current budgets."),
    ("vid_existtime_hrs", "none", "scrape-time", "vid_scrapeTime - vid_postTime", "Elapsed age is computed using scrape time and is a target-age/design variable, not a publication-content feature."),
]

TARGET_COLUMNS = {
    "vid_nview", "vid_nlike", "vid_nshare", "vid_nsave", "vid_ncomment",
    "viral_score", "has_missing_share", "is_young_video",
}


def read_header(path: Path) -> list[str]:
    with path.open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        return next(csv.reader(f), [])


def evidence_locations() -> dict[str, list[str]]:
    paths = [ROOT / "viralscore_full" / "02_feature_engineering.py", ROOT / "viralscore_full" / "02b_hook_features.py", ROOT / "viralscore_full" / "08_full_creator_disjoint_pipeline.py", ROOT / "paper_upgrade" / "RESEARCH_AUDIT.md", ROOT / "paper_upgrade" / "CLAIM_EVIDENCE_MATRIX.md"]
    out = {}
    terms = ["music_nused", "post_hour", "vid_desc_clean", "vid_hashtags_normalized", "hook", "user_nfollower", "vid_existtime_hrs", "topic"]
    for term in terms:
        hits = []
        for p in paths:
            if not p.exists():
                continue
            for n, line in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                if term.lower() in line.lower():
                    hits.append(f"{p.relative_to(ROOT).as_posix()}:{n}: {line.strip()[:240]}")
        out[term] = hits[:8]
    return out


def main() -> None:
    raw_path = ROOT / "data" / "training_data.csv"
    target_path = ROOT / "data" / "train_with_target.csv"
    raw_cols = set(read_header(raw_path))
    target_cols = set(read_header(target_path))
    evidence = evidence_locations()

    rows = []
    seen = set()
    for feature, budgets, status, source, rationale in FEATURES:
        if feature in seen:
            raise AssertionError(f"duplicate candidate feature: {feature}")
        seen.add(feature)
        if status not in {"publication-observable", "early-observation", "scrape-time", "post-outcome", "unknown"}:
            raise AssertionError(f"invalid status: {status}")
        if feature in TARGET_COLUMNS:
            raise AssertionError(f"target column included as candidate: {feature}")
        related = next((t for t in evidence if t in source.lower()), None)
        rows.append({
            "feature": feature,
            "budget": budgets,
            "status": status,
            "source_or_derived_from": source,
            "raw_schema_present": str(any(s.lower() in {c.lower() for c in raw_cols} for s in re.split(r"\s*/\s*|\s*->\s*", source) if s and not s.startswith("fold-local"))),
            "evidence_files": ";".join(related and evidence[related] or []),
            "rationale": rationale,
        })

    if seen & TARGET_COLUMNS:
        raise AssertionError("target columns are not excluded")
    if len(rows) != len(FEATURES) or len({r["feature"] for r in rows}) != len(rows):
        raise AssertionError("candidate feature coverage is not one-row-per-feature")

    with CSV_OUT.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    counts = Counter(r["status"] for r in rows)
    report = [
        "# Feature Availability Report (TASK_A02)", "",
        f"Generated (UTC): {datetime.now(timezone.utc).isoformat()}", "",
        "## Decision", "",
        "This audit classifies candidate predictors for the frozen budgets A–D using only surviving schemas, preprocessing code, and existing documentation. It does not run models and does not infer timing from a feature name alone.", "",
        "## Frozen Budget Interpretation", "",
        "- A: clean metadata/time features; `music_nused` remains excluded unless publication-time availability is established.",
        "- B: A + caption/hashtag text represented by fold-local TF-IDF/SVD.",
        "- C: A + validated/auditable five-second hook descriptors; these are early-observation, not zero-second publication features.",
        "- D: A + text + hook.", "",
        "## Status Counts", "",
        "| Status | Candidate features |", "|---|---:|",
    ]
    report += [f"| {k} | {v} |" for k, v in sorted(counts.items())]
    report += ["", "## Required Decisions Before Modeling", "", "1. Exclude `music_nused` and its log transform from publication-observable A–D unless timestamped provenance demonstrates availability at posting.", "2. Treat hook descriptors as a separate early-observation budget and document the five-second observation requirement plus annotation provenance.", "3. Exclude creator profile/history from the unseen-creator content experiment; the surviving values are scrape-time snapshots without cutoff-aware histories.", "4. Treat `topic`, music identifiers/labels, and `music_originality` as unknown until their provenance is documented.", "5. Keep target/outcome columns out of all candidate budgets.", "", "## Explicitly Excluded Target/Outcome Columns", "", "`vid_nview`, `vid_nlike`, `vid_nshare`, `vid_nsave`, `vid_ncomment`, `viral_score`, `has_missing_share`, and `is_young_video` are target construction or target-derived fields and are not candidate predictors.", "", "## Limitations", "", "- The data contain a scrape timestamp, but not a timestamped feature snapshot at publication for profile/music fields.", "- Hook JSON appears to describe the first five seconds, but annotation generation time, human validation, and exact publication-time availability are not established.", "- `vid_existtime_hrs` is available at scrape time and is treated as a target-age/design variable, not as a predictor.", "- This audit does not establish construct validity or duplicate/near-duplicate safety.", "", "The row-level classification is in `FEATURE_AVAILABILITY_REPORT.csv`."
    ]
    MD_OUT.write_text("\n".join(report) + "\n", encoding="utf-8")
    print(f"Wrote {CSV_OUT} and {MD_OUT}; {len(rows)} candidates; statuses={dict(counts)}")


if __name__ == "__main__":
    main()
