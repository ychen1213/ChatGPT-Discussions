"""Recreate the practicum charts from the teaching CSVs. Requires matplotlib, NumPy and a CJK font."""
from diagnose import *
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt,patches as pa, font_manager as fm
from matplotlib.collections import LineCollection
from matplotlib.colors import LinearSegmentedColormap
p=argparse.ArgumentParser()
p.add_argument('--out',type=Path,default=HERE/'charts')
p.add_argument('--results',type=Path,default=HERE/'results')
args=p.parse_args();dst=args.out;dst.mkdir(parents=True,exist_ok=True)
res=args.results
pal=['#057B71','#C05815','#3964A7','#803F73'];teal,amber,blue,plum=pal
ink='#142C41';gray='#688197'
for nm in ['msyh.ttc','msyhbd.ttc']:
    q=Path('C:/Windows/Fonts')/nm
    if q.exists():fm.fontManager.addfont(str(q))
family=next((s for s in ['Microsoft YaHei','Noto Sans CJK SC','PingFang SC','Source Han Sans SC','SimHei'] if any(z.name==s for z in fm.fontManager.ttflist)),'DejaVu Sans')
plt.rcParams.update({'font.family':family,'font.size':10.4,'axes.unicode_minus':False,'lines.linewidth':2,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#b4c6d2','axes.linewidth':.8,'axes.labelcolor':ink,'axes.titlecolor':ink,'xtick.color':ink,'ytick.color':ink,'text.color':ink,'axes.grid':True,'grid.color':'#DFE7ED','grid.linewidth':.6,'axes.axisbelow':True,'legend.frameon':False,'legend.fontsize':9.4,'axes.titlesize':11.3,'axes.titleweight':'bold','savefig.dpi':260,'xtick.labelsize':9.4,'ytick.labelsize':9.4})
def pair(lt,rt,h=3.28,ratio=(1,1),space=.38):
    fig,(a,b)=plt.subplots(1,2,figsize=(7.95,h),gridspec_kw=dict(width_ratios=ratio))
    fig.subplots_adjust(top=.86,left=.08,right=.978,bottom=.19,wspace=space)
    for i,ax,t in [('a',a,lt),('b',b,rt)]:ax.set_title('('+i+')   '+t,loc='left',pad=10)
    return a,b
def save(num):
    plt.savefig(dst/f'L{num}.png',bbox_inches='tight',pad_inches=.09,facecolor='white')
    plt.close()
def note(a,x,y,s,c=ink,sz=10.2,**kw):a.text(x,y,s,color=c,fontsize=sz,ha='center',va='center',**kw)
def canvas(a,w=10,h=10):a.set(xlim=(0,w),ylim=(0,h));a.axis('off')
def legend(a,y=-.23,cols=2):a.legend(loc='upper center',bbox_to_anchor=(.5,y),ncol=cols,columnspacing=1.05,handlelength=1.6,handletextpad=.5)
def bartext(a,labels,vals,clrs=pal,prec=1,delta=None):
    y=np.arange(len(vals))
    a.barh(y,vals,color=clrs,height=.52);a.set_yticks(y,labels);a.invert_yaxis()
    r=max(vals);a.set_xlim(0,r*1.35)
    for j,v in enumerate(vals):a.text(v+r*.04,j,f'{v:.{prec}f}',va='center',fontsize=9.55)
def mat(a,X,cols,idx,l=None,r=None,fmt='.1f',div=False,sz=9.6):
    if l is None:l=np.min(X)
    if r is None:r=np.max(X)
    cm=LinearSegmentedColormap.from_list('map',[amber,'#FBFAF7',blue] if div else ['#F0F6F6','#91C9C3','#064E5B'])
    a.grid(False)
    a.imshow(X,aspect='auto',vmin=l,vmax=r,cmap=cm)
    a.set_xticks(np.arange(len(cols)),cols);a.set_yticks(np.arange(len(idx)),idx)
    for i,row in enumerate(X):
        for j,x in enumerate(row):
            u=(float(x)-l)/(r-l)
            note(a,j,i,format(x,fmt),'white' if (u>.78 or div and u<.16) else ink,sz)
    a.tick_params(length=0)
    for sp in ['bottom','left']:a.spines[sp].set_visible(False)
def cols(rows,key):return np.array([float(x[key]) for x in rows])
def vec(rows,k):return cols(rows,k).reshape(3,4)
def hline(a,n=0):a.axhline(n,color=gray,lw=1.1,ls='--')
def lin(a,x,y,c,t,**kw):a.plot(x,y,color=c,marker='o',ms=4.3,label=t,**kw)
mean=load(res/'means.csv')
gm=vec(mean,'gm');ratio=gm/base
obs=load(res/'observations.csv')
pred=load(res/'holdD/predictions.csv')
rank=load(res/'holdD/ranking.csv')
model=load(res/'models.csv');met=load(res/'metrics.csv')
fit=f(284,1.23);gx=np.array([float(rank[0]['g_'+str(w)]) for w in W])
C=np.arange(4);Y=np.arange(3)
def wav(a):a.set_xticks(C,W);a.set_xlabel('波长 (nm)')
a,b=pair('P 的四色排序','校准批的量测 / 默认仿真',2.92,space=.32)
lin(a,C,base[0]*100,blue,'默认仿真');lin(a,C,gm[0]*100,amber,'合成量测');wav(a);a.set_ylabel('WQ (%)');a.legend(loc='upper left')
mat(b,ratio[:2],W,['P','S'],.4,1.6,'.3f',True,10.5);b.set_xlabel('波长 (nm)')
save(1)
coords=load(res/'pairs.csv')[:9]
def wafer(a,v=None):
    a.set_aspect('equal');a.set_xlim(-1.11,1.11);a.set_ylim(-1.11,1.11);a.axis('off')
    a.add_patch(pa.Circle((0,0),1,ec=gray,fc='#F3F8FB',lw=1.4))
    for i,w in enumerate(coords):
        x=float(w['center_x_R']);y=float(w['center_y_R'])
        c=blue if v is None else (teal if v[i]>0 else amber)
        a.add_patch(pa.Circle((x,y),.19,fc=c,ec='white'))
        note(a,x,y,w['pair'] if v is None else ('%+.1f'%v[i]),'white',8.75)
a,b=pair('每片选定九个配对区','放大 E01 中的三个位置',3.1,(1,1.28),.26)
wafer(a);canvas(b,14)
for x,t,c in zip([2,7,12],['P','S','D'],pal):
    b.plot(x,6,'o',color=c,ms=24)
    note(b,x,6,t,'white',11,fontweight='bold')
    for j,w in enumerate(W):note(b,x,3.85-j*.92,str(w),c,9.7)
    note(b,x,9,['0','60','120'][['P','S','D'].index(t)]+' μm',ink,10)
    b.plot([x,x],[7,8.3],c=gray,lw=1)
for x in [2,7]:b.annotate('',(x+5,7.6),(x,7.6),arrowprops=dict(arrowstyle='<->',color=gray))
save(2)
a,b=pair('八条无效读数的原因','最终保留的成组位置',3.1,(1.05,1),.32)
bartext(a,['低于下限','缺失','失败','饱和'],[3,3,1,1],prec=0);a.set_xlabel('读数条数')
b.bar(C,[17,18,18,17],color=[teal]*3+[blue],width=.58);b.bar(C,[1,0,0,1],bottom=[17,18,18,17],color='#DCC6AC',width=.58)
for i,n in enumerate([17,18,18,17]):note(b,i,n/2,str(n),'white',11)
b.set_xticks(C,['批 A','批 B','批 C','批 D']);b.set_ylim(0,19);b.set_ylabel('三联位置数');b.set_yticks([0,6,12,18])
save(3)
a,b=pair('同一点的三次 P 读数','合并同点重复标准差',3.06)
ys=cols(obs[:3],'wq')*1e5
a.scatter([1,2,3],ys,s=47,c=teal,zorder=4)
for j,x in enumerate(ys):note(a,j+1,x+(.026 if j!=2 else -.029),f'{x:.4f}',ink,9.4)
a.set_ylim(8.51,8.82);a.set_xlim(.55,3.45);a.set_xticks([1,2,3])
a.axhline(np.exp(np.log(ys).mean()),ls='--',color=amber,lw=1.6);a.set_xlabel('重复序号');a.set_ylabel('WQ × 100000')
mat(b,vec(mean,'pooled_log_sd')[:2]*100,W,['P','S'],0,1.4,'.2f');b.set_xlabel('波长 (nm)     数值为 100 × 对数标准差')
save(4)
a,b=pair('硅层内的平面边界','固定刻深的堆栈截面示意',3.44,(1.23,1),.28)
from matplotlib.collections import LineCollection
canvas(a,10,10)
for i,m in enumerate(MARK):
    dat=np.load(HERE/(m+'_geom.npz'))
    u,v=dat['cell'];idx=np.searchsorted(dat['z_edges_nm'],-115)-1
    l,r=dat['slice_offsets'][idx:idx+2];ids=np.where(dat['column_materials'][idx,:r-l]==1)[0]+l
    y=8.4-3.25*i
    for j in ids:
        edges=dat['edges_uv_nm'][slice(*dat['edge_offsets'][j:j+2])].copy()
        edges[:,:,0]=5.6+edges[:,:,0]/u*8.6;edges[:,:,1]=y+edges[:,:,1]/v*2.3
        a.add_collection(LineCollection(edges,colors=pal[i],linewidths=.9))
    a.add_patch(pa.Rectangle((1.3,y-1.15),8.6,2.3,fill=False,edgecolor=gray,lw=.65));note(a,.5,y,m,pal[i],12,fontweight='bold')
    dat.close()
canvas(b); 
for y,h,c,st,cl in [(0,4.9,ink,'Si', 'white'),(4.9,.86,'#C3D9E9','SiO$_2$     10 nm',ink),(5.76,2.26,teal,'n + ik       100 nm','white'),(8.02,1.85,'#F0D6BB','PR     70 nm',ink)]:
    b.add_patch(pa.Rectangle((0,y),10,h,facecolor=c));note(b,5,y+(.52 if y==0 else h/2),st,cl,10)
for x in [1.1,6.5]:b.add_patch(pa.Rectangle((x,1.16),2.4,3.74,fc='#DAEAF2'))
b.annotate('',(2.3,4.88),(2.3,1.12),arrowprops=dict(arrowstyle='<->',color=blue,lw=1.5))
note(b,5,3,'H','white',12);note(b,7.67,3,'填充',ink,9.4)
save(5)
a,b=pair('名义 H = 280 nm 的 WQ (%)','加阶后的基准相对变化 (%)',3.0,space=.29)
mat(a,100*base,W,list(MARK),0,1,'.4f',sz=9.1);mat(b,vec(load(res/'convergence.csv'),'drift_pct'),W,list(MARK),-13,13,'.2f',True,9.5)
for ax in a,b:ax.set_xlabel('波长 (nm)')
save(6)
hh=np.array([274,276,277,278,279,280,281,282,284,286,288,290])
a,b=pair('同一刻深下的 P 双色','同一颜色下的三种标记',3.24)
scans=np.array([f(h) for h in hh])/base
for i in range(2):lin(a,hh,scans[:,0,i],pal[i],str(W[i])+' nm')
for i,m in enumerate(MARK):lin(b,hh,scans[:,i,2],pal[i],m)
for ax in a,b:
    ax.set_xlabel('Si 刻深 H (nm)');ax.set_xticks([274,280,284,290]);ax.axvline(280,c=gray,lw=1,ls='--')
    ax.set_ylabel('WQ / 280 nm 的 WQ');legend(ax,-.25,3)
save(7)
a,b=pair('P 的响应 (%)','S 的响应 (%)',3.84,(1,1),.30)
for ax,i in zip((a,b),[0,1]):
    mat(ax,change[:,i,:],W,['H','k','d','n','PR','角度'],-28,28,'+.1f',True,9.6)
    ax.set_xlabel('波长 (nm)')
save(8)
efolder=HERE.parent/'evidence'/'polar'
vv=[x for x in load(efolder/'aligned.csv') if x['case']=='cap_k']
def curve(rows,key):return cols(rows,key).reshape(13,4)
s=curve(vv,'base');t=curve(vv,'perturbed');step=curve(vv,'fitted_shift');amp=curve(vv,'fitted_scale')
th=curve([x for x in load(efolder/'absorption.csv') if x['dataset']=='verify_d'],'WQ_d102_23')
a,b=pair('P 的 635 nm 曲线','全部 52 点的归一化 RMS',3.24,(1,.91),.36)
xx=np.arange(250,311,5)
for v,c,l,ls in [(s,gray,'基准',':'),(t,blue,'k 增加','-'),(step,teal,'平移后','--'),(th,amber,'d 替代','--')]:
    a.plot(xx,100*v[:,1],color=c,lw=2 if v is not th else 1.5,label=l,ls=ls)
a.set_xticks([250,270,290,310]);a.set_xlabel('Si 刻深 H (nm)');a.set_ylabel('WQ (%)');legend(a,-.23,2)
err=[np.sqrt(np.mean(((v-t)/np.sqrt(np.mean(s*s,axis=0)))**2))*100 for v in [s,step,th,amp]]
bartext(b,['原差异','平移 H','改变 d','每色缩放'],err,[gray,teal,amber,blue],3);b.set_xlabel('归一化 RMS (%)')
save(9)
a,b=pair('训练集 P 和 S 的偏差','单独用高度检验 P / S',3.23,(1,1.2),.42)
mrat=gm[0]/gm[1]
def ps(v):return v[0]/v[1]
for xval,ix,co,tx in [(-.17,0,blue,'P'),(.17,1,teal,'S')]:
    a.bar(C+xval,ratio[ix],color=co,width=.31,label=tx)
hline(a,1);a.set_ylabel('合成量测 / 名义仿真');wav(a);legend(a)
for i,w in enumerate(W):
    lin(b,hh,[100*np.log(ps(f(h))[i]/mrat[i]) for h in hh],pal[i],str(w))
hline(b);b.set_xticks([274,280,284,290]);b.set_xlabel('Si 刻深 H (nm)');b.set_ylabel('100 × 对数比值误差');legend(b,-.24,4)
save(10)
a,b=pair('去掉每色共同变化','保留下来的响应长度 (%)',3.34,(1,1.2),.43)
for z,row,txt,co in zip((-.18,.18),(logs[1],centered[1]),['原始','剩余'],[gray,teal]):a.bar(Y+z,100*row[:,0],width=.33,label=txt,color=co)
a.set_ylabel('100 × 对数变化');a.set_xticks(Y,list(MARK));a.set_xlabel('532 nm   只增大 k');hline(a);legend(a,-.23)
bartext(b,['H','k','d','n','PR','侧壁'],100*energy(centered)/energy(logs),[blue,amber,teal,plum,gray,blue],2)
b.set_xlabel('投影后长度 / 原长度 (%)')
save(11)
a,b=pair('P 和 S 各自给出的倍率','训练批 532 nm 的点间散布',3.35,(1,1),.41)
for i,m in enumerate('PS'):lin(a,C,gm[i]/fit[i],pal[i],m,linestyle='--' if i else '-')
a.scatter(C,gx,s=72,fc='none',edgecolors=ink,lw=1.3,label='共用',zorder=5)
wav(a);a.set_ylabel('量测 / 候选仿真');legend(a,-.22,3)
for i,m in enumerate('PS'):
    v=[x for x in pred if x['mark']==m and x['subset']=='cal' and x['wl']=='532']
    b.scatter(np.arange(1,len(v)+1),cols(v,'gm')/fit[i,0],c=pal[i],s=12,alpha=.77,label=m)
b.axhline(gx[0],color=ink,ls='--',lw=1.25);b.set_ylabel('单点倍率');b.set_xlabel('按批次与点位顺序排列');b.set_xticks([1,17,35,53])
legend(b,-.22)
save(12)
scores={x['candidate']:float(x['train_log_RMS']) for x in rank}
cube=np.array([[[scores[code(h,k,d)] for d in D] for k in K] for h in H])
a,b=pair('固定高度，取最小训练误差','固定 284 nm，查看 k 与 d',3.17,(.97,1.12),.35)
lin(a,H,100*cube.min(axis=(1,2)),blue,'最低分');a.set_xticks(H);a.set_xlabel('Si 刻深 H (nm)');a.set_ylabel('100 × 对数 RMS')
a.scatter([284],[cube.min()*100],s=74,c=amber,zorder=3)
mat(b,cube[3]*100,[f'{v:g}' for v in D],[f'{v:g}' for v in K],fmt='.3f',sz=8.7);b.tick_params(axis='x',labelsize=8.1);b.set_xlabel('吸收层 d (nm)');b.set_ylabel('k')
save(13)
a,b=pair('固定 k 后重新选择 H 和 d','自由度怎样改变约束强度',3.32,(1.1,1),.45)
for v,c,t,ls in [(cube[:,:,2].min(axis=0),amber,'固定 d','-'),(cube.min(axis=(0,2)),blue,'允许 d 变化','--')]:lin(a,K,100*v,c,t,ls=ls)
a.set_ylabel('100 × 最小对数 RMS');a.set_xlabel('候选 k');a.set_xticks([1.17,1.2,1.23]);legend(a,-.23)
for sel,c,t in [([0,1],blue,'P 与 S'),([0,1,2],teal,'P、S 与 D')]:
    A=flat(np.array([strip(x) for x in logs[:,sel]])).T
    z=np.linalg.svd(A,compute_uv=False)
    lin(b,np.arange(1,7),np.maximum(z,1e-5),c,t)
b.set_xticks(range(1,7));b.set_yscale('log');b.set_ylabel('响应矩阵奇异值');b.set_xlabel('从大到小的序号');b.set_ylim(5e-6,2);legend(b,-.23)
save(14)
a,b=pair('验证批留出的 D 逐点误差','同一批数据上的误差中位数',3.08,(1.05,.96),.43)
for i,w in enumerate(W):
    z=[x for x in pred if x['subset']=='test_held' and x['wl']==str(w)]
    a.scatter(np.arange(1,18),cols(z,'relative_error_pct'),c=pal[i],s=14,label=str(w))
a.set_xticks([1,5,9,13,17]);a.set_xlabel('验证批中的位置序号');a.set_ylabel('预测相对误差 (%)');hline(a);legend(a,-.23,4)
mv=[q for q in met if q['subset']=='test_held' and q['wl']=='all']
bartext(b,['库值','H','H 与 d','H 与 k'],cols(mv,'median_abs_pct')[:4],[gray,blue,teal,amber],3)
b.set_xlabel('绝对相对误差中位数 (%)')
save(15)
a,b=pair('改变训练标记，哪个 k 排第一','改变增益模型，哪个 k 排第一',3.12,(1,1),.35)
for ax,labs,kn in [(a,['留 P','留 S','留 D','全用'],['holdP','holdS','holdD','all']),(b,['固定','总倍率','每色'],['fixed','one','holdD'])]:
    z=[next(r for r in model if r['run']==key) for key in kn]
    vals=[int(q['winner'].split('_')[1][1:])/1000 for q in z]
    X=np.arange(len(z))
    ax.vlines(X,1.16,vals,color=pal[:len(z)],lw=2.4);ax.scatter(X,vals,c=pal[:len(z)],s=56)
    for i,v in enumerate(vals):note(ax,i,v+.008,f'{v:.3f}',ink,9.6)
    ax.set_ylim(1.16,1.25);ax.set_yticks([1.17,1.20,1.23]);ax.set_xticks(X,labs);ax.set_xlim(-.5,len(z)-.5)
    ax.set_ylabel('最佳网格 k');hline(ax,1.2)
save(16)
a,b=pair('强制采用最小误差','差距不足时保留多解',3.11,(1,1.15),.29)
inj=load(HERE/'injection.csv');al=['基准','H','k','d']
for ax,n,tag in [(a,4,'nearest'),(b,5,'with_abstention')]:
    z=[q for q in inj if q['rule']==tag and q['noise']=='0.01']
    mat(ax,np.array([[int(q[v]) for v in ['base','H','k','d','unclear'][:n]] for q in z]),(al+['未定'])[:n],al,0,200,'.0f',sz=10.4)
    ax.set_xlabel('算法判断');ax.set_ylabel('真实改变')
save(17)
a,b=pair('B 批 W1 的实际注入刻深','同片 P 的 532 nm 读数',3.50,(1,1),.28)
ht=[float(q['H_nm']) for q in load(res/'truth.csv') if q['lot']=='B' and q['wafer']=='W1' and q['mark']=='P' and q['wl']=='532']
z=[float(q['gm']) for q in pred if q['lot']=='B' and q['wafer']=='W1' and q['mark']=='P' and q['wl']=='532']
for ax,val,txt,fmt in [(a,ht,'H  (nm)','.2f'),(b,np.array(z)*100000,'WQ × 100000','.3f')]:
    ax.axis('off');ax.set_aspect('equal');ax.set_xlim(-1.14,1.14);ax.set_ylim(-1.17,1.09)
    ax.add_patch(pa.Circle((0,0),1,fc='#F0F4F7',ec=gray))
    for i,w in enumerate(coords):
        x=float(w['center_x_R']);y=float(w['center_y_R']);con=(val[i]-np.mean(val))/np.ptp(val)
        c=blue if con>.21 else (amber if con<-.21 else gray)
        ax.add_patch(pa.Rectangle((x-.225,y-.137),.45,.274,fc=c,ec='white',lw=.65));note(ax,x,y,format(val[i],fmt),'white',8.0)
    note(ax,0,-1.11,txt,ink,9.4)
save(18)
a,b=pair('加阶导致的 H 响应差','加阶导致的 k 响应差',3.08,(1,1),.29)
cc=load(res/'convergence.csv')
for ax,v,r in [(a,'H_change_pp',10),(b,'k_change_pp',.15)]:
    mat(ax,vec(cc,v),W,list(MARK),-r,r,'+.3f',True,8.85)
    ax.set_xlabel('波长 (nm)    表中数值为百分点')
save(19)
a,b=pair('每次拿到新数据后的顺序','判断一项改进是否值得保留',3.26,(1.05,1.04),.44)
canvas(a)
for i,(t,s) in enumerate([('配对','同批同片，同一通道定义'),('计算','先查加阶，再看响应'),('拟合','只用训练数据调参数'),('验证','新批次和留出设计')]):
    y=9.1-2.55*i
    a.plot(.65,y,'o',ms=15,c=pal[i]);note(a,.65,y,str(i+1),'white',9.7)
    a.text(1.6,y+.31,t,color=pal[i],fontsize=10.4,fontweight='bold',va='center')
    a.text(1.6,y-.55,s,fontsize=9.6,va='center')
    if i<3:a.plot([.65,.65],[y-.59,y-1.97],c='#b0becb',lw=1.6)
for j,(metric,lab,clr) in enumerate([('median_abs_pct','中位数',teal),('max_abs_pct','最坏点',amber)]):
    b.bar(Y+(j-.5)*.35,cols(mv[1:4],metric),width=.32,color=clr,label=lab)
b.set_xticks(Y,['H','H 与 d','H 与 k']);b.set_ylabel('绝对相对误差 (%)');b.set_ylim(0,2.6);legend(b,-.12)
save(20)

