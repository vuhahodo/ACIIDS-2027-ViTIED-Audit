#!/usr/bin/env python3
"""Exploratory spline-Ridge and alternate-target checks for Round 6."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.stats import spearmanr, rankdata
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, SplineTransformer
from sklearn.linear_model import Ridge
from sklearn.model_selection import GroupKFold
from catboost import CatBoostRegressor

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from paper_upgrade.benchmark_scripts import task_b12_upgraded_benchmark as b12

ART, DATA = b12.ART, b12.DATA
SEEDS = b12.SEEDS
SPLINE_ALPHAS = np.logspace(-3, 5, 25)


def spline_duration(train_x, test_x):
    """Replace linear duration with a train-fitted cubic spline basis."""
    tr, te = train_x.copy(), test_x.copy()
    spline = SplineTransformer(n_knots=5, degree=3, knots="quantile",
                               include_bias=False, extrapolation="linear")
    a = spline.fit_transform(tr[["vid_duration_sec"]])
    b = spline.transform(te[["vid_duration_sec"]])
    names = [f"duration_spline_{i}" for i in range(a.shape[1])]
    tr = tr.drop(columns=["vid_duration_sec"])
    te = te.drop(columns=["vid_duration_sec"])
    for j, name in enumerate(names):
        tr[name], te[name] = a[:, j], b[:, j]
    return tr, te


def prep_ridge(xtr, xte):
    imputer = SimpleImputer(strategy="median").fit(xtr)
    a, b = imputer.transform(xtr), imputer.transform(xte)
    scaler = StandardScaler().fit(a)
    return scaler.transform(a), scaler.transform(b)


def spline_ridge():
    pool = pd.concat([pd.read_csv(DATA / "training_data.csv"),
                      pd.read_csv(DATA / "streaming_data.csv")], ignore_index=True)
    pool["row_id"] = np.arange(len(pool))
    manifest = pd.read_csv(ART / "SPLIT_MANIFEST.csv")
    hookdf = pd.read_csv(ART / "precomputed_hook_features.csv").set_index("row_id")
    hooks = hookdf.filter(regex=r"^hook_")
    rows = []
    for seed in SEEDS:
        split = manifest[f"split_seed_{seed}"]
        ti = manifest.index[split == "train"].to_numpy()
        vi = manifest.index[split == "test"].to_numpy()
        tr, te = pool.iloc[ti].copy(), pool.iloc[vi].copy()
        ytr, yte, *_ = b12.target_pair(tr, te)
        outer = b12.features(tr, te, hooks, seed)
        # Build each inner creator-disjoint feature matrix once for both budgets.
        inner = []
        cv = GroupKFold(n_splits=5)
        for itr, iva in cv.split(tr, ytr, tr.user_name.to_numpy()):
            a, v = tr.iloc[itr], tr.iloc[iva]
            mats = b12.features(a, v, hooks, seed)
            inner.append((a, v, mats, np.asarray(ytr)[itr], np.asarray(ytr)[iva]))
        for budget in ("BUDGET_B", "BUDGET_D"):
            scores = []
            for alpha in SPLINE_ALPHAS:
                fold_scores = []
                for a, v, mats, ya, yv in inner:
                    xa, xv = mats[budget]
                    xa, xv = spline_duration(xa, xv)
                    xa, xv = prep_ridge(xa, xv)
                    pred = Ridge(alpha=float(alpha)).fit(xa, ya).predict(xv)
                    fold_scores.append(spearmanr(yv, pred).statistic)
                scores.append(float(np.nanmean(fold_scores)))
            alpha = float(SPLINE_ALPHAS[int(np.nanargmax(scores))])
            xtr, xte = outer[budget]
            xtr, xte = spline_duration(xtr, xte)
            xtr, xte = prep_ridge(xtr, xte)
            pred = Ridge(alpha=alpha).fit(xtr, np.asarray(ytr)).predict(xte)
            rho = float(spearmanr(yte, pred).statistic)
            rows.append({"seed": seed, "budget": budget, "alpha": alpha,
                         "inner_group_cv_rho": max(scores), "test_rho": rho,
                         "n_test_creators": te.user_name.nunique()})
            print(f"spline Ridge seed={seed} {budget}: rho={rho:+.4f}, alpha={alpha:g}", flush=True)
    result = pd.DataFrame(rows)
    result.to_csv(ART / "ROUND6_SPLINE_RIDGE.csv", index=False)
    return result


def make_alternate_targets(train, test):
    """Unweighted engagement rate and log views; all preprocessing is train-fit."""
    cols = ["vid_nlike", "vid_ncomment", "vid_nshare", "vid_nsave"]
    tr = train.copy(); te = test.copy()
    for col in cols:
        tr[col] = pd.to_numeric(tr[col], errors="coerce")
        te[col] = pd.to_numeric(te[col], errors="coerce")
        fill = tr[col].median() if col == "vid_nshare" else 0.0
        tr[col] = tr[col].fillna(fill); te[col] = te[col].fillna(fill)
    vtr = pd.to_numeric(tr.vid_nview, errors="coerce").fillna(0).clip(lower=0).to_numpy()
    vte = pd.to_numeric(te.vid_nview, errors="coerce").fillna(0).clip(lower=0).to_numpy()
    itr = tr[cols].sum(axis=1).to_numpy(float)
    ite = te[cols].sum(axis=1).to_numpy(float)
    rate_tr, rate_te = itr / np.maximum(vtr, 1), ite / np.maximum(vte, 1)
    cap = float(np.nanquantile(rate_tr, .99))
    er_tr = np.log1p(np.minimum(rate_tr, cap))
    er_te = np.log1p(np.minimum(rate_te, cap))
    views_tr = np.log1p(vtr)
    views_te = np.log1p(vte)
    return {"engagement_rate": (er_tr, er_te, cap),
            "log_views": (views_tr, views_te, np.nan)}


def alternate_targets():
    pool = pd.concat([pd.read_csv(DATA / "training_data.csv"),
                      pd.read_csv(DATA / "streaming_data.csv")], ignore_index=True)
    pool["row_id"] = np.arange(len(pool))
    manifest = pd.read_csv(ART / "SPLIT_MANIFEST.csv")
    hookdf = pd.read_csv(ART / "precomputed_hook_features.csv").set_index("row_id")
    hooks = hookdf.filter(regex=r"^hook_")
    rows = []
    for seed in SEEDS:
        split = manifest[f"split_seed_{seed}"]
        ti = manifest.index[split == "train"].to_numpy()
        vi = manifest.index[split == "test"].to_numpy()
        tr, te = pool.iloc[ti].copy(), pool.iloc[vi].copy()
        matrices = b12.features(tr, te, hooks, seed)
        targets = make_alternate_targets(tr, te)
        assert not set(tr.user_name) & set(te.user_name)
        for target, (ytr, yte, cap) in targets.items():
            for budget in ("BUDGET_B", "BUDGET_D"):
                xtr, xte = matrices[budget]
                imp = SimpleImputer(strategy="median").fit(xtr)
                xa, xb = imp.transform(xtr), imp.transform(xte)
                model = CatBoostRegressor(iterations=500, depth=6, learning_rate=.05,
                    loss_function="RMSE", random_seed=seed, verbose=False, thread_count=-1)
                model.fit(xa, ytr)
                pred = model.predict(xb)
                for j in range(len(te)):
                    rows.append({"row_id": int(vi[j]), "user_name": str(te.iloc[j].user_name),
                        "seed": seed, "target": target, "budget": budget,
                        "y_true": float(yte[j]), "y_pred": float(pred[j]), "rate_cap": cap})
                print(f"target={target} seed={seed} {budget}: rho={spearmanr(yte,pred).statistic:+.4f}", flush=True)
    frame = pd.DataFrame(rows)
    frame.to_csv(ART / "ROUND6_ALTERNATE_TARGET_PREDICTIONS.csv", index=False)
    return frame


def creator_cluster_bootstrap(frame, target, n_boot=10_000, seed=62121):
    d = frame[frame.target == target]
    creators = np.array(sorted(d.user_name.astype(str).unique()))
    lookup = {}
    for budget in ("BUDGET_B", "BUDGET_D"):
        lookup[budget] = {}
        for s, g in d[d.budget == budget].groupby("seed"):
            lookup[budget][s] = {
                c: (h.y_true.to_numpy(float), h.y_pred.to_numpy(float))
                for c, h in g.groupby(g.user_name.astype(str))}
    def stat(counts):
        diffs = []
        for s in SEEDS:
            rs = []
            for budget in ("BUDGET_B", "BUDGET_D"):
                ys, ps = [], []
                for c, n in counts.items():
                    arr = lookup[budget][s].get(c)
                    if arr is not None:
                        for _ in range(n):
                            ys.extend(arr[0]); ps.extend(arr[1])
                rs.append(float(spearmanr(ys, ps).statistic))
            diffs.append(rs[1] - rs[0])
        return float(np.mean(diffs))
    obs = stat({c: 1 for c in creators})
    rng = np.random.RandomState(seed)
    reps = np.empty(n_boot)
    for i in range(n_boot):
        draw = rng.choice(creators, len(creators), replace=True)
        counts = pd.Series(draw).value_counts().to_dict()
        reps[i] = stat(counts)
    return {"target": target, "delta_D_minus_B": obs,
            "ci95_low": float(np.quantile(reps, .025)),
            "ci95_high": float(np.quantile(reps, .975)),
            "bootstrap_se": float(reps.std(ddof=1)),
            "n_boot": n_boot, "n_creators": len(creators)}


def posthoc_centered_bootstrap(n_boot=10_000, seed=62122):
    """Recompute the separate prediction-centering estimand at 10k draws."""
    frame = pd.read_csv(ART / "UPGRADED_PRIMARY_ROW_LEVEL_PREDICTIONS.csv")
    frame = frame[frame.model == "CatBoost"]
    creators = np.array(sorted(frame.user_name.astype(str).unique()))
    lookup = {budget: {} for budget in ("BUDGET_B", "BUDGET_D")}
    for budget in lookup:
        for creator, g in frame[frame.budget == budget].groupby(frame.user_name.astype(str)):
            centered_y, centered_p = [], []
            for _, h in g.groupby("seed", sort=False):
                y = h.y_true.to_numpy(float); p = h.y_pred.to_numpy(float)
                centered_y.append(y - y.mean()); centered_p.append(p - p.mean())
            lookup[budget][creator] = (np.concatenate(centered_y), np.concatenate(centered_p))
    def corr(y, p):
        return float(spearmanr(y, p).statistic)
    def statistic(counts):
        rs = []
        for budget in ("BUDGET_B", "BUDGET_D"):
            yy, pp = [], []
            for creator, n in counts.items():
                pair = lookup[budget].get(creator)
                if pair is not None:
                    yy.extend([pair[0]] * n); pp.extend([pair[1]] * n)
            rs.append(corr(np.concatenate(yy), np.concatenate(pp)))
        return float(rs[1] - rs[0])
    obs = statistic({c: 1 for c in creators})
    rng = np.random.RandomState(seed)
    reps = np.empty(n_boot)
    for i in range(n_boot):
        draw = rng.choice(creators, len(creators), replace=True)
        reps[i] = statistic(pd.Series(draw).value_counts().to_dict())
    out = {"estimand": "posthoc_prediction_centering", "delta_D_minus_B": obs,
           "ci95_low": float(np.quantile(reps, .025)),
           "ci95_high": float(np.quantile(reps, .975)),
           "bootstrap_se": float(reps.std(ddof=1)),
           "n_boot": n_boot, "n_creators": len(creators)}
    pd.DataFrame([out]).to_csv(ART / "ROUND6_POSTHOC_CREATOR_CENTERED_INFERENCE.csv", index=False)
    return out


def main():
    print("Post-hoc centered estimate at 10k:\n", posthoc_centered_bootstrap())
    spline = spline_ridge()
    print("\nSpline Ridge summary:\n", spline.groupby("budget").test_rho.agg(["mean", "std"]))
    alternate = alternate_targets()
    summaries = pd.DataFrame([creator_cluster_bootstrap(alternate, t)
                              for t in ("engagement_rate", "log_views")])
    summaries.to_csv(ART / "ROUND6_ALTERNATE_TARGET_INFERENCE.csv", index=False)
    print("\nAlternate-target D-B inference:\n", summaries.to_string(index=False))


if __name__ == "__main__":
    main()
