"""Derive the two plots and marker ratios from the included tables. No solver needed."""
from pathlib import Path
import csv
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import fontManager,FontProperties
D=Path(__file__).resolve().parent
fn=Path("C:/Windows/Fonts/msyh.ttc")
if fn.is_file():
    fontManager.addfont(str(fn))
    mpl.rcParams['font.family']=FontProperties(fname=str(fn)).get_name()
else:mpl.rcParams['font.family']=['Noto Sans CJK SC','Noto Sans CJK JP','DejaVu Sans']
ink='#153950';grey='#506b7e';teal='#007c76';orange='#c25413';blue='#3b6da2'
mpl.rcParams.update({'text.color':ink,'axes.labelcolor':grey,'xtick.color':grey,'ytick.color':grey,'font.size':11.5,'axes.spines.right':False,'axes.spines.top':False,'axes.spines.left':False,'axes.edgecolor':'#ccdce2','axes.unicode_minus':False,'axes.titleweight':'bold'})
def read(file):
 with open(D/(file+'.csv'),encoding='utf-8-sig') as f:return list(csv.DictReader(f))
wls=(635,780,850)
s={(z['mark'],int(z['step_Si_minus_fill_nm']),int(z['wl_nm'])):float(z['modified_WQ_pct']) for z in read('interface') if z['M']=='28'}
raw={(z['case'],z['mark'],int(z['wl'])):100*float(z['WQ']) for z in read('source_fine')}
assert all(abs(s[m,0,w]-raw['base',m,w])<1e-9 for m in 'SPD' for w in (532,*wls))
mim={(z['mark'],int(z['wl_nm'])):float(z['k_model_ratio']) for z in read('mimic')}
rows=[]
for tag in ('common','dkp','dkm','hp','hm','relief_2','relief_-2','base_Y','mimic','tiltP','dnp','dp'):
 for w in wls:
    def ratio(m):
        if tag=='common':return {635:.60,780:1.875,850:1.875}[w]
        if tag=='mimic':return mim[m,w]
        if tag.startswith('relief'):return s[m,int(tag.split('_')[-1]),w]/s[m,0,w]
        return raw[tag,m,w]/raw['base',m,w]
    a,b,c=[ratio(m) for m in 'SPD']
    rows.append([tag,w,a,b,c,a/b,c/b])
with open(D/'contrasts.csv','w',encoding='utf8',newline='') as f:
    a=csv.writer(f);a.writerow('case,wl_nm,S_over_base,P_over_base,D_over_base,SP_double_ratio,DP_double_ratio'.split(','));a.writerows(rows)
def tidy(ax):
    ax.grid(axis='y',color='#dce7ec',linewidth=.7);ax.set_axisbelow(True)
    ax.tick_params(length=0,pad=5)
fig,axs=plt.subplots(1,3,figsize=(11.5,4.35))
for j,(ax,w,cl) in enumerate(zip(axs,wls,[orange,teal,blue])):
    tidy(ax)
    xx=[-2,-1,0,1,2]
    for m,color,fmt in zip('SPD',[orange,teal,blue],['o','s','^']):
        y=np.array([s[m,x,w]/s[m,0,w] for x in xx])
        ax.plot(xx,y,lw=2.4,color=color,marker=fmt,ms=6,label={'S':'S   BF Segment','P':'P   BF Polar','D':'D   斜向 Segment'}[m])
    ax.axhline(1,ls=(0,(3,3)),lw=1.2,color=grey)
    ax.set_title('C%d    %d nm'%(j+2,w),fontsize=14,loc='left',pad=10)
    ax.set_ylim(.35,2.1);ax.set_xticks(xx);ax.set_yticks([.5,1,1.5,2])
    if j==0:ax.set_ylabel('WQ / 平界面 WQ')
    if j==1:ax.set_xlabel('有符号的界面高差 r（nm）',labelpad=7)
    val=s['S',2,w]/s['S',0,w]
    ax.annotate('%+.1f%%'%((val-1)*100),xy=(2,val),xytext=(2.14,val+(.16 if j else -.18)),fontsize=11.5,color=orange,weight='bold',ha='right')
fig.legend(*axs[0].get_legend_handles_labels(),loc='upper center',ncol=3,frameon=False,bbox_to_anchor=(.53,1.00),columnspacing=3)
fig.subplots_adjust(left=.077,bottom=.19,right=.982,top=.747,wspace=.20);fig.savefig(D/'relief.png',dpi=185);plt.close(fig)
fig,axs=plt.subplots(1,2,figsize=(11.5,4.5))
for j,ax in enumerate(axs):
    tidy(ax);x=np.arange(3)
    for i,(tag,label,color) in enumerate(zip(('dkp','hp','relief_2'),('吸收层 k 全部 +0.12','底层刻深 +2 nm','上界面高差 +2 nm'),(blue,teal,orange))):
        y=[(row[5+j]-1)*100 for row in rows if row[0]==tag]
        xp=x+(i-1)*.24
        ax.bar(xp,y,.226,color=color,label=label,zorder=3)
        for pos,val in zip(xp,y):ax.text(pos,val+(2 if val>=0 else -2),f'{val:+.1f}',ha='center',va='bottom' if val>=0 else 'top',color=color,fontsize=10)
    ax.axhline(0,c=grey,lw=1)
    ax.set_xticks(x,['C2   635 nm','C3   780 nm','C4   850 nm']);ax.set_ylim(-64,82);ax.set_yticks([-50,-25,0,25,50,75]);ax.set_xlim(-.51,2.51)
    if not j:ax.set_ylabel('相对于平界面基准的变化（%）')
    ax.set_title(['S / P     BF Segment 与 BF Polar','D / P     斜向 Mark 与 BF Polar'][j],fontsize=13.4,loc='left',pad=11)
fig.legend(*axs[0].get_legend_handles_labels(),loc='upper center',ncol=3,frameon=False,bbox_to_anchor=(.53,1.0),columnspacing=2.4)
fig.subplots_adjust(left=.08,bottom=.119,right=.984,top=.74,wspace=.14);fig.savefig(D/'contrast.png',dpi=185);plt.close(fig)
