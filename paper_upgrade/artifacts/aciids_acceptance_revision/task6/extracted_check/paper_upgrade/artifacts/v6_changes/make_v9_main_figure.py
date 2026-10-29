from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

r=Path(__file__).resolve().parents[2];src=r/'artifacts/standard_ab_v2'
sets=['A','B','B_E5'];labels={'A':'A','B':'B','B_E5':r'B$_{E5}$'}
colors={'A':'#444444','B':'#0072B2','B_E5':'#D55E00'};markers={'A':'o','B':'s','B_E5':'^'}
plt.rcParams.update({'font.size':8,'axes.labelsize':8,'xtick.labelsize':7,'ytick.labelsize':7.5,'legend.fontsize':6.7,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
fig,(ax,ay)=plt.subplots(1,2,figsize=(5.6,2.9),gridspec_kw={'width_ratios':[1,1.3],'wspace':.95})
e=pd.read_csv(src/'e1_protocol.csv')
for i,s in enumerate(sets):
    v=e[(e.scheme=='video_random_kfold5')&(e.budget==s)].iloc[0].fold_mean_rho
    g=e[(e.scheme=='creator_grouped_kfold5')&(e.budget==s)].iloc[0].fold_mean_rho
    y=2-i
    ax.plot([g,v],[y,y],color='#999999',lw=1)
    ax.scatter(g,y,c=colors[s],s=25,marker='o')
    ax.scatter(v,y,edgecolor=colors[s],facecolor='white',s=25,marker='D')
    ax.text(.31,y+.24,f'gap {v-g:+.2f}',fontsize=7)
ax.set_yticks([2,1,0],[labels[s] for s in sets]);ax.set_xlim(.30,.65);ax.set_ylim(-.5,2.75)
ax.set_xlabel(r'Spearman $\rho$');ax.set_title('(a) Evaluation unit',loc='left',fontsize=8)
ax.scatter([],[],c='black',s=20,label='Creator-grouped')
ax.scatter([],[],edgecolor='black',facecolor='white',marker='D',s=20,label='Post-random')
ax.legend(loc='lower left',bbox_to_anchor=(-.12,-.43),frameon=False,handletextpad=.25)
dur=pd.read_csv(src/'e3_duration.csv');dur=dur[dur.contrast.isna()]
keep=pd.read_csv(src/'x2_duration_keepflag.csv')
rows=[('Drop both',dur,'drop','mean_rho'),('Keep flag only',keep,'value_dropped_keepflag','pooled_rho_mean'),('Repair, clear flag',dur,'repair','mean_rho'),('Repair, keep flag',keep,'repair_keepflag','pooled_rho_mean'),('Raw',dur,'raw','mean_rho'),('Missing + flag',dur,'flag','mean_rho')]
for i,(label,df,mode,col) in enumerate(rows):
    y=5-i;ay.axhline(y,color='#eeeeee',lw=.5)
    for j,s in enumerate(sets):
        z=df[(df['mode']==mode)&(df.budget==s)].iloc[0]
        ay.scatter(z[col],y+(j-1)*.15,c=colors[s],marker=markers[s],s=23,label=labels[s] if i==0 else None)
ay.set_yticks(list(range(5,-1,-1)),[z[0] for z in rows]);ay.set_xlim(.05,.47);ay.set_xlabel(r'Spearman $\rho$');ay.set_title('(b) Duration treatment',loc='left',fontsize=8)
ay.legend(loc='lower center',bbox_to_anchor=(.4,-.43),ncol=3,frameon=False,handletextpad=.2,columnspacing=.7)
fig.subplots_adjust(left=.07,right=.99,top=.87,bottom=.28)
fig.savefig(r/'aciids_lncs_draft/fig_v9_main.pdf')
fig.savefig(r/'artifacts/text_recording_controls/main_figure_v9.png',dpi=180)
print('Generated compact main figure from frozen CSVs.')
