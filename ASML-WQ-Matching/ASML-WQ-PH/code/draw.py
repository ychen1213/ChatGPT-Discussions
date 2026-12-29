"""Original teaching diagrams and quantitative plots. Additional optional dependency: matplotlib."""
from ph import *
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt,font_manager as fm
from matplotlib.patches import FancyBboxPatch,Rectangle
from matplotlib.colors import LinearSegmentedColormap
D=Path(__file__).resolve().parents[1];out=D/'results';data=D/'data'
fn=Path('C:/Windows/Fonts/msyh.ttc')
if fn.exists():
    fm.fontManager.addfont(str(fn));mpl.rcParams['font.family']=fm.FontProperties(fname=str(fn)).get_name()
else:mpl.rcParams['font.family']=['Noto Sans CJK SC','DejaVu Sans']
ink='#13354b';grey='#476276';teal='#007768';red='#bc5017';blue='#345bab';pale='#e3f3ee';warm='#fff1df'
mpl.rcParams.update({'font.size':12,'text.color':ink,'axes.titleweight':'bold','axes.labelcolor':ink,'axes.spines.right':False,'axes.spines.top':False,'axes.spines.left':False,'axes.edgecolor':'#c1d3dc','xtick.color':grey,'ytick.color':grey,'axes.unicode_minus':False})
def tidy(ax,title=None):
    if title:ax.set_title(title,loc='left',pad=12)
    ax.grid(axis='y',color='#dee7ea');ax.set_axisbelow(True);ax.tick_params(length=0,pad=5)
def done(fig,name):
    fig.savefig(D/'fig'/(name+'.png'),dpi=188,bbox_inches='tight',pad_inches=.12,facecolor='white');plt.close(fig)
def scheme(name,title,rows,ends):
    fig,ax=plt.subplots(figsize=(11.4,3.95));ax.axis('off');ax.set(xlim=(0,12),ylim=(0,4.1))
    for k,row in enumerate(rows):
        color=teal if k==0 else red
        y=2.16-1.96*k
        ax.text(.04,y+1.36,title[k],fontsize=14,weight='bold',color=color)
        for j,word in enumerate(row):
            xx=.06+3.04*j
            ax.add_patch(FancyBboxPatch((xx,y+.26),2.65,.89,boxstyle='round,pad=.04,rounding_size=.09',facecolor=pale if not k else warm,linewidth=0))
            ax.text(xx+1.325,y+.70,word,ha='center',va='center',fontsize=12.8)
            if j<3:ax.annotate('',(xx+3.01,y+.71),(xx+2.69,y+.71),arrowprops={'arrowstyle':'->','lw':2,'color':color})
        ax.text(.07,y-.10,ends[k],fontsize=11.4,color=grey)
    done(fig,name)
scheme('roles',['(a)  图 4   已有对准位置数据','(b)  图 5   仅有仿真和工艺范围'],
[['各色位置减均值\nC2A','分解晶圆图\n保留主成分','匹配已有图形库\n保留候选机制','计算位置导数\n反估变化范围'],['列出可能的\n不对称参数','给定工艺范围\nΔp','逐照明条件算\n位置斜率 J','按范围和斜率\n决定浮动或固定']],['输出是可能影响对准位置的模式及范围。一个空间图样可以对应多种原因。','若改用 WQ，此流程只筛查影响强度的因素。还需要检验不同因素能否互相区分。'])
scheme('loop',['(a)  数据回路   为什么要改膜堆','(b)  选点回路   下一次真仿真算哪里'],
[['定义结构与参数\n含工艺波动','全波求解\n输出各通道响应','统一量测口径\n与晶圆结果比较','计算偏差\n明确可接受条件'],['积累输入和\n仿真得分','训练代理模型\n均值与不确定度','挑选新参数\n兼顾探索和改善','回到全波求解\n追加一条记录']],['校准目标来自测量。几何和材料有物理边界，候选可以包含多个结构共享的参数。','循环直到达到预算或收敛条件。用留出的晶圆和结构检查预测。'])
a=read(out/'ratios.csv');v=np.array([[float(r['Q_'+m]) for r in a] for m in 'SPD'])
fig,ax=plt.subplots(figsize=(10.8,3.6));tidy(ax)
for i,(m,c) in enumerate(zip(['S   BF Segment','P   BF Polar','D   斜向 Mark'],[red,teal,blue])):
    x=np.arange(3)+.22*(i-1);ax.bar(x,v[i],.206,color=c,label=m)
    for x0,y in zip(x,v[i]):ax.text(x0,y+.04,f'{y:.3f}',ha='center',color=c)
ax.set_xticks(np.arange(3),['C2     635 nm','C3     780 nm','C4     850 nm'])
ax.set_ylim(0,2);ax.axhline(1,c=grey,linestyle='--');ax.set_ylabel('合成量测 / 基准仿真');ax.legend(loc='lower center',bbox_to_anchor=(.5,.985),ncol=3,frameon=False)
done(fig,'q')
r=read(out/'sensitivity.csv')[:8]
x=np.arange(len(r));fig,ax=plt.subplots(figsize=(11.2,4));tidy(ax)
for i,(f,l,c) in enumerate([('raw_log100_rms','原始方向',blue),('contrast_log100_rms','消除共同倍率后',red)]):
    y=[float(v[f]) for v in r]
    ax.bar(x+(i-.5)*.39,y,.36,label=l,color=c)
    for xx,yy in zip(x+(i-.5)*.39,y):ax.text(xx,yy+.57,'%.2f'%yy if yy<1.5 else '%.1f'%yy,ha='center',fontsize=10.2,color=c)
ax.legend(ncol=2,frameon=False,loc='upper left');ax.set_ylim(0,43);ax.set_ylabel('均方根（100 × 对数变化）')
ax.set_xticks(x,['刻深\n2 nm','吸收层厚\n2 nm','胶厚\n2 nm','k 平移\n0.12','谱形 t\n0.10','吸收层 n\n0.12','胶 n\n0.05','界面高差\n2 nm'])
done(fig,'sensitivity')
a=read(out/'scores.csv');tr=read(out/'search.csv')
x=sorted({float(r['t']) for r in a});y=[2.,0.,-2.]
get=lambda r:(y.index(float(r['dd'])),x.index(float(r['t'])))
z=np.empty((3,len(x)))
for r in a:z[get(r)]=100*float(r['train_log_rms'])
cmap=LinearSegmentedColormap.from_list('sea',['#eff8f5','#afdfce','#4d9b9a','#16425b'])
fig,ax=plt.subplots(figsize=(11.5,4.15));ax.imshow(z,aspect='auto',cmap=cmap,vmin=0)
ax.set_xticks(range(len(x)),['%+.2f'%i if i else '0' for i in x]);ax.set_yticks([0,1,2],['+2','0','-2']);ax.set_xlabel('吸收谱形参数 t');ax.set_ylabel('厚度偏移（nm）');ax.tick_params(length=0,pad=8)
ax.set_title('每格为 100 × 训练对数 RMS     /     圆点编号为模拟选点次序',loc='left',fontsize=13,pad=12)
for i in range(3):
    for j in range(len(x)):ax.text(j,i+.08,f'{z[i,j]:.3f}',color='white' if z[i,j]>1.16 else ink,fontsize=14,ha='center',va='center',weight='bold')
for r in tr:
    i,j=get(r);ax.text(j-.32,i-.29,r['step'],ha='center',va='center',fontsize=9,color='white',bbox={'boxstyle':'circle,pad=.22','facecolor':red,'edgecolor':'none'})
ax.add_patch(Rectangle((x.index(.1)-.48,.52),.96,.96,fill=False,lw=2.4,ec=red))
done(fig,'grid')
fig,ax=plt.subplots(1,2,figsize=(11.4,3.55),gridspec_kw={'width_ratios':[1,1.18]})
tidy(ax[0],'(a)  已评估点的真实误差');tidy(ax[1],'(b)  同一 t 可以配不同倍率')
t=np.arange(1,len(tr)+1);e=[100*float(r['log_rms']) for r in tr]
ax[0].scatter(t,e,c=blue);ax[0].step(t,np.minimum.accumulate(e),where='post',c=teal,lw=2.6)
ax[0].set_ylabel('100 × 训练对数 RMS');ax[0].axvline(5.5,linestyle=':',color=grey);ax[0].set_xticks(t);ax[0].set_xlabel('选点轮次   /   前五点固定')
for i,cl in zip([2,3,4],[red,teal,blue]):
    arr=sorted((float(r['t']),float(r['G'+str(i)])) for r in a if not float(r['dd']))
    ax[1].plot(*zip(*arr),marker='o',lw=2.2,color=cl,label='G'+str(i))
ax[1].legend(frameon=False,ncol=3,loc='upper center',fontsize=10);ax[1].set_ylim(.18,2.26);ax[1].set_xlabel('t   /   固定厚度偏移 0 nm');ax[1].set_ylabel('共同倍率')
fig.tight_layout(w_pad=2);done(fig,'search')
p=read(out/'maps.csv')
fig,axs=plt.subplots(1,3,figsize=(11.7,3.45),gridspec_kw={'width_ratios':[1,1,1.45]})
for j in [0,1]:
    a=axs[j];u=[r for r in p if r['wafer']=='T01'];x,y,w=[np.array([float(r[k]) for r in u]) for k in ['x','y','PC'+str(j+1)]]
    a.set_aspect('equal');a.set(xlim=(-154,154),ylim=(-154,154));a.set_title(['(a)  T01    PC1','(b)  T01    PC2'][j],loc='left')
    a.add_patch(plt.Circle((0,0),146,fill=False,color='#c0d5db'));a.scatter(x,y,c=w,s=108,cmap='RdBu_r',vmin=-.18,vmax=.18)
    a.set_xticks([-100,0,100]);a.set_yticks([-100,0,100]);a.set_xlabel('x（mm）')
    if not j:a.set_ylabel('y（mm）')
    a.tick_params(length=0,labelsize=10)
ax=axs[2];tidy(ax,'(c)  各通道的载荷');v=matrix(read(out/'pca.csv'),False).reshape(-1,9)
for j,c in [(0,teal),(1,red)]:ax.bar(np.arange(9)+.38*(j-.5),v[j],.37,color=c,label='PC'+str(j+1))
ax.set_xticks(np.arange(9),fields,fontsize=10);ax.axhline(0,c=grey,lw=.8);ax.legend(frameon=False,ncol=2,fontsize=10,loc='upper right');ax.set_ylim(-.6,.85);fig.tight_layout();done(fig,'pca')
a=read(out/'alternatives_j.csv')
fig,axs=plt.subplots(1,2,figsize=(11.5,3.6));v=matrix(a,False).reshape(-1,9)
ax=axs[0];tidy(ax,'(a)  厚度与 k 的九通道方向')
for i,label,cl,sty,mk in [(1,'膜厚',blue,'-','o'),(4,'k 等比例',red,'--','x')]:
    ax.plot(v[i]/np.linalg.norm(v[i]),color=cl,linestyle=sty,linewidth=2,marker=mk,ms=7,label=label)
ax.set_xticks(np.arange(9),fields,fontsize=10);ax.set_ylabel('单位长度方向');ax.legend(frameon=False,ncol=2,loc='upper left',fontsize=10);ax.set_ylim(-.505,-.105)
ax=axs[1];tidy(ax,'(b)  留一类 Mark 的跨结构预测')
u=read(D/'spatial'/'by_wafer.csv')
for label,cl,sty,mark in [('h+d',blue,'-','o'),('h+s',red,'--','x')]:
    a=[float(r['held_log100']) for r in u if r['basis']==label and r['set']=='test']
    ax.plot(a,c=cl,ls=sty,marker=mark,lw=2,ms=7,label=label)
ax.set_ylabel('误差（100 × 对数 RMS）');ax.set_xticks(range(6),[f'V{q:02d}' for q in range(1,7)]);ax.legend(ncol=2,frameon=False,loc='upper right',fontsize=10);ax.set_ylim(.76,1.09)
fig.tight_layout(w_pad=2);done(fig,'ambiguity')
r=read(out/'paired_channels.csv');fig,ax=plt.subplots(figsize=(11.1,3.7));tidy(ax)
for a,k,name,cl,marker in [('base','mean_BA','模拟的增厚比值',ink,'o'),('base','B_A_28','默认谱',blue,'^'),('tiltP','B_A_28','正向谱',red,'x'),('tiltM','B_A_28','反向谱',teal,'s')]:
    y=[float(s[k]) for s in r if s['model']==a];ax.plot(y,marker=marker,ls='none',ms=10 if marker=='o' else 8,mew=2 if marker=='x' else 1.4,color=cl,mfc='none',label=name)
ax.legend(ncol=4,loc='lower center',bbox_to_anchor=(.5,1.),frameon=False)
ax.set_xticks(range(9),fields);ax.set_ylabel('WQ（厚）/ WQ（薄）')
for v in (2.5,5.5):ax.axvline(v,color='#a5bfc5',ls=':')
done(fig,'pair')
