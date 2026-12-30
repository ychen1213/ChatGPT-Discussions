"""Reproducible stress tests. No ground-truth parameter table required here."""
from response import *
from scan import cand, derivatives,axis_read,mix
def simulation(src,out,comparison,scan):
    tr,te=readsets(src)
    R,Y=operators(tr,'234')
    lib=load(comparison/'coefficients.csv')
    candidates=arr(lib,['a3_A','b4_B'])
    boot=arr(load(out.parent/'response/boot_train.csv'),['a3_A','b4_B'])
    prec=np.linalg.inv(np.cov(boot.T))
    def pick(w):
        diff=candidates-w[:2]
        return lib[np.argmin(np.sum((diff@prec)*diff,axis=1))]['case']
    M=tr.D
    rows=[];n=len(tr.z)
    rng=np.random.default_rng(250)
    # Impose an independent field of fixed RMS on the common C2 gain.
    radial=np.sum(tr.xy**2,axis=1)
    drift=tr.center(radial)
    for g in tr.groups:drift[g]/=np.std(drift[g])
    rand=rng.normal(size=(n,3))
    for g in tr.groups:
        rand[g]-=rand[g].mean(0);rand[g]/=rand[g].std(0)
    trials=[('original',np.zeros_like(tr.z)),('fixed_C3_x2',np.broadcast_to(np.log([1.,2.,1.]*3),tr.z.shape)),
            ('random_site_color_3pct',np.tile(.03*rand,(1,3)))]
    for k in [1,2,3]:trials.append((f'radial_C2_{k}pct',.01*k*drift[:,None]*np.array([1.,0,0]*3)))
    for tag,f in trials:
        z=tr.center(tr.y+f)
        C=matrices(tr,1.05,z)[0].mean(0);raw=z.T@z
        a=pack(fits(C,R,Y)[0]);b=pack(fits(raw,R,Y)[0])
        rows.append([tag,np.max(np.abs(z@M-tr.z@M)),*a[:2],*b[:2],pick(a)])
    write(out/'stress.csv','added_effect max_delta_contrast spatial_a spatial_b ordinary_a ordinary_b naive_choice',rows)
    print('Stress',rows)
    # Fraction of a candidate's log-response squared surviving same-color common subtraction.
    candidate=next(m for lab,m in cand(src,tr.keys,None) if lab[0]=='t+10_n+0_q064')
    h,d=derivatives(candidate).T
    W=axis_read(src/'kalt.csv')
    W.update(axis_read(src/'extra.csv'))
    def mixcase(k):return mix(np.array([[W[k,o,m,c] for m in 'SPD' for c in (635,780,850)] for o in (0,1)]),.064)
    patterns={'d':d}
    for name,s in [('uniform','k'),('scale','s'),('sl_p','p')]:
        patterns[s]=np.log(mixcase(name+'p')/mixcase(name+'m'))/2
    comp=[]
    for name,v in patterns.items():
        j=np.array([h,v]).T
        T=j@np.linalg.inv(R@j)
        diff=te.z-cvj(te.z,j)
        comp.append(['h+'+name,100*energy(M@v)/energy(v),*pack(Y@T)[:2],rms(diff)])
    write(out/'alternatives.csv','basis second_after_D_pct a b test_rms_log100',comp)
    print('Compare',comp)
    # Stress the observed rank with the same within-wafer point shuffle for all nine channels.
    scores=[]
    for k,x in [('train',tr),('test',te)]:
        Q=x.z@R.T
        cov=Q.T@Q/len(Q)
        U=np.linalg.inv(np.linalg.cholesky(cov))
        scr=np.zeros((501,2,2))
        for g in x.groups:
            A=Q[g]@U.T
            W,_=pair_weights(x.xy[g],1.05)
            order=np.argsort(rng.random((501,len(g))),axis=1)
            order[0]=np.arange(len(g))
            Z=A[order]
            scr+=(Z.transpose(0,2,1)@W@Z)/len(x.ws)
        eig=np.linalg.eigvalsh(scr)
        scores.append([k,*eig[0],*np.percentile(eig[1:],95,axis=0)])
    write(out/'shuffle.csv','part actual_weak actual_strong shuffle95_weak shuffle95_strong',scores)
    print('Space',scores)
    for filename,rows0,weight in [('two',lib,'bootstrap_selected'),('cross',load(scan/'bootstrap.csv'),'wins')]:
        values=np.array([[float(a[k]) for k in ['t','dn','q']] for a in rows0])
        w=np.array([int(a[weight]) for a in rows0])
        rr=[]
        for i,k in enumerate(['t','dn','q']):
            for p in np.unique(values[:,i]):
                rr.append([k,p,w[values[:,i]==p].sum()/w.sum()])
        write(out/(filename+'_selection.csv'),'parameter value share',rr)
        print(filename,np.percentile(np.repeat(values,w,axis=0),[2.5,50,97.5],axis=0))
    # Optional reveal of generator settings. Never imported into the coefficient estimator.
    if (src/'latent.csv').exists():
        actual={(a['wafer'],a['field']):[float(a[k]) for k in ['dh_nm','dd_nm','dpr_nm']] for a in load(src/'latent.csv')}
        GT=te.center(np.array([actual[i] for i in te.ids]))
        U=pc(tr.z@M)[:1].T
        proj=te.z@M@U
        y=te.z@R.T
        C=np.corrcoef(np.column_stack((proj,y,GT)).T)
        write(out/'reveal.csv','proxy r_h r_d r_p',[[k,*C[i,-3:]] for i,k in enumerate(['contrast_PC1','A','B'])])
if __name__=='__main__':
    path=Path(sys.argv[2]);dest=path/'checks';dest.mkdir(parents=True,exist_ok=False)
    simulation(Path(sys.argv[1]),dest,path/'comparison',path/'scan')
