from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.metrics import ndcg_score

ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).parent
v=ROOT/'paper_upgrade/artifacts/standard_ab_v2'
a=ROOT/'paper_upgrade/artifacts/inference_audit'
d=pd.read_csv(v/'e2_row_predictions.csv')
e=pd.read_csv(a/'contrast_estimands.csv')
t=pd.read_csv(a/'threshold_table.csv')
u=pd.read_csv(a/'undefined_counts.csv')
checks=[]
def check(context,field,actual,reported):
    checks.append(dict(context=context,field=field,actual=actual,reported=reported,pass_check=bool(np.isclose(actual,reported,atol=1e-12,rtol=0,equal_nan=True))))

for _,r in e.iterrows():
    x=d[(d.snapshot==r.snapshot)&(d.target==r.target)]
    c,b=r.contrast.split('_minus_')
    pc,pb=f'pred_{r.model}_{c}',f'pred_{r.model}_{b}'
    x=x.dropna(subset=['y_true',pc,pb])
    key=f'{r.model}/{r.snapshot}/{r.target}/{r.contrast}'
    rho=lambda f,p: spearmanr(f.y_true,f[p]).statistic
    check(key,'unresampled_pooled_delta',rho(x,pc)-rho(x,pb),r.unresampled_pooled_delta)
    check(key,'diff_seed_means',np.mean([rho(g,pc)-rho(g,pb) for _,g in x.groupby('seed')]),r.diff_seed_means)

x=d[(d.snapshot=='latest')&(d.target=='y1')].reset_index(drop=True)
# Independent multi-column rank-correlation matrix computes both paired draws jointly.
names=['pred_CatBoost_A','pred_CatBoost_B','pred_CatBoost_B_E5']
arr=x[['y_true',*names]].to_numpy(float)
creators=pd.unique(x.user_name)
blocks=[np.where(x.user_name.to_numpy()==c)[0] for c in creators]
rng=np.random.RandomState(42)
draws=[]
for i in range(2000):
    ids=np.concatenate([blocks[j] for j in rng.choice(len(blocks),size=len(blocks),replace=True)])
    cor=spearmanr(arr[ids],axis=0).statistic[0,1:]
    draws.append([cor[1]-cor[0],cor[2]-cor[1]])
draws=np.asarray(draws)
pd.DataFrame(draws,columns=['B_minus_A','B_E5_minus_B']).to_csv(OUT/'VERIFY_G2_primary_draws.csv',index=False)
for j,c in enumerate(['B_minus_A','B_E5_minus_B']):
    r=e[(e.model=='CatBoost')&(e.snapshot=='latest')&(e.target=='y1')&(e.contrast==c)].iloc[0]
    for field,val in [('boot_mean_delta',draws[:,j].mean()),('ci_95_lower',np.percentile(draws[:,j],2.5)),('ci_95_upper',np.percentile(draws[:,j],97.5)),('bonf_ci_lower',np.percentile(draws[:,j],1.25)),('bonf_ci_upper',np.percentile(draws[:,j],98.75))]:
        check(c,field,val,r[field])

constant_excluded=0
for _,r in t.iterrows():
    x=d[(d.snapshot==r.snapshot)&(d.target==r.target)]
    p=f'pred_{r.model}_{r.budget}'
    metrics=[]; subsets=[]
    for seed,g in x.groupby('seed'):
        sizes=g.groupby('user_name').size()
        eligible=sizes[sizes>=r.threshold_min_vids].index
        g=g[g.user_name.isin(eligible)].copy()
        key=f'{r.snapshot}/{r.target}/{r.model}/{r.budget}/{r.threshold_min_vids}/{seed}'
        check(key,'eligible_creators',g.user_name.nunique(),r[f'seed_{seed}_n_creators'])
        check(key,'eligible_videos',len(g),r[f'seed_{seed}_n_videos'])
        y=g.y_true.to_numpy();pred=g[p].to_numpy()
        centered=g[['y_true',p]]-g.groupby('user_name')[['y_true',p]].transform('mean')
        # All current creator groups have variation; flag any hidden change to that assumption.
        vari=g.groupby('user_name')[['y_true',p]].agg(lambda z: np.ptp(z))
        constant_excluded+=int((vari==0).any(axis=1).sum())
        rho=spearmanr(y,pred).statistic
        cen=spearmanr(centered.y_true,centered[p]).statistic
        k=max(1,int(np.ceil(.1*len(g))))
        ndcg=ndcg_score((y-y.min()).reshape(1,-1),pred.reshape(1,-1),k=k)
        precision=len(set(np.argsort(y)[-k:])&set(np.argsort(pred)[-k:]))/k
        metrics.append([rho,cen,ndcg,precision])
        check(key,'rho',rho,r[f'seed_{seed}_pooled_rho'])
        check(key,'centered_rho',cen,r[f'seed_{seed}_centered_rho'])
        subsets.append(g)
    m=np.asarray(metrics)
    for j,field in enumerate(['pooled_rho','centered_rho','ndcg10','p10']):
        check(key.rsplit('/',1)[0],field+'_mean',m[:,j].mean(),r[field+'_mean'])
        check(key.rsplit('/',1)[0],field+'_std',m[:,j].std(ddof=1),r[field+'_std'])

for _,r in u[u.context=='per_creator_correlation'].iterrows():
    x=d[(d.snapshot==r.snapshot)&(d.target==r.target)]
    valid=[]
    for _,g in x.groupby(['seed','user_name']):
        y=g.y_true.to_numpy();p=g[r.column].to_numpy()
        valid.append(len(g)>=2 and np.isfinite(p).all() and np.ptp(y)>0 and np.ptp(p)>0)
    check(f'{r.snapshot}/{r.target}/{r.column}','undefined_count',len(valid)-sum(valid),r.undefined_count)

res=pd.DataFrame(checks)
res.to_csv(OUT/'VERIFY_G2_checks.csv',index=False)
print('checks',len(res),'failures',int((~res.pass_check).sum()),'constant_groups_in_thresholds',constant_excluded)
print('primary',e[e.is_primary_family][['contrast','unresampled_pooled_delta','diff_seed_means','boot_mean_delta','bonf_ci_lower','bonf_ci_upper']].to_string(index=False))
print('rows/creators/unique_videos',len(x),x.user_name.nunique(),x.vid_id.nunique())
print('bootstrap_undefined',np.isnan(draws).sum(axis=0).tolist())
print('failed_checks',res[~res.pass_check].to_dict('records')[:10])
