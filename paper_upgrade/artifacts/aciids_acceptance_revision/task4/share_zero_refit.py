"""Post-hoc Share=0 sensitivity on frozen latest/y1 CatBoost splits."""

from pathlib import Path
import json
import sys
import time

import numpy as np
import pandas as pd
from catboost import CatBoostRegressor
from scipy.stats import spearmanr
from sklearn.model_selection import GroupShuffleSplit

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "paper_upgrade" / "benchmark_scripts"))
import task_b72_standard_ab_v2 as base  # noqa: E402

OUT = Path(__file__).resolve().parent
old = pd.read_csv(ROOT / "paper_upgrade/artifacts/standard_ab_v2/e2_row_predictions.csv")
old = old[(old.snapshot == "latest") & (old.target == "y1")].copy()
latest, _, full_raw, diagnostics = base.stage_d1()
emb = base.get_v2_e5_embeddings(latest)

rows = []
metrics = []
started = time.time()
for seed in base.SEEDS:
    split = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=seed)
    train_idx, test_idx = next(split.split(latest, groups=latest.user_name))
    train, test = latest.iloc[train_idx].copy(), latest.iloc[test_idx].copy()
    old_y_train, old_y_test = base.build_v2_targets(train, test, "y1")
    original_test = old[old.seed == seed].set_index("row_id").loc[test.index]
    assert np.allclose(old_y_test, original_test.y_true.to_numpy(), atol=1e-9)
    train.vid_nshare = train.vid_nshare.fillna(0.0)
    test.vid_nshare = test.vid_nshare.fillna(0.0)
    y_train, y_test = base.build_v2_targets(train, test, "y1")
    features = base.build_v2_features(train, test, full_raw, "flag", emb, train_idx, test_idx)
    record = pd.DataFrame({
        "seed": seed, "row_id": test.index, "vid_id": test.vid_id.values,
        "user_name": test.user_name.values, "y_original": old_y_test,
        "y_share_zero": y_test,
    })
    for budget in ("A", "B", "B_E5"):
        x_train, x_test = features[budget]
        model = CatBoostRegressor(iterations=500, learning_rate=0.05, depth=6,
                                  loss_function="RMSE", random_seed=0,
                                  thread_count=2, verbose=False)
        model.fit(x_train, y_train)
        pred = model.predict(x_test)
        record[f"pred_CatBoost_{budget}"] = pred
        metrics.append({"seed": seed, "budget": budget,
                        "rho_share_zero": float(spearmanr(y_test, pred).statistic),
                        "rho_original": float(spearmanr(old_y_test,
                             original_test[f"pred_CatBoost_{budget}"].to_numpy()).statistic),
                        "target_changed_rows": int(np.count_nonzero(~np.isclose(old_y_test, y_test))),
                        "test_rows": len(test)})
    rows.append(record)
    print(f"seed {seed} complete in {time.time()-started:.1f}s", flush=True)

pd.concat(rows, ignore_index=True).to_csv(OUT / "share_zero_predictions.csv", index=False)
pd.DataFrame(metrics).to_csv(OUT / "share_zero_seed_metrics.csv", index=False)
(OUT / "share_zero_run.json").write_text(json.dumps({
    "seconds": time.time()-started, "seeds": list(base.SEEDS),
    "n_posts": diagnostics["n_videos"],
    "n_share_missing_latest": int(latest.vid_nshare.isna().sum()),
    "target": "y1 with missing Share replaced by 0 in train and test before training-fold q99",
    "model": "frozen CatBoost 500 iterations, depth 6, learning rate 0.05, seed 0",
}, indent=2), encoding="utf-8")
