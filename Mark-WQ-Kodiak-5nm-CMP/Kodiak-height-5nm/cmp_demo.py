"""Generate a 5 nm smooth oxide dishing profile with new Meridian CMP."""
from run import *
try:
    from markstudio import Step
except ModuleNotFoundError:
    from meridian import Step
def smooth(m,mode,M,N,n=6):
    base,f=load(m)
    assert mode in ('coarse','dual')
    case='CMP_'+mode
    if n!=6:case+=f'_z{n}'
    h=5.
    profile=dict(dish_nm=h,span_nm=250.,fine_dish_nm=h if mode=='dual' else 0.,fine_span_nm=12.,slices=n)
    if m=='P':profile.update(zone_blend_nm=12.)
    p=base.with_step(12,nm=40.,name='SiO₂ 过填至 Z = 40 nm')
    p.recipe.steps[12]=Step('cmp','',10,name='氧化层 CMP 残余起伏',profile=profile)
    p=p.with_step(14,name='Kodiak 代理层 Trial100 等厚',profile={'transfer':1.})
    # Layer-cake integral: average of smoothstep(r/L) by integrating
    # 6t(1-t) times the in-plane area at inward distance t*L.
    s=p.build(step=13).states[-1].interfaces
    cut=s.last.cut
    def mean(order):
        x,wt=np.polynomial.legendre.leggauss(order)
        return float(sum(patch.dish*3.*w*t*(1.-t)*patch.inner(patch.span*t).intersection(s.cell).area/s.cell.area
                     for patch in cut.grooves if patch.dish for t,w in zip(.5*x+.5,wt)))
    d=mean(24)
    print(m,mode,'mean depth',d,'12-point',mean(12),cut.notes,flush=True)
    p=p.with_step(13,nm=10.+d).with_step(15,nm=70.-d,name='PR 顶面平坦',profile={'transfer':0.})
    p.recipe.name=m+' / '+case
    save_project(p,m,case)
    path=ROOT/'runs'/f'{m}_{M}_{N}'/case
    st=p.build()
    face=st.states[13].interfaces.last
    assert abs(face.peak-face.low-5)<1.e-5 and abs(st.states[-1].peak-180)<1.e-5
    print('geometry',m,face.peak,face.low,flush=True)
    p.export(path,lean=True,z_mode='fast',representation='vector',last=850,swap=False)
    ans=calculate(path,M,N,basis='rectangle',window='rect',factorization='normal',normal_step_nm=2.,cache=ModeCache(max_mb=800,workers=1))
    with (path/'done.csv').open('w',encoding='utf-8',newline='')as out:
        w=csv.writer(out)
        w.writerow('mark,M,N,case,Si_fraction,oxide_pv_nm,trial_pv_nm,pr_pv_nm,ox_hi,ox_lo,ox_mean,k_hi,k_lo,k_mean,pr_hi,pr_lo,pr_mean,wl_nm,axis,WQ,WQ_pct,Rplus,Rminus'.split(','))
        for r in ans:
            w.writerow([m,M,N,case,f,5,5,0,10+d,5+d,10,110+d,105+d,110,180,180,180,r['wavelength_nm'],r['wafer_axis'],r['WQ'],r['WQ']*100,r['R_plus'],r['R_minus']])
    print('WQ%',m,mode,[round(v['WQ']*100,7)for v in ans],flush=True)
if __name__=='__main__':
    smooth(sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),*map(int,sys.argv[5:]))
