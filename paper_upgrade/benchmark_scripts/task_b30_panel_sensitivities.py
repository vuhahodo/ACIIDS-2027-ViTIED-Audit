#!/usr/bin/env python3
"""Exploratory source-panel growth and recovered-duration CatBoost B/D checks."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.impute import SimpleImputer
from catboost import CatBoostRegressor

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from paper_upgrade.benchmark_scripts import task_b12_upgraded_benchmark as b12
from paper_upgrade.benchmark_scripts import task_b21_priority_sensitivities as b21

ART = ROOT / "paper_upgrade" / "artifacts"


def fit_predict(train, test, hooks, seed, ytrain, budget):
    xtrain, xtest = b12.features(train, test, hooks, seed)[budget]
    imputer = SimpleImputer(strategy="median").fit(xtrain)
    model = CatBoostRegressor(iterations=500, depth=6, learning_rate=.05,
                              loss_function="RMSE", random_seed=seed,
                              verbose=False, allow_writing_files=False, thread_count=4)
    model.fit(imputer.transform(xtrain), ytrain)
    return model.predict(imputer.transform(xtest))


def main():
    pool = pd.concat([pd.read_csv(b12.DATA / name) for name in
                      ("training_data.csv", "streaming_data.csv")], ignore_index=True)
    pool["row_id"] = np.arange(len(pool))
    panel = pd.read_csv(ART / "ROUND8_SOURCE_PANEL_VIDEO_LEVEL.csv")
    assert np.array_equal(pool.vid_id.to_numpy(), panel.vid_id.to_numpy())
    manifest = pd.read_csv(ART / "SPLIT_MANIFEST.csv")
    hooks = pd.read_csv(ART / "precomputed_hook_features.csv").set_index("row_id").filter(regex=r"^hook_")
    rows, metrics = [], []
    for target in ("first_last_view_growth_rate", "near_48h_view_growth_rate", "recovered_duration_primary"):
        if target == "first_last_view_growth_rate":
            eligible = panel.elapsed_first_last_h.ge(24) & panel.delta_views_first_last.ge(0)
            raw = panel.rate_views_per_h
        elif target == "near_48h_view_growth_rate":
            eligible = panel.has_48h_followup & panel.delta_views_48h.ge(0)
            raw = panel.delta_views_48h / panel.followup_48h_actual_h
        else:
            eligible = pd.Series(True, index=panel.index)
            raw = None
        eligible = eligible.fillna(False).to_numpy(bool)
        for seed in b12.SEEDS:
            split = manifest[f"split_seed_{seed}"].to_numpy()
            tr_idx = np.flatnonzero((split == "train") & eligible)
            te_idx = np.flatnonzero((split == "test") & eligible)
            train, test = pool.iloc[tr_idx].copy(), pool.iloc[te_idx].copy()
            assert not set(train.user_name) & set(test.user_name)
            if target == "recovered_duration_primary":
                # This replaces only source-zero values with a positive value
                # seen for the same video at another public scrape.
                for frame in (train, test):
                    recover = panel.loc[frame.index, "recovered_positive_duration"]
                    missing = frame.vid_duration_sec.eq(0) & recover.notna()
                    frame.loc[missing, "vid_duration_sec"] = recover.loc[missing].to_numpy()
                ytrain, ytest, *_ = b12.target_pair(train, test)
                cap = np.nan
            else:
                train_raw = raw.iloc[tr_idx].to_numpy(float)
                test_raw = raw.iloc[te_idx].to_numpy(float)
                cap = float(np.quantile(train_raw, .99))
                ytrain = np.log1p(np.minimum(train_raw, cap))
                ytest = np.log1p(np.minimum(test_raw, cap))
            preds = {}
            for budget in ("BUDGET_B", "BUDGET_D"):
                pred = fit_predict(train, test, hooks, seed, ytrain, budget)
                preds[budget] = pred
                rows.extend({"target": target, "seed": seed, "budget": budget,
                             "row_id": int(i), "user_name": str(test.loc[i, "user_name"]),
                             "y_true": float(y), "y_pred": float(p), "train_cap": cap}
                            for i, y, p in zip(te_idx, ytest, pred))
            rho_b = spearmanr(ytest, preds["BUDGET_B"]).statistic
            rho_d = spearmanr(ytest, preds["BUDGET_D"]).statistic
            metrics.append({"target": target, "seed": seed, "n_train": len(train),
                            "n_test": len(test), "n_train_creators": train.user_name.nunique(),
                            "n_test_creators": test.user_name.nunique(), "rho_B": rho_b,
                            "rho_D": rho_d, "delta_D_minus_B": rho_d-rho_b})
            print(f"{target} seed {seed}: n={len(test)} creators={test.user_name.nunique()} "
                  f"B={rho_b:.4f} D={rho_d:.4f} delta={rho_d-rho_b:+.4f}", flush=True)
    frame = pd.DataFrame(rows)
    frame.to_csv(ART / "ROUND8_PANEL_SENSITIVITY_PREDICTIONS.csv", index=False)
    metrics = pd.DataFrame(metrics)
    metrics.to_csv(ART / "ROUND8_PANEL_SENSITIVITY_SEEDS.csv", index=False)
    inference = []
    for target in frame.target.unique():
        result = b21.creator_cluster_bootstrap(frame, target, n_boot=2000, seed=82311)
        inference.append(result)
        print(result, flush=True)
    pd.DataFrame(inference).to_csv(ART / "ROUND8_PANEL_SENSITIVITY_INFERENCE.csv", index=False)


if __name__ == "__main__":
    main()
