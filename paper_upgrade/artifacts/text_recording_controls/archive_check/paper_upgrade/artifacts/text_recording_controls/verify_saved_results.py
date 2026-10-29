"""Verify v8 saved-result arithmetic, without model fitting or raw CSVs.

Run at archive root: python verify_saved_results.py
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

root=Path(__file__).resolve().parent
art=root/'paper_upgrade/artifacts' if (root/'paper_upgrade').exists() else root.parent
old=pd.read_csv(art/'standard_ab_v2/e2_row_predictions.csv')
old=old[(old.snapshot=='latest')&(old.target=='y1')]
result={}
for arm,expected in [('A',.361),('B',.388),('B_E5',.426)]:
    col='pred_CatBoost_'+arm
    value=np.mean([spearmanr(g.y_true,g[col]).statistic for _,g in old.groupby('seed')])
    assert abs(value-expected)<.0005
    result['frozen_'+arm]=value
p=pd.read_csv(art/'text_recording_controls/predictions.csv')
assert set(p.seed)=={42,123,456,789,1010}
assert len(p)==len(old)==9096
merged=p.merge(old[['seed','row_id','y_true']],on=['seed','row_id'],validate='one_to_one')
assert np.max(np.abs(merged.y-merged.y_true))<1e-10
arms=[c for c in p if c not in ['seed','row_id','creator','y']]
scores={c:spearmanr(p.y,p[c]).statistic for c in arms}
contrasts=pd.read_csv(art/'text_recording_controls/contrasts.csv').set_index('contrast')
draws=pd.read_csv(art/'text_recording_controls/bootstrap_draws.csv')
changes={
    'BA_controls_change':('B_controls','A_controls','B','A'),
    'EB_controls_change':('E_controls','B_controls','E','B'),
    'BA_caption_change':('B_caption','A_caption','B','A'),
    'BA_caption_baseline_change':('B','A_caption','B','A'),
}
assert len(contrasts)==13 and len(draws)==2000
for name,row in contrasts.iterrows():
    if name in changes:
        a,b,c,d=changes[name];expected=(scores[a]-scores[b])-(scores[c]-scores[d])
    else:
        a,b=name.split('-');expected=scores[a]-scores[b]
    assert abs(expected-row.original_delta)<1e-12,(name,expected,row.original_delta)
    assert abs(draws[name].mean()-row.bootstrap_mean)<1e-12
    lo,hi=draws[name].quantile([.025,.975])
    assert abs(lo-row.lower)<1e-12 and abs(hi-row.upper)<1e-12
    result[name]=expected
metrics=pd.read_csv(art/'text_recording_controls/split_metrics.csv')
assert len(metrics)==30
for _,row in metrics.iterrows():
    g=p[p.seed==row.seed]
    assert abs(spearmanr(g.y,g[row.arm]).statistic-row.rho)<1e-12
strata=pd.read_csv(art/'recording_audit_final/strata.csv')
days=strata[strata.group=='scrape_day']
assert len(days)==7 and days.n.sum()==9114
assert np.max(np.abs(days.n*days.zero_rate-np.round(days.n*days.zero_rate)))<1e-9
print(json.dumps(result,indent=2))
print('PASS: frozen means; 30 new fit scores; 13 original contrasts and bootstrap intervals; 7 scrape-day supports.')
