"""Compare the scan with a common Si etch-depth shift, or with vertical gains.
Numbers are synthetic illustrations for a single stack. Only NumPy is needed.
"""
from pathlib import Path
import csv, numpy as np
HERE=Path(__file__).resolve().parent
WL=(532,635,780,850)
HS=np.arange(250,311,5)
SPAN=np.arange(230,331,5)
NAMES=['fill_n','cap_n','cap_k','cap_d','pr','wall','weak_k','cap_n_minus','cap_k_minus','cap_d_minus','pr_minus']

def read(name):
    f=HERE/(name+'.csv')
    with f.open(encoding='utf-8-sig',newline='') as file:
        rows=list(csv.DictReader(file))
    out={(r['case'],int(r['H_nm']),int(r['wl_nm'])):float(r['WQ']) for r in rows}
    assert len(out)==len(rows)
    assert all(np.isfinite(x) and x>0 for x in out.values())
    return out

def write(name,rows):
    with (HERE/(name+'.csv')).open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)

def mat(db,case,h):
    return np.array([[db[case,x,w] for w in WL] for x in h])

def norm(x): return np.sqrt(np.mean(x*x))
def cos(a,b): return np.sum(a*b)/np.sqrt(np.sum(a*a)*np.sum(b*b))

def shift(ref,d):
    # Local 4-point cubic Lagrange interpolation on SPAN; no extrapolation.
    x=(HS[None,:]+np.asarray(d).reshape(-1,1)-SPAN[0])/5
    j=np.clip(np.floor(x).astype(int),1,len(SPAN)-3)
    t=(x-j)[...,None]
    assert x.min()>=0 and x.max()<=len(SPAN)-1
    return (-ref[j-1]*t*(t-1)*(t-2)/6 + ref[j]*(t+1)*(t-1)*(t-2)/2
            -ref[j+1]*(t+1)*t*(t-2)/2+ref[j+2]*(t+1)*t*(t-1)/6)

def fit(db):
    grid=np.arange(-1500,1501)/100.
    curves=[];results=[]
    for case in NAMES:
        refname='weak' if case=='weak_k' else 'base'
        ref=mat(db,refname,SPAN)
        target=mat(db,case,HS)
        base=mat(db,refname,HS)
        scale=np.sqrt(np.mean(base**2,axis=0))
        shifted=shift(ref,grid)
        assert np.all(shifted>0) and np.allclose(shifted[1500],base)
        diff=(target-base)/scale
        e0=norm(diff)**2
        # At zero shift and at every candidate shift, fit one scale per colour.
        gs=np.sum(shifted*target,axis=1)/np.sum(shifted**2,axis=1)
        es=np.mean(((shifted-target)/scale)**2,axis=(1,2))
        eg=np.mean(((shifted*gs[:,None,:]-target)/scale)**2,axis=(1,2))
        i=np.argmin(es)
        j=np.argmin(eg)
        k=np.argmin(np.mean(((shifted-target)/scale)**2,axis=1),axis=0)
        pct=lambda e:round(float((1-e/e0)*100),5)
        stats=dict(case=case,ref=refname,delta_H_nm=grid[i],shift_removed_pct=pct(es[i]),
                   gain_removed_pct=pct(eg[1500]),shift_plus_gain_removed_pct=pct(eg[j]),
                   joint_delta_H_nm=grid[j],initial_rms_pct=100*norm(diff),
                   after_shift_rms_pct=100*np.sqrt(es[i]),after_gain_rms_pct=100*np.sqrt(eg[1500]),
                   joint_rms_pct=100*np.sqrt(eg[j]))
        for c,w in enumerate(WL):
            stats[f'gain_{w}']=gs[1500,c]
            stats[f'independent_shift_nm_{w}']=grid[k[c]]
            stats[f'change_at_280_pct_{w}']=100*(target[6,c]/base[6,c]-1)
        results.append(stats)
        print(case,grid[i],pct(es[i]),pct(eg[1500]),pct(eg[j]),grid[j],
              'rms%',round(100*norm(diff),3),round(100*np.sqrt(es[i]),3),
              round(100*np.sqrt(eg[1500]),3),'solo',grid[k],'gain',gs[1500].round(4))
        for a,h in enumerate(HS):
            for c,w in enumerate(WL):
                curves.append(dict(case=case,H_nm=h,wl_nm=w,base=base[a,c],perturbed=target[a,c],
                              fitted_shift=shifted[i,a,c],fitted_scale=base[a,c]*gs[1500,c],
                              fitted_both=shifted[j,a,c]*gs[j,c]))
    write('metrics',results)
    write('aligned',curves)
    # Separate k and thickness changes of the flat absorbing film.
    b=mat(db,'base',HS)
    s=np.sqrt(np.mean(b**2,axis=0))
    k=mat(db,'cap_k',HS)
    d=mat(db,'cap_d',HS)
    dm=mat(db,'cap_d_minus',HS)
    km=mat(db,'cap_k_minus',HS)
    delta=np.arange(0,2501)/1000.
    t=delta[:,None,None]/2.5
    est=b+(d-dm)*t/2+(d+dm-2*b)*t*t/2
    mse=np.mean(((est-k)/s)**2,axis=(1,2))
    r=np.argmin(mse)
    print('change k vs change thickness, cosine',cos((k-b)/s,(d-b)/s),'centered cosine',cos((k-km)/s,(d-dm)/s))
    print('same kd RMS%, max relative gap%',100*norm((k-d)/s),100*np.max(np.abs(d/k-1)))
    print('quadratic local d fit nm',delta[r],'RMS%',np.sqrt(mse[r])*100,'explains %',100*(1-mse[r]/mse[0]))
    ratio=abs(d/k-1)*100
    print('k vs d relative gap max by colour %',ratio.max(axis=0))
    print('at H=280')
    for name in ['base','cap_k','cap_d','cap_n','pr','wall','fill_n']:
        a=mat(db,name,[280])[0]
        print(name,'WQ%',(100*a).round(6),'change%',((a/b[6]-1)*100).round(3))
    print('H+5 versus 280 %',100*(b[7]/b[6]-1))
    print('H-5 versus 280 %',100*(b[5]/b[6]-1))
    print('H+1 versus 280 %',100*(shift(mat(db,'base',SPAN),1)[0,6]/b[6]-1))
    print('k+0.03 first-order equiv H per colour nm',(k[6]-b[6])*10/(b[7]-b[5]))
    # Check a known shift against the unperturbed, independently sampled curve.
    for dh in (-10,-5,0,5,10):
        assert np.allclose(shift(mat(db,'base',SPAN),dh)[0],mat(db,'base',HS+dh),atol=1.e-13)

def checks(db):
    checks=[]
    for f in ['check28','checkZ']:
        test=read(f)
        for case in ['base','cap_k','cap_d','cap_n','pr','wall','fill_n']:
            heights=sorted({h for tag,h,w in test if tag==case})
            y=mat(db,case,heights)
            z=mat(test,case,heights)
            b=mat(db,'base',heights)
            a=mat(test,'base',heights)
            rel=y/b
            test_rel=z/a
            for i,h in enumerate(heights):
                for j,w in enumerate(WL):
                    checks.append(dict(check=f,case=case,H_nm=h,wl_nm=w,scan_WQ=y[i,j],check_WQ=z[i,j],
                        check_over_scan_minus_one_pct=100*(z[i,j]/y[i,j]-1),scan_effect_pct=100*(rel[i,j]-1),
                        check_effect_pct=100*(test_rel[i,j]-1),change_of_effect_pp=100*(test_rel[i,j]-rel[i,j])))
            print(f,case,heights,'max abs relative drift% by colour',np.max(abs(z/y-1)*100,axis=0).round(3),
                'max effect change in pp',np.max(abs(test_rel-rel)*100,axis=0).round(3))
    write('checks',checks)

def verify():
    rows=[]
    for name,heights in [('verify_d',HS),('verify28',np.array([275,280,285]))]:
        data=read(name)
        b,k,d=[mat(data,c,heights) for c in ('base','cap_k','fit_d')]
        cmp=read('scan' if name=='verify_d' else 'check28')
        for a,v in [('base',b),('cap_k',k)]:
            assert np.allclose(v[heights==280],mat(cmp,a,[280]),rtol=1e-9,atol=1e-13)
        s=np.sqrt(np.mean(b*b,axis=0))
        err0=norm((k-b)/s)
        err1=norm((k-d)/s)
        print(name,'k vs d, initial, final RMS% and removed%',100*err0,100*err1,100*(1-(err1/err0)**2))
        print('maximum relative difference%',100*np.max(abs(d/k-1),axis=0),'median%',100*np.median(abs(d/k-1)))
        for i,h in enumerate(heights):
            for j,w in enumerate(WL):
                rows.append(dict(dataset=name,H_nm=h,wl_nm=w,WQ0=b[i,j],WQ_k123=k[i,j],WQ_d102_23=d[i,j],
                    rel_k_pct=100*(k[i,j]/b[i,j]-1),rel_d_pct=100*(d[i,j]/b[i,j]-1),
                    rel_gap_pct=100*(d[i,j]/k[i,j]-1),gap_over_rms_pct=100*(d[i,j]-k[i,j])/s[j]))
        for alt in [b[heights==285], k[heights==280], d[heights==280]]:
            print('relative to 280%',(100*(alt/b[heights==280]-1)).round(4))
    write('absorption',rows)

if __name__=='__main__':
    db=read('scan')
    fit(db)
    if all((HERE/(f+'.csv')).exists() for f in ('check28','checkZ')):checks(db)
    if all((HERE/(f+'.csv')).exists() for f in ('verify_d','verify28')):verify()
