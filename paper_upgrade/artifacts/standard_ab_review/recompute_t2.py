"""Independent T2 recomputation from the frozen public-data specification."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from catboost import CatBoostRegressor
from scipy.stats import spearmanr
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import GroupShuffleSplit

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "paper_upgrade/artifacts/vitied_public_source/training_data.csv"
OUT = ROOT / "paper_upgrade/artifacts/standard_ab_review/t2_independent.csv"
SEEDS = [42, 123, 456, 789, 1010]

df = pd.read_csv(SOURCE)
assert "hook" not in df.columns and not any(c.startswith("hook_") for c in df.columns)
df["_scrape"] = pd.to_datetime(df["vid_scrapeTime"], utc=True)
df["_post"] = pd.to_datetime(df["vid_postTime"], utc=True)
df["T_exist"] = (df["_scrape"] - df["_post"]).dt.total_seconds() / 3600
df = df[df.T_exist.notna() & (df.T_exist > 0)].copy()
df = df.sort_values(["vid_id", "_scrape"]).groupby("vid_id", as_index=False).last()
rows = []
pred_rows = []
for seed in SEEDS:
    splitter = GroupShuffleSplit(n_splits=1, test_size=.2, random_state=seed)
    tr_i, te_i = next(splitter.split(df, groups=df.user_name))
    tr, te = df.iloc[tr_i].copy(), df.iloc[te_i].copy()
    assert set(tr.user_name).isdisjoint(set(te.user_name))

    share_med = tr.vid_nshare.median()
    wtr = tr.vid_nview + 3*tr.vid_nlike + 5*tr.vid_ncomment + 7*tr.vid_nshare.fillna(share_med) + 4*tr.vid_nsave
    wte = te.vid_nview + 3*te.vid_nlike + 5*te.vid_ncomment + 7*te.vid_nshare.fillna(share_med) + 4*te.vid_nsave
    cap = float(np.percentile(wtr, 99))
    ytr = np.log1p(np.minimum(wtr, cap) / np.maximum(tr.T_exist, 1.0)).to_numpy()
    yte = np.log1p(np.minimum(wte, cap) / np.maximum(te.T_exist, 1.0)).to_numpy()

    def meta(x):
        dur = pd.to_numeric(x.vid_duration_sec, errors="coerce")
        missing = dur.isna() | (dur <= 0)
        dur = dur.mask(missing)
        hour = pd.to_numeric(x.post_hour, errors="coerce").fillna(0.0)
        day_map = {"Monday":0,"Tuesday":1,"Wednesday":2,"Thursday":3,"Friday":4,"Saturday":5,"Sunday":6}
        day = x.post_day.map(day_map).fillna(0).astype(float)
        return pd.DataFrame({"vid_duration_sec":dur, "dur_missing":missing.astype(float),
            "post_hour":hour, "post_hour_sin":np.sin(2*np.pi*hour/24),
            "post_hour_cos":np.cos(2*np.pi*hour/24), "post_day_num":day,
            "is_weekend":day.isin([5.,6.]).astype(float)}, index=x.index).to_numpy(dtype=float)

    xatr, xate = meta(tr), meta(te)
    text_blocks = []
    for col in ["vid_desc_clean", "vid_hashtags_normalized"]:
        a, b = tr[col].fillna("").astype(str), te[col].fillna("").astype(str)
        vec = TfidfVectorizer(max_features=500, min_df=3, token_pattern=r"[^\s,']+")
        ta = vec.fit_transform(a)
        tb = vec.transform(b)
        svd = TruncatedSVD(n_components=min(10, max(1, ta.shape[1]-1)), random_state=0)
        za, zb = svd.fit_transform(ta), svd.transform(tb)
        if za.shape[1] < 10:
            za = np.pad(za, ((0,0),(0,10-za.shape[1])))
            zb = np.pad(zb, ((0,0),(0,10-zb.shape[1])))
        text_blocks.append((za,zb))
    matrices = {"A":(xatr,xate), "B":(np.column_stack([xatr,*[x[0] for x in text_blocks]]),
                                      np.column_stack([xate,*[x[1] for x in text_blocks]]))}
    for budget,(xa,xb) in matrices.items():
        model=CatBoostRegressor(iterations=500, learning_rate=.05, depth=6,
            loss_function="RMSE", random_seed=0, thread_count=4, verbose=False)
        model.fit(xa,ytr)
        pred=model.predict(xb)
        rho=float(spearmanr(yte,pred).statistic)
        rows.append({"seed":seed,"budget":budget,"rho":rho,"n_train":len(tr),"n_test":len(te)})
        pred_rows.extend({"seed":seed,"budget":budget,"creator":c,"y_true":float(y),"prediction":float(p)}
                         for c,y,p in zip(te.user_name.to_numpy(),yte,pred))

res=pd.DataFrame(rows)
res.to_csv(OUT,index=False)
preds=pd.DataFrame(pred_rows)
preds.to_csv(OUT.with_name("t2_independent_predictions.csv"),index=False)
print(json.dumps({b:{"mean_rho":float(res[res.budget==b].rho.mean()),"seed_rhos":res[res.budget==b].rho.tolist()} for b in ["A","B"]},indent=2))
print(f"saved={OUT}")
