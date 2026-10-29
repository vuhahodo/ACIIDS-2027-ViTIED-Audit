from pathlib import Path
import re
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

r=Path(__file__).resolve().parents[2];d=r/'aciids_lncs_draft'
s=(d/'submission_v7.tex').read_text(encoding='utf-8')
s=s.replace(r'\input{numbers_v7.tex}',r'\input{numbers_v7.tex}'+'\n'+r'\input{numbers_v8.tex}')
s=s.replace('Third, dense text improves pooled ranking over sparse text for the primary retrospective rate outcome, while within-creator and top-decile improvements remain unresolved.', 'Third, dense text shows a modest pooled gain over sparse text in the primary setting. Matched-dimension and snapshot checks leave its interpretation unresolved, with no evidence of within-creator or top-decile gains.')
s=s.replace('Its prevalence varies with creators and scrape dates, motivating explicit recording-process controls.', 'Its prevalence varies with creators and scrape dates, and its predictive increment persists after measured recording-process controls.')
s=s.replace('The cohort label is never a model input.', 'The cohort label is excluded from the frozen input sets and used only in the post-hoc recording-process diagnostics.')
s=s.replace('These methods motivate content modeling, but their outcomes, modalities and splits preclude direct score comparisons here.', 'The original ViTIED framework uses a different evaluation specification from our complete released-post, creator-disjoint audit. Its scores are therefore context for the dataset rather than directly comparable baselines. More generally, differences in cohorts, annotations, outcomes and splits preclude a direct performance comparison across these studies.')
s=s.replace('zero; These snapshot and outcome checks use bootstrap means and are secondary to the two primary contrasts.', 'zero. Table~\\ref{tab:snapshot_checks} gives the numerical evidence for these secondary checks and the Ridge reference.')
# Reinsert compact three-row sensitivity evidence, generated from frozen CSVs.
anchor='For the primary outcome, the paired creator-bootstrap intervals'
idx=s.index(anchor)
table=r'''\begin{table}[H]
\caption{Sensitivity to outcome, snapshot and linear model. Cells are bootstrap means of pooled-$\rho$ contrasts with nominal 95\% creator-bootstrap intervals; a dash denotes an unevaluated contrast.}
\label{tab:snapshot_checks}\centering\scriptsize
\setlength{\tabcolsep}{2pt}
\input{tables_v8/tab_snapshot_checks.tex}
\end{table}

'''
s=s[:idx]+table+s[idx:]
# Explicitly define all new arms before results, including their held-out checks.
needle='A separate full-corpus descriptive check residualizes'
s=s.replace(needle, 'To test text increments after these controls, we also append log age, cohort, scrape day and hour to each original flag-mode A/B/E5 set (retaining its publication-time features). Separately, we add an explicit caption-absence indicator to each original set without the extra controls. We compare B$-$A and E5$-$B within each matched specification, and bootstrap the change in each gain against the frozen specification using the same resampled creators. The asymmetric B$-$(A+caption flag) check asks whether making absence explicit in the metadata baseline reduces the apparent text increment. '+needle)
s=s.replace('Three paired contrasts receive nominal 95\\% creator-bootstrap intervals and lie outside the two primary contrasts.', 'All recording-process contrasts receive nominal 95\\% creator-bootstrap intervals and lie outside the two primary contrasts; these diagnostics are not a second confirmatory family.')
s=s.replace(r'\input{recording_results_v7.tex}',r'\input{recording_results_v8.tex}')
# Add recording-process evidence to synthesis and conclusion.
s=s.replace('Third, pooled text increments depend on representation and snapshot choice', 'The recording audit also finds a residual zero-indicator increment after age, cohort and scrape-time controls; caption absence is informative when added alone, while its increment alongside zero coding is unresolved (Sect.~\\ref{sec:recording}). Third, pooled text increments depend on representation and snapshot choice')
s=s.replace('We therefore recommend reporting the duration treatment, the creator-level evaluation protocol and the outcome horizon alongside any content-signal claim for short-video reach.', 'The recording-process audit links zero prevalence to creators and scrape dates and finds remaining ranking information after measured time/cohort controls; caption absence provides a complementary completeness check. We therefore recommend reporting recording-state and caption-completeness controls, the creator-level evaluation protocol and the outcome horizon alongside any content-signal claim for short-video reach.')
s=s.replace('post-age quartiles','post\\mbox{-}age quartiles')
# Normalize three protocol gaps to the same two-decimal precision as Fig. 1a.
e1=pd.read_csv(r/'artifacts/standard_ab_v2/e1_protocol.csv')
macros={}
protocol=[]
for arm,key,label in [('A','A','A'),('B','B','B'),('B_E5','E',r'B$_{\mathrm{E5}}$')]:
    v=e1[(e1.scheme=='video_random_kfold5')&(e1.budget==arm)].iloc[0]
    g=e1[(e1.scheme=='creator_grouped_kfold5')&(e1.budget==arm)].iloc[0]
    macros['vEightGap'+key]=f'{v.fold_mean_rho-g.fold_mean_rho:+.2f}'
    # Preserve the levels/SDs from the frozen generated table; only gap precision changes.
text=(d/'tables_v2/tab_protocol.tex').read_text()
for key in ['A','B','E']:
    s=re.sub(r'\\gap'+key+r'(?=[{}\s),;])',lambda m:r'\vEightGap'+key,s)
for old,new in [('+0.009',macros['vEightGapA']),('+0.196',macros['vEightGapB']),('+0.083',macros['vEightGapE'])]:text=text.replace(old,new)
td=d/'tables_v8';td.mkdir(exist_ok=True)
(td/'tab_protocol.tex').write_text(text,encoding='utf-8')
s=s.replace('tables_v2/tab_protocol.tex','tables_v8/tab_protocol.tex')
c=pd.read_csv(r/'artifacts/standard_ab_v2/e2_contrasts.csv')
lines=[r'\begin{tabular}{lccc}',r'\toprule',r'Specification & B$-$A & B$_{\mathrm{E5}}-$B & B$_{\mathrm{E5}}-$A\\',r'\midrule']
for label,model,snap,target in [('Views/hour, latest','CatBoost','latest','y2'),('Primary, first snapshot','CatBoost','first','y1'),('Primary, latest, Ridge','Ridge','latest','y1')]:
    vals=[]
    for contrast in ['B_minus_A','B_E5_minus_B','B_E5_minus_A']:
        q=c[(c.model==model)&(c.snapshot==snap)&(c.target==target)&(c.contrast==contrast)&(c.metric=='pooled_rho')]
        if len(q):
            z=q.iloc[0];vals.append(f'{z.mean_delta:+.4f} [{z.ci_95_lower:+.4f}, {z.ci_95_upper:+.4f}]')
        else:vals.append('---')
    lines.append(label+' & '+' & '.join(vals)+r'\\')
lines.extend([r'\bottomrule',r'\end{tabular}'])
(td/'tab_snapshot_checks.tex').write_text('\n'.join(lines)+'\n',encoding='utf-8')
(d/'numbers_v8.tex').write_text('% Generated protocol gaps; new diagnostic numbers are generated separately.\n'+'\n'.join('\\newcommand{\\'+k+'}{'+v+'}' for k,v in macros.items())+'\n',encoding='utf-8')
# Checked against publisher pages/DOI registration metadata on 2026-10-28.
s=s.replace(r'in \emph{RIVF} (2025).',r'in \emph{RIVF}, 938--943 (2025). doi: 10.1109/RIVF68649.2025.11365168.')
s=s.replace(r'in \emph{ECCV} (2024).',r'in \emph{ECCV}, LNCS 15112, 289--306 (2024). doi: 10.1007/978-3-031-72949-2\_17.')
s=s.replace(r'in \emph{ICWSM} (2018).',r'in \emph{ICWSM}, 12(1), 434--443 (2018). doi: 10.1609/icwsm.v12i1.15031.')
(d/'submission_v8.tex').write_text(s,encoding='utf-8')
# Display all seven latest-scrape-day supports beside zero-coded percentages.
x=pd.read_csv(r/'artifacts/recording_audit_final/strata.csv');x=x[x.group=='scrape_day'].copy()
plt.rcParams.update({'font.size':8,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
fig,ax=plt.subplots(figsize=(4.8,2.5));yy=list(range(len(x)))
ax.barh(yy,100*x.zero_rate,color='#3b6f93',height=.65)
ax.set_yticks(yy,[z[5:] for z in x.level]);ax.invert_yaxis();ax.set_xlim(0,122)
for i,(_,row) in enumerate(x.iterrows()):ax.text(100*row.zero_rate+1,i,f'{100*row.zero_rate:.1f}%  (n={int(row.n):,})',va='center',fontsize=7)
ax.set_xticks([0,25,50,75,100]);ax.set_xlabel('Zero-coded duration (%)');ax.set_ylabel('Latest scrape day (2025)');fig.tight_layout()
fig.savefig(d/'fig_v8_scrape_days.pdf');fig.savefig(r/'artifacts/text_recording_controls/scrape_days.png',dpi=180)
print('Created submission_v8.tex, compact sensitivities, protocol table and scrape-day figure.')
