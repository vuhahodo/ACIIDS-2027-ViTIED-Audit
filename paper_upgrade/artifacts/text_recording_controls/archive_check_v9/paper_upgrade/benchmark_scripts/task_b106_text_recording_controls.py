"""Post-hoc text increments under recording controls and explicit caption absence.

Frozen targets, splits, text transformations and model settings. All comparisons
are exploratory and conditional on these fits. No source benchmark is overwritten.
"""
from pathlib import Path
import sys
import json
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.model_selection import GroupShuffleSplit
from catboost import CatBoostRegressor

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from paper_upgrade.benchmark_scripts.task_b102_outcome_sensitivity import load_dataset,build_targets_for_variant,build_features_for_seed

OUT=ROOT/'paper_upgrade/artifacts/text_recording_controls'
OUT.mkdir(exist_ok=True)
df,e5=load_dataset()
frozen=pd.read_csv(ROOT/'paper_upgrade/artifacts/standard_ab_v2/e2_row_predictions.csv')
frozen=frozen[(frozen.snapshot=='latest')&(frozen.target=='y1')]
previous=pd.read_csv(ROOT/'paper_upgrade/artifacts/recording_audit_final/predictions.csv')
caption=df.vid_caption.fillna('').astype(str).str.strip().eq('').astype(float)
controls=pd.DataFrame({'log_age':np.log1p(df.T_exist),'cohort':df.cohort,'scrape_day':df.t_scrape.dt.strftime('%Y-%m-%d'),'scrape_hour':df.t_scrape.dt.hour})
metrics=[];preds=[]
for seed in [42,123,456,789,1010]:
    tr,te=next(GroupShuffleSplit(n_splits=1,test_size=.2,random_state=seed).split(df,groups=df.user_name))
    assert not set(df.user_name.iloc[tr])&set(df.user_name.iloc[te])
    yt,yv,_=build_targets_for_variant(df.iloc[tr],df.iloc[te],'W0',tr,te)
    saved=frozen[frozen.seed==seed].set_index('row_id').loc[te]
    assert np.max(np.abs(saved.y_true.to_numpy()-yv))<1e-10
    features=build_features_for_seed(df.iloc[tr],df.iloc[te],e5,tr,te)
    out=pd.DataFrame({'seed':seed,'row_id':te,'creator':df.user_name.iloc[te].to_numpy(),'y':yv})
    for arm,col in [('A','pred_CatBoost_A'),('B','pred_CatBoost_B'),('E','pred_CatBoost_B_E5')]:out[arm]=saved[col].to_numpy()
    old=previous[previous.seed==seed].set_index('row_id').loc[te]
    assert np.max(np.abs(old.y.to_numpy()-yv))<1e-10
    out['controls_only']=old.controls.to_numpy()
    for budget,arm in [('A','A'),('B','B'),('B_E5','E')]:
        xt,xv=features[(budget,'flag')]
        for suffix in ['controls','caption']:
            name=arm+'_'+suffix
            cache=OUT/f'pred_seed_{seed}_{name}.npy'
            if cache.exists():p=np.load(cache)
            else:
                xtr=pd.DataFrame(xt,columns=[f'f{k}' for k in range(xt.shape[1])]);xte=pd.DataFrame(xv,columns=xtr.columns)
                cats=[]
                if suffix=='controls':
                    for c in controls:
                        xtr[c]=controls[c].iloc[tr].to_numpy();xte[c]=controls[c].iloc[te].to_numpy()
                    cats=['cohort','scrape_day']
                else:
                    xtr['caption_absent']=caption.iloc[tr].to_numpy();xte['caption_absent']=caption.iloc[te].to_numpy()
                model=CatBoostRegressor(iterations=500,learning_rate=.05,depth=6,loss_function='RMSE',random_seed=0,thread_count=4,verbose=False,allow_writing_files=False)
                model.fit(xtr,yt,cat_features=cats);p=model.predict(xte);np.save(cache,p)
            assert p.shape==yv.shape and np.isfinite(p).all()
            out[name]=p;metrics.append(dict(seed=seed,arm=name,rho=spearmanr(yv,p).statistic))
            pd.DataFrame(metrics).to_csv(OUT/'split_metrics.csv',index=False)
            print(seed,name,metrics[-1]['rho'],flush=True)
    preds.append(out)
p=pd.concat(preds,ignore_index=True);p.to_csv(OUT/'predictions.csv',index=False)
arms=['A','B','E','controls_only','A_controls','B_controls','E_controls','A_caption','B_caption','E_caption']
contrasts=[('B_controls','A_controls'),('E_controls','B_controls'),('A_controls','controls_only'),('B','A'),('E','B'),('B','A_caption'),('B_caption','A_caption'),('E_caption','B_caption'),('A_caption','A')]
draws={f'{a}-{b}':[] for a,b in contrasts}
# Difference-in-gain checks directly assess attenuation without comparing CI significance.
gain_pairs=[('BA_controls_change',('B_controls','A_controls'),('B','A')),('EB_controls_change',('E_controls','B_controls'),('E','B')),('BA_caption_change',('B_caption','A_caption'),('B','A')),('BA_caption_baseline_change',('B','A_caption'),('B','A'))]
for name,_,_ in gain_pairs:draws[name]=[]
groups=[g.index.to_numpy() for _,g in p.groupby('creator')]
rng=np.random.default_rng(106)
for j in range(2000):
    idx=np.concatenate([groups[k] for k in rng.integers(0,len(groups),len(groups))]);yy=p.y.to_numpy()[idx]
    scores={a:spearmanr(yy,p[a].to_numpy()[idx]).statistic for a in arms}
    for a,b in contrasts:draws[f'{a}-{b}'].append(scores[a]-scores[b])
    for name,(a,b),(c,d) in gain_pairs:draws[name].append((scores[a]-scores[b])-(scores[c]-scores[d]))
scores={a:spearmanr(p.y,p[a]).statistic for a in arms};rows=[]
for a,b in contrasts:
    name=f'{a}-{b}';lo,hi=np.quantile(draws[name],[.025,.975]);rows.append(dict(contrast=name,original_delta=scores[a]-scores[b],bootstrap_mean=np.mean(draws[name]),lower=lo,upper=hi))
for name,(a,b),(c,d) in gain_pairs:
    lo,hi=np.quantile(draws[name],[.025,.975]);rows.append(dict(contrast=name,original_delta=(scores[a]-scores[b])-(scores[c]-scores[d]),bootstrap_mean=np.mean(draws[name]),lower=lo,upper=hi))
pd.DataFrame(rows).to_csv(OUT/'contrasts.csv',index=False)
pd.DataFrame(draws).to_csv(OUT/'bootstrap_draws.csv',index=False)
(OUT/'DESIGN.json').write_text(json.dumps({'seeds':[42,123,456,789,1010],'bootstrap_draws':2000,'bootstrap_seed':106,'n_fits':30,'controls':list(controls),'caption_indicator':'raw source caption missing or whitespace only','adjustment':'nominal intervals; post-hoc outside primary family','source':'full public ViTIED; frozen labels verified per seed'},indent=2),encoding='utf-8')
print(pd.DataFrame(rows).to_string(index=False),flush=True)
