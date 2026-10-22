#!/usr/bin/env python3
"""Exploratory single-video, unseen-author ranking study on Tsinghua ShortVideo.

No held-out author context, test-batch normalization, visual-feature ID inference,
or post-exposure fields enter the predictors. All model selection uses inner authors.
The cohort has been studied before; its outer splits are NOT confirmatory data.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from catboost import CatBoostClassifier, CatBoostRanker, CatBoostRegressor
from scipy.stats import spearmanr
from sklearn.compose import ColumnTransformer
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.impute import SimpleImputer
from sklearn.metrics import ndcg_score
from sklearn.model_selection import GroupShuffleSplit
from sklearn.preprocessing import OneHotEncoder, StandardScaler


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "paper_upgrade" / "artifacts" / "tsinghua_sample_audit"
OUT = ROOT / "paper_upgrade" / "artifacts" / "creator_coldstart_method"
SEEDS = (42, 123, 456, 789, 1010)


def metric_bundle(y: np.ndarray, score: np.ndarray, authors: np.ndarray) -> dict[str, float]:
    """Macro-author pair concordance is primary; ties earn one half credit."""
    y, score, authors = np.asarray(y), np.asarray(score), np.asarray(authors)
    if not (len(y) == len(score) == len(authors)) or len(y) == 0:
        raise ValueError("Aligned nonempty prediction arrays are required")
    pair_scores, author_rhos = [], []
    for author in np.unique(authors):
        ix = np.flatnonzero(authors == author)
        if len(ix) < 2:
            continue
        a, b = np.triu_indices(len(ix), 1)
        truth = np.sign(y[ix[a]] - y[ix[b]])
        predicted = np.sign(score[ix[a]] - score[ix[b]])
        valid = truth != 0
        if valid.any():
            pair_scores.append(float(np.mean(np.where(predicted[valid] == truth[valid], 1.,
                                                       np.where(predicted[valid] == 0, .5, 0.)))))
        if len(ix) >= 3 and np.unique(y[ix]).size > 1 and np.unique(score[ix]).size > 1:
            author_rhos.append(float(spearmanr(y[ix], score[ix]).statistic))
    k = max(1, math.ceil(.1 * len(y)))
    cutoff = np.sort(y)[-k]
    above = y > cutoff
    boundary = y == cutoff
    relevance = above.astype(float)
    # If observed labels tie at the top-K boundary, share the remaining
    # relevance mass equally. Otherwise row order arbitrarily picks winners.
    relevance[boundary] = (k - int(above.sum())) / int(boundary.sum())
    score_top = np.argsort(score, kind="stable")[-k:]
    return {
        "macro_pair_accuracy": float(np.mean(pair_scores)) if pair_scores else float("nan"),
        "n_pair_authors": len(pair_scores),
        "macro_author_spearman": float(np.mean(author_rhos)) if author_rhos else float("nan"),
        "n_rho_authors": len(author_rhos),
        "pooled_spearman": (float(spearmanr(y, score).statistic)
                             if np.unique(y).size > 1 and np.unique(score).size > 1
                             else float("nan")),
        "precision_top10pct": float(relevance[score_top].sum() / k),
        "binary_ndcg_top10pct": float(ndcg_score(relevance[None, :], score[None, :], k=k)),
    }


def features(train: pd.DataFrame, other: list[pd.DataFrame], seed: int) -> list[np.ndarray]:
    """Train-only metadata and title/tag text representation."""
    cols = ["duration", "category_id", "root_id"]
    prep = ColumnTransformer([
        ("duration", SimpleImputer(strategy="median"), ["duration"]),
        ("category", OneHotEncoder(handle_unknown="ignore", sparse_output=False),
         ["category_id", "root_id"]),
    ])
    train_meta = prep.fit_transform(train[cols])
    other_meta = [prep.transform(x[cols]) for x in other]
    def as_text(frame: pd.DataFrame) -> pd.Series:
        return (frame.title.fillna("") + " " + frame.tag_name.fillna("")).astype(str)
    tfidf = TfidfVectorizer(analyzer="char", ngram_range=(2, 4), min_df=3,
                            max_features=4000, sublinear_tf=True)
    train_text = tfidf.fit_transform(as_text(train))
    n = min(24, train_text.shape[0] - 1, train_text.shape[1] - 1)
    svd = TruncatedSVD(n_components=n, random_state=seed)
    train_matrix = np.hstack((train_meta, svd.fit_transform(train_text)))
    other_matrix = [np.hstack((meta, svd.transform(tfidf.transform(as_text(frame)))))
                    for meta, frame in zip(other_meta, other)]
    scaler = StandardScaler()
    return [scaler.fit_transform(train_matrix).astype("float32"),
            *[scaler.transform(x).astype("float32") for x in other_matrix]]


def make_pairs(frame: pd.DataFrame, seed: int, max_pairs: int = 30000) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    pieces = []
    for _, indices in frame.groupby("author_id", sort=False).indices.items():
        if len(indices) < 2:
            continue
        a, b = np.triu_indices(len(indices), 1)
        pieces.append(np.column_stack((indices[a], indices[b])))
    if not pieces:
        raise ValueError("No within-author training pairs")
    pairs = np.concatenate(pieces)
    if len(pairs) > max_pairs:
        pairs = pairs[rng.choice(len(pairs), max_pairs, replace=False)]
    rate = frame.effective_view_rate_beta11.to_numpy(float)
    n = frame.n_exposures.to_numpy(float)
    # Beta(1,1) posterior for effective views. Uncertain comparisons receive
    # lower weight; this is not an unbiased correction for exposure selection.
    successes = frame.effective_views.to_numpy(float)
    alpha, beta = successes + 1., n - successes + 1.
    variance = alpha * beta / ((alpha + beta) ** 2 * (alpha + beta + 1))
    i, j = pairs[:, 0], pairs[:, 1]
    difference = rate[i] - rate[j]
    keep = difference != 0
    pairs, difference, i, j = pairs[keep], difference[keep], i[keep], j[keep]
    confidence = np.abs(difference) / np.sqrt(variance[i] + variance[j] + 1e-10)
    weights = np.clip(confidence / 2., .05, 1.).astype("float32")
    return pairs, np.sign(difference).astype("float32"), weights


class ResidualRanker(torch.nn.Module):
    def __init__(self, width: int):
        super().__init__()
        self.net = torch.nn.Sequential(torch.nn.Linear(width, 64), torch.nn.ReLU(),
                                       torch.nn.Linear(64, 32), torch.nn.ReLU(),
                                       torch.nn.Linear(32, 1))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x).squeeze(-1)


def fit_residual(x: np.ndarray, teacher: np.ndarray, pairs: np.ndarray,
                 signs: np.ndarray, weights: np.ndarray, variant: str,
                 seed: int, epochs: int, device: str) -> ResidualRanker:
    torch.manual_seed(seed)
    net = ResidualRanker(x.shape[1]).to(device)
    optimizer = torch.optim.AdamW(net.parameters(), lr=.002, weight_decay=.01)
    xx = torch.as_tensor(x, dtype=torch.float32, device=device)
    tt = torch.as_tensor(teacher, dtype=torch.float32, device=device)
    pp = torch.as_tensor(pairs, dtype=torch.long, device=device)
    yy = torch.as_tensor(signs, dtype=torch.float32, device=device)
    ww = torch.as_tensor(weights, dtype=torch.float32, device=device)
    if variant == "uniform_pair":
        ww = torch.ones_like(ww)
    rng = np.random.default_rng(seed)
    for _ in range(epochs):
        order = rng.permutation(len(pairs))
        for batch in np.array_split(order, max(1, math.ceil(len(order) / 2048))):
            ix = torch.as_tensor(batch, dtype=torch.long, device=device)
            idx = pp[ix]
            needed = torch.unique(idx.flatten())
            # Evaluate only paired videos; the same function scores each video
            # independently at inference time.
            residual = net(xx[needed])
            lookup = torch.searchsorted(needed, idx)
            si, sj = residual[lookup[:, 0]], residual[lookup[:, 1]]
            ti, tj = tt[idx[:, 0]], tt[idx[:, 1]]
            pred_gap = (ti + .5 * si) - (tj + .5 * sj)
            loss = (ww[ix] * torch.nn.functional.softplus(-yy[ix] * pred_gap)).mean()
            if variant in ("guarded", "uncertainty_only"):
                loss = loss + .04 * (residual ** 2).mean()
            if variant == "guarded":
                # Trust region: preserve confident baseline ordering. The
                # threshold is in train-score SD units, never test-calibrated.
                teacher_gap = ti - tj
                confident = torch.abs(teacher_gap) >= .5
                reversal = torch.relu(.25 - torch.sign(teacher_gap) * pred_gap)
                if confident.any():
                    loss = loss + .5 * reversal[confident].mean()
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
    return net


def score_residual(net: ResidualRanker, x: np.ndarray, teacher: np.ndarray,
                   device: str) -> np.ndarray:
    net.eval()
    with torch.no_grad():
        residual = net(torch.as_tensor(x, dtype=torch.float32, device=device)).cpu().numpy()
    return teacher + .5 * residual


def run(seeds: tuple[int, ...], epochs: int, iterations: int,
        bootstrap: int, device: str, min_exposures: int = 20) -> None:
    if device == "auto":
        device = "cuda" if torch.cuda.is_available() else "cpu"
    if device == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA requested but unavailable")
    cohort = pd.read_csv(DATA / "video_cohort.csv")
    titles = pd.read_csv(DATA / "video_text.csv")
    cohort = cohort.merge(titles, on="pid", validate="one_to_one")
    cohort = cohort.loc[cohort.n_exposures >= min_exposures].reset_index(drop=True)
    assert cohort.pid.is_unique
    if min_exposures == 20:
        assert len(cohort) == 9116
    output = OUT if min_exposures == 20 else OUT / f"min_exposures_{min_exposures}"
    if (seeds != SEEDS or epochs != 20 or iterations != 350 or bootstrap != 500):
        seed_label = "-".join(map(str, seeds))
        output = output / f"pilot_s{seed_label}_e{epochs}_i{iterations}_b{bootstrap}"
    results, predictions, selection = [], [], []
    variants = ("uniform_pair", "uncertainty_only", "guarded")
    for seed in seeds:
        outer = GroupShuffleSplit(n_splits=1, test_size=.2, random_state=seed)
        a, test_ix = next(outer.split(cohort, groups=cohort.author_id))
        outer_train, test = cohort.iloc[a], cohort.iloc[test_ix]
        inner = GroupShuffleSplit(n_splits=1, test_size=.2, random_state=seed + 10000)
        fit_ix, val_ix = next(inner.split(outer_train, groups=outer_train.author_id))
        train = outer_train.iloc[fit_ix].reset_index(drop=True)
        val = outer_train.iloc[val_ix].reset_index(drop=True)
        test = test.reset_index(drop=True)
        assert not (set(train.author_id) & set(val.author_id))
        assert not (set(outer_train.author_id) & set(test.author_id))
        x_train, x_val, x_test = features(train, [val, test], seed)
        target = np.log(train.effective_view_rate_beta11.to_numpy(float) /
                        (1 - train.effective_view_rate_beta11.to_numpy(float)))
        teacher_model = CatBoostRegressor(iterations=iterations, depth=5,
                                          learning_rate=.05, loss_function="RMSE",
                                          random_seed=seed, verbose=False,
                                          allow_writing_files=False, thread_count=4)
        teacher_model.fit(x_train, target)
        train_teacher = teacher_model.predict(x_train)
        val_teacher = teacher_model.predict(x_val)
        test_teacher = teacher_model.predict(x_test)
        scale = max(float(np.std(train_teacher)), 1e-8)
        mean = float(np.mean(train_teacher))
        train_teacher = (train_teacher - mean) / scale
        val_teacher = (val_teacher - mean) / scale
        test_teacher = (test_teacher - mean) / scale
        pairs, signs, weights = make_pairs(train, seed)
        candidates = {"catboost_text": (val_teacher, test_teacher)}
        sizes = train.author_id.value_counts()
        multi = train.author_id.map(sizes).to_numpy() >= 2
        rank_ix = np.flatnonzero(multi)
        rank_ix = rank_ix[np.argsort(train.author_id.to_numpy()[rank_ix], kind="stable")]
        ranker = CatBoostRanker(iterations=iterations, depth=5, learning_rate=.05,
                               loss_function="PairLogit:max_pairs=100", random_seed=seed,
                               verbose=False, allow_writing_files=False, thread_count=4)
        ranker.fit(x_train[rank_ix], target[rank_ix],
                   group_id=train.author_id.to_numpy()[rank_ix].astype(str))
        candidates["catboost_pairlogit"] = (ranker.predict(x_val), ranker.predict(x_test))
        cutoff = float(np.quantile(train.effective_view_rate_beta11, .9))
        tail = CatBoostClassifier(iterations=iterations, depth=5, learning_rate=.05,
                                  loss_function="Logloss", random_seed=seed,
                                  verbose=False, allow_writing_files=False, thread_count=4)
        tail.fit(x_train, (train.effective_view_rate_beta11 >= cutoff).astype(int))
        candidates["catboost_tail"] = (tail.predict_proba(x_val)[:, 1],
                                        tail.predict_proba(x_test)[:, 1])
        for variant in variants:
            net = fit_residual(x_train, train_teacher, pairs, signs, weights,
                               variant, seed, epochs, device)
            candidates[variant] = (score_residual(net, x_val, val_teacher, device),
                                   score_residual(net, x_test, test_teacher, device))
        val_y = val.effective_view_rate_beta11.to_numpy(float)
        baseline_names = ("catboost_text", "catboost_pairlogit", "catboost_tail")
        baseline_metrics = {name: metric_bundle(val_y, candidates[name][0],
                                                val.author_id.to_numpy())
                            for name in baseline_names}
        best_baseline = max(baseline_names, key=lambda name: baseline_metrics[name]["macro_pair_accuracy"])
        baseline_val = baseline_metrics[best_baseline]
        # Selection uses only inner-validation authors. Require a better
        # primary metric and no >1 pp loss on pooled/tail point estimates.
        eligible = []
        for variant in variants:
            vm = metric_bundle(val_y, candidates[variant][0], val.author_id.to_numpy())
            if (vm["macro_pair_accuracy"] > baseline_val["macro_pair_accuracy"] and
                vm["pooled_spearman"] >= baseline_val["pooled_spearman"] - .01 and
                vm["precision_top10pct"] >= baseline_val["precision_top10pct"] - .01 and
                vm["binary_ndcg_top10pct"] >= baseline_val["binary_ndcg_top10pct"] - .01):
                eligible.append((vm["macro_pair_accuracy"], variant))
        selected = max(eligible)[1] if eligible else best_baseline
        selection.append({"seed": seed, "selected": selected,
                          "best_validation_baseline": best_baseline, "train_rows": len(train),
                          "val_rows": len(val), "test_rows": len(test),
                          "train_authors": train.author_id.nunique(),
                          "val_authors": val.author_id.nunique(),
                          "test_authors": test.author_id.nunique(),
                          "n_train_pairs": len(pairs)})
        for name, (_, test_score) in candidates.items():
            name_out = name
            metric = metric_bundle(test.effective_view_rate_beta11.to_numpy(float),
                                   test_score, test.author_id.to_numpy())
            results.append({"seed": seed, "model": name_out, **metric})
            predictions.extend({"seed": seed, "model": name_out, "pid": int(row.pid),
                                "author_id": int(row.author_id), "n_exposures": int(row.n_exposures),
                                "effective_views": int(row.effective_views),
                                "y_true": float(row.effective_view_rate_beta11),
                                "y_pred": float(pred)}
                               for row, pred in zip(test.itertuples(index=False), test_score))
        chosen = candidates[selected][1]
        results.append({"seed": seed, "model": "validation_selected",
                        **metric_bundle(test.effective_view_rate_beta11.to_numpy(float),
                                        chosen, test.author_id.to_numpy())})
        results.append({"seed": seed, "model": "validation_best_baseline",
                        **metric_bundle(test.effective_view_rate_beta11.to_numpy(float),
                                        candidates[best_baseline][1], test.author_id.to_numpy())})
        for label, score in (("validation_selected", chosen),
                             ("validation_best_baseline", candidates[best_baseline][1])):
            predictions.extend({"seed": seed, "model": label, "pid": int(row.pid),
                                "author_id": int(row.author_id), "n_exposures": int(row.n_exposures),
                                "effective_views": int(row.effective_views),
                                "y_true": float(row.effective_view_rate_beta11),
                                "y_pred": float(pred)}
                               for row, pred in zip(test.itertuples(index=False), score))
        print(f"seed={seed} train={len(train)} test={len(test)} pairs={len(pairs)} selected={selected}", flush=True)
    output.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(results).to_csv(output / "seed_metrics.csv", index=False)
    pd.DataFrame(predictions).to_csv(output / "predictions.csv", index=False)
    pd.DataFrame(selection).to_csv(output / "inner_selection.csv", index=False)
    # Creator bootstrap within each seed; average seed deltas only after
    # resampling creators. This does not turn five overlapping splits into
    # independent external replications.
    rows = pd.DataFrame(predictions)
    boot_rows = []
    rng = np.random.default_rng(20261020)
    all_authors = np.sort(rows.loc[rows.model == "catboost_text", "author_id"].unique())
    author_draws = rng.integers(0, len(all_authors), size=(bootstrap, len(all_authors)))
    for variant in (*variants, "validation_selected"):
        comparator = "validation_best_baseline" if variant == "validation_selected" else "catboost_text"
        per_seed_draws = []
        for seed in seeds:
            sample = rows[(rows.seed == seed) & (rows.model.isin((comparator, variant)))]
            wide = sample.pivot(index="pid", columns="model", values="y_pred")
            meta = sample[sample.model == comparator].set_index("pid")
            diffs = np.full(len(all_authors), np.nan)
            for author, group in meta.groupby("author_id"):
                ids = group.index
                if len(ids) < 2 or group.y_true.nunique() < 2:
                    continue
                y = group.y_true.to_numpy(float)
                a = np.arange(len(y))
                truth = np.sign(y[a[:, None]] - y[a[None, :]])
                tri = np.triu_indices(len(y), 1)
                valid = truth[tri] != 0
                if not valid.any():
                    continue
                def concordance(model: str) -> float:
                    pred = wide.loc[ids, model].to_numpy(float)
                    signs = np.sign(pred[a[:, None]] - pred[a[None, :]])[tri][valid]
                    expected = truth[tri][valid]
                    return float(np.mean(np.where(signs == expected, 1.,
                                                  np.where(signs == 0, .5, 0.))))
                location = np.searchsorted(all_authors, author)
                diffs[location] = concordance(variant) - concordance(comparator)
            # Reuse the same sampled creator IDs across seeds. An author
            # observed in several held-out splits remains one cluster.
            per_seed_draws.append(np.nanmean(diffs[author_draws], axis=1))
        draws = np.mean(per_seed_draws, axis=0)
        point = pd.DataFrame(results)
        pivot = point.pivot(index="seed", columns="model", values="macro_pair_accuracy")
        boot_rows.append({"variant": variant, "comparator": comparator,
                          "delta_macro_pair_accuracy": float((pivot[variant] - pivot[comparator]).mean()),
                          "ci_low": float(np.quantile(draws, .025)),
                          "ci_high": float(np.quantile(draws, .975)),
                          "bootstrap_draws": bootstrap})
    pd.DataFrame(boot_rows).to_csv(output / "creator_bootstrap.csv", index=False)
    manifest = {"status": "exploratory_not_confirmatory", "target": "Beta(1,1) effective-view rate",
                "predictors": "duration, category IDs, title/tag TF-IDF-SVD only",
                "inference": "single unseen-author video", "seeds": seeds,
                "eligibility": f"at least {min_exposures} observed exposures; post-distribution selection",
                "device": device, "epochs": epochs, "catboost_iterations": iterations,
                "bootstrap": bootstrap, "source": "official Tsinghua-FIB ShortVideo sampled data"}
    (output / "protocol.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(pd.DataFrame(results).groupby("model").mean(numeric_only=True).round(4).to_string())
    print(pd.DataFrame(boot_rows).round(4).to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seeds", type=int, nargs="+", default=list(SEEDS))
    parser.add_argument("--epochs", type=int, default=20)
    parser.add_argument("--iterations", type=int, default=350)
    parser.add_argument("--bootstrap", type=int, default=500)
    parser.add_argument("--device", choices=("auto", "cpu", "cuda"), default="auto")
    parser.add_argument("--min-exposures", type=int, choices=(10, 20, 50), default=20)
    args = parser.parse_args()
    run(tuple(args.seeds), args.epochs, args.iterations, args.bootstrap, args.device,
        args.min_exposures)
