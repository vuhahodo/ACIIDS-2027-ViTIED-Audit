#!/usr/bin/env python3
"""Frozen, exploratory nested creator-disjoint mixture study.

No outer score is used for selection. Existing primary benchmark artifacts are
read-only. Every head/feature/calibrator used to train a gate is itself OOF by
creator, including inside every inner selection fold. CPU, resumable caches.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from catboost import CatBoostClassifier, CatBoostRanker, CatBoostRegressor
from scipy.optimize import minimize
from scipy.special import expit, softmax
from scipy.stats import spearmanr
from sklearn.impute import SimpleImputer
from sklearn.model_selection import GroupKFold, GroupShuffleSplit

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from paper_upgrade.benchmark_scripts import task_b12_upgraded_benchmark as old

ART = ROOT / "paper_upgrade/artifacts"
OUT = ART / "mixture_method"
VERSION = "nested-mixture-v1"
SEEDS = (42, 123, 456, 789, 1010)
REGS = (.001, .01, .1, 1.)
METRICS = ("macro_pair", "pooled_rho", "precision10", "ndcg10")


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def ecdf(reference, values):
    reference = np.sort(np.asarray(reference, float))
    if not len(reference) or not np.isfinite(reference).all() or not np.isfinite(values).all():
        raise ValueError("Nonfinite/empty calibration data")
    return np.searchsorted(reference, values, side="right") / len(reference)


def pair_table(y, groups, status=None, category="all"):
    """Non-tied label pairs, equal total weight per eligible creator."""
    pairs, weights = [], []
    for group in np.unique(groups):
        ix = np.flatnonzero(groups == group)
        a, b = np.triu_indices(len(ix), 1)
        a, b = ix[a], ix[b]
        mask = y[a] != y[b]
        if category != "all":
            sa, sb = status[a], status[b]
            mask &= {"both_missing": sa & sb, "both_positive": ~sa & ~sb,
                     "mixed": sa != sb}[category]
        a, b = a[mask], b[mask]
        if len(a):
            pos = np.where(y[a] > y[b], a, b)
            neg = np.where(y[a] > y[b], b, a)
            pairs.append(np.column_stack((pos, neg)))
            weights.append(np.full(len(a), 1. / len(a)))
    if not pairs:
        return np.empty((0, 2), int), np.empty(0)
    w = np.concatenate(weights)
    return np.concatenate(pairs), w / w.sum()


def metrics(y, pred, groups, multiplicity=None, pooled_only=False):
    """Macro pairs and continuous-relevance NDCG with expected score-tie credit.

    Bootstrap multiplicity applies to creator means for macro metrics and rows
    for pooled/tail metrics. Copies of a sampled creator remain one cluster.
    """
    y, pred, groups = np.asarray(y), np.asarray(pred), np.asarray(groups)
    if not len(y) or not np.isfinite(y).all() or not np.isfinite(pred).all():
        raise ValueError("Aligned finite nonempty data required")
    if not (len(y) == len(pred) == len(groups)):
        raise ValueError("Unaligned arrays")
    values, counts, rhos, rho_weights = [], [], [], []
    pair_count = 0
    for c in ([] if pooled_only else np.unique(groups)):
        mult = 1 if multiplicity is None else int(multiplicity.get(c, 0))
        if mult == 0:
            continue
        ix = np.flatnonzero(groups == c)
        a, b = np.triu_indices(len(ix), 1)
        truth = np.sign(y[ix[a]] - y[ix[b]])
        valid = truth != 0
        if valid.any():
            signs = np.sign(pred[ix[a]] - pred[ix[b]])[valid]
            values.append(np.mean(np.where(signs == truth[valid], 1., np.where(signs == 0, .5, 0.))))
            counts.append(mult)
            pair_count += int(valid.sum()) * mult
        if len(ix) >= 3 and len(np.unique(y[ix])) > 1 and len(np.unique(pred[ix])) > 1:
            rhos.append(spearmanr(y[ix], pred[ix]).statistic)
            rho_weights.append(mult)
    repeat = np.ones(len(y), int) if multiplicity is None else np.array([multiplicity.get(c, 0) for c in groups])
    ix = np.repeat(np.arange(len(y)), repeat)
    if not len(ix):
        return {k: np.nan for k in (*METRICS, "macro_rho", "centered_rho", "n_creators", "n_pairs")}
    yy, pp, gg = y[ix], pred[ix], groups[ix]
    k = max(1, int(np.ceil(.1 * len(ix))))
    cutoff = np.sort(yy)[-k]
    relevance = (yy > cutoff).astype(float)
    boundary = yy == cutoff
    relevance[boundary] = (k - relevance.sum()) / boundary.sum()
    # Average relevance of all tied scores, including ties across cutoff.
    discounts = np.zeros(len(yy))
    discounts[:k] = 1 / np.log2(np.arange(k) + 2)
    order = np.argsort(-pp, kind="stable")
    _, start, size = np.unique(-pp[order], return_index=True, return_counts=True)
    relsum = np.add.reduceat(relevance[order], start)
    gain = yy - yy.min()
    gainsum = np.add.reduceat(gain[order], start)
    discountsum = np.add.reduceat(discounts, start)
    slots = np.maximum(0, np.minimum(size, k - start))
    precision = float(np.sum(relsum / size * slots) / k)
    dcg = float(np.sum(gainsum / size * discountsum))
    ideal = float(np.dot(np.sort(gain)[::-1][:k], discounts[:k]))
    yc, pc = yy.copy(), pp.copy()
    for c in ([] if pooled_only else np.unique(gg)):
        mask = gg == c
        yc[mask] -= yy[mask].mean()
        pc[mask] -= pp[mask].mean()
    def rho(a, b):
        return float(spearmanr(a, b).statistic) if np.ptp(a) and np.ptp(b) else 0.
    return {"macro_pair": float(np.average(values, weights=counts)) if values else np.nan,
            "pooled_rho": rho(yy, pp), "precision10": precision,
            "ndcg10": dcg / ideal if ideal else 1.,
            "macro_rho": float(np.average(rhos, weights=rho_weights)) if rhos else np.nan,
            "centered_rho": rho(yc, pc), "n_creators": int(sum(counts)), "n_pairs": pair_count}


def icc(y, groups):
    sizes, means, within = [], [], 0.
    for c in np.unique(groups):
        v = y[groups == c]
        sizes.append(len(v)); means.append(v.mean())
        within += np.sum((v - v.mean()) ** 2)
    n, k = len(y), len(sizes)
    if k < 2 or n <= k:
        return 0.
    sizes = np.asarray(sizes)
    msw = within / (n - k)
    msb = np.sum(sizes * (np.asarray(means) - y.mean()) ** 2) / (k - 1)
    n0 = (n - np.sum(sizes ** 2) / n) / (k - 1)
    between = max(0., (msb - msw) / n0)
    return between / (between + msw) if between + msw else 0.


def gate_features(heads, missing):
    return np.column_stack((np.ones(len(heads)), missing.astype(float),
                            abs(heads[:, 0] - heads[:, 1]), abs(heads[:, 0] - heads[:, 2]),
                            abs(heads[:, 1] - heads[:, 2])))


def gate_predict(weights, heads, missing):
    z = gate_features(heads, missing) if weights.shape[0] == 5 else np.ones((len(heads), 1))
    return np.sum(softmax(z @ weights, axis=1) * heads, axis=1)


def fit_gate(heads, missing, y, groups, reg, adaptive):
    z = gate_features(heads, missing) if adaptive else np.ones((len(heads), 1))
    pairs, pw = pair_table(y, groups)
    if not len(pairs):
        raise ValueError("No usable within-creator training pairs")
    a, b = pairs.T
    def objective(flat):
        w = flat.reshape(z.shape[1], 3)
        probability = softmax(z @ w, axis=1)
        pred = np.sum(probability * heads, axis=1)
        margin = (pred[a] - pred[b]) / .1
        loss = np.dot(pw, np.logaddexp(0., -margin)) + reg * np.sum(w * w) / 2
        ds = np.zeros(len(y))
        d = -pw * expit(-margin) / .1
        np.add.at(ds, a, d); np.add.at(ds, b, -d)
        jac = z.T @ (ds[:, None] * probability * (heads - pred[:, None])) + reg * w
        return float(loss), jac.ravel()
    result = minimize(objective, np.zeros(z.shape[1] * 3), jac=True, method="L-BFGS-B",
                      options={"maxiter": 200, "ftol": 1e-9})
    if not np.isfinite(result.fun):
        raise ValueError("Nonfinite gate loss")
    return result.x.reshape(z.shape[1], 3), {"converged": bool(result.success), "loss": float(result.fun)}


def select_candidate(scores, names, baseline_names):
    """Choose using inner scores only; deterministic tie-break by name."""
    def key(name):
        return (-scores[name]["macro_pair"], name)
    anchor = scores.get("regression", scores[baseline_names[0]])
    eligible = [name for name in baseline_names
                if np.isfinite(scores[name]["macro_pair"])
                and scores[name]["pooled_rho"] >= anchor["pooled_rho"] - .01
                and scores[name]["precision10"] >= anchor["precision10"] - .02]
    if not eligible:
        raise ValueError("No comparator meets regression-anchored guardrails")
    baseline = sorted(eligible, key=key)[0]
    base = scores[baseline]
    feasible = [name for name in names if np.isfinite(scores[name]["macro_pair"])
                and scores[name]["pooled_rho"] >= max(base["pooled_rho"], anchor["pooled_rho"]) - .01
                and scores[name]["precision10"] >= max(base["precision10"], anchor["precision10"]) - .02
                and scores[name]["macro_pair"] > base["macro_pair"]]
    return baseline, sorted(feasible, key=key)[0] if feasible else baseline


def prepare_embeddings(frame, path, model_dir):
    text = ("query: " + frame.vid_desc_clean.fillna("").astype(str) + " " +
            frame.vid_hashtags_normalized.fillna("").astype(str)).tolist()
    text_hash = hashlib.sha256(json.dumps(text, ensure_ascii=False).encode()).hexdigest()
    meta_path = path.with_suffix(".json")
    if path.exists() and meta_path.exists() and json.loads(meta_path.read_text())["text_sha256"] == text_hash:
        return np.load(path)
    import torch
    from transformers import AutoModel, AutoTokenizer
    torch.set_num_threads(6)
    tokenizer = AutoTokenizer.from_pretrained(str(model_dir), local_files_only=True)
    model = AutoModel.from_pretrained(str(model_dir), local_files_only=True).eval()
    chunks = []
    for start in range(0, len(text), 32):
        batch = tokenizer(text[start:start + 32], padding=True, truncation=True, max_length=512, return_tensors="pt")
        with torch.inference_mode():
            hidden = model(**batch).last_hidden_state
            mask = batch["attention_mask"].unsqueeze(-1)
            pooled = (hidden * mask).sum(1) / mask.sum(1)
            chunks.append(torch.nn.functional.normalize(pooled, dim=1).numpy())
        if start % 640 == 0:
            print(f"E5 encoded {start}/{len(text)}", flush=True)
    embeddings = np.concatenate(chunks).astype("float32")
    np.save(path, embeddings)
    meta_path.write_text(json.dumps({"model": "intfloat/multilingual-e5-small", "text_sha256": text_hash,
        "pooling": "masked mean, L2 normalized", "prefix": "query: ", "max_length": 512,
        "model_files": {p.name: digest(p) for p in model_dir.glob("*") if p.is_file()}}, indent=2))
    return embeddings


class Study:
    def __init__(self, args):
        self.args = args
        self.pool = pd.concat([pd.read_csv(old.DATA / n) for n in ("training_data.csv", "streaming_data.csv")], ignore_index=True)
        self.manifest = pd.read_csv(ART / "SPLIT_MANIFEST.csv")
        self.hooks = pd.read_csv(ART / "precomputed_hook_features.csv").set_index("row_id").filter(regex="^hook_")
        self.panel = pd.read_csv(ART / "ROUND8_SOURCE_PANEL_VIDEO_LEVEL.csv")
        if args.dataset == "tsinghua":
            folder = ART / "tsinghua_sample_audit"
            data = pd.read_csv(folder / "video_cohort.csv").merge(pd.read_csv(folder / "video_text.csv"), on="pid", validate="one_to_one")
            data = data[data.n_exposures >= 20].reset_index(drop=True)
            self.pool = pd.DataFrame({"vid_id": data.pid.astype(str), "user_name": data.author_id.astype(str),
                "vid_duration_sec": data.duration, "vid_desc_clean": data.title, "vid_hashtags_normalized": data.tag_name,
                "post_hour": 0., "post_day": "Monday", "outcome": data.effective_view_rate_beta11})
            self.hooks = pd.DataFrame(index=self.pool.index)
            self.manifest = self.pool[["vid_id", "user_name"]].copy()
            for seed in SEEDS:
                tr, te = next(GroupShuffleSplit(n_splits=1, test_size=.2, random_state=seed).split(self.pool, groups=self.pool.user_name))
                self.manifest[f"split_seed_{seed}"] = "train"
                self.manifest.loc[te, f"split_seed_{seed}"] = "test"
            # Category fields are legitimate single-video content metadata.
            self.categories = pd.get_dummies(data[["category_id", "root_id"]].astype(str)).to_numpy(float)
        else:
            self.categories = None
            assert len(self.pool) == 7046 and self.pool.user_name.nunique() == 358
            assert np.array_equal(self.pool.vid_id.astype(str), self.manifest.vid_id.astype(str))
            assert np.array_equal(self.panel.vid_id.astype(str), self.pool.vid_id.astype(str))
        assert np.array_equal(self.hooks.index, self.pool.index)
        self.out = OUT / args.dataset / f"{args.text}_{args.duration}_{args.budget}"
        if args.baseline_only:
            self.out = self.out / "baseline_only"
        self.out.mkdir(parents=True, exist_ok=True)
        self.embeddings = prepare_embeddings(self.pool, OUT / f"{args.dataset}_e5.npy", OUT / "e5_model") if args.text == "e5" else None
        self.fingerprint = hashlib.sha256((VERSION + digest(__file__) + (hashlib.sha256(self.embeddings.tobytes()).hexdigest() if self.embeddings is not None else "") + self.pool.to_csv(index=False) +
            self.hooks.to_csv() + self.manifest.to_csv(index=False) + self.panel.to_csv(index=False) +
            str((args.iterations, args.folds, args.text, args.duration, args.budget))).encode()).hexdigest()
        self.cache = self.out / "cache" / self.fingerprint[:16]
        self.cache.mkdir(parents=True, exist_ok=True)
        protocol = {"version": VERSION, "status": "exploratory_previously_inspected_outer_tests", "dataset": args.dataset,
            "target": "log1p(views/max(age_hours,1))" if args.dataset == "vitied" else "Beta(1,1) effective-view rate; exposures>=20",
            "primary_metric": "macro within-creator non-tied pair concordance", "text": args.text, "duration": args.duration,
            "budget": args.budget, "iterations": args.iterations, "inner_folds": args.folds,
            "seeds": args.seeds, "regularization": REGS, "guardrails": {"pooled_rho": -.01, "precision10": -.02},
            "gate": "linear softmax on missing duration and three head disagreements; equal-creator logistic pairs",
            "head_calibration": "ECDF of head training outputs; never test-batch; gate receives creator-OOF scores",
            "fingerprint": self.fingerprint, "python": sys.version, "numpy": np.__version__,
            "selection_anchor": "regression; comparator and candidate must retain its pooled/tail performance; candidate also protects chosen comparator",
            "bootstrap": args.bootstrap, "single_video_inference": True, "independent_confirmation": False}
        (self.out / "protocol.json").write_text(json.dumps(protocol, indent=2), encoding="utf-8")

    def labels(self, ix):
        frame = self.pool.loc[ix]
        if self.args.dataset == "tsinghua":
            return frame.outcome.to_numpy(float)
        views = pd.to_numeric(frame.vid_nview, errors="raise").to_numpy(float)
        age = pd.to_numeric(frame.vid_existtime_hrs, errors="raise").to_numpy(float)
        if not np.isfinite(views).all() or not np.isfinite(age).all() or (views < 0).any() or (age <= 0).any():
            raise ValueError("Invalid outcome inputs")
        return np.log1p(views / np.maximum(age, 1.))

    def missing(self, ix):
        return self.pool.loc[ix].vid_duration_sec.fillna(0).to_numpy(float) <= 0

    def gate_missing(self, ix):
        if self.args.duration == "drop_all":
            return np.zeros(len(ix), dtype=bool)
        missing = self.missing(ix)
        if self.args.duration == "recovered":
            recovery = self.panel.set_index("row_id").loc[ix, "recovered_positive_duration"]
            return missing & recovery.isna().to_numpy()
        return missing

    def matrices(self, train_ix, test_ix, seed):
        train, test = self.pool.loc[train_ix].copy(), self.pool.loc[test_ix].copy()
        assert set(train.user_name).isdisjoint(test.user_name)
        for frame in (train, test):
            zero = frame.vid_duration_sec.fillna(0).le(0)
            if self.args.duration == "recovered":
                recovery = self.panel.set_index("row_id").loc[frame.index, "recovered_positive_duration"]
                frame.loc[zero & recovery.notna(), "vid_duration_sec"] = recovery[zero & recovery.notna()]
                zero = frame.vid_duration_sec.fillna(0).le(0)
            if self.args.duration != "raw":
                frame.loc[zero, "vid_duration_sec"] = np.nan
        matrices = old.features(train, test, self.hooks, seed)
        xa, xb = matrices["BUDGET_D" if self.args.budget == "D" else "BUDGET_B"]
        xa, xb = xa.copy(), xb.copy()
        if self.args.text == "e5":
            cols = [c for c in xa if "_svd_" in c]
            xa, xb = xa.drop(columns=cols), xb.drop(columns=cols)
        if self.args.duration in ("drop_keep_flag", "drop_all"):
            xa, xb = xa.drop(columns="vid_duration_sec"), xb.drop(columns="vid_duration_sec")
        if self.args.duration not in ("drop_all", "raw"):
            xa["duration_missing"] = train.vid_duration_sec.isna().astype(float)
            xb["duration_missing"] = test.vid_duration_sec.isna().astype(float)
        imputer = SimpleImputer(strategy="median", keep_empty_features=True)
        a, b = imputer.fit_transform(xa), imputer.transform(xb)
        if self.embeddings is not None:
            a, b = np.column_stack((a, self.embeddings[train_ix])), np.column_stack((b, self.embeddings[test_ix]))
        if self.categories is not None:
            # Fixed category vocabulary is label-free, but omit unseen columns
            # based on train support, so the retained representation is train-fit.
            support = self.categories[train_ix].sum(0) > 0
            a = np.column_stack((a, self.categories[train_ix][:, support]))
            b = np.column_stack((b, self.categories[test_ix][:, support]))
        return a, b

    def heads(self, train_ix, test_ix, seed, tag):
        oof_only = "/oof" in tag
        key = hashlib.sha256(np.asarray(train_ix, int).tobytes() + np.asarray(test_ix, int).tobytes() + str((seed, oof_only)).encode()).hexdigest()[:24]
        path = self.cache / f"heads_{key}.npz"
        if path.exists():
            with np.load(path) as saved:
                return {k: saved[k] for k in saved.files}
        a, b = self.matrices(train_ix, test_ix, seed)
        y = self.labels(train_ix)
        groups = self.pool.loc[train_ix].user_name.to_numpy()
        params = dict(iterations=self.args.iterations, depth=6, learning_rate=.05, random_seed=seed,
                      verbose=False, allow_writing_files=False, thread_count=self.args.threads)
        global_model = CatBoostRegressor(loss_function="RMSE", **params).fit(a, y)
        if self.args.baseline_only:
            result = {"regression": global_model.predict(b)}
            np.savez_compressed(path, **result)
            print(f"  regression {tag} rows={len(train_ix)}/{len(test_ix)}", flush=True)
            return result
        order = np.argsort(groups, kind="stable")
        pair_model = CatBoostRanker(loss_function="PairLogit:max_pairs=100", **params).fit(a[order], y[order], group_id=groups[order])
        cutoff = np.quantile(y, .9)
        tail = CatBoostClassifier(loss_function="Logloss", **params).fit(a, (y >= cutoff).astype(int))
        # YetiRank is a comparator, never a gate input. Avoid fitting this
        # unused comparator in sub-OOF folds; outer/inner evaluation retains it.
        listwise = None if oof_only else CatBoostRanker(loss_function="YetiRank", **params).fit(a[order], y[order], group_id=groups[order])
        raw_train = [global_model.predict(a), pair_model.predict(a), tail.predict_proba(a)[:, 1]]
        raw_test = [global_model.predict(b), pair_model.predict(b), tail.predict_proba(b)[:, 1]]
        result = {"heads": np.column_stack([ecdf(r, p) for r, p in zip(raw_train, raw_test)]),
                  "regression": raw_test[0], "pairwise": raw_test[1], "tail": raw_test[2],
                  "yetirank": np.zeros(len(b)) if listwise is None else listwise.predict(b)}
        np.savez_compressed(path, **result)
        print(f"  heads {tag} rows={len(train_ix)}/{len(test_ix)}", flush=True)
        return result

    def oof(self, train_ix, seed, tag):
        result = np.full((len(train_ix), 3), np.nan)
        groups = self.pool.loc[train_ix].user_name.to_numpy()
        for fold, (a, b) in enumerate(GroupKFold(self.args.folds).split(train_ix, groups=groups)):
            result[b] = self.heads(train_ix[a], train_ix[b], seed, f"{tag}/oof{fold}")["heads"]
        assert np.isfinite(result).all()
        return result

    def candidates(self, train_ix, test_ix, seed, tag):
        heads = self.heads(train_ix, test_ix, seed, tag)
        candidates = {name: heads[name] for name in ("regression", "pairwise", "tail", "yetirank")}
        x = heads["heads"]
        candidates["regression_ecdf"] = x[:, 0]
        candidates["fixed_M7"] = x @ np.array([.5, .25, .25])
        y = self.labels(train_ix)
        groups = self.pool.loc[train_ix].user_name.to_numpy()
        value = icc(y, groups)
        candidates["icc_mixture"] = x @ np.array([value / 2, 1 - value, value / 2])
        oof = self.oof(train_ix, seed, tag)
        fits = {}
        for adaptive in (False, True):
            for reg in REGS:
                name = f"{'adaptive' if adaptive else 'global'}_{reg}"
                w, fit = fit_gate(oof, self.gate_missing(train_ix), y, groups, reg, adaptive)
                candidates[name] = gate_predict(w, x, self.gate_missing(test_ix))
                fits[name] = {"weights": w.tolist(), **fit}
        return candidates, {"icc_train": value, "gates": fits}

    def run_seed(self, seed):
        path = self.out / f"seed_{seed}_predictions.csv"
        selection_path = self.out / f"seed_{seed}_selection.json"
        if path.exists() and selection_path.exists() and json.loads(selection_path.read_text()).get("fingerprint") == self.fingerprint:
            print(f"seed={seed}: verified completed cache", flush=True)
            return
        split = self.manifest[f"split_seed_{seed}"]
        train_ix, test_ix = np.flatnonzero(split == "train"), np.flatnonzero(split == "test")
        groups = self.pool.loc[train_ix].user_name.to_numpy()
        fold_metrics, audit = [], []
        for fold, (a, b) in enumerate(GroupKFold(self.args.folds).split(train_ix, groups=groups)):
            tr, va = train_ix[a], train_ix[b]
            predictions, fit = self.candidates(tr, va, seed, f"seed{seed}/inner{fold}")
            for name, pred in predictions.items():
                fold_metrics.append({"inner_fold": fold, "model": name, **metrics(self.labels(va), pred, self.pool.loc[va].user_name.to_numpy())})
            audit.append({"fold": fold, "train_creators": sorted(self.pool.loc[tr].user_name.unique().tolist()),
                          "validation_creators": sorted(self.pool.loc[va].user_name.unique().tolist()), **fit})
        summary = pd.DataFrame(fold_metrics).groupby("model")[list(METRICS)].mean().to_dict("index")
        baseline_names = [n for n in summary if not n.startswith("adaptive_")]
        adaptive_names = [n for n in summary if n.startswith("adaptive_")]
        baseline, chosen = select_candidate(summary, adaptive_names, baseline_names)
        candidates, final_fit = self.candidates(train_ix, test_ix, seed, f"seed{seed}/outer")
        frame = pd.DataFrame({"seed": seed, "row_id": test_ix, "user_name": self.pool.loc[test_ix].user_name.to_numpy(),
                              "y_true": self.labels(test_ix), "duration_missing": self.missing(test_ix)})
        for name, pred in candidates.items():
            frame[name] = pred
        frame["selected"] = candidates[chosen]
        frame["best_baseline"] = candidates[baseline]
        # Selection is fixed and recorded before outer scoring.
        selection = {"seed": seed, "fingerprint": self.fingerprint, "baseline": baseline, "selected": chosen,
                     "inner_mean": summary, "inner_audit": audit, "final_fit": final_fit}
        selection_path.write_text(json.dumps(selection, indent=2), encoding="utf-8")
        pd.DataFrame(fold_metrics).to_csv(self.out / f"seed_{seed}_inner_metrics.csv", index=False)
        frame.to_csv(path, index=False)
        print(f"seed={seed} baseline={baseline} selected={chosen}", flush=True)

    def report_metrics(self):
        frames = [pd.read_csv(self.out / f"seed_{s}_predictions.csv") for s in self.args.seeds]
        all_predictions = pd.concat(frames, ignore_index=True)
        all_predictions.to_csv(self.out / "predictions.csv", index=False)
        identifiers = {"seed", "row_id", "user_name", "y_true", "duration_missing"}
        names = [c for c in all_predictions if c not in identifiers]
        rows, strata = [], []
        for frame in frames:
            for name in names:
                y, pred, groups = frame.y_true.to_numpy(), frame[name].to_numpy(), frame.user_name.to_numpy()
                rows.append({"seed": frame.seed.iloc[0], "model": name, **metrics(y, pred, groups)})
                for status in (False, True):
                    mask = frame.duration_missing.to_numpy() == status
                    if mask.any():
                        strata.append({"seed": frame.seed.iloc[0], "model": name, "stratum": f"missing_{status}", **metrics(y[mask], pred[mask], groups[mask])})
                for category in ("both_missing", "both_positive", "mixed"):
                    pairs, w = pair_table(y, groups, frame.duration_missing.to_numpy(), category)
                    if len(pairs):
                        d = pred[pairs[:, 0]] - pred[pairs[:, 1]]
                        strata.append({"seed": frame.seed.iloc[0], "model": name, "stratum": category,
                                       "macro_pair": float(np.dot(w, np.where(d > 0, 1., np.where(d == 0, .5, 0.))))})
        pd.DataFrame(rows).to_csv(self.out / "seed_metrics.csv", index=False)
        pd.DataFrame(strata).to_csv(self.out / "strata_metrics.csv", index=False)
        print(pd.DataFrame(rows).groupby("model")[list(METRICS)].mean().round(5).to_string(), flush=True)


def bootstrap(folder, draws):
    data = pd.read_csv(folder / "predictions.csv")
    authors = np.sort(data.user_name.unique())
    grouped = list(data.groupby("seed"))
    # Precompute per-creator concordance: preserves sampled creator multiplicity.
    pair_diffs = []
    for _, frame in grouped:
        diff = {}
        for c, block in frame.groupby("user_name"):
            a = metrics(block.y_true.to_numpy(), block.selected.to_numpy(), block.user_name.to_numpy())["macro_pair"]
            b = metrics(block.y_true.to_numpy(), block.best_baseline.to_numpy(), block.user_name.to_numpy())["macro_pair"]
            diff[c] = a - b
        pair_diffs.append(np.array([diff.get(c, np.nan) for c in authors]))
    observed = np.mean([np.array([metrics(f.y_true.to_numpy(), f.selected.to_numpy(), f.user_name.to_numpy())[k] -
                         metrics(f.y_true.to_numpy(), f.best_baseline.to_numpy(), f.user_name.to_numpy())[k] for k in METRICS])
                         for _, f in grouped], axis=0)
    reg_metrics = ("pooled_rho", "precision10")
    observed = np.r_[observed, np.mean([[metrics(f.y_true.to_numpy(), f.selected.to_numpy(), f.user_name.to_numpy())[k] -
                     metrics(f.y_true.to_numpy(), f.regression.to_numpy(), f.user_name.to_numpy())[k]
                     for k in reg_metrics] for _, f in grouped], axis=0)]
    inference_metrics = (*METRICS, "pooled_rho_vs_regression", "precision10_vs_regression")
    rng = np.random.default_rng(20261020)
    samples = []
    # Pooled/tail bootstrap uses direct resampled rows, with expected credit for ties.
    for draw in range(draws):
        chosen = rng.integers(len(authors), size=len(authors))
        counts = dict(zip(authors, np.bincount(chosen, minlength=len(authors))))
        per_seed = []
        for j, (_, f) in enumerate(grouped):
            y, g = f.y_true.to_numpy(), f.user_name.to_numpy()
            a = metrics(y, f.selected.to_numpy(), g, counts, pooled_only=True)
            b = metrics(y, f.best_baseline.to_numpy(), g, counts, pooled_only=True)
            c = metrics(y, f.regression.to_numpy(), g, counts, pooled_only=True)
            per_seed.append([np.nanmean(pair_diffs[j][chosen]), *[a[k] - b[k] for k in METRICS[1:]],
                             *[a[k] - c[k] for k in reg_metrics]])
        samples.append(np.nanmean(per_seed, axis=0))
        if (draw + 1) % 1000 == 0:
            print(f"bootstrap {draw + 1}/{draws}", flush=True)
    samples = np.asarray(samples)
    pd.DataFrame(samples, columns=inference_metrics).to_csv(folder / "bootstrap_draws.csv", index=False)
    rows = [{"metric": k, "estimate": observed[i], "ci_low": np.nanquantile(samples[:, i], .025),
             "ci_high": np.nanquantile(samples[:, i], .975), "one_sided95_low": np.nanquantile(samples[:, i], .05),
             "n_creators": len(authors), "draws": draws} for i, k in enumerate(inference_metrics)]
    result = pd.DataFrame(rows)
    result.to_csv(folder / "paired_creator_bootstrap.csv", index=False)
    passed = bool(rows[0]["ci_low"] > 0 and rows[1]["one_sided95_low"] > -.01 and rows[2]["one_sided95_low"] > -.02
                  and rows[4]["one_sided95_low"] > -.01 and rows[5]["one_sided95_low"] > -.02)
    (folder / "decision.json").write_text(json.dumps({"criteria_passed": passed, "independent_confirmation": False,
        "sota_claim_supported": False, "reason": "Previously explored cohorts; intervals conditional on fitted models and frozen selection procedure.",
        "selection_adjustment": "Nested inner selection; one selected-minus-validation-best-baseline primary contrast. Other candidates descriptive."}, indent=2))
    print(result.to_string(index=False), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", choices=("vitied", "tsinghua"), default="vitied")
    parser.add_argument("--text", choices=("tfidf", "e5"), default="tfidf")
    parser.add_argument("--duration", choices=("missing", "raw", "drop_keep_flag", "drop_all", "recovered"), default="missing")
    parser.add_argument("--budget", choices=("B", "D"), default="D")
    parser.add_argument("--seeds", nargs="+", type=int, default=list(SEEDS))
    parser.add_argument("--iterations", type=int, default=500)
    parser.add_argument("--folds", type=int, default=5)
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--bootstrap", type=int, default=10000)
    parser.add_argument("--inference-only", action="store_true")
    parser.add_argument("--baseline-only", action="store_true", help="Matched B/D sensitivity; no gate tuning")
    args = parser.parse_args()
    if args.dataset == "tsinghua" and args.duration == "recovered":
        parser.error("No repaired Tsinghua duration source")
    study = Study(args)
    if not args.inference_only:
        for seed in args.seeds:
            if args.baseline_only:
                split = study.manifest[f"split_seed_{seed}"]
                tr, te = np.flatnonzero(split == "train"), np.flatnonzero(split == "test")
                p = study.heads(tr, te, seed, f"baseline seed{seed}")
                frame = pd.DataFrame({"seed": seed, "row_id": te, "user_name": study.pool.loc[te].user_name.to_numpy(),
                                      "y_true": study.labels(te), "duration_missing": study.missing(te),
                                      "regression": p["regression"], "selected": p["regression"], "best_baseline": p["regression"]})
                frame.to_csv(study.out / f"seed_{seed}_predictions.csv", index=False)
            else:
                study.run_seed(seed)
        study.report_metrics()
    if args.bootstrap and not args.baseline_only:
        bootstrap(study.out, args.bootstrap)


if __name__ == "__main__":
    main()
