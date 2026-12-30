"""Local distinguishability under different spectral assumptions, and paired wafer checks."""
from surface import *
def design(src,bank,out,wide=None):
    tr,te=readsets(src)
    out.mkdir(parents=True,exist_ok=False)
    models=surfaces(bank,tr.keys)
    if wide is not None:models.update(surfaces(wide,tr.keys))
    d=models['hd'];s=models['hs8' if 'hs8' in models else 'hs']
    if not np.allclose(d.h,s.h) or not np.allclose(d.y[:,1],s.y[:,1]):raise ValueError('Use a common nominal height curve')
    I=np.tile(np.eye(tr.k),(3,1))
    tab=[]
    for a in d.h:
        x=np.array([[a,0.]])
        h,jd=d.f(x)[1][0].T
        jk=s.f(x)[1][0,:,1]
        models0={'h_only':h[:,None],'h_k':np.column_stack([h,jk]),'h_k_each_color':np.column_stack([h,jk[:,None]*I]),
            'h_gain':np.column_stack([h,I]),'h_k_gain':np.column_stack([h,jk,I])}
        for k,J in models0.items():
            coeff=np.linalg.lstsq(J,jd,rcond=None)[0]
            e=jd-J@coeff
            tab.append([a,k,np.linalg.matrix_rank(J),*([coeff[0],coeff[1]] if k in ('h_k','h_k_gain') else [coeff[0],'']),
                100*energy(e)/energy(jd),rms(e),*(100*e)])
    write(out/'direction.csv',['h','alternative','rank','dh_per_d','s_per_d','residual_energy_pct','rms_per_nm',*tr.keys],tab)
    values=[];summary=[]
    for w,g in zip(te.ws,te.groups):
        z=te.z[g]
        errors=[]
        for f in (d,s):
            est=np.zeros_like(z)
            for held in np.array_split(np.arange(z.shape[1]),3):
                keep=np.setdiff1d(np.arange(z.shape[1]),held)
                _,p,_=fit(z,f,keep)
                est[:,held]=p[:,held]
            errors.append(est-z)
        a,b=errors
        values.append([w,rms(a),rms(b),rms(b)-rms(a),*(10000*(b*b-a*a).mean(0))])
    write(out/'by_wafer.csv',['wafer','hd','hs','hs_minus_hd',*['sqdiff_'+k for k in tr.keys]],values)
    rng=np.random.default_rng(8601)
    n=len(values)
    v=np.array([u[1:3] for u in values])
    ix=rng.integers(0,n,(5000,n))
    ws=np.sqrt((v[ix]**2).mean(1))
    dif=ws[:,1]-ws[:,0]
    delta=np.sqrt((v**2).mean(0))
    write(out/'by_wafer_summary.csv','n hd hs difference p025 p975 fraction_positive',
        [[n,*delta,delta[1]-delta[0],*np.percentile(dif,[2.5,97.5]),np.mean(dif>0)]])
if __name__=='__main__':design(*map(Path,sys.argv[1:5]))
