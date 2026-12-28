"""Rebuild the data plots from the delivered tables. Adjust CJK_FONT on non-Windows systems."""
from fit import *
import os,matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from matplotlib.patches import Rectangle,Circle,PathPatch,FancyBboxPatch
from matplotlib.path import Path as GPath
from matplotlib.colors import LinearSegmentedColormap,TwoSlopeNorm
fp=os.environ.get('CJK_FONT','C:/Windows/Fonts/msyh.ttc')
fm.fontManager.addfont(fp)
navy='#133a53';ink='#12344b';teal='#008679';gold='#d67b09';red='#c3493e';blue='#2966af';gray='#58707b';lite='#e2ebed';soft='#eff6f7'
col=[blue,teal,gold];colf=[blue,teal,red]
mpl.rcParams.update({'font.family':fm.FontProperties(fname=fp).get_name(),'font.size':12.5,'text.color':ink,'axes.labelcolor':ink,'xtick.color':gray,'ytick.color':gray,'axes.edgecolor':'#afc2ca','axes.spines.top':False,'axes.spines.right':False,'axes.titlesize':14,'axes.titleweight':'bold','axes.titlelocation':'left','axes.titlepad':12,'axes.unicode_minus':False,'legend.frameon':False,'axes.axisbelow':True,'lines.linewidth':2.3,'savefig.facecolor':'white'})
cm=LinearSegmentedColormap.from_list('div',[blue,'#f7fafb',red])
dest=D/'fig'
def finish(n,layout=True):
    if layout:plt.tight_layout(pad=.7)
    plt.savefig(dest/(n+'.png'),dpi=155,bbox_inches='tight',pad_inches=.13)
    plt.close()
def padded(ax):ax.grid(axis='y',color=lite)
def load(p,fields):return np.array([[float(row[f]) for f in fields] for row in read(p)])
def heat(ax,v,r,c,fmt='.2f',vmin=None,vmax=None,zero=0,fs=12):
    if vmin is None:vmin=-abs(v).max();vmax=-vmin
    norm=TwoSlopeNorm(zero,vmin,vmax) if vmin<zero<vmax else mpl.colors.Normalize(vmin,vmax)
    cmap=cm if vmin<zero<vmax else LinearSegmentedColormap.from_list('seq',['#f2f7f6',teal])
    ax.imshow(v,cmap=cmap,norm=norm,aspect='auto')
    ax.set_xticks(range(len(c)),c);ax.set_yticks(range(len(r)),r)
    for s in ax.spines.values():s.set_visible(False)
    ax.tick_params(length=0,pad=6)
    for (i,j),x in np.ndenumerate(v):
        rgb=cmap(norm(x))
        ax.text(j,i,format(x,fmt),ha='center',va='center',color='white' if np.mean(rgb[:3])<.59 else ink,fontsize=fs)
def geom():
    fig,axs=plt.subplots(3,1,figsize=(10,4.5))
    for ax,m,label in zip(axs,marks,['BF Segment','BF Polar','斜向 Segment']):
        a=np.load(cfg/(m+'-geometry.npz'));j=a['slice_offsets'][8]
        e=a['edges_uv_nm'][slice(*a['edge_offsets'][j:j+2])]
        pts=[];cd=[]
        for i,(u,v) in enumerate(e):
            if i==0 or np.linalg.norm(u-e[i-1,1])>1.e-5:
                pts.append(u);cd.append(GPath.MOVETO)
            pts.append(v);cd.append(GPath.LINETO)
        ax.set_facecolor('#dbecee');ax.add_patch(PathPatch(GPath(pts,cd),fc=navy,ec='none'))
        ax.autoscale();ax.margins(0);ax.set_title(f'{m}    {label}      /      z = {a["z_edges_nm"][8:10].mean():.0f} nm',fontsize=11.7,pad=4)
        ax.set_ylabel('v / nm',fontsize=10);ax.tick_params(labelsize=9.5,length=2)
    axs[2].set_xlabel('局部坐标 u / nm     ·     深色 Si，浅色 SiO2     ·     每行独立缩放',fontsize=11)
    finish('geometry')
    fig,ax=plt.subplots(figsize=(10,3.6));ax.set_xlim(0,10);ax.set_ylim(-.4,5.4);ax.axis('off')
    for y,h,c,l,t in [(0,.74,navy,'Si 衬底',''),(.74,1.65,'#cce6e8','SiO2 填平  +  Si 结构','h = 271 / 274 / 269 nm'),(2.39,.35,'#96d1d5','SiO2 覆盖层','10 nm'),(2.74,1.05,'#e0a250','高吸收替代膜 Trial100','d = 100 nm'),(3.79,.70,'#a1bfdf','光刻胶 PR','t = 70 nm')]:
        ax.add_patch(Rectangle((.2,y),5.4,h,fc=c));ax.text(5.88,y+.5*h,l,va='center',fontsize=12);ax.text(8.4,y+.5*h,t,va='center',fontsize=10.5,color=gray)
    for x in [.35,.72,1.09,1.46,2.98,3.35,3.72,4.09]:
        ax.add_patch(Rectangle((x,.7),.19,1.69,fc=navy))
    ax.annotate('入射',xy=(2.1,4.52),xytext=(2.1,5.18),ha='center',arrowprops={'arrowstyle':'-|>','color':teal},color=teal)
    ax.annotate('反射 +1 级',xy=(3.28,4.54),xytext=(4.5,5.18),arrowprops={'arrowstyle':'<-','color':red},color=red)
    ax.text(.2,-.35,'剖面示意  /  非 TEM 图，未按比例绘制',color=gray,fontsize=10)
    finish('stack')
def overview():
    F=extract('fine.csv');Y=obs(cal)[1];C=Y/F['base'][:,1:]
    fig,axs=plt.subplots(1,3,figsize=(10,3.5),sharey=True)
    for i,ax in enumerate(axs):
        ax.set_title(marks[i]+'    '+['BF Segment','BF Polar','斜向结构'][i])
        ax.plot([2,3,4],100*F['base'][i,1:],'o--',color=gray,label='默认 RCWA')
        ax.plot([2,3,4],100*Y[i],'o-',color=teal,label='合成 PH')
        ax.set_yscale('log');ax.set_xticks([2,3,4],['C2','C3','C4']);ax.set_ylim(.02,6.5);padded(ax)
        ax.set_yticks([.03,.1,.3,1,3],['0.03','0.1','0.3','1','3'])
    axs[0].set_ylabel('WQ / %  ·  对数轴');axs[0].legend(fontsize=10)
    finish('overview')
    fig,(a,b)=plt.subplots(1,2,figsize=(10,3.3),width_ratios=[.93,1.2])
    a.set_title('量测 / 默认仿真');heat(a,C,list(marks),['C2','C3','C4'],'.3f',.2,1.8,1,14)
    for i,m in enumerate(marks):
        b.scatter(np.arange(3)+(i-1)*.11,C[i],s=90,marker=['o','s','^'][i],color=col[i],label=m,zorder=3)
    gg=score(Y,F['base'][:,1:])[0]
    b.hlines(gg,np.arange(3)-.28,np.arange(3)+.28,colors=navy,lw=1.5,linestyles='--')
    b.set_title('各色三个倍率能否共用一条线');b.set_xticks(range(3),['C2','C3','C4']);b.set_ylim(.45,2.12);b.legend(ncol=3,loc='upper left',fontsize=10);b.set_ylabel('倍率');padded(b)
    finish('ratio')
    fig,(a,b)=plt.subplots(1,2,figsize=(10,3.65),width_ratios=[1,1.25])
    T=read(cal/'sites.csv')[:34];X=np.array([[float(r[k]) for k in ['x','y']] for r in T])
    a.add_patch(Circle((0,0),150,fc=soft,ec='#a4bdc4'))
    a.scatter(*X.T,c=teal,s=44)
    for i,r in enumerate(read(cal/'rejected.csv')[:3]):
        t=next(r0 for r0 in read(cal/'raw.csv') if r0['wafer']=='T01' and r0['field']==r['site'] and r0['mark']=='S')
        x,y=float(t['x_mm']),float(t['y_mm'])
        a.scatter(x,y,c=red,marker='x',s=70);a.text(x+10,y+4,r['site'],color=red,fontsize=9)
    a.scatter(*X[0],fc='none',ec=gold,lw=2,s=145);a.text(X[0,0]-46,128,'F01',fontsize=10)
    a.set(xlim=(-162,162),ylim=(-156,154),aspect='equal',xlabel='X / mm',ylabel='Y / mm');a.set_title('T01    37 个位置 → 34 组')
    b.set_title('F01    三种 Mark 的相对坐标');b.add_patch(Circle((0,0),.3,fc=soft,ec=teal,linestyle='--'))
    for i,(x,y) in enumerate([(0,0),(.16,-.12),(-.12,.15)]):
        b.scatter(x,y,c=col[i],s=110,zorder=4);b.text(x+.035,y+.012,marks[i],color=col[i])
    b.set(aspect='equal',xlim=(-.365,.365),ylim=(-.34,.34),xlabel='相对 X / mm',ylabel='相对 Y / mm')
    finish('pairing')
    fig,(a,b)=plt.subplots(1,2,figsize=(10,3.15),width_ratios=[1.27,1])
    cov=load(cal/'repeat_cov.csv',cols);sd=np.sqrt(np.diag(cov))
    a.bar(cols,sd,color=np.repeat(col,3));a.axhline(np.median(sd),color=navy,ls='--',lw=1.5)
    a.set_ylabel('单次标准差 / 对数点');a.set_title('72 对同点复测');padded(a)
    w=load(cal/'perwafer.csv',['E2','E3','E4'])
    for j in range(3):b.plot(np.arange(12)+1,w[:,j],'-o',color=col[j],label=f'C{j+2}',ms=4)
    b.axhline(5,ls='--',color=red,lw=1.5);b.legend(ncol=3,loc='center',fontsize=10);b.set_ylim(0,30)
    b.set_title('逐片计算共同倍率后的残差');b.set(xlabel='晶圆 T 编号',ylabel='E / %',xticks=[1,4,8,12]);padded(b)
    finish('rep')
if __name__=='__main__':geom();overview()

