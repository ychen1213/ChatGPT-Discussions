"""Independent off-grid direct checks, plus repeated artificial noise trials for fixed designs."""
from surface import *
from types import SimpleNamespace
def ctr(x):return x-x.mean(axis=0)
def sharp(y):return y/np.linalg.norm(y)
def addnoise(z,rng):
    return z + rng.normal(0,.0075,z.shape)+rng.normal(0,.003,(len(z),1))
def prod(a,b):return (a@b)/np.sqrt((a@a)*(b@b))
def bendtest(train,test,fc=ctr,gc=ctr):
    p,q,r=cfit(train[:,:3],train[:,3:6])
    u,v=train[:,:3]@p,train[:,3:6]@q
    s,t=test[:,:3]@p,test[:,3:6]@q
    def transform(x,fun):
        a=x[:,0]
        return np.column_stack((a,fun(a*a)))
    fit=np.linalg.lstsq(transform(u,fc),v[:,1],rcond=None)[0]
    forecast=transform(s,gc)@fit
    return [*np.diag(corrs(s,t)),*curvature(u,v,s,t,fc,gc)[1:]],np.column_stack((s[:,0],t[:,1],forecast))
def stress(src,bank,out,nruns=100):
    tr,te=readsets(src)
    c=load(bank/'direct_check.csv')
    keys=tr.keys;lib=surfaces(bank/'surfaces.csv',keys)
    f=lib['hd']
    rng=np.random.default_rng(6677)
    out.mkdir(parents=True,exist_ok=False)
    angles=[];grid=[]
    for r in (1,1.25,2,3,4,5,6):
        h=np.linspace(-r,r,301);z=f.f(np.column_stack([h,0*h]))[0];z=ctr(z)
        T=sharp(f.J[:,0]);perp=z-np.outer(z@T,T)
        values=np.linalg.svd(z,compute_uv=False)**2
        angles.append([r,100*values[1]/sum(values),rms(perp),*np.sqrt(np.mean(perp**2,axis=0))*100])
    write(out/'bending.csv',['range_nm','PC2_pct','normal_log100',*keys],angles)
    # Quadratic out-of-sample prediction using ONE Mark's first shared coordinate.
    actual,obs=bendtest(tr.z,te.z,tr.center,te.center)
    write(out/'observed_curve.csv','U1 V2 V2_from_U1',obs)
    val=load(bank/'surfaces.csv')
    x=arr([a for a in val if a['case']=='hd' and float(a['a'])==0],keys)
    y=arr([a for a in c if a['tag']=='one'],keys)
    train=np.log(x);test=np.log(y)
    def stack(x,n):
        return np.vstack([ctr(addnoise(x,rng)) for _ in range(n)])
    old=[];draw=[]
    for j in range(200):
        trainz=stack(train,12);testz=stack(test,6)
        def block(n):
            return lambda y:(y.reshape(n,-1)-y.reshape(n,-1).mean(1,keepdims=True)).ravel()
        s,t=bendtest(trainz,testz,block(12),block(6))
        old.append(s)
        if j==0:draw=t
    write(out/'one_factor_curve.csv','U1 V2 V2_from_U1',draw)
    write(out/'one_factor_CCA_trials.csv','cca1 cca2 cca3 second_quadratic_R2 reverse_R2 residual_corr R2_U1_to_U2 R2_V1_to_V2',old)
    arr0=np.array(old)
    bc=[['old_holdout',*actual]]
    for label,r in zip(['p025','median','p975'],np.percentile(arr0,[2.5,50,97.5],axis=0)):
        bc.append(['height_only_'+label,*r])
    write(out/'is_cc2_a_bend.csv','study rho1 rho2 rho3 quadratic_test_R2 reverse_R2 residual_corr R2_U1_to_U2 R2_V1_to_V2',bc)
    print('Second score from first',bc)
    # Independent direct WQ. Only WQ and the definition of each design are used to fit.
    res=[];trial=[];summary=[];preds=[];per=[]
    for name in ['one','two']:
        cc=[a for a in c if a['tag']==name]
        theta=arr(cc,['h','a'])
        z=ctr(np.log(arr(cc,keys)))
        for m,(v,b) in predict(z,lib).items():
            res.append([name,m,*evalrows(z,v),b])
            print('direct',name,m,round(rms(v-z),5),round(b,4))
            for row,o,p in zip(cc,z,v):preds.append([name,m,row['h'],row['a'],rms(o-p)])
        for kind in ('hd','hs'):
            model=lib[kind]
            for k in (0,1):
                guess=theta@model.J.T if k==0 else model.f(theta)[0]
                per.append([name,kind,k,rms(z-ctr(guess))])
        for j in range(nruns):
            y=ctr(addnoise(z,rng))
            for m,(v,b) in predict(y,lib).items():trial.append([name,j,m,rms(y-v),b])
        for model in sorted(set(r[2] for r in trial)):
            v=np.array([[r[3],r[4]] for r in trial if r[0]==name and r[2]==model])
            summary.append([name,model,*np.percentile(v[:,0],[2.5,50,97.5]),np.mean(v[:,1])])
    write(out/'direct_case.csv','design model rms_log100 S P D energy_pct boundary_fraction',res)
    write(out/'noise_summary.csv','design model p025 median p975 boundary_fraction',summary)
    write(out/'noise_trials.csv','design trial model log100 boundary_fraction',trial)
    write(out/'point_errors.csv','design model h_nm d_nm error_log100',preds)
    write(out/'oracle_inputs.csv','design surface nonlinear rms_log100',per)
    # In projected coordinates only. Same training axes for the measured and modeled values.
    u,v,r=cfit(tr.z[:,:3],tr.z[:,3:6])
    crds=[]
    for kind,model in lib.items():
        for a in np.arange(-4,4.01,1):
            h=np.linspace(-6,6,121)
            z=model.f(np.column_stack([h,h*0+a]))[0]
            p=(z[:,:3]@u+z[:,3:6]@v)/2
            crds.extend([[kind,h0,a,*b] for h0,b in zip(h,p)])
    write(out/'contours.csv','case h second CC1 CC2 CC3',crds)
    # Nonlinearity of the two teaching hypotheses when t and q are held constant.
    for i in (-6,-4,-2,0,2,4,6):
        for k in [-4,4]:
            t=np.array([[i,k]],float)
            raw=lib['hd'].f(t)[0]
            b=lib['hs'].f(t)[0]
            # Nearest location on hs, in the full nine-channel log metric, without offsets.
            p=np.zeros((1,2));p[:]=t
            for _ in range(12):
                y,J=lib['hs'].f(p)
                p=np.clip(p+(raw-y)@np.linalg.pinv(J[0]).T,-f.sc,f.sc)
            e=raw-lib['hs'].f(p)[0]
            grid.append([i,k,rms(raw-b),*p[0],rms(e),*(100*e[0])])
    write(out/'separability.csv',['h','d','same_shift','nearest_h','nearest_k_pct','nearest_log100',*keys],grid)
    print('complete',len(trial),'trial records')
if __name__=='__main__':
    stress(*map(Path,sys.argv[1:4]))
