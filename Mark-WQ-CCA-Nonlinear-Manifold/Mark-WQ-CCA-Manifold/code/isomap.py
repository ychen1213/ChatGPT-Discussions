"""Isomap built on two visible Marks only. Neighbors are chosen by whole-wafer inner CV.
NumPy dense implementation for moderate sized training sets; no graph over test points.
"""
from shared import *
def distance(x,y):
    return np.sqrt(np.maximum((x*x).sum(1)[:,None]+(y*y).sum(1)-2*x@y.T,0))
def embed(X,T,k):
    n=len(X)
    if k>=n-1:raise ValueError('Too few sites for the chosen k')
    d=distance(X,X)
    np.fill_diagonal(d,np.inf)
    I=np.argpartition(d,k-1,axis=1)[:,:k]
    G=np.full_like(d,np.inf)
    G[np.arange(n)[:,None],I]=d[np.arange(n)[:,None],I]
    G=np.minimum(G,G.T)
    np.fill_diagonal(G,0.)
    temp=np.empty_like(G)
    for j in range(n):
        np.add(G[:,j:j+1],G[j:j+1,:],out=temp)
        np.minimum(G,temp,out=G)
    if not np.isfinite(G).all():return None
    # Each new point connects only to the training graph.
    w=distance(T,X); ix=np.argpartition(w,k-1,axis=1)[:,:k]
    geod=np.full_like(w,np.inf)
    for j in range(k):
        a=ix[:,j]
        np.minimum(geod,w[np.arange(len(T)),a,None]+G[a],out=geod)
    sq=G*G; cm=sq.mean(0)
    def center(d2):
        return -.5*(d2-cm-d2.mean(1)[:,None]+cm.mean())
    lam,V=np.linalg.eigh(center(sq));v=V[:,::-1][:,:2];s=lam[::-1][:2]
    if s[1]<s[0]*1e-10:return None
    return v*np.sqrt(s),center(geod**2)@v/np.sqrt(s)
def predict(X,Y,T,k):
    out=embed(X,T,k)
    if out is None:return None
    U,V=out
    return [V[:,:dim]@np.linalg.lstsq(U[:,:dim],Y,rcond=None)[0] for dim in (1,2)]
def infer(tr,te,out):
    if len(tr.ws)<4 or len(tr.z)>1000:
        raise ValueError('This dense Isomap demonstration needs 4+ train wafers and <=1000 paired training sites; subsample whole train wafers or skip this optional step.')
    out.mkdir(parents=True,exist_ok=False)
    A=tr.z;B=te.z;rows=[];cv=[]
    grid=[k for k in [8,16,32,64] if k<min(len(A)-sum(len(g) for g in tr.groups[s::4]) for s in range(4))-1]
    for i in range(3):
        target=np.array_split(np.arange(A.shape[1]),3)[i]
        known=np.setdiff1d(np.arange(A.shape[1]),target)
        X=A[:,known];Y=A[:,target];T=B[:,known]
        for k in grid:
            parts=[]
            for fold in range(4):
                val=np.concatenate(tr.groups[fold::4]);u=np.setdiff1d(np.arange(len(A)),val)
                v=predict(X[u],Y[u],X[val],k)
                if v is None:break
                errors=np.array([y-Y[val] for y in v])
                for w in np.unique(tr.w[val]):
                    use=(tr.w[val]==w)
                    errors[:,use,:]-=errors[:,use,:].mean(axis=1,keepdims=True)
                parts.append(errors)
            if len(parts)<4:continue
            res=np.concatenate(parts,axis=1)
            for dim in range(2):
                rows.append(['SPD'[i],k,dim+1,rms(res[dim])])
    write(out/'validation_grid.csv','held k dim inner_rms',rows)
    preds={};choice=[]
    for dim in [1,2]:
        viable={k:np.mean([v**2 for m,kn,r,v in rows if kn==k and r==dim])**.5 for k in grid if sum(kn==k and r==dim for m,kn,r,v in rows)==3}
        if not viable:raise ValueError('No connected training graph across folds')
        k=min(viable,key=viable.get)
        y=np.zeros_like(B)
        for target in np.array_split(np.arange(A.shape[1]),3):
            known=np.setdiff1d(np.arange(A.shape[1]),target)
            v=predict(A[:,known],A[:,target],B[:,known],k)
            if v is None:raise ValueError('Disconnected training graph')
            y[:,target]=te.center(v[dim-1])
        choice.append([dim,k,viable[k],rms(B-y)])
        preds['isomap'+str(dim)]=y
    write(out/'selected.csv','dim k train_inner_log100 test_log100',choice)
    report_errors(out,'validation.csv',te,preds)
    print('Isomap',choice)
if __name__=='__main__':infer(*readsets(Path(sys.argv[1])),Path(sys.argv[2]))
