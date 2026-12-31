from model import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
fonts={f.name for f in font_manager.fontManager.ttflist}
font=next((f for f in ['Microsoft YaHei','Noto Sans CJK SC','PingFang SC','SimHei'] if f in fonts),'sans-serif')
ink='#142F45';slate='#50677B';blue='#2369A2';green='#007B71';orange='#CB592B';light='#DFE9EB'
plt.rcParams.update({'font.family':font,'font.size':11,'axes.unicode_minus':False,'axes.edgecolor':light,'axes.axisbelow':True,
 'axes.grid':True,'grid.color':'#e2ebed','axes.spines.right':False,'axes.spines.top':False,'text.color':ink,'axes.labelcolor':slate,
 'xtick.color':slate,'ytick.color':slate,'axes.titleweight':'bold','axes.titlelocation':'left','axes.titlecolor':ink,'axes.titlepad':10})
def axes(title,sub,n=3,w=14,h=5.25):
    f,ax=plt.subplots(1,n,figsize=(w,h))
    f.subplots_adjust(left=.071,right=.978,wspace=.32,top=.69,bottom=.226)
    f.text(.036,.897,title,fontsize=19,weight='bold')
    f.text(.036,.812,sub,fontsize=11.7,color=slate)
    return f,ax
def saveplot(f,k,note):
    f.text(.036,.048,note,fontsize=10.5,color=slate)
    f.savefig(ROOT/'fig'/(k+'.png'),dpi=148,facecolor='white');plt.close(f)
def vals(rec,keys):return np.array([[float(r[c]) for c in keys.split()] for r in rec]).T
def sign():
    f,axs=axes('同样是斜率反号，排查顺序可以完全不同','横纵轴均已扣除 B 的最小二乘线性部分。蓝线是偏回归，橙色虚线是残差 Theil–Sen。散点颜色只表示生成组别。')
    pts=rows(OUT/'sign_samples.csv');tab=rows(OUT/'signs.csv')
    for a,name,caption in zip(axs,['control','leverage','fold'],['漏掉控制变量','少数高杠杆位置','一个变量沿曲线折返']):
        g,x,b,y=vals([r for r in pts if r['example']==name],'branch A B Y')
        x=x-b*(b@x)/(b@b);y=y-b*(b@y)/(b@b)
        v=next(t for t in tab if t['example']==name and t['group']=='all')
        p,q,t=[float(v[c]) for c in ('OLS','raw_TS','FWL_TS')]
        a.scatter(x,y,s=16,color=np.where(g==0,green,orange),alpha=.59,linewidths=0)
        a.set_title(caption)
        X=np.array([min(x),max(x)])
        a.plot(X,p*X,c=blue,lw=2)
        a.plot(X,t*X+np.median(y-t*x),c=orange,lw=2,ls='--')
        a.set_xlabel('OLS  %+.2f      残差 TS  %+.2f'%(p,t))
    saveplot(f,'sign','左图直接用原始两列时 TS 为 +1.03，统一控制 B 后反号消失。另两图统一口径后仍反号。三个例子均为构造数据。')
def drift():
    f,axs=axes('读数变化的三个来源','三组计算使用旧教学库的局部 RCWA 响应。每个小图只改变标题中指定的一类量。')
    a,b,c=axs
    h,al=vals(rows(OUT/'working_point.csv'),'h_nm alpha')
    a.plot(h,al,'o-',color=green,lw=2);a.set(xlabel='刻深中心偏移 (nm)',ylabel='α')
    a.set_title('①  改变工作点')
    k,y,z=vals(rows(OUT/'weak_excitation.csv'),'relative_h_sd observed_alpha true_alpha')
    b.plot(k,y,'o-',color=orange,lw=2,label='有固定噪声');b.plot(k,z,'o--',color=green,lw=1.6,label='无噪声')
    b.set(xlabel='刻深起伏标准差 / 初始值',ylabel='α');b.set_title('②  仅改变刻深起伏幅度');b.invert_xaxis();b.legend(loc='upper left',fontsize=9)
    for tag,v,col in [('two','两个方向',green),('q_3pp','增加短程共同光学场',blue)]:
        x,y=vals([r for r in rows(OUT/'scale.csv') if r['process']==tag and float(r['distance'])<=4],'distance alpha')
        c.plot(x,y,'o-',color=col,lw=2,label=v)
    c.legend(loc='upper right',fontsize=9);c.set_title('③  仅改变点对间隔')
    c.set(xlabel='点对距离（相对单位）',ylabel='α');c.set_ylim(-.956,-.805)
    saveplot(f,'drift','各图纵轴范围不同。中图固定真实工作点，右图固定所有物理响应和各来源的空间协方差函数。曲线不代表现场数据。')
def edge():
    f,axs=axes('635 nm 的三个转折并不重合','新算的三种教学结构。横轴为吸收层上下界面的共同峰谷差 u，吸收层平均厚度为 100 nm。')
    a,b,c=axs
    for M,col,mark in [('20',blue,'o'),('28',orange,'s'),('32',green,'D')]:
        tab=[r for r in rows(OUT/'edge_local.csv') if r['M']==M]
        x,log,raw,t,s=vals(tab,'u_nm dlogS635 dA635 det alpha')
        for ax,y in zip(axs,[log,raw,t*1000]):
            ax.plot(x,y,color=col,label={'20':'20 × 4','28':'28 × 6','32':'32 × 7'}[M],marker=mark,ms=5,lw=1.8)
    for j,(ax,title) in enumerate(zip(axs,['单色斜率过零','S 和 P 的斜率差过零','两个参考方向趋于共线'])):
        ax.set_title(title);ax.axhline(0,c=ink,lw=1,ls='--');ax.set_xlabel('界面峰谷差 u (nm)')
        ax.set_xlim(2.33,3.88);ax.set_xticks([2.4,2.8,3.2,3.6])
    a.set_ylabel('S635 对数斜率 (1/nm)')
    b.set_ylabel('A635 响应 (1/nm)');c.set_ylabel('1000 × det(RJ)')
    a.legend(fontsize=9,frameon=True,loc='upper left')
    saveplot(f,'edge','虚线标出零。前两处过零在 2.6 到 2.8 nm 附近。右图在 3.4 nm 左右过零，条件读数会剧烈变化。点为有限差分，线只供读图。')
if __name__=='__main__':drift();sign();edge()
