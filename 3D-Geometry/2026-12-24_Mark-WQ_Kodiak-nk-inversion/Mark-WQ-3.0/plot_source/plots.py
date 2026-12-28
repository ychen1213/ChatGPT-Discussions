import sys
from pathlib import Path
sys.path.insert(0,str(Path('case')))
from study import *
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt,font_manager as fm,patches as pp
from matplotlib.colors import LinearSegmentedColormap,LogNorm
for f in ['msyh.ttc','msyhbd.ttc']:
    if Path('C:/Windows/Fonts/'+f).exists():fm.fontManager.addfont('C:/Windows/Fonts/'+f)
ink='#132f46';teal='#007768';amber='#c25b20';blue='#355da1';purple='#70537e';grey='#678090';red='#ac342d'
pal=[teal,amber,blue,purple]
plt.rcParams.update({'font.family':'Microsoft YaHei','font.size':11,'axes.unicode_minus':False,'lines.linewidth':2,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#bdccd2','axes.linewidth':.8,'axes.labelcolor':ink,'axes.titlecolor':ink,'xtick.color':ink,'ytick.color':ink,'text.color':ink,'axes.grid':True,'grid.color':'#DFE7ED','grid.linewidth':.55,'axes.axisbelow':True,'legend.frameon':False,'legend.fontsize':9.2,'axes.titlesize':11.4,'axes.titleweight':'bold','savefig.dpi':255,'xtick.labelsize':9.7,'ytick.labelsize':9.7})
def new(n=2,h=3.10,w=.36):
    fig,ax=plt.subplots(1,n,figsize=(8.15,h))
    fig.subplots_adjust(top=.86,left=.09,right=.965,bottom=.2,wspace=w)
    return ax
def name(ax,t):ax.set_title(t,loc='left',pad=10)
def savepic(f):plt.savefig('fig/'+f+'.png',bbox_inches='tight',pad_inches=.10);plt.close()
def mat(a,Z,idx,cols,fmt='.2f',lim=None,pos=False,sz=10.7):
    a.grid(False);mx=lim or abs(Z).max()
    cm=LinearSegmentedColormap.from_list('z',(['#fff','#006f66'] if pos else ['#355d93','#fafbfa','#b6511c']))
    a.imshow(Z,cmap=cm,aspect='auto',vmin=0 if pos else -mx,vmax=mx)
    for i,line in enumerate(Z):
        for j,v in enumerate(line):
            a.text(j,i,format(v,fmt),ha='center',va='center',color='white' if abs(v)>mx*.706 else ink,fontsize=sz)
    a.set_yticks(range(len(idx)),idx);a.set_xticks(range(len(cols)),cols);a.tick_params(length=0)
    for s in a.spines.values():s.set_visible(False)
def bar(ax,vs,labels,cols=pal,prec=2,limit=None,scale=1.24):
    ax.bar(range(len(vs)),vs,width=.54,color=cols)
    ax.set_xticks(range(len(vs)),labels)
    ax.set_ylim(0,limit or max(vs)*scale)
    for j,v in enumerate(vs):ax.text(j,v+(.063 if max(vs)<1.5 and max(vs)>1 else .024)*ax.get_ylim()[1],f'{v:.{prec}f}',ha='center',fontsize=9.4)
def wave(ax):
    ax.set_xticks(range(4),CW);ax.set_xlabel('波长 (nm)')
def three(ax,Z):
    for j,m in enumerate(M):ax.plot(range(4),Z[:,j],color=pal[j],marker=['o','s','^'][j],label=m)
    wave(ax)
def boxes(n,lines,cap,f):
    fig,ax=plt.subplots(figsize=(8.0,2.35));ax.set(xlim=(0,12),ylim=(0,4));ax.axis('off')
    for j,(top,txt) in enumerate(lines):
        w=12/n;l=j*w+.06;c=pal[j%4]
        ax.add_patch(pp.FancyBboxPatch((l,1.15),w-.4,2.66,boxstyle='round,pad=0.03,rounding_size=0.08',fc=c+'0E',ec=c+'A5',lw=1))
        ax.text(l+(w-.4)/2,3.29,top,ha='center',va='center',weight='bold',color=c,fontsize=11.5)
        ax.text(l+(w-.4)/2,2.12,txt,ha='center',va='center',linespacing=1.6,fontsize=10.2)
        if j<n-1:ax.annotate('',(l+w-.01,2.48),(l+w-.42,2.48),arrowprops=dict(arrowstyle='-|>',lw=1.2,color=grey))
    ax.text(5.9,.46,cap,fontsize=10.8,ha='center',va='center',color=ink)
    savepic(f)
boxes(3,[('输入各自的几何','同一吸收膜的 n、k 共享\nP、S、D 各自建模'),('消去每色共同倍率','取三项的对数并减均值\n每色保留两个独立对比'),('比较所有候选','找交点与弱约束区\n回原求解器复核')],'最后检查新几何或新批次。冻结参数与倍率，全程保留未排除的解。','path')
boxes(4,[('结构记录','截面方向、位置\n版图周期、线宽'),('仿真记录','层号、颜色、轴\n级次、截断阶数'),('量测记录','批片、点位、重复\n设备、配方、下限'),('分析记录','同组配对、留出\n版本与冻结时间')],'任何一项定义不一致，先纠正输入，再解释偏差。','chain')
boxes(3,[('校准组 A','H 取 280 nm\n只读这一组的三种标记'),('冻结','锁定四色 n、k 与倍率\n保存模型、选择规则'),('几何对照 B','已知 H 取 284 nm\n直接算出新的十二个读数')],'这是同一电磁模型的几何迁移试验。现场另外留整批晶圆做验证。','holdpath')
a,b,c,d=new(4,2.98,.29);t=np.linspace(.05,.95,300)
for i,ax in enumerate([a,b,c,d]):
    name(ax,['(a)   横切','(b)   近似平行','(c)   两个交点','(d)   窗内无解'][i])
    sets=[(.85-.70*t,.15+.7*t),(.79-.6*t,.80-.62*t),(.22+2.35*(t-.5)**2,t*0+.45),(.74+.16*t,.12+.33*t)]
    for y,col in zip(sets[i],[blue,amber]):
        ax.fill_between(t,y-.046,y+.046,alpha=.16,color=col);ax.plot(t,y,color=col,lw=1.8)
    ax.set(xlim=(0,1),ylim=(0,1),xticks=[],yticks=[],xlabel='n')
    if i==0:ax.set_ylabel('k')
    if i==0:ax.scatter([.5],[.5],s=28,c=ink,zorder=5)
    if i==2:ax.scatter([.5+u*np.sqrt(.23/2.35) for u in [-1,1]],[.45]*2,s=25,c=ink,zorder=5)
savepic('four')
a,b=new(2,2.98,.31)
for ax,eps,tit in [(a,0,'(a)   只有共同吸收变化'),(b,1,'(b)   增加与结构有关的响应')]:
    name(ax,tit);ks=np.linspace(.3,2.1,101)
    Z=-2*(ks[:,None]-1.2)*np.ones((1,3))+eps*np.sin((ks[:,None]-1.2)*np.array([2.2,-1.9,.7]))*.21
    for j,m in enumerate(M):ax.plot(ks,Z[:,j],c=pal[j],ls=['-','--',':'][j],label=m,lw=2.2)
    ax.set(xlabel='消光系数 k',ylim=(-2.12,2.12),xticks=[.3,.9,1.5,2.1]);ax.legend(loc='upper right')
a.set_ylabel('同一结构相对基准的对数变化')
savepic('common')
a,b=new(2,2.95,.42)
name(a,'(a)   固定 n 与 k 的粗网格');name(b,'(b)   单元内的两条等值线')
N=np.linspace(1.2,3,13);K=np.linspace(.3,2.1,13)
a.scatter(*np.meshgrid(N,K),c=teal,s=8);a.set_xticks(N[::3]);a.set_yticks(K[::3]);a.set(xlabel='n',ylabel='k')
a.add_patch(pp.Rectangle((1.95,.6),.15,.15,ec=amber,fc=amber+'36',lw=2))
t=np.linspace(0,1);b.plot(t,(.3+.28*t)/(1+.4*t),color=blue);b.plot(t,(.79-.69*t)/(1+.2*t),color=amber)
b.scatter([0,1,0,1],[0,0,1,1],s=48,c=teal);b.set(xlim=(-.08,1.08),ylim=(-.08,1.08),xticks=[0,.5,1],yticks=[0,.5,1],xlabel='单元内的 n 坐标 u',ylabel='k 坐标 v')
savepic('units')
folder=Path('case/results');raw=read('case/raw.csv')
A,B,Ah,Bh,Bd,A2,B2,T,Y=matrices(raw);L=np.log(Y/A);mu,ma,co,inter=split(L)
a,b=new(2,3.12,.27);name(a,'(a)   库值仿真');name(b,'(b)   合成 PH 量测')
for ax,X in [(a,A),(b,Y)]:
    three(ax,X);ax.set_yscale('log');ax.set_ylim(3e-5,.08);ax.legend(ncol=3,loc='lower right')
a.set_ylabel('WQ（小数，对数纵轴）')
savepic('first')
a,b=new(2,2.9,.21)
name(a,'(a)   合成读数 / 库值仿真');name(b,'(b)   同色扣均值，100 × 对数残差')
mat(a,np.exp(L.T),M,CW,'.3f',4.45,True);mat(b,center(L.T.T).T*100,M,CW,'+.2f',10)
for ax in [a,b]:ax.set_xlabel('波长 (nm)')
savepic('correction')
a,b=new(2,3.25,.32);name(a,'(a)   同色共同倍率');name(b,'(b)   扣除行列主效应后的交互项')
a.plot(range(4),np.exp(L.mean(1)),marker='o',color=teal,label='库值折算的倍率')
a.plot(range(4),gain,marker='s',color=amber,label='合成时注入的倍率')
a.legend(loc='center right');a.set_ylim(.55,4.15);a.set_ylabel('倍率');wave(a)
mat(b,inter.T*100,M,CW,'+.2f',13);b.set_xlabel('波长 (nm)，100 × 对数差')
savepic('decomp')
a,b=new(2,3.14,.38)
name(a,'(a)   同色对数比对照');name(b,'(b)   780 nm 的三种修正倍率')
for i,lab in enumerate(['P/S','D/S']):
    a.plot(range(4),100*ratios(L)[:,i],c=pal[i],marker='os'[i],label=lab)
a.axhline(0,color=grey,lw=1,ls='--');a.legend(loc='lower right',ncol=2);wave(a);a.set_ylabel('100 × ln(量测比 / 仿真比)')
bar(b,np.exp(L[2]),list(M),prec=3);[t.set_y(v-.62) or t.set_color('white') for t,v in zip(b.texts,np.exp(L[2]))];b.axhline(np.exp(L[2].mean()),ls='--',c=ink,lw=1.2);b.set_ylabel('倍率')
savepic('ratio')
a,b=new(2,3,.23)
name(a,'(a)   加阶后库值 WQ 的相对变化 (%)');name(b,'(b)   加阶后材料响应的漂移')
mat(a,100*(A2/A-1).T,M,CW,'+.2f',12.)
g=100*center(np.log(B2/A2)-np.log(B/A))
mat(b,g.T,M,CW,'+.2f',abs(g).max())
for ax in [a,b]:ax.set_xlabel('波长 (nm)')
savepic('accuracy')
a,b=new(2,3.15,.34)
name(a,'(a)   膜厚增加 2 nm 后');name(b,'(b)   硅刻深增加 4 nm 后')
for ax,Z in [(a,Bd),(b,Bh)]:
    mat(ax,100*(Z/B-1).T,M,CW,'+.2f',None);ax.set_xlabel('波长 (nm)')
savepic('geovary')
a,b=new(2,3.3,.38);name(a,'(a)   公共项占主导的例子');name(b,'(b)   只看保留的结构误差')
z=np.log(Bd/B)
for ax,var in [(a,100*rms(z)),(b,100*rms(center(z)))]:
    bar(ax,var,CW,prec=3);ax.set_xlabel('波长 (nm)');ax.set_ylabel('对数差 RMS × 100')
savepic('film')
a,b=new(2,3.25,.35)
name(a,'(a)   材料输入与默认值的差异');name(b,'(b)   最优倍率吸收了多少偏差')
for i,tag in enumerate(['n','k']):
    a.plot(range(4),T[:,i],marker='os'[i],color=pal[i],label='输入 '+tag)
    a.axhline([1.8,1.2][i],color=pal[i],lw=1.3,ls='--')
a.legend(ncol=2,loc='center right');a.set(ylim=(.46,2.54),ylabel='光学常数');wave(a)
b.plot(range(4),100*rms(L),marker='o',color=ink,label='库值绝对误差')
b.plot(range(4),100*rms(center(L)),marker='s',color=teal,label='扣除共同倍率')
b.legend(loc='center right');b.set_ylabel('对数残差 RMS × 100');wave(b)
savepic('truth')
a,b=new(2,3.20,.34);name(a,'(a)   用单波长作例子');name(b,'(b)   量测误差通过共用分母相关')
z=L[0];bar(a,z,list(M),prec=3,scale=1.4);a.axhline(z.mean(),color=ink,ls='--',lw=1.3);a.set_ylabel('532 nm 的 ln C')
w,V=np.linalg.eigh(np.array([[2.,1.],[1.,2.]]));t=np.linspace(0,2*np.pi,301)
for j,matr in enumerate([V@np.diag(w**.5),np.eye(2)*2**.5]):
    uv=matr@np.stack((np.cos(t),np.sin(t)))
    b.plot(*uv,color=[teal,amber][j],ls=['-','--'][j],label=['保留相关','忽略相关'][j])
b.set(xlim=(-2.8,2.8),ylim=(-1.96,2.25),xlabel='P/S 对数误差 ÷ σ',ylabel='D/S 对数误差 ÷ σ');b.legend(loc='upper left',fontsize=8.6,ncol=2)
savepic('cov')
