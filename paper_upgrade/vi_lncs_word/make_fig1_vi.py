from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

r=Path(__file__).resolve().parents[1];src=r/'artifacts/standard_ab_v2'
sets=['A','B','B_E5'];labels={'A':'A','B':'B','B_E5':r'B$_{E5}$'}
colors={'A':'#444444','B':'#0072B2','B_E5':'#D55E00'};markers={'A':'o','B':'s','B_E5':'^'}
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.labelsize':8,'xtick.labelsize':7,'ytick.labelsize':7.5,'legend.fontsize':6.7,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
fig,(ax,ay)=plt.subplots(1,2,figsize=(6.4,2.9),gridspec_kw={'width_ratios':[1,1.3],'wspace':1.05})
e=pd.read_csv(src/'e1_protocol.csv')
for i,s in enumerate(sets):
    v=e[(e.scheme=='video_random_kfold5')&(e.budget==s)].iloc[0].fold_mean_rho
    g=e[(e.scheme=='creator_grouped_kfold5')&(e.budget==s)].iloc[0].fold_mean_rho
    y=2-i
    ax.plot([g,v],[y,y],color='#999999',lw=1)
    ax.scatter(g,y,c=colors[s],s=25,marker='o')
    ax.scatter(v,y,edgecolor=colors[s],facecolor='white',s=25,marker='D')
    ax.text(.31,y+.24,f'chênh {v-g:+.2f}',fontsize=7)
ax.set_yticks([2,1,0],[labels[s] for s in sets]);ax.set_xlim(.30,.65);ax.set_ylim(-.5,2.75)
ax.set_xlabel(r'Spearman $\rho$');ax.set_title('(a) Đơn vị đánh giá',loc='left',fontsize=8)
ax.scatter([],[],c='black',s=20,label='Chia theo người sáng tạo')
ax.scatter([],[],edgecolor='black',facecolor='white',marker='D',s=20,label='Chia ngẫu nhiên theo bài')
ax.legend(loc='lower left',bbox_to_anchor=(-.12,-.43),frameon=False,handletextpad=.25)
dur=pd.read_csv(src/'e3_duration.csv');dur=dur[dur.contrast.isna()]
keep=pd.read_csv(src/'x2_duration_keepflag.csv')
rows=[('Bỏ giá trị và chỉ báo',dur,'drop','mean_rho'),('Bỏ giá trị, giữ chỉ báo',keep,'value_dropped_keepflag','pooled_rho_mean'),('Điền bù, bỏ chỉ báo',dur,'repair','mean_rho'),('Điền bù, giữ chỉ báo',keep,'repair_keepflag','pooled_rho_mean'),('Giữ nguyên',dur,'raw','mean_rho'),('Đánh dấu (chính)',dur,'flag','mean_rho')]
for i,(label,df,mode,col) in enumerate(rows):
    y=5-i;ay.axhline(y,color='#eeeeee',lw=.5)
    for j,s in enumerate(sets):
        z=df[(df['mode']==mode)&(df.budget==s)].iloc[0]
        ay.scatter(z[col],y+(j-1)*.15,c=colors[s],marker=markers[s],s=23,label=labels[s] if i==0 else None)
ay.set_yticks(list(range(5,-1,-1)),[z[0] for z in rows]);ay.set_xlim(.05,.47);ay.set_xlabel(r'Spearman $\rho$');ay.set_title('(b) Cách xử lý thời lượng',loc='left',fontsize=8)
ay.legend(loc='lower center',bbox_to_anchor=(.4,-.43),ncol=3,frameon=False,handletextpad=.2,columnspacing=.7)
fig.subplots_adjust(left=.07,right=.99,top=.87,bottom=.28)

fig.savefig(r/'vi_lncs_word/fig1_vi.png',dpi=300)
print('Generated compact main figure from frozen CSVs.')
