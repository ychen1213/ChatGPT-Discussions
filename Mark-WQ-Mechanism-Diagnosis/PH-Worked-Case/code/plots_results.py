"""Summary plots. Execute after audit and the optional paired analysis."""
from figures import *
def inference():
    F=group(extract('fine.csv'));Z=cands();Y=obs(cal)[1]
    fig,axs=plt.subplots(1,3,figsize=(10,3.5))
    for i,a in enumerate(axs):
        x=F['base_Y'][:,i]/F['base'][:,i]-1;z=Y[:,i]/F['base'][:,i]
        for j,ls in ((1,'--'),(2,'-')):
            u=np.array([min(x)-.07*np.ptp(x),max(x)+.07*np.ptp(x)])
            a.plot(u,z[0]+(u-x[0])*(z[j]-z[0])/(x[j]-x[0]),ls,color=col[j],lw=1.8,label=['','S + P','S + D'][j])
        for h in range(3):
            a.scatter(x[h],z[h],s=74,c=col[h],zorder=3)
            a.annotate(marks[h],(x[h],z[h]),xytext=(-7 if x[h]==max(x) else 5,7),textcoords='offset points',fontsize=11)
        a.set_title('C'+str(i+2));a.margins(y=.3);a.set_xlabel('正交 / 原轴 − 1');padded(a)
    axs[0].set_ylabel('量测 / 原轴');axs[1].legend(fontsize=9,loc='lower right')
    finish('lines')
    fig,(a,b)=plt.subplots(1,2,figsize=(10,3.45))
    for i,f in enumerate('ABC'):
        vals=[score(Y,Z[f+str(j).zfill(2)]) for j in range(13)]
        a.plot(range(13),[max(v[1]) for v in vals],'-o',ms=4,label=f,color=colf[i])
        b.plot(range(13),[v[2] for v in vals],'-o',ms=4,label=f,color=colf[i])
    for t,title in [(a,'每个波长允许共同倍率'),(b,'直接与量测比较')]:
        t.axhline(5,c=gray,ls='--',lw=1.4);t.set_title(title);padded(t);t.set_xlabel('正交功率占比 / %');t.set_ylabel('最差误差 / %');t.legend(ncol=3,fontsize=10,loc='upper right');t.set_ylim(bottom=0)
    b.set_ylim(top=155)
    finish('grid')
    fig,(a,b)=plt.subplots(1,2,figsize=(10,3.65))
    h=load(res/'height_scan.csv',['height_shift','maxE',*cols])
    a.plot(h[:,0],h[:,1],'-o',c=blue);a.axhline(5,c=red,ls='--',lw=1.5);a.set(xlabel='共同刻深偏移 / nm',ylabel='最差 E / %',ylim=(0,h[:,1].max()*1.1));a.set_title('只改共同刻深，倍率放开');padded(a)
    yy=np.log(Y/Z['base']);z=100*(yy-yy.mean(0))
    for j,m in enumerate(marks):
        b.plot(h[:,0],h[:,2+j*3+1],'-o',color=col[j],label=m,ms=4)
        b.axhline(z[j,1],color=col[j],ls='--',lw=1.3)
    b.set_title('C3    曲线与同色目标虚线');b.set(xlabel='共同刻深偏移 / nm',ylabel='去共同项 / 对数点');b.legend(ncol=3,fontsize=10);padded(b)
    finish('height')
    fig,ax=plt.subplots(figsize=(10,3.9))
    keys=['base','hp','hm','h_spread','dkp','tiltP','dnp','pp','prnp','te80','A06','B06']
    scores=np.array([score(Y,Z[k])[-1] for k in keys]);e=np.array([max(score(Y,Z[k])[1]) for k in keys])
    x=np.arange(len(keys));ax.bar(x-.19,scores,width=.38,color='#93afc1',label='直接误差');ax.bar(x+.19,e,width=.38,color=teal,label='允许共同倍率后的最差 E')
    ax.set_xticks(x,keys,rotation=20);ax.set_ylabel('最大乘性误差 / %');padded(ax);ax.axhline(5,c=red,ls='--',lw=1.4);ax.legend(loc='upper right')
    finish('candidates')
    fig,(a,b)=plt.subplots(1,2,figsize=(10,3.35))
    v=read(val/'direct.csv')
    for j,k in enumerate(['G_only','lock_A06','lock_B06','lock_C06']):
        t=next(y for y in v if y['model']==k)
        a.plot(range(1,7),[float(t['V%02d'%i]) for i in range(1,7)],'-o',ms=4,label=k,c=[gray,*colf][j])
    a.axhline(5,ls='--',color=red,lw=1.3);a.set(xlabel='验证晶圆 V 编号',ylabel='冻结预测误差 / %',xticks=range(1,7));a.legend(fontsize=10,ncol=2,loc='center');padded(a);a.set_title('每片均值的最差信号')
    v=load(res/'stress.csv',['V_with_fixed_G','V_noG'])
    for j,k in enumerate('ABC'):
        b.plot([0,1],v[j*2:j*2+2,0],'-o',color=colf[j],label=k)
    b.plot([0,1],v[2:4,1],':s',color=gray,label='B 无倍率')
    b.set(xticks=[0,1],xticklabels=['28 / 6','32 / 7'],ylabel='整组冻结预测误差 / %',xlabel='截断阶 M / N',xlim=(-.1,1.15),ylim=(0,8));b.axhline(5,ls='--',color=red,lw=1.3);b.set_title('只改数值设置');b.legend(ncol=4,fontsize=9);padded(b)
    finish('validation')
def space():
    fig,ax=plt.subplots(figsize=(10,2.75))
    J=np.array([[float(r[k]) for k in cols] for r in read(res/'derivatives.csv') if r['model']=='B_dhp'])
    heat(ax,J,['吸收层 d','刻深 h','PR 厚度'],cols)
    ax.set_title('B06    参数增加 1 nm 时的局部响应  /  对数点每纳米')
    finish('jacobian')
    fig,ax=plt.subplots(figsize=(10,4))
    r=read(val/'spatial.csv'); ks=['B_d','B_h','B_p','B_dh','B_dhp','A_dh','A_dhp','nom_dhp'];labels=['C2','C3','C4','S','P','D']
    vals=lambda k,f: [float(next(v for v in r if v['hold']==l and v['model']==k)[f]) for l in labels]
    matrix=np.stack([vals(k,'rmse') for k in ks]+[vals('B_d','baseline')])
    heat(ax,matrix,ks+['只猜均值'],labels,'.3f',0,4.6);ax.set_title('V 组遮挡预测    每列遮住三个信号，数值越小越好  /  对数点')
    finish('predict')
    fig,axs=plt.subplots(1,3,figsize=(10,3.65));arr=read(val/'predicted.csv');xy=load(val/'sites.csv',['x','y'])[:34]
    sel=np.array([[float(r[s]) for s in ('z','pred','difference')] for r in arr if r['hold']=='C3' and r['wafer']=='V01' and r['signal']=='S3'])
    m=np.ceil(abs(sel).max())
    for j,ax in enumerate(axs):
        ax.add_patch(Circle((0,0),150,fc=soft,ec='#c7d3d6'));q=ax.scatter(*xy.T,c=sel[:,j],s=124,vmin=-m,vmax=m,cmap=cm)
        ax.set(xlim=(-155,155),ylim=(-155,155),aspect='equal',xticks=[-100,0,100],yticks=[-100,0,100],xlabel='X / mm')
        ax.set_title(['实测模拟值','遮住 C3 后的预测','实测减预测'][j],fontsize=13)
    axs[0].set_ylabel('Y / mm')
    fig.subplots_adjust(bottom=.24,wspace=.32);fig.colorbar(q,cax=fig.add_axes([.17,.065,.66,.037]),orientation='horizontal',label='S3 片内偏离 / 对数点')
    finish('maps',False)
    fig,axs=plt.subplots(1,3,figsize=(10,3.45))
    for j,m in enumerate(marks):
        v=np.array([[float(r[s]) for s in ('z','pred')] for r in arr if r['hold']=='C3' and r['signal']==m+'3'])
        b=np.ceil(abs(v).max());a=axs[j];a.plot([-b,b],[-b,b],ls='--',lw=1.3,color=gray);a.scatter(*v.T,s=14,c=col[j],alpha=.65)
        a.set_title(f'{m}3   RMSE = {np.sqrt((np.diff(v)**2).mean()):.2f}',fontsize=12);a.set_xlabel('合成量测 / 对数点')
    axs[0].set_ylabel('遮挡预测 / 对数点')
    finish('scatter')
    fig,ax=plt.subplots(figsize=(10,3.35))
    tab=read(key/'test.csv')
    ax.errorbar(np.arange(3)-.24,[float(r['Q_obs']) for r in tab[:3]],yerr=[float(r['half_t7']) for r in tab[:3]],fmt='ko',label='配对均值及区间',capsize=5)
    for j,k in enumerate('ABC'):
        ax.scatter(np.arange(3)+j*.16-.08,[float(r['Q_pred']) for r in tab[3*j:3*j+3]],marker=['s','o','^'][j],label=k+'06',s=74,color=colf[j])
    ax.set_xticks(range(3),list(marks));ax.set_ylabel('双差 Q / 对数点');ax.set_ylim(-46,-8);ax.legend(loc='upper right',ncol=4,fontsize=10);padded(ax)
    finish('split')
if __name__=='__main__':inference();space()
