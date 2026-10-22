#!/usr/bin/env python3
"""Matched text/duration sensitivity on the frozen B12 primary target.

This is a new exploratory family. It preserves the five creator-disjoint split
manifests, train-only target cap/share imputation, B12 metadata/hooks, and
CatBoost hyperparameters. No old benchmark artifact is overwritten.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd
from catboost import CatBoostRegressor
from scipy.stats import spearmanr
from sklearn.impute import SimpleImputer

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from paper_upgrade.benchmark_scripts import task_b12_upgraded_benchmark as frozen
from paper_upgrade.benchmark_scripts import task_b64_nested_mixture as mixture

ART = ROOT / "paper_upgrade/artifacts"
OUT = ART / "primary_e5_duration"
MODES = ("raw", "missing", "drop_keep_flag", "drop_all", "recovered")
TEXTS = ("tfidf", "e5")
SEEDS = tuple(frozen.SEEDS)


def prepared_pool():
    pool = pd.concat([pd.read_csv(frozen.DATA / n) for n in ("training_data.csv", "streaming_data.csv")], ignore_index=True)
    manifest = pd.read_csv(ART / "SPLIT_MANIFEST.csv")
    hooks = pd.read_csv(ART / "precomputed_hook_features.csv").set_index("row_id").filter(regex=r"^hook_")
    panel = pd.read_csv(ART / "ROUND8_SOURCE_PANEL_VIDEO_LEVEL.csv")
    assert len(pool) == len(manifest) == len(panel) == len(hooks) == 7046
    assert pool.user_name.nunique() == 358 and hooks.shape[1] == 14
    assert np.array_equal(pool.vid_id.astype(str), manifest.vid_id.astype(str))
    assert np.array_equal(pool.vid_id.astype(str), panel.vid_id.astype(str))
    assert np.array_equal(hooks.index, pool.index)
    return pool, manifest, hooks, panel


def duration_views(train, test, mode, panel):
    """Apply a train-compatible missingness treatment without touching labels."""
    train, test = train.copy(), test.copy()
    recovery = panel.set_index("row_id")["recovered_positive_duration"]
    for frame in (train, test):
        duration = pd.to_numeric(frame.vid_duration_sec, errors="coerce")
        zero = duration.isna() | duration.le(0)
        if mode == "recovered":
            recovered = recovery.loc[frame.index]
            duration.loc[zero & recovered.notna()] = recovered.loc[zero & recovered.notna()]
            zero = duration.isna() | duration.le(0)
        if mode != "raw":
            duration.loc[zero] = np.nan
        frame["vid_duration_sec"] = duration
        frame["duration_missing_flag"] = zero.astype(float)
    return train, test


def run_condition(text, mode, threads):
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    os.environ["MKL_NUM_THREADS"] = "1"
    pool, manifest, hooks, panel = prepared_pool()
    embeddings = None
    if text == "e5":
        embeddings = np.load(ART / "mixture_method/vitied_e5.npy", mmap_mode="r")
        assert embeddings.shape == (7046, 384)
    rows = []
    for seed in SEEDS:
        col = f"split_seed_{seed}"
        train_ix = manifest.index[manifest[col] == "train"].to_numpy()
        test_ix = manifest.index[manifest[col] == "test"].to_numpy()
        train, test = pool.loc[train_ix], pool.loc[test_ix]
        assert set(train.user_name).isdisjoint(test.user_name)
        y_train, y_test = frozen.target_pair(train, test)[:2]
        adjusted_train, adjusted_test = duration_views(train, test, mode, panel)
        matrices = frozen.features(adjusted_train, adjusted_test, hooks, seed)
        for budget in ("B", "D"):
            a, b = (x.copy() for x in matrices[f"BUDGET_{budget}"])
            if text == "e5":
                columns = [c for c in a if "_svd_" in c]
                a, b = a.drop(columns=columns), b.drop(columns=columns)
            if mode in ("drop_keep_flag", "drop_all"):
                a, b = a.drop(columns="vid_duration_sec"), b.drop(columns="vid_duration_sec")
            if mode not in ("raw", "drop_all"):
                a["duration_missing"] = adjusted_train.duration_missing_flag
                b["duration_missing"] = adjusted_test.duration_missing_flag
            imputer = SimpleImputer(strategy="median", keep_empty_features=True)
            xa, xb = imputer.fit_transform(a), imputer.transform(b)
            if embeddings is not None:
                xa = np.column_stack((xa, embeddings[train_ix]))
                xb = np.column_stack((xb, embeddings[test_ix]))
            model = CatBoostRegressor(iterations=500, depth=6, learning_rate=.05,
                loss_function="RMSE", random_seed=seed, verbose=False,
                allow_writing_files=False, thread_count=threads)
            pred = model.fit(xa, y_train).predict(xb)
            for row_id, creator, truth, score in zip(test_ix, test.user_name, y_test, pred):
                rows.append({"seed": seed, "row_id": int(row_id), "user_name": creator,
                             "budget": budget, "y_true": float(truth), "y_pred": float(score)})
        print(f"{text}/{mode}: seed {seed} finished", flush=True)
    folder = OUT / f"{text}_{mode}"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "predictions.csv"
    pd.DataFrame(rows).to_csv(path, index=False)
    return str(path)


def matched_frames():
    frames = {}
    for text in TEXTS:
        for mode in MODES:
            frame = pd.read_csv(OUT / f"{text}_{mode}" / "predictions.csv")
            b = frame[frame.budget == "B"].drop(columns="budget").rename(columns={"y_pred": "pred_B"})
            d = frame[frame.budget == "D"].drop(columns="budget").rename(columns={"y_pred": "pred_D"})
            merged = b.merge(d, on=["seed", "row_id", "user_name", "y_true"], validate="one_to_one")
            assert len(merged) * 2 == len(frame)
            frames[(text, mode)] = [block for _, block in merged.groupby("seed", sort=True)]
    return frames


def infer(draws):
    frames = matched_frames()
    creators = np.sort(np.unique(np.concatenate([f.user_name.to_numpy() for f in frames[("tfidf", "raw")]])))
    assert len(creators) == 241
    keys = [(text, mode) for text in TEXTS for mode in MODES]
    observed = {}
    for key in keys:
        observed[key] = float(np.mean([spearmanr(f.y_true, f.pred_D).statistic -
                                        spearmanr(f.y_true, f.pred_B).statistic for f in frames[key]]))
    rng = np.random.default_rng(20261020)
    samples = np.zeros((draws, len(keys)))
    for draw in range(draws):
        chosen = rng.integers(len(creators), size=len(creators))
        multiplicity = dict(zip(creators, np.bincount(chosen, minlength=len(creators))))
        for j, key in enumerate(keys):
            effects = []
            for f in frames[key]:
                truth, group = f.y_true.to_numpy(), f.user_name.to_numpy()
                rho_d = mixture.metrics(truth, f.pred_D.to_numpy(), group, multiplicity, True)["pooled_rho"]
                rho_b = mixture.metrics(truth, f.pred_B.to_numpy(), group, multiplicity, True)["pooled_rho"]
                effects.append(rho_d - rho_b)
            samples[draw, j] = np.mean(effects)
        if (draw + 1) % 500 == 0:
            print(f"primary target bootstrap {draw + 1}/{draws}", flush=True)
    rows = []
    for j, (text, mode) in enumerate(keys):
        values = samples[:, j]
        rows.append({"text": text, "duration": mode, "delta_rho_D_minus_B": observed[(text, mode)],
                     "ci_low": np.quantile(values, .025), "ci_high": np.quantile(values, .975),
                     "n_creators": len(creators), "draws": draws})
    result = pd.DataFrame(rows)
    result.to_csv(OUT / "PRIMARY_TARGET_MATCHED_SENSITIVITY.csv", index=False)
    interactions = []
    for mode in MODES:
        e, t = keys.index(("e5", mode)), keys.index(("tfidf", mode))
        vals = samples[:, e] - samples[:, t]
        interactions.append({"duration": mode, "e5_gain_minus_tfidf_gain": observed[("e5", mode)] - observed[("tfidf", mode)],
                             "ci_low": np.quantile(vals, .025), "ci_high": np.quantile(vals, .975), "draws": draws})
    pd.DataFrame(interactions).to_csv(OUT / "PRIMARY_TARGET_TEXT_INTERACTION.csv", index=False)
    print(result.to_string(index=False), flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase", choices=("fit", "inference", "all"), default="all")
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--bootstrap", type=int, default=3000)
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "PROTOCOL.json").write_text(json.dumps({"status": "exploratory_posthoc_sensitivity",
        "target": "exact B12 train-capped weighted-composite log-rate", "seeds": SEEDS,
        "text": {"tfidf": "frozen 500-term/10-SVD-per-channel", "e5": "precomputed multilingual-e5-small 384d"},
        "duration": MODES, "model": "CatBoost 500 trees, depth 6, learning rate 0.05",
        "bootstrap_draws": args.bootstrap, "frozen_12_36_families_reused": False,
        "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}, indent=2))
    if args.phase in ("fit", "all"):
        jobs = [(text, mode) for text in TEXTS for mode in MODES]
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            futures = [pool.submit(run_condition, text, mode, args.threads) for text, mode in jobs]
            for future in as_completed(futures):
                print("saved", future.result(), flush=True)
    if args.phase in ("inference", "all"):
        infer(args.bootstrap)


if __name__ == "__main__":
    main()
