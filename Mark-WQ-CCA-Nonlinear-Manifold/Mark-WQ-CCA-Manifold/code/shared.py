"""Cross-Mark CCA and prediction checks on disjoint wafers. NumPy only."""
from inline import *
from itertools import combinations

def cfit(X,Y):
    # Data have already been centered separately on each wafer.
    u,s,v=np.linalg.svd(X,full_matrices=False)
    a,b,w=np.linalg.svd(Y,full_matrices=False)
    if min(s[-1]/max(s[0],1e-30),b[-1]/max(b[0],1e-30))<1e-8:raise ValueError('Singular block, review reliable channels')
    l,r,m=np.linalg.svd(u.T@a,full_matrices=False)
    P=v.T@(l/s[:,None])*np.sqrt(len(X))
    Q=w.T@(m.T/b[:,None])*np.sqrt(len(X))
    sign=np.where(P[0]<0,-1.,1.)
    return P*sign,Q*sign,r

def corrs(X,Y):
    x=X-X.mean(0);y=Y-Y.mean(0)
    return (x.T@y)/np.outer(np.linalg.norm(x,axis=0),np.linalg.norm(y,axis=0))
def curvature(u,v,s,t,train_center,test_center):
    # Each view removes its own first score and quadratic term, fit on train only.
    def design(a,center):
        return np.column_stack([a[:,0],center(a[:,0]**2)])
    def pred(a,b,y):
        return design(b,test_center)@np.linalg.lstsq(design(a,train_center),y[:,1],rcond=None)[0]
    eu=s[:,1]-pred(u,s,u)
    ev=t[:,1]-pred(v,t,v)
    return [np.corrcoef(s[:,1],t[:,1])[0,1],1-energy(t[:,1]-pred(u,s,v))/energy(t[:,1]),
        1-energy(s[:,1]-pred(v,t,u))/energy(s[:,1]),np.corrcoef(eu,ev)[0,1],
        1-energy(eu)/energy(s[:,1]),1-energy(ev)/energy(t[:,1])]
def diffrange(x,y,groups,rng,n=2000):
    # Resample complete wafers with trained coefficients kept fixed.
    k=len(groups)
    wt=rng.multinomial(k,np.ones(k)/k,size=n)
    sumg=lambda a:wt@np.stack([a[g].sum(axis=0) for g in groups])
    return np.percentile(sumg(x*y)/np.sqrt(sumg(x*x)*sumg(y*y)),[2.5,97.5],axis=0)
def stable(x,y,groups,rng,N=1000):
    p,q,_=cfit(x,y);u=x@p[:,:2]
    out=[]
    for _ in range(N):
        ix=np.concatenate([groups[i] for i in rng.integers(len(groups),size=len(groups))])
        ph,qh,_=cfit(x[ix],y[ix])
        z=x@ph[:,:2]
        rot=abs(corrs(u,z))
        angles=np.linalg.svd(np.linalg.qr(u)[0].T@np.linalg.qr(z)[0],compute_uv=False)
        out.append([rot[0,0],rot[0,1],angles[-1]])
    out=np.array(out)
    return [np.mean(out[:,1]>out[:,0]),*np.percentile(out[:,0],[5,50,95]),np.percentile(out[:,2],5)]
def design(a,rank,quad,data):
    z=a[:,:rank]
    if not quad:return z
    g=np.column_stack([z[:,j]*z[:,k] for j in range(rank) for k in range(j,rank)])
    return np.column_stack((z,data.center(g)))
def regress(tr,te):
    # Each fold uses the two predictor Marks only to construct its low-D coordinates.
    preds={}
    for i in range(3):
        id0,id1=[k for k in range(3) if k!=i]
        a,b=[np.split(s.z,3,axis=1) for s in (tr,te)]
        x,y=a[id0],a[id1];xt,yt=b[id0],b[id1]
        X=np.hstack((x,y));V=np.hstack((xt,yt))
        p,q,_=cfit(x,y)
        scores=(x@p+y@q)/2
        val=(xt@p+yt@q)/2
        U=pc(X).T
        pairs={'cca':(scores,val),'pca':(X@U,V@U)}
        folds={'ols':(X,V),'zero':(np.zeros_like(X[:,:1]),np.zeros_like(V[:,:1]))}
        for method,(train,test) in pairs.items():
            for r in [1,2,min(3,tr.k)]:
                for flag in ([False,True] if r<3 else [False]):
                    folds[method+str(r)+('_curve' if flag else '')]=(design(train,r,flag,tr),design(test,r,flag,te))
        for tag,(x0,x1) in folds.items():
            coeff=np.linalg.lstsq(x0,a[i],rcond=None)[0]
            pred=preds.setdefault(tag,[[],[]])
            pred[0].append(x0@coeff)
            pred[1].append(x1@coeff)
    return {k:(np.hstack(a),np.hstack(b)) for k,(a,b) in preds.items()}
def report_errors(out,fname,ds,models):
    res=[]
    for m,v in models.items():
        for w,g in [('ALL',np.arange(len(ds.z))),*zip(ds.ws,ds.groups)]:
            e=(v-ds.z)[g]
            res.append([m,w,rms(e),*[rms(a) for a in np.hsplit(e,3)],100*(1-energy(e)/energy(ds.z[g]))])
    write(out/fname,'model wafer log100_RMS S P D energy_explained_pct',res)
def run(tr,te,out):
    rng=np.random.default_rng(7603)
    rows=[];trans=[];sizes=[];scores=[];axes=[];balance=[];by=[];summary=[]
    bends=[]
    for i,j in combinations(range(3),2):
        A,B='SPD'[i],'SPD'[j]
        k=A+B
        x,y=np.hsplit(tr.z,3)[i],np.hsplit(tr.z,3)[j]
        xt,yt=np.hsplit(te.z,3)[i],np.hsplit(te.z,3)[j]
        p,q,s=cfit(x,y);U,V=x@p,y@q
        u,v=xt@p,yt@q
        bends.append([k,*curvature(U,V,u,v,tr.center,te.center)])
        tst=np.diag(corrs(u,v))
        lo,hi=diffrange(u,v,te.groups,rng)
        sizes.append([k,*stable(x,y,tr.groups,rng)])
        # Within-wafer shuffle: maintain each mark's color structure, break site pairing.
        null=[]
        for _ in range(500):
            vy=v.copy()
            for g in te.groups:vy[g]=v[rng.permutation(g)]
            null.append(np.diag(corrs(u,vy)))
        ref=np.percentile(np.abs(null),95,axis=0)
        for n in range(len(s)):
            rows.append([k,n+1,s[n],tst[n],lo[n],hi[n],ref[n]])
            for m,X,vec,score in [(A,x,p,U),(B,y,q,V)]:
                for c,weight,loading in zip(tr.c,vec[:,n]/100,corrs(X,score)[:,n]):
                    axes.append([k,n+1,m,c,weight,loading])
        for w,g in zip(te.ws,te.groups):
            for n,rho in enumerate(np.diag(corrs(u[g],v[g]))):by.append([k,w,n+1,rho])
        for part,ds,x0,y0,u0,v0 in [('train',tr,x,y,U,V),('test',te,xt,yt,u,v)]:
            # Exact sum of the pairwise contributions to observed same-color covariance.
            xcoef=np.linalg.inv(p);ycoef=np.linalg.inv(q)
            C=u0.T@v0/len(u0)
            for n,c in enumerate(tr.c):
                cc=np.outer(xcoef[:,n],ycoef[:,n])*C/(x0[:,n].std()*y0[:,n].std())
                corr=corrs(x0,y0)[n,n]
                assert np.isclose(cc.sum(),corr)
                balance.append([k,part,c,corr,cc[0,0],cc[1,1],cc.sum()-cc[0,0]-cc[1,1]])
            for a,(w,f) in enumerate(ds.ids):
                scores.append([k,part,w,f,*u0[a],*v0[a]])
        print(k,'train',s.round(4),'test',tst.round(4),'stability',np.round(sizes[-1][1:],4))
    write(out/'correlations.csv','pair root train test test_boot_low test_boot_high shuffled_abs_p95',rows)
    write(out/'curvature.csv','pair rho2 R2_U1_to_V2 R2_V1_to_U2 residual_corr R2_U1_to_U2 R2_V1_to_V2',bends)
    write(out/'stability.csv','pair first_closer_to_second frac_corr_p05 frac_corr_median frac_corr_p95 plane_cos_p05',sizes)
    write(out/'weights.csv','pair root mark color weight_per_log100 structure_loading',axes)
    write(out/'components.csv','pair part color corr from_CC1 from_CC2 remainder',balance)
    write(out/'validation_wafer.csv','pair wafer root r',by)
    write(out/'scores.csv',['pair','part','wafer','site',*['U'+str(n+1) for n in range(tr.k)],*['V'+str(n+1) for n in range(tr.k)]],scores)
    forecasts=regress(tr,te)
    for s,x in enumerate([tr,te]):
        report_errors(out,['train_prediction.csv','test_prediction.csv'][s],x,{k:v[s] for k,v in forecasts.items()})
    # Estimate relationships of a held-out Mark using each of the two others separately.
    for i,j in [(i,j) for i in range(3) for j in range(3) if i!=j]:
        x,y=np.hsplit(tr.z,3)[i],np.hsplit(tr.z,3)[j]
        u,v=np.hsplit(te.z,3)[i],np.hsplit(te.z,3)[j]
        for n in range(1,tr.k+1):
            for sub in combinations(range(tr.k),n):
                K=np.linalg.lstsq(x[:,sub],y,rcond=None)[0]
                dv=u[:,sub]@K-v
                summary.append(['SPD'[i],'SPD'[j],''.join([tr.c[k] for k in sub]),rms(dv),100*(1-energy(dv)/energy(v))])
    write(out/'single_mark.csv','source target colors test_log100RMS test_energy_pct',summary)
    # Stress: common spatial spectral readout error in all Marks at the last retained color.
    for amp in (0,.01,.03,.05,.10):
        bb=[]
        for ds in [tr,te]:
            z=ds.z.copy();r=np.sum(ds.xy**2,axis=1);r=ds.center(r)
            if r.std()<1e-12:break
            z[:,ds.k-1::ds.k]+=amp*(r/r.std())[:,None]
            bb.append(np.hsplit(z,3))
        if len(bb)!=2:continue
        for i,j in combinations(range(3),2):
            p,q,r=cfit(bb[0][i],bb[0][j])
            y=np.diag(corrs(bb[1][i]@p,bb[1][j]@q))
            trans.extend([['SPD'[i]+'SPD'[j],amp,n+1,v] for n,v in enumerate(y)])
    write(out/'shared_drift.csv','pair added_radial_log_sigma root test_r',trans)

if __name__=='__main__':
    out=Path(sys.argv[2]);out.mkdir(exist_ok=False,parents=True)
    run(*readsets(Path(sys.argv[1])),out)
