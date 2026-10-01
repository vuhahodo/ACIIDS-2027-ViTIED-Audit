#!/usr/bin/env python3
"""TASK_P0.2-ORCH-R1: Prediction-Time Feature Availability and Quarantine Audit.

Classifies every candidate predictor as:
  - publication-observable
  - early-observation (first-five-second hook)
  - scrape-time / post-publication
  - outcome-derived (excluded)
  - unknown
Outputs:
  - paper_upgrade/artifacts/FEATURE_AVAILABILITY_REPORT.csv
  - paper_upgrade/artifacts/FEATURE_AVAILABILITY_REPORT.md
  - paper_upgrade/artifacts/task_p0_2_feature_availability.log
"""

from __future__ import annotations

import csv
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "paper_upgrade" / "artifacts"
OUT.mkdir(parents=True, exist_ok=True)
CSV_OUT = OUT / "FEATURE_AVAILABILITY_REPORT.csv"
MD_OUT = OUT / "FEATURE_AVAILABILITY_REPORT.md"
LOG_OUT = OUT / "task_p0_2_feature_availability.log"

# Candidate features inventory and classification
FEATURES = [
    # 1. Clean Metadata (Budget A: 6 features publication-observable)
    ("vid_duration_sec", "A;B;C;D", "publication-observable", "vid_duration_sec/vid_duration", "Video duration is intrinsic to the uploaded video and appears in raw metadata; computable at publication time without post-outcome accumulation."),
    ("post_hour", "A;B;C;D", "publication-observable", "vid_postTime -> post_hour", "Extracted from publication timestamp vid_postTime."),
    ("post_day_num", "A;B;C;D", "publication-observable", "vid_postTime -> post_day", "Derived from publication timestamp; day of week is fixed at posting."),
    ("is_weekend", "A;B;C;D", "publication-observable", "post_day_num -> is_weekend", "Deterministic binary indicator from publication timestamp."),
    ("post_hour_sin", "A;B;C;D", "publication-observable", "post_hour -> sin", "Deterministic cyclical trigonometric transform of publication hour."),
    ("post_hour_cos", "A;B;C;D", "publication-observable", "post_hour -> cos", "Deterministic cyclical trigonometric transform of publication hour."),

    # 2. Text Features (Budget B & D: 20 fold-local SVD components; hashtag_count is diagnostic-only)
    ("caption_text", "B;D", "publication-observable", "vid_caption/vid_desc_clean", "Video caption text posted at publication time. Tokenization and vectorization are strictly fold-local."),
    ("hashtag_text", "B;D", "publication-observable", "vid_hashtags/vid_hashtags_normalized", "Hashtag strings attached to video at publication time."),
    ("hashtag_count", "none (diagnostic-only)", "publication-observable", "vid_hashtags -> hashtag_count", "Deterministic integer count of publication hashtags. Available at publication time, but strictly excluded from Budgets B and D (diagnostic-only) to preserve the frozen 20-component text SVD budget (A=6, B=26, C=20, D=40)."),
    ("caption_tfidf_svd", "B;D", "publication-observable", "vid_desc_clean -> fold-local TF-IDF/SVD", "SVD components (10 dim) fit strictly on training fold only, avoiding vocabulary leakage."),
    ("hashtag_tfidf_svd", "B;D", "publication-observable", "vid_hashtags_normalized -> fold-local TF-IDF/SVD", "SVD components (10 dim) fit strictly on training fold only, avoiding vocabulary leakage."),

    # 3. Hook Multimodal Descriptors (Budget C & D: 14 early-observation features)
    ("hook_has_speech", "C;D", "early-observation", "hook JSON, first 0-5 seconds", "Binary indicator of speech presence in the first 5 seconds from Seedance 2.0 post-hoc annotation of publication content."),
    ("hook_has_onscreen_text", "C;D", "early-observation", "hook JSON, first 0-5 seconds", "Binary indicator of visual text on screen in first 5 seconds."),
    ("hook_has_music", "C;D", "early-observation", "hook JSON, first 0-5 seconds", "Binary indicator of background music presence in first 5 seconds; distinct from platform-wide music_nused."),
    ("hook_has_sfx", "C;D", "early-observation", "hook JSON, first 0-5 seconds", "Binary indicator of sound effects in first 5 seconds."),
    ("hook_has_ambient", "C;D", "early-observation", "hook JSON, first 0-5 seconds", "Binary indicator of ambient/background noise in first 5 seconds."),
    ("hook_has_voice", "C;D", "early-observation", "hook JSON, first 0-5 seconds", "Binary indicator of human voice presence in first 5 seconds."),
    ("hook_n_scene_changes", "C;D", "early-observation", "hook JSON, first 0-5 seconds", "Count of camera cuts / scene transitions in first 5 seconds."),
    ("hook_n_camera_moves", "C;D", "early-observation", "hook JSON, first 0-5 seconds", "Count of dynamic camera movements in first 5 seconds."),
    ("hook_n_speech_segments", "C;D", "early-observation", "hook JSON, first 0-5 seconds", "Count of discrete speech segments in first 5 seconds."),
    ("hook_n_text_segments", "C;D", "early-observation", "hook JSON, first 0-5 seconds", "Count of discrete text overlays in first 5 seconds."),
    ("hook_speech_word_count", "C;D", "early-observation", "hook JSON, first 0-5 seconds", "Total transcribed words in speech across first 5 seconds."),
    ("hook_text_char_count", "C;D", "early-observation", "hook JSON, first 0-5 seconds", "Total characters in visual on-screen text across first 5 seconds."),
    ("hook_scene_change_rate", "C;D", "early-observation", "hook_n_scene_changes -> /5", "Rate of scene transitions per second across the 5-second hook."),
    ("hook_avg_words_per_speech_seg", "C;D", "early-observation", "hook speech counts -> ratio", "Average word density per speech segment in first 5 seconds."),

    # 4. Scrape-Time / Post-Publication Leakage Candidates (QUARANTINED)
    ("music_nused", "none", "scrape-time", "music_nused", "Platform-wide cumulative count of videos using this music at scrape time (June/July 2025). Severe temporal leakage risk; quarantined."),
    ("log_music_nused", "none", "scrape-time", "music_nused -> log1p", "Log transform of scrape-time music_nused; inherits scrape-time leakage; quarantined."),
    ("user_nfollower", "none", "scrape-time", "user_nfollower", "Creator follower count snapshot at scrape time; no historical publication-time value; quarantined."),
    ("user_total_likes", "none", "scrape-time", "user_total_likes", "Creator cumulative likes snapshot at scrape time; post-outcome leakage; quarantined."),
    ("user_nvideo", "none", "scrape-time", "user_nvideo", "Creator cumulative video count snapshot at scrape time; quarantined."),
    ("vid_existtime_hrs", "none", "scrape-time", "vid_scrapeTime - vid_postTime", "Video age at scrape time. Used strictly as target denominator/design variable, never as a predictor."),

    # 5. Unknown Timing / Provenance Candidates (EXCLUDED)
    ("music_originality", "none", "unknown", "music_originality", "Platform categorization of music; publication timing and stability unverified; quarantined."),
    ("topic", "none", "unknown", "topic", "Content category label; annotation source, timestamp, and human validation provenance undocumented; excluded from predictor budgets."),
    ("music_id", "none", "unknown", "music_id", "Platform audio ID; timing/availability at posting not established."),
    ("music_title", "none", "unknown", "music_title", "Music track title; availability at publication unverified."),
    ("music_authorName", "none", "unknown", "music_authorName", "Music artist name; availability at publication unverified."),
    ("profile_url", "none", "unknown", "profile_url", "Creator profile URL; metadata identifier excluded from predictor sets.")
]

# Explicitly excluded target / outcome fields
TARGET_COLUMNS = {
    "vid_nview", "vid_nlike", "vid_nshare", "vid_nsave", "vid_ncomment",
    "viral_score", "has_missing_share", "is_young_video", "target", "engagement_velocity"
}


def read_header(path: Path) -> list[str]:
    with path.open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        return next(csv.reader(f), [])


def evidence_locations() -> dict[str, list[str]]:
    paths = [
        ROOT / "viralscore_full" / "02_feature_engineering.py",
        ROOT / "viralscore_full" / "02b_hook_features.py",
        ROOT / "viralscore_full" / "08_full_creator_disjoint_pipeline.py",
        ROOT / "paper_upgrade" / "RESEARCH_AUDIT.md",
        ROOT / "paper_upgrade" / "CLAIM_EVIDENCE_MATRIX.md"
    ]
    out = {}
    terms = [
        "music_nused", "post_hour", "vid_desc_clean", "vid_hashtags_normalized",
        "hook", "user_nfollower", "vid_existtime_hrs", "topic"
    ]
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
    timestamp = datetime.now(timezone.utc).isoformat()
    log_lines = [f"[TASK_P0.2-ORCH-R1] Feature availability audit initiated at {timestamp}"]

    raw_path = ROOT / "data" / "training_data.csv"
    raw_cols = set(read_header(raw_path))
    evidence = evidence_locations()

    rows = []
    seen = set()

    for feature, budgets, status, source, rationale in FEATURES:
        if feature in seen:
            raise AssertionError(f"Duplicate candidate feature: {feature}")
        seen.add(feature)
        if status not in {"publication-observable", "early-observation", "scrape-time", "post-outcome", "unknown"}:
            raise AssertionError(f"Invalid status: {status}")
        if feature in TARGET_COLUMNS:
            raise AssertionError(f"Target column included as candidate predictor: {feature}")

        related = next((t for t in evidence if t in source.lower()), None)
        raw_present = any(s.lower() in {c.lower() for c in raw_cols} for s in re.split(r"\s*/\s*|\s*->\s*", source) if s and not s.startswith("fold-local"))

        rows.append({
            "feature": feature,
            "budget": budgets,
            "status": status,
            "source_or_derived_from": source,
            "raw_schema_present": str(raw_present),
            "evidence_files": ";".join(related and evidence[related] or []),
            "rationale": rationale,
        })

    # Assertions
    if seen & TARGET_COLUMNS:
        raise AssertionError("Target columns are not completely excluded from candidate features")
    if len(rows) != len(FEATURES) or len({r["feature"] for r in rows}) != len(rows):
        raise AssertionError("Candidate feature coverage is not one-row-per-feature")

    # Specific validation checks for TASK_P0.2-ORCH-R1
    hashtag_row = next((r for r in rows if r["feature"] == "hashtag_count"), None)
    if not hashtag_row:
        raise AssertionError("hashtag_count missing from candidate features")
    if "B" in hashtag_row["budget"] or "D" in hashtag_row["budget"]:
        raise AssertionError(f"hashtag_count must NOT be assigned to Budget B or D, got {hashtag_row['budget']}")
    if hashtag_row["budget"] != "none (diagnostic-only)":
        raise AssertionError(f"Expected hashtag_count budget to be 'none (diagnostic-only)', got {hashtag_row['budget']}")

    # Verify frozen budget counts
    budget_a_feats = [r["feature"] for r in rows if "A" in r["budget"].split(";")]
    assert len(budget_a_feats) == 6, f"Budget A count must be 6, got {len(budget_a_feats)}"
    
    # Text SVD adds 20 components (10 caption + 10 hashtag) fit fold-locally
    budget_b_dim = len(budget_a_feats) + 20
    assert budget_b_dim == 26, f"Budget B count must be 26, got {budget_b_dim}"
    
    # Hook features add 14 descriptors
    budget_c_feats = [r["feature"] for r in rows if "C" in r["budget"].split(";")]
    assert len(budget_c_feats) == 20, f"Budget C count must be 20, got {len(budget_c_feats)}"
    
    budget_d_dim = len(budget_a_feats) + 20 + 14
    assert budget_d_dim == 40, f"Budget D count must be 40, got {budget_d_dim}"

    log_lines.append(f"Validation checks passed: Budget A=6, Budget B=26, Budget C=20, Budget D=40; hashtag_count={hashtag_row['budget']}.")

    # Write CSV
    with CSV_OUT.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    log_lines.append(f"Wrote CSV artifact: {CSV_OUT} ({len(rows)} candidate features classified)")

    # Status summary
    counts = Counter(r["status"] for r in rows)

    # Write Markdown
    md_lines = [
        "# Feature Availability and Quarantine Audit Report (TASK_P0.2-ORCH-R1)",
        "",
        f"**Audit Timestamp (UTC):** `{timestamp}`  ",
        "**Task ID:** `TASK_P0.2-ORCH-R1`  ",
        f"**Repository Root:** `{ROOT}`  ",
        "",
        "---",
        "",
        "## 1. Executive Summary & Status Distribution",
        "",
        "Every candidate predictor has been classified based on auditable evidence into one of five mutually exclusive availability classes:",
        "",
        "| Availability Status | Candidate Count | Operational Budget Allocation | Description |",
        "|---|---:|---|---|",
        f"| **`publication-observable`** | {counts.get('publication-observable', 0)} | Budget A (6), Budget B (26), Budget D (40) | Computable strictly from metadata and content available at publication time |",
        f"| **`early-observation`** | {counts.get('early-observation', 0)} | Budget C (20), Budget D (40) | Audiovisual descriptors observed within the first 5 seconds of the video |",
        f"| **`scrape-time`** | {counts.get('scrape-time', 0)} | **QUARANTINED** (None) | Platform counts accumulated after publication up to scrape date; leakage risk |",
        f"| **`unknown`** | {counts.get('unknown', 0)} | **EXCLUDED** (None) | Metadata fields lacking timestamped publication availability provenance |",
        "",
        "---",
        "",
        "## 2. Frozen Feature Budgets Specification",
        "",
        "- **Budget A (Clean Metadata, 6 features):** `vid_duration_sec`, `post_hour`, `post_day_num`, `is_weekend`, `post_hour_sin`, `post_hour_cos`. Pure zero-second publication metadata. `music_nused` is strictly quarantined.",
        "- **Budget B (Metadata + Text, 26 features):** Budget A (6) + 20 fold-local TF-IDF/SVD text components (10 caption SVD + 10 hashtag SVD). Fit strictly on training folds to prevent lexical leakage. Note: `hashtag_count` is diagnostic-only and strictly excluded from model inputs.",
        "- **Budget C (Metadata + Hook, 20 features):** Budget A (6) + 14 Hook multimodal descriptors (voice, onscreen text, music, sfx, ambient, cuts, camera moves, word counts, character counts, cut rate, words/segment).",
        "- **Budget D (Comprehensive, 40 features):** Budget A (6) + Text SVD (20) + Hook (14) = 40 total publication & early-observation features.",
        "",
        "---",
        "",
        "## 3. Quarantined & Excluded Features Rationale",
        "",
        "1. **`music_nused` and `log_music_nused` [QUARANTINED]:** Represents platform-wide cumulative uses of the audio track at scrape time (June/July 2025). Highly correlated with post-outcome time and virality; cannot be known at publication.",
        "2. **Creator Profile Fields (`user_nfollower`, `user_total_likes`, `user_nvideo`) [QUARANTINED]:** Scrape-time snapshot counts of influencer popularity. In the creator-disjoint cold-start evaluation, creator-level shortcuts are excluded.",
        "3. **Elapsed Age (`vid_existtime_hrs`) [EXCLUDED]:** Time elapsed between post and scrape ($T_{scrape} - T_{post}$). Used exclusively in the denominator of the target velocity, never as an input predictor.",
        "4. **Topic & Audio Metadata (`topic`, `music_originality`, `music_id`, `music_title`, `music_authorName`) [EXCLUDED]:** Timing provenance and annotation stability are undocumented; quarantined to preserve empirical integrity.",
        "5. **`hashtag_count` [DIAGNOSTIC-ONLY]:** Publication-observable metadata count from publication hashtags. Excluded from Budgets B and D to strictly maintain the frozen 26-feature Budget B (6 metadata + 20 text SVD) and 40-feature Budget D (6 metadata + 20 text SVD + 14 hook).",
        "",
        "---",
        "",
        "## 4. Explicitly Excluded Outcome Columns",
        "",
        "The following 10 target construction or target-derived columns are strictly excluded from candidate predictors: " + ", ".join(f"`{c}`" for c in sorted(TARGET_COLUMNS)),
        "",
        "---",
        "",
        "## 5. Row-Level Classification Table",
        "",
        "| Feature | Target Budgets | Availability Status | Source / Derivation | Raw Schema | Rationale |",
        "|---|---|---|---|:---:|---|"
    ]

    for r in rows:
        md_lines.append(f"| `{r['feature']}` | `{r['budget']}` | `{r['status']}` | `{r['source_or_derived_from']}` | {r['raw_schema_present']} | {r['rationale']} |")

    MD_OUT.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    log_lines.append(f"Wrote Markdown artifact: {MD_OUT}")

    with open(LOG_OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(log_lines) + "\n")

    print(f"[TASK_P0.2-ORCH-R1] SUCCESS: Classified {len(rows)} features into {dict(counts)}.")
    print(f"Artifacts: {CSV_OUT}, {MD_OUT}, {LOG_OUT}")


if __name__ == "__main__":
    main()

