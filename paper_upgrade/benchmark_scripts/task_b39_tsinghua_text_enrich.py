#!/usr/bin/env python3
"""Recover per-video title and tag from the publisher's interaction sample."""
from __future__ import annotations

import zipfile
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT / "paper_upgrade" / "external_data" / "TsinghuaShortVideo" / "sampled_dataset.zip"
OUT = ROOT / "paper_upgrade" / "artifacts" / "tsinghua_sample_audit"


def main() -> None:
    blocks = []
    with zipfile.ZipFile(ARCHIVE) as archive:
        with archive.open("interaction.csv") as stream:
            for chunk in pd.read_csv(stream, usecols=["pid", "title", "tag_name"],
                                     chunksize=150_000):
                blocks.append(chunk.drop_duplicates("pid"))
    text = pd.concat(blocks, ignore_index=True).drop_duplicates("pid")
    cohort = pd.read_csv(OUT / "video_cohort.csv", usecols=["pid"])
    assert cohort.pid.is_unique and set(cohort.pid) == set(text.pid)
    text.to_csv(OUT / "video_text.csv", index=False)
    print({"videos": len(text), "nonempty_titles": int(text.title.notna().sum()),
           "nonempty_tags": int(text.tag_name.notna().sum())})


if __name__ == "__main__":
    main()
