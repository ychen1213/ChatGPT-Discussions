"""Offline PH diagnostic. Python 3.10+, NumPy. No external services.
python code/ph.py data new_output      # independent V wafers, hold out each mark, grid audit
python code/ph.py MYDATA next_run --next  # use plan.csv + completed nodes only
"""
from pathlib import Path
import argparse,csv,math
import numpy as np
fields=[m+str(c) for m in 'SPD' for c in (2,3,4)]
def save(path,head,rows):
    with path.open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f);w.writerow(head);w.writerows(rows)
def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def matrix(rows,positive=True):
    z=np.array([[float(r[k]) for k in fields] for r in rows]).reshape(-1,3,3)
    if not len(z) or not np.isfinite(z).all() or positive and z.min()<=0:raise ValueError('Require finite complete channels, positive WQ')
    return z
def sample(file):
    r=read(file);w=np.array([a['wafer'] for a in r])
    if len(set((a['wafer'],a['site']) for a in r if a['wafer'] and a['site']))!=len(r):raise ValueError('Missing ID or duplicate wafer and site')
    x=matrix(r);ids=sorted(set(w))
    # Equal weight per wafer. Average a wafer in intensity, combine wafers on a log scale.
    a=np.stack([np.log(x[w==u].mean(0)) for u in ids])
    z=np.log(x)
    for u in ids:z[w==u]-=z[w==u].mean(0)
    return r,ids,a,z.reshape(len(w),9)
def node_map(file):
    values={}
    for r in read(file):
        k=(float(r['t']),float(r['dd']));o=int(r['orth'])
        if o not in (0,1) or o in values.get(k,{}):raise ValueError('Bad or duplicated node')
        if not all(map(math.isfinite,k)):raise ValueError('Nonfinite coordinate')
        values.setdefault(k,{})[o]=matrix([r])[0]
    if not values or len({tuple(sorted(row)) for row in values.values()})!=1 or any(0 not in v for v in values.values()):
        raise ValueError('Give a nominal signal for each node and use consistent orthogonal settings')
    return values
def rms(e):return np.sqrt(np.mean(e*e,axis=(-2,-1)))
def peak(e):return 100*np.expm1(abs(e).max(axis=(-2,-1)))
def profile(y,node,qs,ms=(0,1,2),freeg=True):
    # Residual e = log(Y) - log(prediction); minimize training mean square in log units
    q=np.array(qs if 1 in node else [0.])
    L=np.log(node[0]+q[:,None,None]*(node.get(1,node[0])-node[0]))
    gap=y-L
    gain=gap[:,ms,:].mean(1) if freeg else np.zeros((len(q),3))
    err=gap-gain[:,None,:]
    loss=rms(err[:,ms,:])
    i=int(np.argmin(loss))
    return dict(loss=float(loss[i]),q=float(q[i]),lg=gain[i],pred=L[i]+gain[i],e=err[i])
def step(allnodes,prior,steps=10):
    # Only scored configurations are used to train this GP. Output loss in natural log units.
    if len(prior)==len(allnodes):return None,None,None,None
    for j in allnodes:
        if j not in prior and len(prior)<min(5,len(allnodes)):return j,None,None,None
    X=np.array(allnodes,dtype=float)
    X=(X-X.min(0))/np.maximum(np.ptp(X,axis=0),1e-10)
    sel=[allnodes.index(k) for k in prior]
    a=X[sel]
    def kernel(A,B):return np.exp(-.5*(((A[:,None]-B[None,:])/[.34,.60])**2).sum(2))
    K=kernel(a,a)+np.eye(len(a))*1.e-6
    cross=kernel(a,X);values=np.log(np.array(list(prior.values()))+1e-6)
    mu=values.mean()+cross.T@np.linalg.solve(K,values-values.mean())
    sigma=max(values.std(),.05)*np.sqrt(np.maximum(0,1-(cross*np.linalg.solve(K,cross)).sum(0)))
    beta=1.8-1.4*np.clip((len(a)-5)/max(1,steps-6),0,1)
    score=mu-beta*sigma;score[sel]=np.inf
    j=int(np.argmin(score))
    return allnodes[j],mu[j],sigma[j],beta
def search(keys,nodes,y,qs,budget):
    obs={};history=[]
    for i in range(min(len(keys),budget)):
        k,u,s,b=step(keys,obs,budget)
        fit=profile(y,nodes[k],qs)
        obs[k]=fit['loss'];history.append([i+1,*k,u,s,b,fit['q'],fit['loss'],min(obs.values())])
    return history
def assess(src,out,nq=121,qmax=.12,budget=10,ask=False,finish=False):
    if not 0<=qmax<=1 or nq<2 or budget<1:raise ValueError('Invalid q grid or budget')
    out.mkdir(parents=True,exist_ok=False)
    qs=np.linspace(0,qmax,nq)
    train,wafers,yt,z=sample(src/'train.csv');y=yt.mean(0)
    nodes=node_map(src/'nodes.csv')
    keys=[(float(r['t']),float(r['dd'])) for r in read(src/'plan.csv')]
    if len(set(keys))!=len(keys) or not set(nodes)<=set(keys) or not np.isfinite(np.array(keys)).all():raise ValueError('Duplicated or inconsistent plan')
    if (0,0) not in nodes:raise ValueError('Include reference (0,0)')
    profiles={k:profile(y,v,qs) for k,v in nodes.items()}
    save(out/'scores.csv',['t','dd','q','G2','G3','G4','train_log_rms','train_peak_pct'],[[*k,f['q'],*np.exp(f['lg']),f['loss'],peak(f['e'])] for k,f in sorted(profiles.items(), key=lambda v:v[1]['loss'])])
    if ask:
        k,u,s,b=step(keys,{j:profiles[j]['loss'] for j in keys if j in nodes},budget)
        if k is None:print('All candidates evaluated')
        else:
            save(out/'next.csv',['t','dd','mean_log_loss','std_log_loss','beta'],[[*k,u,s,b]])
            print('Next uncomputed trial:',k)
        return
    if finish:
        keys=[k for k in keys if k in nodes]
    if set(keys)!=set(nodes):raise ValueError('Need complete nodes, --next for acquisition or --finish to score evaluated nodes only.')
    base=nodes[0,0][0];d=y-np.log(base)
    save(out/'ratios.csv',['channel','Q_S','Q_P','Q_D','R_SP','R_DP','minimax_G','minimax_peak_pct'],[[2+i,*np.exp(v),np.exp(v[0]-v[1]),np.exp(v[2]-v[1]),np.exp(.5*(max(v)+min(v))),100*np.expm1(.5*np.ptp(v))] for i,v in enumerate(d.T)])
    if len(yt)>1:
        rng=np.random.default_rng(720);dr=[]
        for i in range(1500):
            gap=yt[rng.integers(len(yt),size=len(yt))].mean(0)-np.log(base)
            dr.append([*(gap[0]-gap[1]),*(gap[2]-gap[1])])
        save(out/'bootstrap_ratios.csv',['pair','channel','lo','median','hi'],[[tag,2+c,*np.exp(np.quantile(np.array(dr)[:,j*3+c],[.025,.5,.975]))] for j,tag in enumerate(('SP','DP')) for c in range(3)])
    hist=[] if finish else search(keys,nodes,y,qs,budget)
    if not finish:save(out/'search.csv',['step','t','dd','GP_mean_log_loss','GP_std_log_loss','beta','q','log_rms','best_so_far'],hist)
    bkey=min(profiles,key=lambda k:profiles[k]['loss'])
    hkey=bkey if finish else tuple(min(hist,key=lambda r:r[-2])[1:3])
    def pick(pool,allowq,allowg,ms=(0,1,2)):
        rec=[(k,profile(y,nodes[k],qs if allowq else [0],ms,allowg)) for k in pool]
        return min(rec,key=lambda o:o[1]['loss'])
    fixed=[(0,0)]
    frozen=[('nominal',*pick(fixed,False,False)),('G',*pick(fixed,False,True)),('tdG',*pick(keys,False,True)),('qG',*pick(fixed,True,True)),('tdq',*pick(keys,True,False)),('BO',hkey,profiles[hkey]),('grid',bkey,profiles[bkey])]
    if finish:frozen=frozen[:5]+[('best_evaluated',bkey,profiles[bkey])]
    for j,k in enumerate(('t_minus','t_plus')):
        target=[a for a in keys if a[1]==0 and ((a[0]<0) if j==0 else (a[0]>0))]
        if target:frozen.append((k,*pick(target,True,True)))
    # For each fold the omitted mark is excluded even in node selection.
    folds=[pick(keys,True,True,tuple(j for j in range(3) if j!=i)) for i in range(3)]
    save(out/'locked.csv',['model','t','dd','q','G2','G3','G4',*fields],[[tag,*k,f['q'],*np.exp(f['lg']),*np.exp(f['pred']).ravel()] for tag,k,f in frozen])
    print('Nominal ratios',np.exp(d).round(4));print('Best evaluated node',bkey) if finish else print('Search best',hkey,'grid best',bkey)
    # Training PCA. Save both scores in wafer coordinates and loadings over Mark/color.
    U,sv,vt=np.linalg.svd(z,full_matrices=False)
    save(out/'pca.csv',['component','share',*fields],[[j+1,s*s/max(1e-25,sv@sv),*vt[j]] for j,s in enumerate(sv)])
    save(out/'maps.csv',['wafer','site','x','y',*['PC'+str(j+1) for j in range(len(sv))]],[[r['wafer'],r['site'],r.get('x',''),r.get('y',''),*v] for r,v in zip(train,U*sv)])
    if not (src/'test.csv').exists():print('No wafer holdout supplied');return
    _,vnames,yv,zv=sample(src/'test.csv')
    if set(vnames)&set(wafers):raise ValueError('Train and test share wafer IDs')
    v=yv.mean(0)
    save(out/'models.csv',['model','t','dd','q','G2','G3','G4','train_log_rms','train_peak_pct','test_log_rms','test_peak_pct','worst_wafer_peak_pct'],[[tag,*k,f['q'],*np.exp(f['lg']),f['loss'],peak(f['e']),rms(v-f['pred']),peak(v-f['pred']),peak(yv-f['pred']).max()] for tag,k,f in frozen])
    save(out/'test_by_wafer.csv',['model','wafer','log_rms','peak_pct',*fields],[[tag,u,rms(vec),peak(vec),*vec.ravel()] for tag,k,f in frozen for u,vec in zip(vnames,yv-f['pred'])])
    save(out/'holdmark.csv',['held','t','dd','q','G2','G3','G4','training_log_rms','test_SorPorD_C2_pct','test_C3_pct','test_C4_pct','test_peak_pct'],[['SPD'[i],*k,f['q'],*np.exp(f['lg']),f['loss'],*100*np.expm1(f['pred'][i]-v[i]),peak((f['pred']-v)[i:i+1,:])] for i,(k,f) in enumerate(folds)])
    save(out/'sitePC_transfer.csv',['first_n','train_energy','test_energy'],[[i,(sv[:i]@sv[:i])/max(1e-25,sv@sv),np.linalg.norm(zv@vt[:i].T)**2/max(1e-25,np.linalg.norm(zv)**2)] for i in range(1,len(vt)+1)])
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('data',type=Path);ap.add_argument('out',type=Path);grp=ap.add_mutually_exclusive_group();grp.add_argument('--next',action='store_true');grp.add_argument('--finish',action='store_true');ap.add_argument('--qmax',type=float,default=.12);ap.add_argument('--nq',type=int,default=121);ap.add_argument('--budget',type=int,default=10)
    a=ap.parse_args();assess(a.data,a.out,a.nq,a.qmax,a.budget,a.next,a.finish)
