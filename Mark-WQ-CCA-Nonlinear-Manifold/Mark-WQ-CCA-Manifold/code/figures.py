"""Rebuild the four Chinese research figures from demo outputs."""
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib import font_manager as fm
from inline import *
font=next((f for f in ['Microsoft YaHei','Noto Sans CJK SC','PingFang SC','SimHei'] if f in {a.name for a in fm.fontManager.ttflist}),'sans-serif')
navy='#123249';teal='#087B71';sea='#2077AA';red='#C65935';gray='#486475';line='#DBE5E7'
mpl.rcParams.update({'font.family':font,'font.size':11,'axes.unicode_minus':False,'axes.spines.top':False,'axes.spines.right':False,
    'axes.edgecolor':line,'axes.labelcolor':gray,'text.color':navy,'xtick.color':gray,'ytick.color':gray,
    'axes.titlecolor':navy,'axes.titleweight':'bold','axes.titlelocation':'left','axes.titlesize':13,
    'axes.axisbelow':True,'axes.grid':True,'grid.color':'#E3ECEE','grid.linewidth':.85,'axes.labelpad':6})
D=Path(__file__).resolve().parents[1]
R=Path(sys.argv[1]) if len(sys.argv)>1 else D/'results'
F=Path(sys.argv[2]) if len(sys.argv)>2 else D/'fig'
F.mkdir(exist_ok=True,parents=True)
def fig(title,sub,n=2,h=5.5):
    f,ax=plt.subplots(1,n,figsize=(13,h))
    f.subplots_adjust(left=.073,right=.977,bottom=.242,top=.72,wspace=.31)
    f.text(.041,.904,title,fontsize=20,weight='bold')
    f.text(.041,.82,sub,fontsize=12,color=gray)
    return f,ax
def end(f,n,txt):
    f.text(.041,.047,txt,fontsize=10.8,color=gray)
    f.savefig(F/(n+'.png'),dpi=158,facecolor='white');plt.close(f)
def one():
    tr,te=readsets(D/'data')
    rows=[r for r in load(R/'cca/scores.csv') if r['part']=='test' and r['pair']=='SP']
    f,ax=fig('同一批 204 个位置，单色相关接近零，两个多色组合却高度同步','BF Segment 记为 S，BF Polar 记为 P。每个点来自一片验证晶圆上的同一位置。训练片决定权重。',3,5.45)
    f.subplots_adjust(wspace=.34,top=.69,left=.07,right=.982)
    for j,(x,y,lx,ly,tag,c) in enumerate([(te.z[:,0]*100,te.z[:,te.k]*100,'S2 的片内偏移','P2 的片内偏移','原始第二色',gray),
        (*arr(rows,['U1','V1']).T,'S 的第一组得分 U1','P 的第一组得分 V1','CCA 第一组',sea),
        (*arr(rows,['U2','V2']).T,'S 的第二组得分 U2','P 的第二组得分 V2','CCA 第二组',teal)]):
        a=ax[j];r=np.corrcoef(x,y)[0,1]
        a.set_title(tag+'     r = %.3f'%r,pad=11,color=c)
        a.scatter(x,y,s=23,edgecolor='white',linewidth=.35,color=c,alpha=.76)
        a.axhline(0,lw=.8,c=gray,alpha=.55);a.axvline(0,lw=.8,c=gray,alpha=.55)
        a.set(xlabel=lx,ylabel=ly)
    end(f,'shared','第二色的相关分解为  -0.462 + 0.473 - 0.007 ≈ 0.004。前两项来自两组得分，最后一项包含交叉项和第三组。')
def two():
    f,ax=fig('出现第二组强相关，也可能只改变了一个参数','横轴只用 S，纵轴只用 P。橙点是训练数据拟合的二次关系在新位置上的预测，蓝点是验证值。',2,5.9)
    f.subplots_adjust(left=.074,right=.97,wspace=.23,top=.69)
    for a,name,tag in zip(ax,['observed','one_factor'],['原有 6 片验证晶圆','只改变高度的直接仿真']):
        x,y,p=arr(load(R/('challenges/'+name+'_curve.csv')),['U1','V2','V2_from_U1']).T
        r2=1-energy(y-p)/energy(y)
        a.set_title(tag+'     验证 R² = %.3f'%r2,pad=11)
        a.scatter(x,y,s=28 if len(x)>100 else 47,color=sea,alpha=.64,edgecolor='white',linewidth=.4)
        a.scatter(x,p,s=18 if len(x)>100 else 37,color=red,marker='D',edgecolor='white',linewidth=.3)
        a.axhline(0,lw=.7,c=gray,zorder=0)
        a.set(xlabel='S 的第一组得分 U1',ylabel='P 的第二组得分 V2')
    end(f,'bend','右图画出第一次加噪试验的 36 个验证点。200 次试验的 R² 中位数见正文。所有颜色先按各自晶圆或扫描组去均值。')
def three():
    f,ax=fig('只看趋势，三个模型很接近。换成绝对均值，差异就显出来了','每轮遮住一种 Mark。只用另外两种选模型、估计各色共同倍率，最后在 6 片验证晶圆上计分。',2,5.7)
    f.subplots_adjust(left=.136,right=.958,wspace=.20,top=.69)
    data=load(R/'blind/summary.csv')
    tags=['CCA 联动','片内局部拟合','同色倍率一致']
    cols=[sea,gray,teal]
    for a,c,title,lim in zip(ax,['held_wave','held_mean'],['第三种 Mark 的片内变化','第三种 Mark 的绝对均值'],[1.19,6.22]):
        v=[float(next(r[c] for r in data if r['selection']==k)) for k in ('cca','local','mean')]
        y=np.arange(3)
        a.barh(y,v,height=.5,color=cols)
        a.set_yticks(y,labels=tags if a is ax[0] else ['']*3)
        a.set_title(title,pad=13);a.invert_yaxis()
        a.grid(False,axis='y');a.set_xlim(0,lim);a.set_xlabel('100 × 对数 RMS，越小越好')
        a.tick_params(axis='y',length=0,pad=11)
        for j,x in enumerate(v):a.text(x+.023*lim,j,'%.3f'%x,va='center',weight='bold',fontsize=12,color=cols[j])
    end(f,'absolute','两图的横轴范围不同。均值误差先对验证片取平均，再汇总 3 种 Mark 和 3 个颜色。这里没有使用公司数据。')
def four():
    f,ax=fig('曲率何时值得算，厚度与 k 何时可以分开','左图比较两个相同自由度的高度模型。右图对同一批带噪 WQ 分别拟合两张曲面，再预测第三种 Mark。',2,6.03)
    f.subplots_adjust(left=.094,right=.976,top=.69,bottom=.25,wspace=.27)
    a,b=ax
    rows=load(R/'challenges/bending.csv')
    data=arr(rows,['range_nm','normal_log100','S2','P2','S3'])
    for j,c,label in [(1,teal,'九通道 RMS'),(2,sea,'S2'),(3,red,'P2'),(4,'#8272AC','S3')]:
        a.plot(data[:,0],data[:,j],color=c,label=label,lw=2,marker='o',ms=4.5)
    a.set(xlabel='围绕工作点均匀扫描的高度半宽 (nm)',ylabel='偏离切线的幅度 (100 × 对数 RMS)')
    a.legend(ncols=2,fontsize=9,loc='upper left',handlelength=1.4);a.set_title('高度扫描越宽，偏离切线越明显',pad=11)
    a.set_xticks(range(1,7))
    rows=load(R/'extension/paired.csv')
    one,two=[arr([r for r in rows if r['source']==s],['hs8_minus_hd']).ravel() for s in ('two','konly')]
    bins=np.linspace(min(one.min(),two.min()),max(one.max(),two.max()),27)
    for y,c,label in [(two,sea,'设定为高度 + k'),(one,red,'设定为高度 + 厚度')]:
        b.hist(y,bins=bins,color=c,alpha=.75,label=label)
    b.axvline(0,color=navy,ls='--',lw=1.5);b.set_xlabel('k 曲面误差减去厚度曲面误差')
    b.set_ylabel('试验次数');b.set_title('负值支持 k，正值支持厚度',pad=11)
    b.set_ylim(0,b.get_ylim()[1]*1.32);b.legend(loc='upper center',ncols=2,fontsize=9,handlelength=1.2)
    end(f,'resolve','右图每组 200 次，只重抽噪声，位置与模型固定。直方图的重叠反映此设计下分辨两类变化的难度。')
if __name__=='__main__':one();two();three();four()
