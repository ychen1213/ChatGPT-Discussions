"""Three independent counterexamples. No field data are used for calibration."""
from model import *
from field import diagnostic,cen
def demos():
    rng=np.random.default_rng(80400)
    data=[];rows1=[]
    # A clean joint Gaussian system with an omitted variable, and a rare leverage regime.
    n=400
    b=rng.normal(size=n);x=b+.45*rng.normal(size=n)
    y=-x+2.5*b+.08*rng.normal(size=n)
    ex1=(x,b,y,np.zeros(n))
    b=rng.normal(size=n);x=rng.normal(size=n);rare=np.arange(n)%20==0
    x[rare]=7*np.where(np.arange(n)[rare]%40==0,1,-1)
    y=np.where(rare,-2*x,x)+.25*b+.08*rng.normal(size=n)
    ex2=(x,b,y,rare)
    # One physical curve, one-sided sampling plus a longer tail across a minimum.
    b=rng.normal(size=n);u=rng.normal(.6,.13,n);u[rare]=rng.normal(-1.6,.06,rare.sum())
    x=u**2;y=u+.25*b+.02*rng.normal(size=n)
    ex3=(x,b,y,rare)
    for tag,(a,b,y,flag) in zip(['control','leverage','fold'],[ex1,ex2,ex3]):
        M=cen(np.stack([a,b,y],1))
        vals=diagnostic(M)
        rows1.append([tag,'all',n,*vals]);print(tag,np.round(vals[:3],4))
        data.extend([[tag,int(z),*v] for z,v in zip(flag,M)])
        for v in [0,1]:
            idx=flag==v
            if idx.sum()>=4 and idx.sum()<n:
                rows1.append([tag,str(v),idx.sum(),*diagnostic(cen(M[idx]))])
    save('signs','example group n OLS raw_TS FWL_TS sdX100 max_leverage top1pct_share max_delete_fixed',rows1)
    save('sign_samples','example branch A B Y',data)
def scale_proof():
    from design import rowdef,whitened_noise,tangent
    j=J0[:,:2];PB=G@G.T/3;PU=I-PB
    def ell(A):
        return (np.linalg.slogdet(A.T@PU@A)[1]-np.linalg.slogdet(A.T@PB@A)[1])/4
    l,H,D,tab=rowdef(j,whitened_noise())
    Z,K,sd,D=tangent(j,whitened_noise())
    # Volume balance is insensitive to a right basis change.
    assert np.isclose(ell(Z),ell(j))
    dlog=(PU@Z@np.linalg.inv(Z.T@PU@Z)-PB@Z@np.linalg.inv(Z.T@PB@Z))/2
    row=(K.T@dlog*sd).ravel()
    assert np.linalg.matrix_rank(np.vstack([H,row]))==20
    def tau(A):return np.trace(PU@A@np.linalg.pinv(A))/2
    dtau=(I-Z@np.linalg.pinv(Z))@PU@np.linalg.pinv(Z).T
    row2=(K.T@dtau*sd).ravel()
    assert np.linalg.matrix_rank(np.vstack([H,row2]))==20
    raw=[]
    for a in [.5,1,2]:
        j1=(PB+a*PU)@j
        assert np.isclose(ell(j1)-ell(j),np.log(a))
        raw.append([a,ell(j1),ell(j1)-ell(j),np.linalg.norm(row),*ab(Tj(j1)),*np.linalg.svd(np.linalg.qr(j1)[0].T@PB@np.linalg.qr(j1)[0],compute_uv=False),tau(j1),np.linalg.norm(row2)])
    save('volume_readout','a ell change_ell ref_se alpha beta lam1 lam2 tau ref_se_tau',raw)
    print('ell',np.round(raw,5))
def pca():
    # A rank-one signal plus anisotropic correlated readout noise.
    from design import whitened_noise
    N=whitened_noise()
    f=J0[:,0]*.10
    C=np.outer(f,f)+N
    a=np.linalg.eigh(C)[1][:,-1]
    L=np.linalg.cholesky(N)
    T=np.linalg.inv(L);v=L@np.linalg.eigh(T@C@T.T)[1][:,-1]
    data=[]
    for k,x in [('raw',a),('whitened_back',v)]:
        x=x/np.linalg.norm(x)
        f0=f/np.linalg.norm(f)
        data.append([k,abs(x@f0),np.sum(x[::4]**2),100*(x@np.outer(f,f)@x)/(x@C@x)])
    save('pca_control','method absolute_cosine_h loading_532_sq signal_pct_at_projection',data)
    print('pca',data)
if __name__=='__main__':demos();scale_proof();pca()
