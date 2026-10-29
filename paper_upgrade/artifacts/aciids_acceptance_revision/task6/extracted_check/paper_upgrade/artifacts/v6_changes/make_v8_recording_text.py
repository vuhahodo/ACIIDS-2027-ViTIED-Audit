from pathlib import Path
import pandas as pd

r=Path(__file__).resolve().parents[2];d=r/'aciids_lncs_draft'
out=r/'artifacts/text_recording_controls'
new=pd.read_csv(out/'contrasts.csv').set_index('contrast')
old=pd.read_csv(r/'artifacts/recording_audit_final/contrasts.csv').set_index('contrast')
metrics=pd.read_csv(out/'split_metrics.csv');means=metrics.groupby('arm').rho.mean()
oldmetrics=pd.read_csv(r/'artifacts/recording_audit_final/split_metrics.csv').groupby('arm').rho.mean()
macros={}
for prefix,table,keys in [('New',new,list(new.index)),('Old',old,list(old.index))]:
    for i,key in enumerate(keys):
        row=table.loc[key]
        macros[f'vEight{prefix}Point{chr(65+i)}']=f'{row.original_delta:+.3f}'
        macros[f'vEight{prefix}Low{chr(65+i)}']=f'{row.lower:+.3f}'
        macros[f'vEight{prefix}High{chr(65+i)}']=f'{row.upper:+.3f}'
macros['vEightControlsRho']=f"{oldmetrics['controls']:.3f}"
macrofile=d/'numbers_v8.tex';initial=macrofile.read_text(encoding='utf-8').split('% Recording diagnostic numbers')[0]
macrofile.write_text(initial+'% Recording diagnostic numbers\n'+'\n'.join('\\newcommand{\\'+k+'}{'+v+'}' for k,v in macros.items())+'\n',encoding='utf-8')
text=r'''Zero-coded duration is not constant for most creators: \vSevenMixed{} of \nCre{} creators have both recording states, while \vSevenAllZero{} have only zeros and \vSevenNoZero{} have none. Its prevalence spans \vSevenScrapeMin--\vSevenScrapeMax\% across latest scrape days (Fig.~\ref{fig:scrape_days}) and \vSevenAgeMin--\vSevenAgeMax\% across post\mbox{-}age quartiles. The two cohorts have similar overall zero shares (Table~\ref{tab:cohort}); cohort membership alone therefore misses much of this heterogeneity. Scrape logs are needed to distinguish creator composition, post type and recording conditions.
\begin{figure}[H]
\centering\includegraphics[width=.93\linewidth]{fig_v8_scrape_days.pdf}
\caption{Zero-coded duration by latest scrape day, with post counts. Each post contributes once. Day-level differences mix recording conditions and creator/cohort composition.}
\label{fig:scrape_days}
\end{figure}

Controls alone reach split-mean $\rho=\vEightControlsRho$, close to set B's \rhocbB{} and above set A's \rhocbA{} on the same splits. This is a joint age/cohort/scrape-time model, not an age-only result. Age also appears in the outcome denominator, so this comparison directly illustrates the retrospective nature of the task. Table~\ref{tab:recording} tests the remaining text increments on a common control background.

Captions are absent for \vSevenCaptionPct\% of posts (initial \vSevenCaptionInitial\%, streaming \vSevenCaptionStreaming\%). An absent caption already yields a zero caption TF--IDF vector, although hashtags may remain. The explicit indicator check therefore measures the effect of giving the metadata model direct access to absence and of making that encoding explicit in the text models.
\begin{table}[H]
\caption{Post-hoc recording diagnostics. Levels are five-split mean $\rho$; gains are original concatenated-appearance contrasts with nominal 95\% creator-bootstrap intervals (2,000 draws). Parentheses identify the comparator. All A/B/E5 arms retain the original flag-mode features.}
\label{tab:recording}\centering\scriptsize
\setlength{\tabcolsep}{3pt}
\begin{tabular}{lcc}
\toprule
Inputs & Mean $\rho$ & Pooled gain [95\% CI]\\
\midrule
'''
text+=f"Controls only & {oldmetrics['controls']:.3f} & ---\\\\\n"
for arm,label,key in [('duration','Controls + zero (vs. controls)','duration-controls'),('caption','Controls + caption flag (vs. controls)','caption-controls'),('both','Controls + both flags (vs. zero arm)','both-duration')]:
    z=old.loc[key];text+=f"{label} & {oldmetrics[arm]:.3f} & {z.original_delta:+.3f} [{z.lower:+.3f}, {z.upper:+.3f}]\\\\\n"
text+=r'\midrule'+'\n'
for arm,label,key in [('A_controls','A + controls (vs. controls)','A_controls-controls_only'),('B_controls','B + controls (vs. A + controls)','B_controls-A_controls'),('E_controls',r'B$_{\mathrm{E5}}$ + controls (vs. B + controls)','E_controls-B_controls'),('A_caption','A + caption flag (vs. A)','A_caption-A'),('B_caption','B + caption flag (vs. A + flag)','B_caption-A_caption'),('E_caption',r'B$_{\mathrm{E5}}$ + caption flag (vs. B + flag)','E_caption-B_caption')]:
    z=new.loc[key];text+=f"{label} & {means[arm]:.3f} & {z.original_delta:+.3f} [{z.lower:+.3f}, {z.upper:+.3f}]\\\\\n"
text+=r'''\bottomrule
\end{tabular}
\end{table}
'''
text+='\n'
for label,key in [('B$-$A gain with controls','BA_controls_change'),('E5$-$B gain with controls','EB_controls_change'),('B$-$A gain with caption flags in both sets','BA_caption_change')]:
    z=new.loc[key];text+=f"The change in {label}, relative to its frozen counterpart, is {z.original_delta:+.3f} [{z.lower:+.3f}, {z.upper:+.3f}]. "
z=new.loc['B-A_caption']
text+=f"Holding B fixed and adding caption absence to A leaves B$-$(A+flag) at {z.original_delta:+.3f} [{z.lower:+.3f}, {z.upper:+.3f}]. "
text+=r'''These paired changes, rather than differences in interval significance, assess attenuation. With creator fixed effects and measured time/cohort controls, the descriptive full-corpus partial rank correlations remain \vSevenZeroPartial{} for zero coding and \vSevenCaptionPartial{} for caption absence. These diagnostics characterize observed associations without identifying a scraper mechanism.
'''
(d/'recording_results_v8.tex').write_text(text,encoding='utf-8')
print('Generated final recording diagnostics from saved CSVs.')
