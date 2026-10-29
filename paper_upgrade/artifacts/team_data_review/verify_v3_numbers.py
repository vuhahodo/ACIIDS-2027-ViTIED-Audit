from pathlib import Path
import re
import numpy as np
import pandas as pd
R=Path(__file__).resolve().parents[3];O=Path(__file__).parent;A=R/'paper_upgrade/artifacts';D=R/'paper_upgrade/aciids_lncs_draft'
mac={k:v for k,v in re.findall(r'\\newcommand\{\\(\w+)\}\{(.*)\}',(D/'tables_v3/numbers_v3.tex').read_text())}
e=pd.read_csv(A/'inference_audit/contrast_estimands.csv');t=pd.read_csv(A/'inference_audit/threshold_table.csv');c=pd.read_csv(A/'boosting_sensitivity/model_contrast_comparison.csv');p=pd.read_csv(A/'boosting_sensitivity/model_performance_comparison.csv');pred=pd.read_csv(A/'standard_ab_v2/e2_row_predictions.csv');draw=pd.read_csv(O/'VERIFY_G3_bootstrap_draws.csv')
checks=[]
def num(s):
 s=s.replace('{,}','').replace('$-$','-')
 return [float(z) for z in re.findall(r'[-+]?\d+(?:\.\d+)?',s)]
def ck(key,actual,expected,tol=.0005000001):
 aa=np.atleast_1d(actual).astype(float);bb=np.atleast_1d(expected).astype(float)
 checks.append(dict(context=key,actual=str(aa.tolist()),source=str(bb.tolist()),pass_check=bool(aa.shape==bb.shape and np.allclose(aa,bb,atol=tol,rtol=0,equal_nan=True))))
def macro(key,val,tol=.0005000001):ck(key,num(mac[key]),val,tol)
primary=pred[(pred.snapshot=='latest')&(pred.target=='y1')]
for key,val in [('vNAppear',len(primary)),('vNDistinctVid',primary.vid_id.nunique()),('vNDistinctCre',primary.user_name.nunique())]:macro(key,val,0)
for tag,contrast in [('BA','B_minus_A'),('EB','B_E5_minus_B'),('EA','B_E5_minus_A')]:
 er=e[(e.model=='CatBoost')&(e.snapshot=='latest')&(e.target=='y1')&(e.contrast==contrast)].iloc[0];cr=c[c.contrast==contrast].iloc[0]
 for model,row in [('CB',er),('LGBM',cr)]:
  fields={'OrigPoolDelta':('unresampled_pooled_delta' if model=='CB' else 'lightgbm_unresampled_pooled_delta'),'SeedMeanDiff':('diff_seed_means' if model=='CB' else 'lightgbm_diff_seed_means'),'BootMeanDelta':('boot_mean_delta' if model=='CB' else 'lightgbm_bootstrap_mean_delta'),'CiLower':('ci_95_lower' if model=='CB' else 'lightgbm_ci_95_lower'),'CiUpper':('ci_95_upper' if model=='CB' else 'lightgbm_ci_95_upper')}
  for part,field in fields.items():macro('v'+part+model+tag,row[field])
  vals=[row[fields['BootMeanDelta']],row[fields['CiLower']],row[fields['CiUpper']]];macro('vCi'+model+tag,vals)
  if tag!='EA':
   lo,hi=(er.bonf_ci_lower,er.bonf_ci_upper) if model=='CB' else np.percentile(draw[contrast],[1.25,98.75])
   for key,val in [('BonfLower',lo),('BonfUpper',hi),('BonfCi',[lo,hi])]:macro('v'+key+model+tag,val)
for mode,mtag in [('flag','Flag'),('drop','Drop')]:
 for b,btag in [('A','A'),('B','B'),('B_E5','E')]:
  r=p[(p.duration_mode==mode)&(p.budget==b)].iloc[0]
  for mo,src in [('CB','catboost'),('LGBM','lightgbm')]:
   macro('vRho'+mo+btag+mtag,r[src+'_mean_rho']);macro('vSd'+mo+btag+mtag,r[src+'_sd_rho'])
  macro('vDiffRhoLGBMCB'+btag+mtag,r.diff_mean_rho_lgbm_minus_cb)
for threshold,tag in [(2,'Two'),(5,'Five'),(10,'Ten')]:
 for b,btag in [('A','A'),('B','B'),('B_E5','E')]:
  r=t[(t.threshold_min_vids==threshold)&(t.model=='CatBoost')&(t.snapshot=='latest')&(t.target=='y1')&(t.budget==b)].iloc[0]
  for part,field in [('Rho','pooled_rho_mean'),('Sd','pooled_rho_std'),('Cen','centered_rho_mean')]:macro('vThresh'+tag+part+btag,r[field])
  if b=='A':macro('vThresh'+tag+'Cre',r.n_creators_mean,.05000001);macro('vThresh'+tag+'Vid',r.n_videos_mean,.50000001)
for b,tag in [('A','A'),('B','B'),('B_E5','E')]:
 r=c[c.contrast=='flag_minus_drop_'+b].iloc[0]
 for mo,src in [('CB','catboost'),('LGBM','lightgbm')]:macro('vDurDrop'+mo+tag,[r[src+'_bootstrap_mean_delta'],r[src+'_ci_95_lower'],r[src+'_ci_95_upper']])
 macro('vDiffDurDrop'+tag,r.diff_bootstrap_mean_lgbm_minus_cb)
# Independently parse table numeric cells, skipping semantic labels with E5/10% digits.
rows=[s for s in (D/'tables_v3/tab_primary_family.tex').read_text().splitlines() if '&' in s and not s.startswith('Contrast')]
for line,contrast in zip(rows,['B_minus_A','B_E5_minus_B','B_E5_minus_A']):
 r=e[(e.model=='CatBoost')&(e.snapshot=='latest')&(e.target=='y1')&(e.contrast==contrast)].iloc[0]
 values=num('&'.join(line.split('&')[1:]));expected=[r.unresampled_pooled_delta,r.diff_seed_means,r.boot_mean_delta,r.ci_95_lower,r.ci_95_upper]
 if contrast!='B_E5_minus_A':expected.extend([r.bonf_ci_lower,r.bonf_ci_upper])
 ck('tab_primary/'+contrast,values,expected)
threshold=2
for line in (D/'tables_v3/tab_threshold.tex').read_text().splitlines():
 if '&' not in line or line.startswith('Min.'):continue
 cells=line.split('&')
 if '\\ge' in cells[0]:threshold=int(num(cells[0])[0])
 b='B_E5' if 'E5' in cells[1] else cells[1].strip()
 r=t[(t.threshold_min_vids==threshold)&(t.model=='CatBoost')&(t.snapshot=='latest')&(t.target=='y1')&(t.budget==b)].iloc[0]
 vals=num('&'.join(cells[2:]));ck('tab_threshold/'+str(threshold)+'/'+b,vals,[r.n_creators_mean,round(r.n_videos_mean),round(r.pooled_rho_mean,3),round(r.pooled_rho_std,3),round(r.centered_rho_mean,3)])
res=pd.DataFrame(checks);res.to_csv(O/'VERIFY_V3_numeric_checks.csv',index=False)
print('checks',len(res),'failed',int((~res.pass_check).sum()));print(res[~res.pass_check].to_string(index=False));print('macro count',len(mac),'checked',len(set(x['context'] for x in checks if x['context'].startswith('v'))))
family=e[e.is_primary_family]
print('primary abs boot_minus_point',family.disc_boot_minus_pooled.abs().to_list());print('primary point_minus_seed',(family.unresampled_pooled_delta-family.diff_seed_means).to_list())
try:
 import fitz
 doc=fitz.open(D/'submission_v3.pdf');print('PDF pages',len(doc));print('PDF unresolved markers',sum(page.get_text().count('??') for page in doc)); print('Table10 pages',[i+1 for i,page in enumerate(doc) if 'Table 10.' in page.get_text()])
except ImportError:print('PDF page count UNVERIFIED: fitz unavailable')
