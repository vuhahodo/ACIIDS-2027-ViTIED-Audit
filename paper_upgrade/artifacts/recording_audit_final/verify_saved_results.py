"""Verify headline numbers without raw CSVs, E5, or model fitting.

Run from the extracted archive root: python verify_saved_results.py
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

root=Path(__file__).resolve().parent
if (root/'paper_upgrade').exists():
    artifacts=root/'paper_upgrade/artifacts'
else:
    artifacts=root.parent
p=pd.read_csv(artifacts/'standard_ab_v2/e2_row_predictions.csv')
p=p[(p.snapshot=='latest')&(p.target=='y1')]
result={}
for arm,expected in [('A',.361),('B',.388),('B_E5',.426)]:
    col='pred_CatBoost_'+arm
    score=np.mean([spearmanr(g.y_true,g[col]).statistic for _,g in p.groupby('seed')])
    assert abs(score-expected)<.0005,(arm,score)
    result[arm]=score
q=pd.read_csv(artifacts/'recording_audit_final/predictions.csv')
saved=pd.read_csv(artifacts/'recording_audit_final/contrasts.csv')
for _,r in saved.iterrows():
    a,b=r.contrast.split('-')
    delta=spearmanr(q.y,q[a]).statistic-spearmanr(q.y,q[b]).statistic
    assert abs(delta-r.original_delta)<1e-12
    result[r.contrast]=delta
summary=json.loads((artifacts/'recording_audit_final/summary.json').read_text())
c=pd.read_csv(artifacts/'recording_audit_final/creator_rates.csv')
assert c.n.sum()==9114 and len(c)==384
assert abs(np.average(c.zero_rate,weights=c.n)-summary['zero_rate'])<1e-12
assert abs(np.average(c.caption_missing_rate,weights=c.n)-summary['caption_missing_rate'])<1e-12
print(json.dumps(result,indent=2))
print('PASS: frozen headline split means, new original contrasts, corpus support and absence rates.')
