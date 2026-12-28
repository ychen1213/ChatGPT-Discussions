from plots import *
from maps import panel
grid=read(folder/'grid.csv')
ST={}
for tag in ['obs','noise','fine','plus2']:
    C,n,k,X,o=parse(grid,read(folder/(tag+'.csv')))
    ST[tag]=(o,[analyse(int(c),n,k,U,V) for c,U,V in zip(C,X,o)])
logY,Z=ST['obs']
def plot4():
    fig,axes=plt.subplots(2,2,figsize=(8.15,5.95));fig.subplots_adjust(hspace=.63,wspace=.26,bottom=.17,top=.93)
    for i,ax in enumerate(axes.flat):
        s=Z[i][0]
        he=panel(ax,Z[i],logY[i],'('+('abcd'[i])+')   '+str(CW[i])+' nm     '+str(len(Z[i][1]))+' 个交点')
        ax.set_xticks([1.2,1.8,2.4,3]);ax.set_yticks([.3,.9,1.5,2.1]);ax.title.set_fontweight('bold')
    cax=fig.add_axes([.17,.044,.70,.023]);cb=fig.colorbar(he,cax=cax,orientation='horizontal',ticks=[.01,.1,1,10]);cb.set_ticklabels(['≤ 0.01','0.1','1','≥ 10']);cb.set_label('去倍率误差 E')
    savepic('fourreal')
plot4()
a,b=new(2,3.14,.28)
for ax,j,txt in [(a,2,'(a)   780 nm 的三个插值交点'),(b,3,'(b)   850 nm 的单个插值交点')]:
    panel(ax,Z[j],logY[j],txt,((1.5,3),(.5,1.05)) if j==2 else ((1.45,2.35),(.48,.85)),j==2)
    ax.set_xticks([1.5,1.8,2.1,2.4,2.7,3] if j==2 else [1.5,1.7,1.9,2.1,2.3])
savepic('zoom')
a,b=new(2,3.25,.41);name(a,'(a)   只改变一个光学常数');name(b,'(b)   局部方向的灵敏度')
for lab,col,ls,m in [('default_e',grey,'库值','s'),('n_only_e',amber,'只扫 n','o'),('k_only_e',teal,'只扫 k','^')]:
    a.plot(np.arange(4),[r[0][lab] for r in Z],c=col,label=ls,marker=m)
a.set_ylabel('去倍率误差 E');wave(a);a.legend(ncol=3,loc='upper left',columnspacing=1,handlelength=1.5);a.set_ylim(0,8)
for lab,col,ls,m in [('smax',blue,'最强方向','o'),('smin',amber,'最弱方向','s')]:
    b.plot(np.arange(4),[r[0][lab] for r in Z],c=col,label=ls,marker=m)
b.set_ylabel('未缩放奇异值');b.legend(ncol=1,loc='center right');wave(b);b.set_ylim(0,.25)
savepic('restricted')
a,b=new(2,3.14,.35)
name(a,'(a)   固定 n 后的最低误差');name(b,'(b)   筛选点在 n 轴上的覆盖范围')
for i,z in enumerate(Z):
    s,_,_,E,_,xx,yy,mask=z
    a.plot(xx,E.min(axis=1),color=pal[i],label=str(CW[i]))
    b.scatter(xx[mask.any(1)],np.ones(mask.any(1).sum())*i,s=10,c=pal[i],marker='|')
    for r in z[1]:b.scatter(r['n'],i,s=44,c='white',edgecolor=ink,zorder=5,linewidth=1.3)
a.axhline(.50,color=grey,ls='--',lw=1.35);a.legend(ncol=2,columnspacing=.8);a.set(xlabel='n',ylabel='最小 E',xlim=(1.2,3),ylim=(0,2.15))
b.set(yticks=range(4),yticklabels=CW,ylim=(3.5,-.5),xlim=(1.2,3),xlabel='n',ylabel='波长 (nm)');b.set_xticks([1.2,1.6,2.0,2.4,2.8,3.0])
savepic('profile')
a,b=new(2,3.21,.35)
for j,(ax,title) in enumerate([(a,'(a)   参考分支的 n'),(b,'(b)   参考分支的 k')]):
    name(ax,title);key='nk'[j]
    for zz,l,col,m in [('obs','原读数',teal,'o'),('noise','加微扰',amber,'s'),('plus2','厚度错 2 nm',blue,'^')]:
        ax.plot(range(4),[r[0][key] for r in ST[zz][1]],c=col,marker=m,label=l)
    wave(ax);ax.set_ylabel(key)
    if j==0:ax.legend(ncol=1,loc='upper right',fontsize=8.5,handlelength=1.6);ax.set_ylim(1.70,2.44)
savepic('stress')
a,b=new(2,3.29,.36)
for ax,i in [(a,0),(b,2)]:
    panel(ax,ST['fine'][1][i],ST['fine'][0][i],('(a)   ' if ax is a else '(b)   ')+str(CW[i])+' nm   ·   无插值交点')
    z=ST['fine'][1][i][0];ax.text(.04,.90,'最低 E = %.3f'%z['e100'],transform=ax.transAxes,color=red,bbox={'fc':'white','ec':'none','alpha':.86})
    ax.set(xlim=(1.17,3.03),ylim=(.26,2.11))
savepic('falseroot')
F=read('case/three/frozen.csv');r=read('case/scores/branches.csv')
a,b=new(2,3.22,.42);name(a,'(a)   原求解器校正三支解');name(b,'(b)   冻结后预测新几何')
for i,m in enumerate('ABC'):
    z=[q for q in F if q['branch']==m and q['step']!='4']
    a.semilogy(range(4),[float(q['res100']) for q in z],color=pal[i],marker='os^'[i],label=m)
    b.bar(np.arange(3)+(i-1)*.225,[float(r[i][s+'_error']) for s in M],.22,label=m,color=pal[i])
a.set(xticks=range(4),xlabel='校正次数',ylabel='去倍率误差 E（对数刻度）',ylim=(1e-8,.22));a.legend(loc='upper right',ncol=3,handlelength=1,columnspacing=.8)
b.set(xticks=range(3),xticklabels=list(M),xlabel='Mark',ylabel='有符号预测误差 (%)',ylim=(0,9.6));b.legend(loc='upper right',ncol=3,columnspacing=.8,handlelength=1)
for i,v in enumerate(r):b.text(1+(i-1)*.225,float(v['S_error'])+.2,format(float(v['S_error']),'.2f') if i else '<.01',ha='center',fontsize=8.8)
savepic('branches')
a,b=new(2,3.20,.28);name(a,'(a)   四色冻结预测的误差');name(b,'(b)   校准读数微扰后的新几何误差 (%)')
for j,(tag,lab,col) in enumerate([('obs','原始输入',teal),('noise','校准微扰',amber)]):
    z=np.array([float(q['error_pct']) for q in read(folder/'recheck.csv') if q['geometry']=='hold' and q['input']==tag]).reshape(4,3)
    a.plot(range(4),np.max(abs(z),axis=1),marker='os'[j],color=col,label=lab)
a.set_ylabel('每色最大绝对误差 (%)');wave(a);a.legend(loc='upper left',fontsize=8.6)
mat(b,z.T,M,CW,'+.3f',.8,sz=9.7);b.set_xlabel('波长 (nm)')
savepic('hold')
a,b=new(2,3.15,.4);name(a,'(a)   780 nm 的候选与倍率');name(b,'(b)   加入微扰前后')
for j,Z0 in enumerate([Z,ST['noise'][1]]):
    for i,p in enumerate(Z0[2][1]):
        if not j:
            a.scatter(p['n'],p['k'],s=95*p['G'],color=pal[i]);a.text(p['n'],p['k']+.024,'G = %.3f'%p['G'],ha='center',fontsize=9)
        b.scatter(p['n'],p['k'],s=55,c=[teal,amber][j],marker=['o','s'][j],label=None if i else ['原读数','微扰'][j])
for ax in (a,b):ax.set(xlim=(1.6,3.17),ylim=(.59,1),xlabel='n',ylabel='k')
b.legend(loc='upper left');savepic('pairs')
