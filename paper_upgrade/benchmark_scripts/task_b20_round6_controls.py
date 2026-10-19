#!/usr/bin/env python3
"""Round-6 controls: creator-centered refit, age-residual inference, tail bootstrap audit."""
from pathlib import Path
import argparse
import sys
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from sklearn.impute import SimpleImputer
from catboost import CatBoostRegressor

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from paper_upgrade.benchmark_scripts import task_b12_upgraded_benchmark as b12

ART, DATA = b12.ART, b12.DATA
SEEDS = b12.SEEDS
BOOT = 10_000
PERM = 10_000


def rho(y, p):
    ry, rp = rankdata(np.asarray(y, float)), rankdata(np.asarray(p, float))
    ry -= ry.mean(); rp -= rp.mean()
    den = np.sqrt(np.dot(ry, ry) * np.dot(rp, rp))
    return float(np.dot(ry, rp) / den) if den else np.nan


def centered(v, creators):
    out = np.asarray(v, float).copy()
    c = np.asarray(creators).astype(str)
    for name in np.unique(c):
        ix = c == name
        out[ix] -= out[ix].mean()
    return out


def fit_cat(seed, xtr, ytr, xte):
    imp = SimpleImputer(strategy="median").fit(xtr)
    model = CatBoostRegressor(iterations=500, depth=6, learning_rate=.05,
        loss_function="RMSE", random_seed=seed, verbose=False, thread_count=-1)
    model.fit(imp.transform(xtr), ytr)
    return model.predict(imp.transform(xte))


def row_level_controls():
    pool = pd.concat([pd.read_csv(DATA / "training_data.csv"),
                      pd.read_csv(DATA / "streaming_data.csv")], ignore_index=True)
    pool["row_id"] = np.arange(len(pool))
    manifest = pd.read_csv(ART / "SPLIT_MANIFEST.csv")
    hooks = pd.read_csv(ART / "precomputed_hook_features.csv").set_index("row_id").filter(regex=r"^hook_")
    centered_rows, residual_rows = [], []
    for seed in SEEDS:
        print(f"Round-6 refits, seed={seed}", flush=True)
        split = manifest[f"split_seed_{seed}"]
        train_idx = manifest.index[split == "train"].to_numpy()
        test_idx = manifest.index[split == "test"].to_numpy()
        tr, te = pool.iloc[train_idx].copy(), pool.iloc[test_idx].copy()
        assert not set(tr.user_name) & set(te.user_name)
        ytr, yte, *_ = b12.target_pair(tr, te)
        # Fit the age residualization relationship only on the outer training fold.
        log_age_tr = np.log(pd.to_numeric(tr.vid_existtime_hrs, errors="coerce").clip(lower=1).to_numpy())
        log_age_te = np.log(pd.to_numeric(te.vid_existtime_hrs, errors="coerce").clip(lower=1).to_numpy())
        design_tr = np.column_stack([np.ones(len(tr)), log_age_tr])
        design_te = np.column_stack([np.ones(len(te)), log_age_te])
        ytr_arr, yte_arr = np.asarray(ytr, float), np.asarray(yte, float)
        age_coef = np.linalg.lstsq(design_tr, ytr_arr, rcond=None)[0]
        yr_tr, yr_te = ytr_arr - design_tr @ age_coef, yte_arr - design_te @ age_coef

        matrices = b12.features(tr, te, hooks, seed)
        for budget in ("BUDGET_B", "BUDGET_D"):
            xtr, xte = matrices[budget]
            # Learn within-creator deviations by centering the training target
            # inside each training creator. Test outcomes are centered only for
            # evaluation; held-out outcome means are never model inputs.
            yc_tr = centered(ytr_arr, tr.user_name.to_numpy())
            pred = fit_cat(seed, xtr, yc_tr, xte)
            yc_te, pc_te = centered(yte_arr, te.user_name.to_numpy()), centered(pred, te.user_name.to_numpy())
            for j in range(len(te)):
                centered_rows.append({"row_id": int(test_idx[j]), "user_name": str(te.iloc[j].user_name),
                    "seed": seed, "budget": budget, "y_centered": float(yc_te[j]),
                    "pred_centered": float(pc_te[j])})

            # Refit the same model on the train-fitted age-residual target and
            # retain row predictions so creator-cluster inference is possible.
            pred_r = fit_cat(seed, xtr, yr_tr, xte)
            for j in range(len(te)):
                residual_rows.append({"row_id": int(test_idx[j]), "user_name": str(te.iloc[j].user_name),
                    "seed": seed, "budget": budget, "y_true": float(yr_te[j]), "y_pred": float(pred_r[j])})

    cdf = pd.DataFrame(centered_rows)
    rdf = pd.DataFrame(residual_rows)
    cdf.to_csv(ART / "ROUND6_CREATOR_CENTERED_PREDICTIONS.csv", index=False)
    rdf.to_csv(ART / "ROUND6_AGE_RESIDUAL_ROW_PREDICTIONS.csv", index=False)
    return cdf, rdf


def bootstrap_creator_centered(df, rng, n_boot=BOOT):
    creators = np.array(sorted(df.user_name.astype(str).unique()))
    lookup = {}
    for budget in ("BUDGET_B", "BUDGET_D"):
        lookup[budget] = {}
        for seed, g in df[df.budget == budget].groupby("seed"):
            lookup[budget][seed] = {c: h for c, h in g.groupby(g.user_name.astype(str))}
    def calc(counts):
        rs = []
        for budget in ("BUDGET_B", "BUDGET_D"):
            ys, ps = [], []
            for seed in SEEDS:
                for creator, count in counts.items():
                    h = lookup[budget][seed].get(creator)
                    if h is not None:
                        for _ in range(count):
                            ys.extend(h.y_centered.to_numpy()); ps.extend(h.pred_centered.to_numpy())
            rs.append(rho(ys, ps))
        return rs[1] - rs[0]
    obs = calc({c: 1 for c in creators})
    reps = np.empty(n_boot)
    for i in range(n_boot):
        draw = rng.choice(creators, len(creators), replace=True)
        counts = pd.Series(draw).value_counts().to_dict()
        reps[i] = calc(counts)
    return obs, *np.quantile(reps, [.025, .975]), float(reps.mean()), len(creators)


def age_residual_inference(df, rng_boot, rng_perm, n_boot=BOOT, n_perm=PERM):
    creators = np.array(sorted(df.user_name.astype(str).unique()))
    data = {}
    for seed in SEEDS:
        data[seed] = {}
        for budget, g in df[df.seed == seed].groupby("budget"):
            c = g.user_name.astype(str).to_numpy()
            data[seed][budget] = {"y": g.y_true.to_numpy(float), "p": g.y_pred.to_numpy(float),
                "creator": c, "lookup": {name: np.flatnonzero(c == name) for name in np.unique(c)}}
    def statistic(counts, swap=None):
        deltas = []
        for seed in SEEDS:
            rhos = []
            for budget in ("BUDGET_B", "BUDGET_D"):
                d = data[seed][budget]
                idx_parts = []
                for name, count in counts.items():
                    idx = d["lookup"].get(name)
                    if idx is not None:
                        idx_parts.extend([idx] * count)
                ix = np.concatenate(idx_parts) if idx_parts else np.array([], int)
                rhos.append(rho(d["y"][ix], d["p"][ix]))
            deltas.append(rhos[1] - rhos[0])
        return float(np.nanmean(deltas))
    full_counts = {c: 1 for c in creators}
    obs = statistic(full_counts)
    reps = np.empty(n_boot)
    for i in range(n_boot):
        draw = rng_boot.choice(creators, len(creators), replace=True)
        reps[i] = statistic(pd.Series(draw).value_counts().to_dict())
    # Creator-level paired randomization: swap the B/D prediction labels for
    # each sampled creator in every split, leaving outcomes fixed.
    perm = np.empty(n_perm)
    for i in range(n_perm):
        swap = set(creators[rng_perm.randint(0, 2, size=len(creators)).astype(bool)])
        deltas = []
        for seed in SEEDS:
            parts = []
            for budget in ("BUDGET_B", "BUDGET_D"):
                d = data[seed][budget]
                ys, ps = [], []
                for name, ix in d["lookup"].items():
                    use = ("BUDGET_D" if budget == "BUDGET_B" else "BUDGET_B") if name in swap else budget
                    other = data[seed][use]
                    ys.extend(d["y"][ix]); ps.extend(other["p"][other["lookup"][name]])
                parts.append(rho(ys, ps))
            deltas.append(parts[1] - parts[0])
        perm[i] = np.mean(deltas)
    p_raw = (1 + np.sum(np.abs(perm) >= abs(obs))) / (n_perm + 1)
    return obs, *np.quantile(reps, [.025, .975]), p_raw, float(reps.mean()), len(creators)


def tail_bootstrap_bias(primary, rng, n_boot=BOOT):
    from sklearn.metrics import ndcg_score
    out = []
    for model in ("Ridge", "RandomForest", "CatBoost"):
        for metric in ("ndcg", "p10"):
            b = primary[(primary.model == model) & (primary.budget == "BUDGET_B")]
            d = primary[(primary.model == model) & (primary.budget == "BUDGET_D")]
            creators = np.array(sorted(set(b.user_name.astype(str)) & set(d.user_name.astype(str))))
            lookup = {}
            for key, frame in (("B", b), ("D", d)):
                lookup[key] = {}
                for seed, g in frame.groupby("seed"):
                    c = g.user_name.astype(str).to_numpy()
                    lookup[key][seed] = (g.y_true.to_numpy(float), g.y_pred.to_numpy(float),
                        {name: np.flatnonzero(c == name) for name in np.unique(c)})
            def calc(counts):
                seed_delta = []
                for seed in SEEDS:
                    scores = []
                    for key in ("B", "D"):
                        y0, p0, loc = lookup[key][seed]
                        ix = np.concatenate([loc[c] for c, n in counts.items() if c in loc for _ in range(n)])
                        y, p = y0[ix], p0[ix]
                        k = max(1, int(np.ceil(len(y) * .1)))
                        if metric == "ndcg":
                            score = ndcg_score((y-y.min()).reshape(1, -1), p.reshape(1, -1), k=k)
                        else:
                            yt, yp = set(np.argsort(y)[-k:]), set(np.argsort(p)[-k:])
                            score = len(yt & yp) / k
                        scores.append(float(score))
                    seed_delta.append(scores[1] - scores[0])
                return float(np.mean(seed_delta))
            obs = calc({c: 1 for c in creators})
            reps = np.empty(n_boot)
            for i in range(n_boot):
                draw = rng.choice(creators, len(creators), replace=True)
                reps[i] = calc(pd.Series(draw).value_counts().to_dict())
            out.append({"model": model, "metric": metric, "delta_D_minus_B": obs,
                "bootstrap_mean": float(reps.mean()), "bootstrap_bias": float(reps.mean()-obs),
                "ci95_low": float(np.quantile(reps, .025)), "ci95_high": float(np.quantile(reps, .975)),
                "n_boot": n_boot, "creators": len(creators)})
            pd.DataFrame(out).to_csv(ART / "ROUND6_TOP_TAIL_BOOTSTRAP_AUDIT.csv", index=False)
            print(f"tail {model} {metric}: estimate={obs:+.5f}; bootstrap mean={reps.mean():+.5f}; bias={reps.mean()-obs:+.5f}; CI=[{np.quantile(reps,.025):+.5f},{np.quantile(reps,.975):+.5f}]", flush=True)
    return pd.DataFrame(out)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--tail-only", action="store_true",
        help="Run only the 10,000-resample top-tail bootstrap from frozen primary predictions.")
    args = parser.parse_args()
    ART.mkdir(parents=True, exist_ok=True)
    if args.tail_only:
        primary = pd.read_csv(ART / "UPGRADED_PRIMARY_ROW_LEVEL_PREDICTIONS.csv")
        tail_bootstrap_bias(primary, np.random.RandomState(62029))
        return
    centered_df, residual_df = row_level_controls()
    rng = np.random.RandomState(62026)
    c = bootstrap_creator_centered(centered_df, rng)
    pd.DataFrame([{"delta_D_minus_B": c[0], "ci95_low": c[1], "ci95_high": c[2],
        "bootstrap_mean": c[3], "n_creators": c[4], "n_boot": BOOT}]).to_csv(
            ART / "ROUND6_CREATOR_CENTERED_INFERENCE.csv", index=False)
    a = age_residual_inference(residual_df, np.random.RandomState(62027), np.random.RandomState(62028))
    pd.DataFrame([{"delta_D_minus_B": a[0], "ci95_low": a[1], "ci95_high": a[2],
        "raw_swap_p": a[3], "bootstrap_mean": a[4], "n_creators": a[5],
        "n_boot": BOOT, "n_perm": PERM}]).to_csv(ART / "ROUND6_AGE_RESIDUAL_INFERENCE.csv", index=False)
    primary = pd.read_csv(ART / "UPGRADED_PRIMARY_ROW_LEVEL_PREDICTIONS.csv")
    tails = tail_bootstrap_bias(primary, np.random.RandomState(62029))
    tails.to_csv(ART / "ROUND6_TOP_TAIL_BOOTSTRAP_AUDIT.csv", index=False)
    print("\nCreator-centered refit:", pd.read_csv(ART / "ROUND6_CREATOR_CENTERED_INFERENCE.csv").to_string(index=False))
    print("\nAge-residual target:", pd.read_csv(ART / "ROUND6_AGE_RESIDUAL_INFERENCE.csv").to_string(index=False))


if __name__ == "__main__":
    main()
