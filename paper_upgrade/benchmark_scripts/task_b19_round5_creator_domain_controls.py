#!/usr/bin/env python3
"""Round-5 CatBoost controls: within-creator hook permutation and domain flags."""
from pathlib import Path
import ast
import sys
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.impute import SimpleImputer
from sklearn.model_selection import GroupKFold
from catboost import CatBoostRegressor

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from paper_upgrade.benchmark_scripts import task_b12_upgraded_benchmark as b12

ART, DATA = b12.ART, b12.DATA
SEEDS = b12.SEEDS
DOMAINS = ["beauty", "fashion", "food", "health", "mom_and_baby", "tech_and_household"]


def cat(seed):
    return CatBoostRegressor(iterations=500, depth=6, learning_rate=.05,
        loss_function="RMSE", random_seed=seed, verbose=False, thread_count=-1)


def topic_flags(frame):
    out = pd.DataFrame(0, index=frame.index, columns=[f"domain_{d}" for d in DOMAINS])
    for i, value in frame.topic.items():
        try:
            labels = ast.literal_eval(value) if isinstance(value, str) else []
        except (ValueError, SyntaxError):
            labels = []
        for label in labels:
            key = str(label).strip().lower()
            if f"domain_{key}" in out.columns:
                out.loc[i, f"domain_{key}"] = 1
    return out


def permute_within_creator(x, users, cols, seed):
    x = x.copy()
    rng = np.random.RandomState(seed)
    for _, idx in pd.Series(np.arange(len(users))).groupby(users).groups.items():
        idx = np.asarray(list(idx), dtype=int)
        if len(idx) > 1:
            x.iloc[idx, x.columns.get_indexer(cols)] = x.iloc[
                idx[rng.permutation(len(idx))], x.columns.get_indexer(cols)
            ].to_numpy()
    return x


def main():
    train_src = pd.read_csv(DATA / "training_data.csv")
    stream_src = pd.read_csv(DATA / "streaming_data.csv")
    pool = pd.concat([train_src, stream_src], ignore_index=True)
    pool["row_id"] = np.arange(len(pool))
    manifest = pd.read_csv(ART / "SPLIT_MANIFEST.csv")
    hookdf = pd.read_csv(ART / "precomputed_hook_features.csv").set_index("row_id")
    hooks = hookdf.filter(regex=r"^hook_")
    hook_cols = list(hooks.columns)
    primary = pd.read_csv(ART / "UPGRADED_PRIMARY_ROW_LEVEL_PREDICTIONS.csv")
    within_perm, domain_rows, groupfold = [], [], []

    for seed in SEEDS:
        print(f"Round-5 controls seed {seed}", flush=True)
        split = manifest[f"split_seed_{seed}"]
        itr = manifest.index[split == "train"].to_numpy()
        ite = manifest.index[split == "test"].to_numpy()
        tr, te = pool.iloc[itr].copy(), pool.iloc[ite].copy()
        ytr, yte, *_ = b12.target_pair(tr, te)
        mats = b12.features(tr, te, hooks, seed)

        # Preserve each creator's multivariate hook distribution but break
        # within-creator video/outcome alignment separately in train and test.
        xtr, xte = mats["BUDGET_D"]
        p_tr = permute_within_creator(xtr, tr.user_name.to_numpy(), hook_cols, seed + 314)
        p_te = permute_within_creator(xte, te.user_name.to_numpy(), hook_cols, seed + 2718)
        imp = SimpleImputer(strategy="median").fit(p_tr)
        pred = cat(seed).fit(imp.transform(p_tr), ytr).predict(imp.transform(p_te))
        rho_perm = float(spearmanr(yte, pred).statistic)
        base_b = primary[(primary.seed == seed) & (primary.model == "CatBoost") &
                         (primary.budget == "BUDGET_B")].sort_values("row_id")
        base_d = primary[(primary.seed == seed) & (primary.model == "CatBoost") &
                         (primary.budget == "BUDGET_D")].sort_values("row_id")
        within_perm.append({"seed": seed, "rho_B": float(spearmanr(base_b.y_true, base_b.y_pred).statistic),
                            "rho_D_aligned": float(spearmanr(base_d.y_true, base_d.y_pred).statistic),
                            "rho_D_within_creator_permuted": rho_perm,
                            "delta_permuted_D_minus_B": rho_perm - float(spearmanr(base_b.y_true, base_b.y_pred).statistic)})

        # Domain flags are known cohort labels. Compare B+domain with D+domain
        # so the latter contrast tests added opening-segment features conditional
        # on text and domain indicators.
        flags_tr, flags_te = topic_flags(tr), topic_flags(te)
        for base in ["BUDGET_B", "BUDGET_D"]:
            a, b = mats[base]
            xa = pd.concat([a, flags_tr], axis=1)
            xb = pd.concat([b, flags_te], axis=1)
            im = SimpleImputer(strategy="median").fit(xa)
            pr = cat(seed).fit(im.transform(xa), ytr).predict(im.transform(xb))
            domain_rows.append({"seed": seed, "budget_plus_domain": base,
                                "spearman": float(spearmanr(yte, pr).statistic)})

    pd.DataFrame(within_perm).to_csv(ART / "WITHIN_CREATOR_HOOK_PERMUTATION.csv", index=False)
    pd.DataFrame(domain_rows).to_csv(ART / "CATBOOST_DOMAIN_ADJUSTED_B_D.csv", index=False)
    q = pd.DataFrame(domain_rows).pivot(index="seed", columns="budget_plus_domain", values="spearman")
    q["delta_D_plus_domain_minus_B_plus_domain"] = q["BUDGET_D"] - q["BUDGET_B"]
    q.reset_index().to_csv(ART / "CATBOOST_DOMAIN_ADJUSTED_D_B_CONTRAST.csv", index=False)

    # Same K and estimator for video-random vs creator-grouped folds.
    for fold, (itr, ite) in enumerate(GroupKFold(n_splits=5).split(pool, groups=pool.user_name), 1):
        print(f"GroupKFold control fold {fold}/5", flush=True)
        tr, te = pool.iloc[itr].copy(), pool.iloc[ite].copy()
        ytr, yte, *_ = b12.target_pair(tr, te)
        xtr, xte = b12.features(tr, te, hooks, 6000+fold)["BUDGET_D"]
        im = SimpleImputer(strategy="median").fit(xtr)
        pred = cat(6000+fold).fit(im.transform(xtr), ytr).predict(im.transform(xte))
        groupfold.append({"fold": fold, "spearman": float(spearmanr(yte, pred).statistic),
                          "train_creators": tr.user_name.nunique(), "test_creators": te.user_name.nunique(),
                          "train_videos": len(tr), "test_videos": len(te)})
    pd.DataFrame(groupfold).to_csv(ART / "CREATOR_GROUPKFOLD_5_CONTROL.csv", index=False)
    print("\nWithin-creator permutation\n", pd.DataFrame(within_perm).to_string(index=False))
    print("\nDomain-adjusted paired splits\n", q.to_string())
    print("\nGroupKFold(5) Budget D\n", pd.DataFrame(groupfold).to_string(index=False))


if __name__ == "__main__":
    main()
