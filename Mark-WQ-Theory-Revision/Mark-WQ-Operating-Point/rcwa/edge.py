"""Optional direct calculation. Set MERIDIAN_SOURCE. No production data."""
from pathlib import Path
import os,sys,csv,tempfile,time
from concurrent.futures import ProcessPoolExecutor
root=Path(__file__).resolve().parents[1]
os.environ.setdefault("MERIDIAN_SOURCE",str(root.parents[1]/"Meridian"))
from run import load,shape,calculate,ModeCache,CASES
def sweep(task):
    m,M,N=task
    more="--extend" in sys.argv
    prefix='verify' if M==32 else ('outer' if more else 'edge')
    fpath=Path(os.environ.get("WQ_OUT",root/'input'))/f'{prefix}_{m}{M}.csv'
    if fpath.exists():raise FileExistsError(fpath)
    t=time.time()
    base,f=load(m)
    cache=ModeCache(max_mb=850,workers=1)
    grid=list(range(22,35,2)) if M==20 else list(range(24,33,2))
    cases=[(v,0) for v in grid]+[(v,d) for v in grid if M==20 or 26<=v<=30 for d in [-1,1]]
    if more:
        first=36 if M==20 else 34
        cases=[(v,0) for v in range(first,41,2)]+[(v,d) for v in range(first-2,39,2) for d in [-1,1]]
    if M==32:cases=[(32,0),(36,0),(34,-1),(34,1),(34,0)]
    with fpath.open('x',encoding='utf8',newline='') as file:
        wr=csv.writer(file)
        wr.writerow(['mark','M','N','u_nm','delta_d_nm','wl','axis','WQ'])
        for v,d in cases:
            u=v/10
            CASES['pv']=(u,u,0)
            j=shape(base,f,'pv').with_step(14,nm=100.+d)
            model=j.build()
            for ix,pv,z0 in [(13,u,10),(14,u,110+d),(15,0,180+d)]:
                face=model.states[ix-1].interfaces.last
                assert abs((face.peak-face.low)-pv)<1e-5 and abs(face.peak-(1-f)*pv-z0)<1e-5
            with tempfile.TemporaryDirectory() as path:
                p=Path(path)/'case'
                j.export(p,lean=True,z_mode='fast',representation='vector',last=850,swap=False)
                a=calculate(p,M,N,basis='rectangle',window='rect',factorization='normal',normal_step_nm=2.,cache=cache)
            assert [r['wavelength_nm'] for r in a]==[532,635,780,850]
            assert ''.join(r['wafer_axis'] for r in a)=='YXYX'
            for r in a:
                assert r['WQ']>0 and abs(r['WQ']-2*r['R_plus']/.29)<1e-10
                wr.writerow([m,M,N,u,d,r['wavelength_nm'],r['wafer_axis'],r['WQ']])
            file.flush()
            print(m,M,u,d,round(time.time()-t,2),flush=True)
if __name__=='__main__':
    tasks=[(m,M,N) for M,N in [(28,6),(20,4)] for m in 'SPD']
    if '--verify' in sys.argv:tasks=[(m,32,7) for m in 'SPD']
    with ProcessPoolExecutor(6) as e:list(e.map(sweep,tasks))
