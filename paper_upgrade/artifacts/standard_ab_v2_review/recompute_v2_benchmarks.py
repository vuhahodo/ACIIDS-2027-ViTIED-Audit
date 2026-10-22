"""Independent V2 A/B E2 + E1(B) recomputation from rebuilt public table."""
from pathlib import Path
import sys
import numpy as np, pandas as pd
from scipy.stats import spearmanr
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.model_selection import GroupShuffleSplit, KFold, GroupKFold
from catboost import CatBoostRegressor

ROOT=Path(__file__).resolve().parents[3]; OUT=ROOT/'paper_upgrade/artifacts/standard_ab_v2_review'
d=pd.read_csv(OUT/'v2_latest_rebuilt.csv')
SEEDS=[42,123,456,789,1010]
THREADS=int(sys.argv[1]) if len(sys.argv)>1 else 4
def target(tr,te):
    sm=tr.vid_nshare.median()
    wt=tr.vid_nview+3*tr.vid_nlike+5*tr.vid_ncomment+7*tr.vid_nshare.fillna(sm)+4*tr.vid_nsave
    we=te.vid_nview+3*te.vid_nlike+5*te.vid_ncomment+7*te.vid_nshare.fillna(sm)+4*te.vid_nsave
    q=np.percentile(wt,99)
    return np.log1p(np.minimum(wt,q)/np.maximum(tr.T_exist,1)).to_numpy(),np.log1p(np.minimum(we,q)/np.maximum(te.T_exist,1)).to_numpy()
def meta(x):
    dur=pd.to_numeric(x.duration_sec,errors='coerce'); miss=dur.isna()|(dur<=0); dur=dur.mask(miss)
    h=pd.to_numeric(x.post_hour,errors='coerce').fillna(0.)
    dm={'Monday':0,'Tuesday':1,'Wednesday':2,'Thursday':3,'Friday':4,'Saturday':5,'Sunday':6}
    day=x.post_day.map(dm).fillna(0).astype(float)
    return np.column_stack([h,np.sin(2*np.pi*h/24),np.cos(2*np.pi*h/24),day,day.isin([5.,6.]).astype(float),dur,miss.astype(float)])
def matrices(tr,te):
    a,b=meta(tr),meta(te); out={'A':(a,b)}; z=[]
    for col in ['caption_clean','hashtags_norm']:
        ct,cv=tr[col].fillna('').astype(str),te[col].fillna('').astype(str)
        v=TfidfVectorizer(max_features=500,min_df=3,token_pattern=r"[^\s,']+")
        st=v.fit_transform(ct); sv=v.transform(cv)
        s=TruncatedSVD(n_components=min(10,max(1,st.shape[1]-1)),random_state=0)
        xt=s.fit_transform(st); xv=s.transform(sv)
        if xt.shape[1]<10:
            xt=np.pad(xt,((0,0),(0,10-xt.shape[1]))); xv=np.pad(xv,((0,0),(0,10-xv.shape[1])))
        z.append((xt,xv))
    out['B']=(np.column_stack([a,z[0][0],z[1][0]]),np.column_stack([b,z[0][1],z[1][1]]))
    return out
def fit_rho(x,ytr,yte):
    m=CatBoostRegressor(iterations=500,learning_rate=.05,depth=6,loss_function='RMSE',random_seed=0,thread_count=THREADS,verbose=False)
    m.fit(x[0],ytr); return float(spearmanr(yte,m.predict(x[1])).statistic)

rows=[]
for seed in SEEDS:
    ti,vi=next(GroupShuffleSplit(n_splits=1,test_size=.2,random_state=seed).split(d,groups=d.user_name))
    tr,te=d.iloc[ti],d.iloc[vi]; ytr,yte=target(tr,te); mats=matrices(tr,te)
    assert set(tr.user_name).isdisjoint(set(te.user_name))
    for b in ['A','B']:
        rows.append({'experiment':'E2','scheme':'creator_disjoint','seed':seed,'budget':b,'rho':fit_rho(mats[b],ytr,yte)})
pd.DataFrame(rows).to_csv(OUT/f'v2_e2_ab_recomputed_t{THREADS}.csv',index=False)

e1=[]
for scheme,splitter in [('video_random',KFold(n_splits=5,shuffle=True,random_state=42)),('creator_grouped',GroupKFold(n_splits=5))]:
    folds=splitter.split(d,groups=d.user_name) if scheme=='creator_grouped' else splitter.split(d)
    for fi,(ti,vi) in enumerate(folds):
        tr,te=d.iloc[ti],d.iloc[vi]; ytr,yte=target(tr,te); mats=matrices(tr,te)
        e1.append({'experiment':'E1','scheme':scheme,'fold':fi,'budget':'B','rho':fit_rho(mats['B'],ytr,yte)})
e1=pd.DataFrame(e1); e1.to_csv(OUT/f'v2_e1_b_recomputed_t{THREADS}.csv',index=False)
print('E2\n',pd.DataFrame(rows).to_string(index=False))
print('E2 means\n',pd.DataFrame(rows).groupby('budget').rho.agg(['mean','std']))
print('E1\n',e1.to_string(index=False));print('E1 means\n',e1.groupby('scheme').rho.agg(['mean','std']))
