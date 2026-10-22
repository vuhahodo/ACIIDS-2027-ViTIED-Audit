"""Independent A-budget duration-mode recomputation, V3."""
from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import spearmanr
from sklearn.model_selection import GroupShuffleSplit
from catboost import CatBoostRegressor
ROOT=Path(__file__).resolve().parents[3]; OUT=ROOT/'paper_upgrade/artifacts/standard_ab_v2_review'
d=pd.read_csv(OUT/'v2_latest_rebuilt.csv'); full=pd.read_csv(OUT/'v2_snapshots_rebuilt.csv')
seeds=[42,123,456,789,1010]
def targets(tr,te):
 sm=tr.vid_nshare.median(); wt=tr.vid_nview+3*tr.vid_nlike+5*tr.vid_ncomment+7*tr.vid_nshare.fillna(sm)+4*tr.vid_nsave; we=te.vid_nview+3*te.vid_nlike+5*te.vid_ncomment+7*te.vid_nshare.fillna(sm)+4*te.vid_nsave
 q=np.percentile(wt,99); return np.log1p(np.minimum(wt,q)/np.maximum(tr.T_exist,1)).to_numpy(),np.log1p(np.minimum(we,q)/np.maximum(te.T_exist,1)).to_numpy()
def features(x,mode):
 h=pd.to_numeric(x.post_hour,errors='coerce').fillna(0.); dm={'Monday':0,'Tuesday':1,'Wednesday':2,'Thursday':3,'Friday':4,'Saturday':5,'Sunday':6};day=x.post_day.map(dm).fillna(0).astype(float)
 cols=[h,np.sin(2*np.pi*h/24),np.cos(2*np.pi*h/24),day,day.isin([5.,6.]).astype(float)]
 dur=pd.to_numeric(x.duration_sec,errors='coerce'); zero=dur.isna()|(dur<=0)
 if mode=='flag': cols += [dur.mask(zero),zero.astype(float)]
 elif mode in ('raw','photo'): cols += [dur.fillna(0.)]
 elif mode=='drop': pass
 if mode=='photo': cols += [x.vid_url.astype(str).str.contains('/photo/',na=False).astype(float)]
 return np.column_stack(cols)
rows=[]
for seed in seeds:
 ti,vi=next(GroupShuffleSplit(n_splits=1,test_size=.2,random_state=seed).split(d,groups=d.user_name)); tr,te=d.iloc[ti],d.iloc[vi]; yt,yv=targets(tr,te)
 for mode in ['raw','flag','drop','photo']:
  m=CatBoostRegressor(iterations=500,learning_rate=.05,depth=6,loss_function='RMSE',random_seed=0,thread_count=2,verbose=False)
  m.fit(features(tr,mode),yt); pred=m.predict(features(te,mode)); rho=float(spearmanr(yv,pred).statistic)
  rows.append({'seed':seed,'mode':mode,'rho':rho})
res=pd.DataFrame(rows);res.to_csv(OUT/'v3_a_duration_recomputed.csv',index=False)
print(res.to_string(index=False));print('\nMEANS\n',res.groupby('mode').rho.agg(['mean','std']))
