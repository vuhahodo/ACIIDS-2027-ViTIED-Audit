from pathlib import Path
import sys,importlib.util,hashlib,json
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.model_selection import GroupShuffleSplit
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[3];O=Path(__file__).parent;A=R/'paper_upgrade/artifacts';V=A/'standard_ab_v2';G=A/'boosting_sensitivity'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
guard=[p for p in V.rglob('*') if p.is_file()]+[G/x for x in ['lgbm_row_predictions.csv','lgbm_seed_metrics.csv','lgbm_contrasts.csv']]
before={str(p):digest(p) for p in guard}
spec=importlib.util.spec_from_file_location('g3b_reviewed',R/'paper_upgrade/benchmark_scripts/task_b84_boosting_sensitivity.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
latest,first,full,diag=m.load_v2_base_tables();emb=m.load_e5_embeddings_validated(V)
tr,te=next(GroupShuffleSplit(n_splits=1,test_size=.2,random_state=42).split(latest,groups=latest.user_name))
shapes=[]
conf=json.loads((G/'config.json').read_text())
for mode in ['flag','drop']:
 f=m.build_v2_features(latest.iloc[tr],latest.iloc[te],full,mode,emb,tr,te)
 for b,(x,z) in f.items():
  key=f'budget_{b}_{mode}';reported=conf['realized_feature_shapes'][key][1]
  shapes.append(dict(key=key,actual_features=x.shape[1],config_features=reported,train_rows=len(x),test_rows=len(z),match=x.shape[1]==reported))
pd.DataFrame(shapes).to_csv(O/'VERIFY_G3b_shapes.csv',index=False)
after={str(p):digest(p) for p in guard}
pd.DataFrame([dict(path=str(p.relative_to(R)),before_sha256=before[str(p)],after_sha256=after[str(p)],unchanged=before[str(p)]==after[str(p)]) for p in guard]).to_csv(O/'VERIFY_G3b_guard_hashes.csv',index=False)
perf=pd.read_csv(G/'model_performance_comparison.csv');cmp=pd.read_csv(G/'model_contrast_comparison.csv');con=pd.read_csv(G/'lgbm_contrasts.csv');met=pd.read_csv(G/'lgbm_seed_metrics.csv');cbmet=pd.read_csv(V/'e2_seed_metrics.csv');cbcon=pd.read_csv(V/'e2_contrasts.csv');dur=pd.read_csv(V/'e3_duration.csv');cbp=pd.read_csv(V/'e2_row_predictions.csv');cbp=cbp[(cbp.snapshot=='latest')&(cbp.target=='y1')]
checks=[]
def ck(key,field,a,b):checks.append(dict(context=key,field=field,actual=a,reported=b,match=bool(np.isclose(a,b,atol=1e-12,rtol=0,equal_nan=True))))
for _,r in cmp.iterrows():
 l=con[con.contrast==r.contrast].iloc[0]
 for field in ['diff_seed_means','unresampled_pooled_delta','bootstrap_mean_delta','ci_95_lower','ci_95_upper']:ck(r.contrast,'lightgbm_'+field,l[field],r['lightgbm_'+field])
 if r.contrast_type=='feature_budget':
  c=cbcon[(cbcon.model=='CatBoost')&(cbcon.snapshot=='latest')&(cbcon.target=='y1')&(cbcon.contrast==r.contrast)].iloc[0]
  ca,ba=r.contrast.split('_minus_');actual=spearmanr(cbp.y_true,cbp['pred_CatBoost_'+ca]).statistic-spearmanr(cbp.y_true,cbp['pred_CatBoost_'+ba]).statistic
  vals=[c.diff_seed_means,actual,c.mean_delta,c.ci_95_lower,c.ci_95_upper]
 else:
  c=dur[(dur['mode']=='contrast')&(dur.budget==r.budget)&(dur.contrast=='flag_minus_drop')].iloc[0];vals=[dur[(dur['mode']=='flag')&(dur.budget==r.budget)].iloc[0].mean_rho-dur[(dur['mode']=='drop')&(dur.budget==r.budget)].iloc[0].mean_rho,np.nan,c.mean_delta,c.ci_95_lower,c.ci_95_upper]
 for field,val in zip(['diff_seed_means','unresampled_pooled_delta','bootstrap_mean_delta','ci_95_lower','ci_95_upper'],vals):ck(r.contrast,'catboost_'+field,val,r['catboost_'+field])
for _,r in perf.iterrows():
 l=met[(met['mode']==r.duration_mode)&(met.budget==r.budget)]
 for field,src in [('mean_rho','pooled_rho'),('centered_rho','centered_rho'),('ndcg10','ndcg10'),('p10','p10')]:ck(r.duration_mode+'/'+r.budget,'lightgbm_'+field,l[src].mean(),r['lightgbm_'+field])
pd.DataFrame(checks).to_csv(O/'VERIFY_G3b_comparison_checks.csv',index=False)
print('loader',diag,'latest',len(latest),'first',len(first),'full',len(full));print('guard_files',len(guard),'modified',sum(before[k]!=after[k] for k in before));print('historical_log_sha256',digest(V/'run_log_v2.txt'));print('table_checks',len(checks),'failures',sum(not x['match'] for x in checks));print(pd.DataFrame(shapes).to_string(index=False));print('log_hash_manifest',O/'VERIFY_G3b_guard_hashes.csv')
