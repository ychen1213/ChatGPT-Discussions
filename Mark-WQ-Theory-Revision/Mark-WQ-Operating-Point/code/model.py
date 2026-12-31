"""Teaching data in positive WQ fractions. All 12-vectors are S,P,D in wavelength order."""
from pathlib import Path
import os,csv,itertools
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'input'
OUT=Path(os.environ.get('OP_OUT',ROOT/'results'))
WL=[532,635,780,850]
keys=[m+str(w) for m in 'SPD' for w in WL]
pairs=['SP','SD','PD']
I=np.eye(12)
G=np.tile(np.eye(4),(3,1))
def rows(f):
    with f.open(encoding='utf-8-sig',newline='') as h:return list(csv.DictReader(h))
def save(name,head,data):
    OUT.mkdir(exist_ok=True,parents=True)
    with (OUT/(name+'.csv')).open('w',encoding='utf-8',newline='') as h:
        w=csv.writer(h);w.writerow(head.split() if isinstance(head,str) else head);w.writerows(data)
def A(c=1,pair='SP'):
    return I[4*'SPD'.index(pair[0])+c]-I[4*'SPD'.index(pair[1])+c]
def B(c=1):return G[:,c]/3
R=np.vstack((A(),B()))
Y=np.vstack((A(2),B(3)))
def Tj(j,r=R):
    return np.linalg.solve((r@j).T,j.T).T
def Tc(c,r=R):
    return np.linalg.solve((r@c@r.T).T,(c@r.T).T).T
def ab(T):return np.diag(Y@T)
def blocklib():
    base={}
    for f in ['direct','extra','n_grid']:
        for r in rows(DATA/(f+'.csv')):
            name=r['case'].removesuffix('_Y')
            if f=='direct' and not name.startswith('grid_'):continue
            assert r['M_cut']=='28' and r['N_cut']=='6'
            v=base.setdefault(name,np.full((2,12),np.nan))
            c=WL.index(int(r['wl']))
            index=keys.index(r['mark']+r['wl'])
            o=int(r['axis']!='YXYX'[c])
            assert np.isnan(v[o,index])
            v[o,index]=float(r['WQ'])
    for v in base.values():assert np.isfinite(v).all() and v.min()>0
    return base
lib=blocklib()
def name(h,a=0,kind='d'):return 'grid_%s_%+.1f_%+.1f'%('h' if a==0 else kind,h,a)
def mix(n,q=.064):return np.array([1-q,q])@lib[n]
def gradient(h=0,q=.064):
    def z(h,a=0,kind='d'):return np.log(mix(name(h,a,kind),q))
    v=mix(name(h),q)
    dh=(z(h+2)-z(h-2))/4
    dd=(z(h,4)-z(h,-4))/8
    ds=(z(h,4,'s')-z(h,-4,'s'))/8
    dq=(lib[name(h)][1]-lib[name(h)][0])/v*.01
    return v,np.stack([dh,dd,ds,dq],1)
def mainj():
    b,j=gradient()
    dn=(np.log(mix('t+10_n+8_b'))-np.log(mix('t+10_n-8_b')))/.16*.01
    dp=(np.log(mix('sl_pp'))-np.log(mix('sl_pm')))/4
    return b,np.column_stack([j,dn,dp])
def printdir():
    r=[]
    for h in (-4,-2,0,2,4):
        b,j=gradient(h);j=j[:,:2]
        t=Tj(j)
        u=np.linalg.qr(j)[0];P=u@u.T
        r.append([h,*ab(t),np.linalg.cond(R@j),*np.linalg.svd(R@j,compute_uv=False),np.linalg.norm(P-P0,'fro')])
    save('working_point','h_nm alpha beta cond_RJ smax smin P_distance',r)
    print('h, alpha, beta, cond',np.round(np.array(r)[:,:4],4))
def make_planes(o,step=1.):
    # At h=0. Three one-variable scans give a local derivative of the h,d response.
    # q is in percentage points, dn in units of 0.01, u=h in nm.
    if o=='h':return [gradient(s*2)[1][:,:2] for s in (-1,1)],4
    if o=='q':return [gradient(q=.064+s*.01*step)[1][:,:2] for s in (-1,1)],2*step
    if o=='n':
        def col(s,k):return (np.log(mix('t+10_n%+d_%sp'%(s,k)))-np.log(mix('t+10_n%+d_%sm'%(s,k))))/4
        return [np.column_stack([col(s,'h'),col(s,'d')]) for s in [-8,8]],16
    raise ValueError(o)
def blind():
    # Differentiate at the common nominal J. n secant uses +/-2 nm local d steps.
    j=gradient()[1][:,:2];t=Tj(j)
    Q=np.linalg.pinv(j)
    P=j@Q
    jac=[];tjac=[];pjac=[];out=[]
    for par in ('h','q','n'):
        (l,r),step=make_planes(par)
        dj=(r-l)/step
        dT=(I-t@R)@dj@np.linalg.inv(R@j)
        x=(I-P)@dj@Q;dP=x+x.T
        jac.append(ab(dT));tjac.append(dT.ravel());pjac.append(dP.ravel())
        out.append([par,*ab(dT),np.linalg.norm(dT),np.linalg.norm(dP)])
    save('local_derivatives','parameter alpha beta dT_norm dP_norm',out)
    j2,jt,jp=(np.stack(a,1) for a in [jac,tjac,pjac])
    null=np.linalg.svd(j2,full_matrices=True)[2][-1]
    null/=null[np.argmax(abs(null))]
    save('blind_vector','dh_nm dq_pp dn_units_0p01 d_alpha d_beta dT_norm dP_norm',
         [[*null,*(j2@null),np.linalg.norm(jt@null),np.linalg.norm(jp@null)]])
    save('local_rank','matrix rank s1 s2 s3',
        [[tag,np.linalg.matrix_rank(k),*np.pad(np.linalg.svd(k,compute_uv=False),(0,3-min(k.shape)))] for tag,k in [('ab',j2),('T',jt),('P',jp)]])
    print('unseen to two slopes',np.round(null,5),np.linalg.norm(jp@null))
def bands():
    v,j=mainj()
    w=j[:,[0,1,3]] * np.array([.5,.75,1.])
    z=j[:,:2]
    ref=Tj(z)
    out=[]
    for r in [0,0.5,1,2,4,8]:
        # These are population covariances, no finite-wafer fluctuations.
        L=np.exp(-.5*(r/np.array([5.,2.5,.9]))**2)
        for nm,amp in [('two',[1,1,0]),('two_reweighted',[.25,4,0]),('q_1pp',[1,1,1]),('q_3pp',[1,1,9])]:
            C=(w*(L*amp))@w.T;T=Tc(C)
            defect=(I-ref@R)@C@R.T
            assert np.allclose(T-ref,defect@np.linalg.inv(R@C@R.T))
            out.append([r,nm,*ab(T),np.linalg.norm(defect),np.linalg.cond(R@C@R.T),np.linalg.norm(T-ref)])
    save('scale','distance process alpha beta defect_norm anchor_cond dT_norm',out)
    print('band tests',np.round(np.array([a[2:4] for a in out[:4]]),5))
    # Same two-dimensional source plane and unchanged electronics. Noise and excitation interact.
    out=[]
    S=np.diag((.006*np.ones(12))**2)
    for a in [1,.5,.25,.1,.05]:
        c=(w[:,:2]*np.array([a*a,1]))@w[:,:2].T
        out.append([a,*ab(Tc(c)),*ab(Tc(c+S)),np.linalg.cond(R@c@R.T)])
    save('weak_excitation','relative_h_sd true_alpha true_beta observed_alpha observed_beta cond_clean',out)
    # Same geometry and statistics of local sources except for a changed mix of two latent states.
    out=[]
    for pi in (.01,.1,.25,.5,.75,.9,.99):
        c=w[:,:2]@w[:,:2].T
        d=w[:,2]*6
        total=c+pi*(1-pi)*np.outer(d,d)
        out.append([pi,*ab(Tc(total)),*ab(Tc(c))])
    save('two_states','pi pooled_alpha pooled_beta within_alpha within_beta',out)
v0,J0=gradient()
P0=J0[:,:2]@np.linalg.pinv(J0[:,:2])
if __name__=='__main__':printdir();blind();bands()
