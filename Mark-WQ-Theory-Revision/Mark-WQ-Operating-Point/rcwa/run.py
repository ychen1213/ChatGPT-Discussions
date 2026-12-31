"""Re-run the synthetic 3-Mark stacks. Input: project snapshots in inputs/.
Launch from the source directory after setting MERIDIAN_SOURCE or install Meridian 0.3.3.
python run.py S 20 4       # also P and D. see README.md for additional cases.
"""
from pathlib import Path
import os, sys, time, csv, json, shutil
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[key]='1'
import numpy as np
if os.environ.get('MERIDIAN_SOURCE'):
    sys.path.insert(0, os.environ['MERIDIAN_SOURCE'])
try:
    from markstudio import Project,calculate,ModeCache
except ModuleNotFoundError:
    from meridian import Project,calculate,ModeCache

ROOT=Path(__file__).resolve().parent
# oxide/Kodiak, Kodiak/PR, PR/air peak-to-valley heights (nm)
CASES={'flat':(0,0,0),'both5_PR0':(5,5,0),'both5_PR5':(5,5,5),
       'both5_PR2p5':(5,5,2.5),'lower5':(5,0,0),
       'both1_PR0':(1,1,0),'both2_PR0':(2,2,0),'both3_PR0':(3,3,0),
       'both4_PR0':(4,4,0),'lower10_upper5':(10,5,0),'both10_PR0':(10,10,0),
       'fixed_tops5':(5,5,0),'fixed_tops5_PR5':(5,5,5)}
def load(m):
    base=Project.open(ROOT/'inputs'/(m+'.json'))
    # Determine f in the material plane immediately below Si top.
    state=base.build(step=11).states[-1]
    f=state.plane(-.001)['Si'].area/(state.width*state.height)
    assert .01<f<.95
    return base,f
def shape(base,f,case):
    a,b,c=CASES[case]
    comp=0 if case.startswith('fixed_') else 1-f
    T13=10.+comp*a
    T14=100.+comp*(b-a)
    T15=70.+comp*(c-b)
    r14=b/a if a else 1.
    r15=c/b if b else 0.
    j=base.with_step(12,nm=-a,name='SiO₂ 填充至沟内目标高度').with_step(
        13,nm=T13,name='SiO₂ 覆盖，保留台阶',profile={'transfer':1.}).with_step(
        14,nm=T14,name='Kodiak 代理层 Trial100',profile={'transfer':r14}).with_step(
        15,nm=T15,name='PR 顶面形貌传递',profile={'transfer':r15})
    j.recipe.name=base.target.kind+' / '+case
    return j
def save_project(j,m,case):
    p=ROOT/'jobs'/m
    p.mkdir(parents=True,exist_ok=True)
    j.save(p/(case+'.json'))
def run(m,M,N,cases):
    tic=time.perf_counter()
    base,f=load(m)
    print(m,M,N,'Si fraction',f,flush=True)
    cache=ModeCache(max_mb=1250,workers=1)
    dest=ROOT/'runs'/f'{m}_{M}_{N}'
    for case in cases:
        job=shape(base,f,case)
        if M==20:save_project(job,m,case)
        path=dest/case
        if (path/'done.csv').exists():continue
        path.mkdir(exist_ok=True,parents=True)
        model=job.build()
        a,b,c=CASES[case]
        zp=[]
        for num,pv,z0 in zip((13,14,15),(a,b,c),(10.,110.,180.)):
            face=model.states[num-1].interfaces.last
            assert abs((face.peak-face.low)-pv)<1.e-6
            mean=face.peak-(1-f)*pv
            if not case.startswith('fixed_'):assert abs(mean-z0)<1e-5
            zp.extend([face.peak,face.low,mean])
        job.export(path,lean=True,z_mode='fast',representation='vector',last=850,swap=False)
        res=calculate(path,M,N,basis='rectangle',window='rect',factorization='normal',normal_step_nm=2.,cache=cache)
        assert [r['wavelength_nm'] for r in res]==[532,635,780,850] and ''.join(r['wafer_axis'] for r in res)=='YXYX'
        assert all(np.isfinite(r['WQ']) and abs(r['WQ']-2*r['R_plus']/.29)<1e-10 for r in res)
        with (path/'done.csv').open('w',encoding='utf-8',newline='')as out:
            w=csv.writer(out)
            w.writerow('mark,M,N,case,Si_fraction,oxide_pv_nm,trial_pv_nm,pr_pv_nm,ox_hi,ox_lo,ox_mean,k_hi,k_lo,k_mean,pr_hi,pr_lo,pr_mean,wl_nm,axis,WQ,WQ_pct,Rplus,Rminus'.split(','))
            for r in res:
                w.writerow([m,M,N,case,f,a,b,c,*zp,r['wavelength_nm'],r['wafer_axis'],r['WQ'],r['WQ']*100,r['R_plus'],r['R_minus']])
        print(m,M,N,case,[round(r['WQ']*100,7) for r in res],round(time.perf_counter()-tic,2),'s',flush=True)
if __name__=='__main__':
    run(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4:] or list(CASES))
