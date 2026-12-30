"""Compare the measured response ratios with derivative pairs for h and d.
Usage: python -B code/compare.py data my_comparison [site/candidates.csv] [2 3 4].
"""
from scan import cand,derivatives
from response import *
def run(src,out,external=None,channels=('2','3','4')):
    tr,te=readsets(src);R,Y=operators(tr,channels)
    Cs,_=matrices(tr,1.05)
    H,T=fits(Cs.mean(0),R,Y)
    v=pack(H)
    boot=sampling(Cs,R,Y)
    if len(boot)<1800: raise ValueError('Too many ill-supported bootstrap samples; check rank and spatial coherence')
    out.mkdir(parents=True,exist_ok=False)
    cov=np.cov(boot[:,:2].T)
    if np.linalg.cond(cov)>1e8:raise ValueError('Bootstrap covariance singular')
    prec=np.linalg.inv(cov)
    def loss(diff):
        return np.einsum('...i,ij,...j->...',diff,prec,diff)
    res=[]
    for labels,m in cand(src,tr.keys,external):
        J=derivatives(m)
        c=np.linalg.cond(R@(J/np.linalg.norm(J,axis=0)))
        if c>1e5:continue
        Th=J@np.linalg.inv(R@J);M=Y@Th
        k=pack(M);err=k-v
        res.append([*labels,*k,np.sqrt(loss(err[:2])),np.linalg.norm(err),c,*predict(M,R,Y,te.z)])
    if not res:raise ValueError('Unusable pivots')
    candidates=np.array([a[4:6] for a in res])
    counts=np.zeros(len(res),int)
    for z in np.array_split(boot[:,:2],10):
        delta=z[:,None,:]-candidates
        counts+=np.bincount(loss(delta).argmin(1),minlength=len(res))
    full=sorted([[*a,w] for a,w in zip(res,counts)],key=lambda a:a[12])
    write(out/'coefficients.csv','case t dn q '+HEAD+' train_distance2 train_L2_all8 pivot_cond test_A3 test_A4 test_B3 test_B4 bootstrap_selected',full)
    print('Measured',np.round(v[:2],5),'training resample s.d.',np.round(np.sqrt(cov.diagonal()),5))
    print('Smallest weighted 2-coefficient distance',full[0][:6])
    if not external:
        for a in full:
            if a[1] in (0,.10) and a[2]==0 and a[3] in (0,.064):print(a[0],np.round(a[4:6],5),round(a[12],3))
if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]) if len(sys.argv)>3 else None,sys.argv[4:7] or ['2','3','4'])
