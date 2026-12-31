"""Independent u,d scans. u is buried-interface peak-to-valley, not depth h."""
from model import *
from design import whitened_noise
def calc():
    raw=[];loc=[];stability=[];effects=[]
    old=rows(DATA/'WQ_comparison.csv')
    for M in (20,28,32):
        grid={}
        for m in 'SPD':
            packet=rows(DATA/f'verify_{m}{M}.csv') if M==32 else rows(DATA/f'edge_{m}{M}.csv')+rows(DATA/f'outer_{m}{M}.csv')
            for r in packet:
                k=int(round(10*float(r['u_nm']))),int(r['delta_d_nm'])
                index=keys.index(m+r['wl'])
                v=grid.setdefault(k,np.full(12,np.nan))
                if not np.isnan(v[index]):
                    # Two repeated M=20 u=3.4 d=+/-1 states in both independent runs.
                    assert M==20 and k in [(34,-1),(34,1)]
                    assert np.isclose(v[index],float(r['WQ']),rtol=1e-8,atol=0)
                    continue
                v[index]=float(r['WQ'])
        for (x,d),v in sorted(grid.items()):
            assert np.isfinite(v).all()
            raw.append([M,x/10,d,*v])
        for a in old:
            if int(a['M'])==M and a['case']=='both3_PR0' and (30,0) in grid:
                assert np.isclose(grid[30,0][keys.index(a['mark']+a['wl_nm'])],float(a['WQ']),rtol=1e-7,atol=0)
        def L(t,d=0):return np.log(grid[t,d])
        for ix in ([34] if M==32 else range(24 if M==20 else 26,39,2)):
            z=grid[ix,0];du=(L(ix+2)-L(ix-2))/.4;dd=(L(ix,1)-L(ix,-1))/2
            J=np.column_stack([du,dd]);Q=R@J;T=Tj(J)
            a,b=ab(T)
            C=np.stack([A(3),B(3)])
            det=np.linalg.det(Q)
            ang=np.degrees(np.arctan2(a*det,det))
            s=np.linalg.svd(J,compute_uv=False)
            s2=np.linalg.svd(Q,compute_uv=False)
            V=whitened_noise()
            W=J*np.array([.1,.5])
            F=W@W.T
            fixed=np.linalg.svd(np.linalg.solve(np.linalg.cholesky(V),W),compute_uv=False)[-1]
            noisy=ab(Tc(F+V))
            effects.append([M,ix/10,a,b,*noisy,fixed])
            loc.append([M,ix/10,100*z[1],100*z[2],du[1],A()@du,A(2)@du,det,a*det,a,b,np.linalg.cond(Q),s2[-1],s[-1],ang,A(2)@Tj(J,C)[:,0],np.linalg.cond(C@J),A(2)@du/(A()@du)])
            # Compare two charts by direct prediction of the full plane and angles at the same J.
            for ref in range(4):
                H=np.stack([A(ref),B(ref)])
                u=Tj(J,H)
                rep=np.linalg.solve(np.linalg.cholesky(H@V@H.T),H@W)
                stability.append([M,ix/10,WL[ref],np.linalg.cond(H@J),np.linalg.norm(u),A(2)@u[:,0],B(3)@u[:,1],np.linalg.norm(u@H@J-J),np.linalg.svd(rep,compute_uv=False)[-1],fixed])
    save('edge_grid',['M','u_nm','delta_d_nm',*keys],raw)
    save('edge_local','M u_nm S635_pct S780_pct dlogS635 dA635 dA780 det numerator alpha beta cond_RJ minRJ minJ angle_deg alpha_850_to_780 cond850 single_source_ratio',loc)
    save('anchor_check','M u_nm anchor cond normT alpha_to780 beta_to850 algebra_residual minSNR minSNR_full',stability)
    save('edge_noise','M u_nm true_alpha true_beta ols_alpha ols_beta minSNR_full',effects)
    print('4 goals: M,u,alpha,beta,cond,minJ,altAlpha,cond850')
    print(np.round(np.array(loc)[:,[0,1,9,10,11,13,15,16]],5))
if __name__=='__main__':calc()
