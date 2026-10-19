#!/usr/bin/env python3
"""Check retained machine JSON structure and deterministic feature extraction.

This is a file-integrity audit, not validation against human labels or video frames.
"""
from pathlib import Path
import hashlib
import json
import sys
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from paper_upgrade.benchmark_scripts.task_b01_manifest import extract_hook_features_row

ART = ROOT / "paper_upgrade" / "artifacts"


def main():
    pool = pd.concat([pd.read_csv(ROOT / "data" / f) for f in
                      ("training_data.csv", "streaming_data.csv")], ignore_index=True)
    stored = pd.read_csv(ART / "precomputed_hook_features.csv")
    feature_names = [c for c in stored if c.startswith("hook_")]
    assert len(pool) == len(stored) == 7046
    parsed, complete, nonempty_visual, nonempty_audio, match = 0, 0, 0, 0, 0
    hashes = set()
    invalid_rows = []
    for i, raw in enumerate(pool.hook):
        try:
            obj = json.loads(raw)
            valid = isinstance(obj, dict)
        except (TypeError, ValueError):
            obj, valid = None, False
        if valid:
            parsed += 1
            keys = [obj.get(k) for k in ("0-1", "1-2", "2-3", "3-4", "4-5")]
            complete += all(isinstance(k, dict) for k in keys)
            nonempty_visual += all(isinstance(k, dict) and isinstance(k.get("visual"), dict)
                                   and bool(k["visual"]) for k in keys)
            nonempty_audio += all(isinstance(k, dict) and isinstance(k.get("audio"), dict)
                                  and bool(k["audio"]) for k in keys)
            hashes.add(hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest())
        recalculated = extract_hook_features_row(raw)
        equal = all(np.isclose(float(recalculated[c]), float(stored.loc[i, c]), equal_nan=True)
                    for c in feature_names)
        match += equal
        if not equal:
            invalid_rows.append(i)
    zero = pool.vid_duration_sec.eq(0)
    result = {
        "n_video": len(pool), "n_features": len(feature_names),
        "json_parseable": parsed, "five_expected_segments_present": int(complete),
        "all_segments_have_nonempty_visual_dict": int(nonempty_visual),
        "all_segments_have_nonempty_audio_dict": int(nonempty_audio),
        "unique_canonical_json_hashes": len(hashes),
        "feature_rows_reproduced_exactly": int(match),
        "mismatch_row_count": len(invalid_rows),
        "zero_coded_duration_count": int(zero.sum()),
        "warning": "Structure and deterministic extraction do not establish semantic descriptor accuracy."
    }
    (ART / "ROUND8_DESCRIPTOR_INTERNAL_AUDIT.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
