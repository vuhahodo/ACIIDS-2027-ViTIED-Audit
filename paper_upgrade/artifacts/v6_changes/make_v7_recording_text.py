from pathlib import Path
import json
import pandas as pd
from scipy.stats import spearmanr

root=Path(__file__).resolve().parents[2]
draft=root/'aciids_lncs_draft';out=root/'artifacts/recording_audit_final'
s=json.loads((out/'summary.json').read_text()); strata=pd.read_csv(out/'strata.csv')
metrics=pd.read_csv(out/'split_metrics.csv');contrasts=pd.read_csv(out/'contrasts.csv').set_index('contrast')
macros={}
p=pd.read_csv(root/'artifacts/standard_ab_v2/e2_row_predictions.csv');p=p[(p.snapshot=='latest')&(p.target=='y1')]
for arm,key in [('A','A'),('B','B'),('B_E5','E')]:
    col='pred_CatBoost_'+arm
    q=p.groupby('user_name').filter(lambda g:len(g)>=2 and g.y_true.max()>g.y_true.min() and g[col].max()>g[col].min()).copy()
    yy=q.y_true-q.groupby('user_name').y_true.transform('mean');vv=q[col]-q.groupby('user_name')[col].transform('mean')
    macros['vSevenCentered'+key]=f'{spearmanr(yy,vv).statistic:.4f}'
macros.update(vSevenMixed=str(s['mixed_creators']),vSevenAllZero=str(s['all_zero_creators']),vSevenNoZero=str(s['no_zero_creators']),vSevenCaptionPct=f"{100*s['caption_missing_rate']:.1f}",vSevenZeroPartial=f"{s['zero_creator_time_partial_rank_r']:+.3f}",vSevenCaptionPartial=f"{s['caption_missing_creator_time_partial_rank_r']:+.3f}")
for group,pre in [('scrape_day','Scrape'),('age_quartile','Age')]:
    x=strata[strata.group==group].zero_rate
    macros['vSeven'+pre+'Min']=f'{100*x.min():.1f}';macros['vSeven'+pre+'Max']=f'{100*x.max():.1f}'
co=strata[strata.group=='cohort'].set_index('level')
macros['vSevenCaptionInitial']=f"{100*co.loc['initial','caption_missing_rate']:.1f}"
macros['vSevenCaptionStreaming']=f"{100*co.loc['streaming','caption_missing_rate']:.1f}"
(draft/'numbers_v7.tex').write_text('% Generated from recording_audit_final and frozen saved predictions.\n'+'\n'.join('\\newcommand{\\'+k+'}{'+v+'}' for k,v in macros.items())+'\n',encoding='utf-8')
text=r'''Zero-coded duration is not constant for most creators: \vSevenMixed{} of \nCre{} creators have both recording states, while \vSevenAllZero{} have only zeros and \vSevenNoZero{} have none. Its prevalence spans \vSevenScrapeMin--\vSevenScrapeMax\% across latest scrape days and \vSevenAgeMin--\vSevenAgeMax\% across post-age quartiles. The two cohorts have similar overall zero shares (Table~\ref{tab:cohort}), so cohort membership alone does not summarize this heterogeneity. These patterns are compatible with several mixtures of creator characteristics, post types and recording conditions; scrape logs are needed to distinguish their causes.

Captions are absent for \vSevenCaptionPct\% of the full corpus (initial \vSevenCaptionInitial\%, streaming \vSevenCaptionStreaming\%). We retain these posts and represent absent caption text as an empty string; hashtags may still be present. Table~\ref{tab:recording} checks whether absence itself adds ranking information after measured time and cohort controls. These are post-hoc diagnostics using scrape-time inputs, outside the primary comparison family.
\begin{table}[H]
\caption{Recording-process controls: five-split mean held-out $\rho$ and original concatenated-appearance gain over the indicated comparator, with nominal 95\% creator-bootstrap intervals (2,000 draws). Control inputs are specified in Methods.}
\label{tab:recording}\centering\footnotesize
\setlength{\tabcolsep}{3pt}
\begin{tabular}{lcc}
\toprule
Inputs & Split mean $\rho$ & Pooled gain [95\% CI]\\
\midrule
'''
means=metrics.groupby('arm').rho.mean()
text+=f"Controls only & {means['controls']:.3f} & ---\\\\\n"
for arm,label,contrast,comp in [('duration','Controls + zero indicator','duration-controls','controls'),('caption','Controls + caption absence','caption-controls','controls'),('both','Controls + both indicators','both-duration','zero arm')]:
    r=contrasts.loc[contrast]
    text+=f"{label} & {means[arm]:.3f} & {r.original_delta:+.3f} [{r.lower:+.3f}, {r.upper:+.3f}]"
    if arm=='both':text+=' (vs. zero arm)'
    text+='\\\\\n'
text+=r'''\bottomrule
\end{tabular}
\end{table}
The zero indicator retains a positive pooled increment after the measured controls. Caption absence has a smaller increment when added alone, while its interval includes zero when duration zero coding is already present. With creator fixed effects and the measured time/cohort controls, the descriptive partial rank correlations with the primary outcome are \vSevenZeroPartial{} for the zero indicator and \vSevenCaptionPartial{} for caption absence. These full-corpus residual associations complement the held-out control comparison; neither identifies a recording mechanism or removes unmeasured differences. Caption and duration completeness should therefore be audited jointly when comparing text representations.
'''
(draft/'recording_results_v7.tex').write_text(text,encoding='utf-8')
print('Generated v7 numbers and recording-results text')
