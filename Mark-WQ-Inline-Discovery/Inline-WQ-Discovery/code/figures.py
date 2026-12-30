"""Optional figures for the included teaching data. Requires Matplotlib and a CJK font."""
from inline import *
import os
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
D=Path(__file__).resolve().parents[1]
R=D/'results'; F=D/'fig';F.mkdir(parents=True,exist_ok=True)
fonts={f.name for f in fm.fontManager.ttflist}
mpl.rcParams.update({'font.family':next((t for t in [os.environ.get('CJK_FONT','Microsoft YaHei'),'SimHei','Noto Sans CJK SC','PingFang SC'] if t in fonts),'DejaVu Sans'),
    'font.size':12,'text.color':'#19364a','axes.labelcolor':'#355066','xtick.color':'#355066','ytick.color':'#355066',
    'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#c7d6df','axes.unicode_minus':False,'axes.titlepad':14,'axes.titleweight':'bold','axes.titlesize':14})
ink='#18364a'; blue='#14619e';teal='#057567';orange='#bf501a'; grey='#65798a'
def head(title,sub):
    f,aa=plt.subplots(1,2,figsize=(12.5,5.75))
    f.subplots_adjust(left=.079,right=.969,bottom=.176,top=.725,wspace=.26)
    f.text(.04,.925,title,fontsize=19,weight='bold',va='center')
    f.text(.04,.848,sub,fontsize=12,color=grey)
    for ax in aa:ax.set_axisbelow(True);ax.grid(axis='y',color='#e0e8ec')
    return f,aa
def end(f,name,foot):
    f.text(.041,.025,foot,size=10.7,color=grey);f.savefig(F/(name+'.png'),dpi=150,facecolor='white');plt.close(f)
train,test=readsets(D/'data')
V=pc(train.z@train.D)[0]
j=load(R/'scan/candidates.csv')
u={r['side']:np.array([float(r[k]) for k in train.keys]) for r in j if r['case']=='t+10_n+0_q064'}
h=train.D@np.log(u['hp']/u['hm'])
h/=np.linalg.norm(h);V*=np.sign(h@V)
f,(l,r)=head('剔除同色共同变化后，剩下的方向像不像刻深？','合成 PH 数据   /   12 片训练确定方向，6 片验证   /   九通道取对数并在每片内分别中心化')
x=np.arange(9)
l.bar(x,V,color=blue,alpha=.77,label='差异部分 PC1')
l.scatter(x,h,c=orange,marker='D',s=40,label='刻深扫描方向',zorder=4)
l.axhline(0,color=ink,lw=.8);l.set_xticks(x,train.keys);l.tick_params(axis='x',labelsize=10)
l.set_ylim(-.59,.68);l.legend(frameon=False,ncol=2,loc='upper center',fontsize=10)
l.set_title('两个方向都归一到单位长度',loc='left')
l.set_ylabel('归一化通道权重')
for k in [2.5,5.5]:l.axvline(k,color='#b9c9d0',ls=':')
T=load(R/'response/point_coordinates.csv');T=[a for a in T if a['part']=='test']
c=arr(T,['A','A3','B','B4'])*100
r.scatter(*c[:,:2].T,alpha=.6,s=22,color=teal,edgecolors='none')
r.axhline(0,c=ink,alpha=.35,lw=.75);r.axvline(0,c=ink,alpha=.35,lw=.75)
r.set_xlabel('第二色相对变化 A2  (100 × 对数差)');r.set_ylabel('第三色相对变化 A3  (同单位)')
r.set_title('验证片上 S/P 的两色变化方向相反',loc='left')
r.text(.96,.87,'r = %.3f'%np.corrcoef(c[:,:2].T)[0,1],color=teal,ha='right',transform=r.transAxes,fontsize=14)
end(f,'contrast','S 为 BF Segment，P 为 BF Polar，D 为带斜向分段的普通 Mark。刻深使用 t = 0.10、q = 6.4% 的教学工作点。')
f,(l,r)=head('两个可观测的斜率，分别检验不同假设','实线为 RCWA 教学模型，横带为训练片按整片重抽样的 2.5% 至 97.5% 范围。两图均固定 Δn = 0。')
Q=load(R/'comparison/coefficients.csv')
boot=load(R/'response/range.csv')
for i,ax in enumerate([l,r]):
    k=['a3_A','b4_B'][i];color=[blue,teal][i]
    a=next(t for t in boot if t['coefficient']==k and t['part']=='train')
    ax.axhspan(float(a['p025']),float(a['p975']),color='#d4e1eb',alpha=.75)
    ax.axhline(float(a['estimate']),lw=1.35,ls='--',c=ink)
    for s in range(2):
        subset=[q for q in Q if float(q['dn'])==0 and (float(q['t'])==[0,.1][s] if i==0 else float(q['q'])==[0,.064][s])]
        xy=sorted((float(q[['q','t'][i]])*[100,1][i],float(q[k])) for q in subset)
        label=[['t = 0','t = 0.10'],['q = 0','q = 6.4%']][i][s]
        ax.plot(*zip(*xy),lw=1.8 if s else 3.7,c=color if s else orange,ls='--' if s==1 else '-',marker='o' if i==1 and s else None,label=label)
    ax.set_xlabel(['正交响应混合比例 q (%)','吸收光谱变化幅度 t'][i])
    ax.legend(frameon=False,fontsize=10,loc=['lower right','upper right'][i])
    ax.set_title(['指标 α    对光学混合更敏感','指标 β    对吸收光谱更敏感'][i],loc='left')
    ax.text(.03,[.90,.045][i],['训练估计  −0.947','训练估计  0.428'][i],c=ink,transform=ax.transAxes,fontsize=11,ha='left',bbox=dict(boxstyle='round,pad=.17',fc='white',ec='none',alpha=.9))
    if i:ax.set_xticks([-.15,-.10,-.05,0,.05,.1,.15])
end(f,'slopes','每个面板中的两条仿真曲线几乎重合。这里的分工来自当前教学结构和工作点，换膜堆后必须重新核对。')
f,(l,r)=head('验证与反例    什么能预测，什么会误导','左图轮流用两种 Mark 预测第三种的片内波动。右图仅在合成量测上加入第二色共用的空间图形。')
b=load(R/'scan/by_wafer.csv')
for tag,s,c0,m in [('t+0_n+0_q064','默认 k',orange,'s'),('t+10_n+0_q064','调整 k',teal,'o')]:
    v=[t for t in b if t['case']==tag]
    l.scatter(np.arange(6),[float(t['rms_log100']) for t in v],s=63,marker=m,color=c0,label=s,zorder=4)
for i in range(6):
    v=[float(t['rms_log100']) for t in b if t['case'] in ['t+0_n+0_q064','t+10_n+0_q064'] and t['wafer']=='V%02d'%(i+1)]
    l.plot([i,i],v,color='#a3b6c0',lw=2)
l.set_xticks(np.arange(6),['V%02d'%(i+1) for i in range(6)])
l.set_ylabel('预测误差 (100 × 对数 RMS)');l.set_ylim(.77,1.18);l.legend(frameon=False,fontsize=10,ncol=2,loc='upper right')
l.set_title('六片验证晶圆的误差均下降',loc='left')
v=load(R/'pairs/paired.csv')
for name,c0,tag,dx in [('single',blue,'逐片估计',-.11),('difference',orange,'跨片同位置相减',.11)]:
    z=[float(t['b4_B']) for t in v if t['part']=='train' and t['processing']==name]
    x=np.arange(3)+dx
    r.scatter(x,z,s=65,marker='o' if name=='single' else 'D',color=c0,label=tag,zorder=3)
    for a,b0 in zip(x,z):r.text(a,b0+(.014 if name=='single' else -.029),f'{b0:.3f}',ha='center',size=10,c=c0)
r.set_ylim(.185,.52);r.set_xlim(-.48,2.48);r.set_xticks(np.arange(3),['无干扰','固定径向图形','逐片反号'])
r.set_title('同位置相减只消除可重复的图形',loc='left');r.set_ylabel('指标 β');r.legend(frameon=False,ncol=2,loc='upper right',fontsize=10)
end(f,'test','左图两模型均固定 q = 6.4%。右图叠加的图形为约 2% 的对数 RMS。配对法的基准值和逐片法不同，应各自在组内比较。')
