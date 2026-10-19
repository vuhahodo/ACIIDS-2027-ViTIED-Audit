#!/usr/bin/env python3
"""Audit publisher media numbering against all directly matched video IDs."""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "paper_upgrade" / "artifacts" / "tsinghua_sample_audit"
DATA = ROOT / "paper_upgrade" / "external_data" / "TsinghuaShortVideo"


def listed_ids(name: str, suffix: str) -> set[int]:
    body = (DATA / name).read_text(encoding="utf-8")
    return {int(x) for x in re.findall(r'href="([0-9]+)\.' + suffix + r'"', body)}


def main() -> None:
    cohort = pd.read_csv(OUT / "video_cohort.csv", usecols=["pid", "author_id", "n_exposures"])
    direct = pd.read_csv(OUT / "validated_media_crosswalk.csv",
                         usecols=["pid_media", "pid_full"])
    cohort = cohort.sort_values("pid").reset_index(drop=True)
    cohort["pid_media_rank_inferred"] = np.arange(1, len(cohort) + 1)
    checked = direct.merge(cohort, left_on="pid_full", right_on="pid", validate="one_to_one")
    failures = checked.pid_media.ne(checked.pid_media_rank_inferred)
    if failures.any():
        raise ValueError(f"Rank mapping fails for {failures.sum()} directly matched IDs")
    visual = listed_ids("list_video_feature_total.html", "npy")
    asr = listed_ids("list_asr_en.html", "txt")
    expected = set(range(1, len(cohort) + 1))
    if visual != expected or asr != expected:
        raise ValueError("Portal feature/ASR indexes do not cover every inferred rank ID")
    cohort["directly_verified_by_interaction"] = cohort.pid.isin(direct.pid_full)
    cohort.to_csv(OUT / "full_media_rank_mapping.csv", index=False)
    summary = {"full_video_count": len(cohort),
               "direct_anchor_pairs": len(checked),
               "direct_anchor_rank_match": int((~failures).sum()),
               "inferred_only_pairs": int((~cohort.directly_verified_by_interaction).sum()),
               "feature_ids_listed": len(visual), "asr_ids_listed": len(asr),
               "all_rank_ids_listed_for_visual_and_asr": True,
               "eligible20_all": int(cohort.n_exposures.ge(20).sum()),
               "eligible20_directly_verified": int((cohort.n_exposures.ge(20)
                                                      & cohort.directly_verified_by_interaction).sum()),
               "mapping_interpretation": "Rank rule is empirically exact on direct anchors; remaining IDs are inferred, not directly joined."}
    (OUT / "rank_mapping_support.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
