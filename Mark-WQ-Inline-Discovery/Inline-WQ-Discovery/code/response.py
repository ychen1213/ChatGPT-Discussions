"""Empirical transfer coefficients from different sites on the same wafer.
Run after choosing an anchor on training wafers only. Example:
python -B code/response.py data my_response 2 3 4
The externally supplied candidates.csv option is handled in compare.py.
"""
from inline import *
def operators(ds,channels):
    a,b,c=map(str,channels)
    if len({a,b,c})!=3:raise ValueError('Three distinct channel numbers required')
    A=np.stack([contrast(ds,k) for k in (a,b,c)])
    B=np.stack([ds.P[ds.c.index(k)] for k in (a,b,c)])
    return np.vstack([A[0],B[0]]),np.vstack([A[1],A[2],B[1],B[2]])
def pair_weights(xy,scale):
    n=len(xy)
    if n<6:raise ValueError('Need at least 6 distinct sites per wafer for pair weights')
    d=np.linalg.norm(xy[:,None]-xy[None,:],axis=2)
    np.fill_diagonal(d,np.inf)
    if np.any(d<=0):raise ValueError('Duplicated coordinates, check pairing')
    r=np.median(np.min(d,axis=1))
    K=(d<=scale*r).astype(float)
    if K.sum()==0:raise ValueError('No nearby pairs')
    s=K.sum(1)
    a=(s-s.sum()/(2*n-2))/(n-2)
    W=(K-a[:,None]-a[None,:])*(1-np.eye(n))
    if np.linalg.norm(W)<1e-9: raise ValueError('All pairs equivalent: change the neighborhood or sampling')
    W/=K.sum()
    np.testing.assert_allclose(W.sum(0),0,atol=1e-10)
    return W,int(K.sum()/2)
def matrices(ds,scale,z=None):
    if z is None:z=ds.z
    rows=[];counts=[]
    for g in ds.groups:
        W,n=pair_weights(ds.xy[g],scale)
        rows.append(z[g].T@W@z[g]);counts.append(n)
    return np.stack(rows),counts
def fits(C,R,Y):
    Q=R@C@R.T
    if not np.all(np.isfinite(Q)) or np.linalg.cond(Q)>1e8: raise ValueError('Anchor combination is singular/ill-conditioned')
    T=C@R.T@np.linalg.inv(Q)
    H=Y@T
    return H,T
def pack(H):
    return H[[0,3,1,2,0,1,2,3],[0,1,0,1,1,1,0,0]]
HEAD='a3_A b4_B a4_A b3_B a3_B a4_B b3_A b4_A'
def sampling(Cs,R,Y,draws=2000):
    rng=np.random.default_rng(520)
    n=len(Cs)
    idx=rng.integers(n,size=(draws,n))
    weights=np.stack([(idx==j).sum(1) for j in range(n)]).T/n
    b=(weights@Cs.reshape(n,-1)).reshape(draws,*Cs.shape[1:])
    q=R@b@R.T
    good=(np.linalg.cond(q)<1e6)&(np.linalg.eigvalsh(q)[:,0]>0)
    H=(Y@b[good]@R.T)@np.linalg.inv(q[good])
    return np.stack([pack(h) for h in H]) if good.any() else np.empty((0,8))
def predict(H,R,Y,x):
    residual=x@Y.T-x@R.T@H.T
    return np.sqrt(np.mean(residual**2,axis=0))*100
def run(src,out,channels):
    tr,te=readsets(src)
    R,Y=operators(tr,channels)
    N=noise(src,tr)
    rows=[];allcoef=[];summ=[];evals=[];byw=[]
    out.mkdir(exist_ok=False,parents=True)
    write(out/'operators.csv',['role',*tr.keys],[[k,*v] for k,v in zip(['A','B','A3','A4','B3','B4'],np.vstack([R,Y]))])
    for tag,x in [('train',tr),('test',te)]:
        c0=x.z.T@x.z/(len(x.z)-len(x.groups))
        def add(method,c,n=''):
            Q=R@c@R.T
            H,T=fits(c,R,Y)
            cc=np.linalg.cond(Q);mn=min(np.linalg.eigvalsh(Q))
            e=np.linalg.norm(c-T@(R@c))/max(np.linalg.norm(c),1e-18)
            summ.append([tag,method,n,cc,mn,e,*pack(H)])
            if mn<=0 or cc>100:print('Caution: poorly supported anchors',tag,method,cc,mn)
            for key,z in zip(x.keys,T):allcoef.append([tag,method,key,*z])
            if tag=='train':evals.append([method,*predict(H,R,Y,te.z)])
            return H
        add('zero_lag',c0)
        if N is not None:add('repeat_adjusted',c0-N)
        for i,scale in enumerate((1.05,1.45,2.05)):
            try:Cs,count=matrices(x,scale)
            except ValueError as ex:
                if i==0:raise
                print('Skipping comparison radius',scale,str(ex));continue
            H=add('spatial_'+str(scale),Cs.mean(0),sum(count))
            if i==0:
                boot=sampling(Cs,R,Y)
                print(tag,'first two coefficients',pack(H)[:2],len(boot),'valid draws')
                if len(boot):
                    z=np.percentile(boot,[2.5,50,97.5],axis=0)
                    for key,w,v in zip(HEAD.split(),pack(H),z.T):
                        rows.append([tag,key,w,*v,len(boot),2000])
                for n,(k,g) in enumerate(zip(x.ws,x.groups)):
                    for v,s in zip(g,x.z[g]):
                        byw.append([tag,k,x.ids[v][1],*x.xy[v],*(R@s),*(Y@s)])
                if tag=='train' and len(boot):write(out/'boot_train.csv',HEAD,boot)
    write(out/'estimates.csv','part method undirected_pairs cond min_anchor_eig relative_moment_residual '+HEAD,summ)
    write(out/'response_matrix.csv','part method channel A B',allcoef)
    write(out/'range.csv','part coefficient estimate p025 median p975 valid total',rows)
    write(out/'point_coordinates.csv','part wafer site x y A B A3 A4 B3 B4',byw)
    write(out/'test_error.csv','train_method A3_log100 A4_log100 B3_log100 B4_log100',evals)
if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3:6] or ['2','3','4'])
