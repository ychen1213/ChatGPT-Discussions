"""Enumerate readouts for a rank-2 plane. All information numbers are conditional design examples."""
from model import *
def whitened_noise(factor=1.0):
    # Assumed log-noise of one idealized independent observation. A per-color shared term.
    s=np.tile([.08*factor,.012,.008,.008],3)
    return np.diag(s*s)+.004**2*(G@G.T)
def candidate_defs(cross=False):
    for pair in pairs:
        for c,d in itertools.permutations(range(4),2):
            r=np.stack([A(c,pair),B(c)])
            for k,y in enumerate([A(d,pair),B(d)]):
                yield ('alpha' if k==0 else 'beta')+f'_{pair}_{WL[c]}_{WL[d]}',r,y,k
            if cross:
                yield f'gamma_{pair}_{WL[c]}_{WL[d]}',r,A(d,pair),1
                yield f'delta_{pair}_{WL[c]}_{WL[d]}',r,B(d),0
def tangent(J,V,no=100):
    # Whiten once and keep that metric fixed. Channels may have correlated noise.
    l=np.linalg.cholesky(V)
    u,s,v=np.linalg.svd(np.linalg.solve(l,J)*[.5,.75],full_matrices=True)
    U=u[:,:2];F=u[:,2:]
    Z=l@U
    # sd of a whitened signal/noise subspace rotation from 1st order perturbation
    sd=np.sqrt(1+s**2)/s**2/np.sqrt(no)
    M=np.linalg.solve(l,J)
    mean=np.stack([np.linalg.solve(l,(a[1]-a[0])/t) for a,t in (make_planes(k) for k in ['h','q','n'])])
    # Columns are local changes of U in the normal space for each unknown. Order (normal,signal).
    D=(F.T@mean@np.linalg.pinv(M)@U).reshape(3,-1).T/np.tile(sd,len(F.T))[:,None]
    return Z,l@F,sd,D
def rowdef(J,N,cross=False):
    Z,K,sd,D=tangent(J,N)
    labels=[];noise=[];allrows=[]
    for key,r,y,k in candidate_defs(cross):
        H=r@Z
        F=np.linalg.inv(H)
        d=np.linalg.det(H)
        T=Z@F
        c=y@T[:,k]
        # Row in the 20-dimensional standardized tangent space.
        u=np.outer(y@(I-T@r)@K,F[:,k]*sd).ravel()
        # Relative delta-method uncertainty of the anchor determinant.
        rel=np.linalg.norm((F@r@K).T*sd)
        labels.append(key);noise.append(u)
        allrows.append([key,c,np.linalg.norm(u),d,rel,1/rel,np.linalg.cond(H),*list(u@D)])
    return labels,np.array(noise),D,allrows
def choose(H,D,eligible):
    # All rows share their tangent-space noise. Evaluate determinant of projected information.
    # Exhaust all triples in small chunks, then a nested greedy path.
    F=np.linalg.qr(D)[0]
    def score(S):
        P=np.linalg.svd(H[S],full_matrices=False)
        tol=P[1][0]*1e-9
        Q=P[2][P[1]>tol]
        a=Q@F
        vals=np.maximum(0,np.linalg.eigvalsh(a.T@a))
        eff=np.prod(vals)**(1/3) if vals[0]>1e-12 else 0.
        sv=np.linalg.svd(Q@D,compute_uv=False)
        return [eff,*vals,np.linalg.matrix_rank(Q@D),*np.pad(sv,(0,3-len(sv)))]
    triples=np.array(list(itertools.combinations(eligible,3)))
    if len(triples)==0:raise ValueError("Too few stable anchors")
    h=H[triples]
    s=np.linalg.svd(h,compute_uv=False)
    good=s[:,2]>1e-9*s[:,0]
    # Joint covariance H H^T, determinant score on the full-information scale.
    m=h[good]
    vals=np.linalg.det(m@F)**2/np.maximum(1e-100,np.linalg.det(m@m.transpose(0,2,1)))
    best=triples[good][np.argmax(vals)].tolist()
    assert np.allclose(score(best)[0]**3,max(vals),atol=1e-7)
    path=[(best.copy(),score(best))]
    for budget in range(4,9):
        gain,ix=max((score(best+[j])[0],j) for j in eligible if j not in best)
        best.append(ix)
        path.append((best.copy(),score(best)))
    return path,score,len(triples)
def select():
    J=J0[:,:2];r=[]
    for scale in [1,3]:
        labels,H,D,tab=rowdef(J,whitened_noise(scale))
        assert len(labels)==72
        save('readouts_x%d'%scale,'readout nominal se det rel_sd_det det_snr cond d_h d_q d_n',tab)
        eligible=[k for k,row in enumerate(tab) if row[5]>3.]
        opt,fun,total=choose(H,D,eligible)
        if scale==1:fixed=opt[0][0]
        r0=[labels.index('alpha_SP_635_780'),labels.index('beta_SP_635_850')]
        A0=[(r0,fun(r0),'old'),(fixed,fun(fixed),'fixed_3'),(list(range(len(H))),fun(list(range(len(H)))),'all')]
        for S,v,k in A0+[(s,v,'best_3' if len(s)==3 else 'add') for s,v in opt]:
            r.append([scale,len(eligible),total,k,len(S),*v,'|'.join(labels[i] for i in S) if len(S)<12 else 'all'])
        print('scale',scale,'eligible',len(eligible),'triples',total,'row rank',np.linalg.matrix_rank(H),'old',np.round(fun(r0),5))
        for a in [opt[0],opt[2],opt[-1]]:print(len(a[0]),np.round(a[1],4),'last',labels[a[0][-1]])
    save('choice','noise532_x eligible triples method count D_eff worst_fraction mid_fraction best_fraction rank smax smid smin labels',r)
def budget():
    f,j=mainj()
    rows1=[];rows2=[];rows3=[]
    for col,nm in enumerate(['h','d','scaled_k','q','n','pr']):
        b=G@G.T/3@j[:,col];u=j[:,col]-b
        rows1.append([nm,100*b@b/(j[:,col]@j[:,col]),100*u@u/(j[:,col]@j[:,col]),max(abs(G.T@u))])
    save('bu','source B_energy_pct U_energy_pct residual_sum',rows1)
    for scenario,mask in [('full',np.ones(12,bool)),('one_weak',np.arange(12)!=0),('no_532',np.arange(12)%4!=0)]:
        cov=whitened_noise()[mask][:,mask]
        l=np.linalg.cholesky(cov)
        X=np.linalg.solve(l,j[mask]);U=np.linalg.solve(l,G[mask])
        for paper,design in [('calibrated',np.zeros((len(X),0))),('common',U),('arbitrary',np.eye(len(X)))]:
            k=np.linalg.matrix_rank(design) if design.size else 0
            H=X-design@np.linalg.pinv(design)@X
            s=np.linalg.svd(H,compute_uv=False)
            rows2.append([scenario,paper,len(X)-k,(s>1e-9).sum(),*s])
        for alt,ix,addg in [('h',[0],False),('h+k',[0,2],False),('h+q+n+pr+k',[0,2,3,4,5],False),('h+gain',[0],True),('h+q+n+pr+k+gain',[0,2,3,4,5],True)]:
            z=np.column_stack([X[:,ix],U]) if addg else X[:,ix]
            v=X[:,1]
            w=np.linalg.lstsq(z,v,rcond=None)[0]
            e=v-z@w
            rows3.append([scenario,alt,100*e@e/(v@v),np.linalg.norm(e)])
    save('mean_rank','scenario calibration available rank s1 s2 s3 s4 s5 s6',rows2)
    save('mean_alias','scenario competitors_for_d residual_pct residual_norm',rows3)
def completeness():
    J=J0[:,:2];D=G@G.T/3;L=D+2*(I-D)
    labels,H,K,tab=rowdef(J,whitened_noise(),True)
    defs=list(candidate_defs(True))
    ix=[i for i,v in enumerate(labels) if v.startswith(('alpha','beta'))]
    gr=labels.index('gamma_SP_635_780')
    allset=list(range(len(H)))
    raw=[];dash=[]
    for i,(key,r,y,k) in enumerate(defs):
        a=y@Tj(J,r)[:,k];b=y@Tj(L@J,r)[:,k]
        ratio={'gamma':2,'delta':.5}.get(key.split('_')[0],1.)
        assert np.isclose(b,ratio*a,rtol=1e-7,atol=1e-9)
        raw.append([key,a,b,ratio,b-a])
    allowed=[i for i in allset if tab[i][5]>3]
    a0=[i for i in allowed if i in ix]
    for name,s in [('ab',ix),('ab_plus_gamma',ix+[gr]),('ab_all_cross',allset),('ab_pass',a0),('ab_pass_gamma',a0+[gr]),('all_pass',allowed)]:
        sv=np.linalg.svd(H[s],compute_uv=False)
        dash.append([name,len(s),np.linalg.matrix_rank(H[s]),sv[-1],sv[-2]])
    print(dash)
    save('invariance','readout original doubled_U expected_factor observed_difference',raw)
    save('readout_rank','family count rank last_sv penultimate_sv',dash)
    save('readouts_with_cross','readout nominal se det rel_sd_det det_snr cond d_h d_q d_n',tab)
    opt,fun,total=choose(H,K,allowed)
    save('choice_with_cross','eligible triples count D_eff worst_fraction mid_fraction best_fraction rank smax smid smin labels',
        [[len(allowed),total,len(a),*v,'|'.join(labels[i] for i in a)] for a,v in opt])
    print('with cross',[labels[i] for i in opt[0][0]],opt[0][1])
    checks=[]
    for amp in (1,3):
        names,h2,k2,t2=rowdef(J,whitened_noise(amp),True)
        valid=[i for i in allset if t2[i][5]>3]
        op,fun2,ct=choose(h2,k2,valid) if amp!=1 else (opt,fun,total)
        for rule,a in [('nominal',opt[0][0]),('optimal_here',op[0][0])]:
            checks.append([amp,rule,ct,*fun2(a),'|'.join(names[i] for i in a)])
    save('noise_design','noise532_x rule triples D_eff worst_fraction mid_fraction best_fraction rank smax smid smin labels',checks)
if __name__=='__main__':select();budget();completeness()
