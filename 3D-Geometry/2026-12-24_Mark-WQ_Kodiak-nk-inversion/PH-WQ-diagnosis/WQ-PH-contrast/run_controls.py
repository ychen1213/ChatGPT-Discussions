"""Extra hypotheses on the same illustrative geometries, with no field data."""
from run_example import HERE
from forward import ROOT,Project,Material,calculate
from markstudio.delivery import reference
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from tempfile import TemporaryDirectory
import csv
names=[('S',280,100),('P',280,100),('D',280,100),('S',290,100),('S',280,105),('S',280,110)]
def solve_extra(task):
    M,N,kind,i=task
    mark,H,d=names[i]
    j=Project.open(ROOT/'research/BF-Polar-convergence/Polar-WQ-Check/Polar-115-70-control.json')
    j.target.polar_zones=j.target.polar_bump='REF'
    if mark!='P':
        j.target.kind='Segment' if mark=='S' else 'PeriodicSegment'
        j.target.fine=200 if mark=='S' else 260
        j.target.fill=.23
        j.target.segment_angle=0 if mark=='S' else 45
        j.target.polar_zones=j.target.polar_bump="XY"
    j=j.with_step(10,nm=float(H)).with_step(14,nm=float(d)).with_step(15,nm=70.).with_profile(10,angle=90.)
    waves=(532,635,780,840,850)
    j=j.bind('Trial100',Material('trial','v1','example',tuple((w,1.8,1.2) for w in waves)))
    if kind in ['pr','check']:
        dn=.05 if kind=='pr' else 0.
        j=j.bind('PR',Material('pr_variation','study','example',tuple((w,reference('PR',w).real+dn,reference('PR',w).imag) for w in waves)))
    with TemporaryDirectory() as tmp:
        p=Path(tmp)/'sim'
        j.export(p,lean=True,z_mode='fast',representation='vector',last=850,swap=(kind=='swap'))
        rows=calculate(p,M,N,basis='rectangle',window='rect',factorization='normal',normal_step_nm=2.)
    assert ''.join(a['wafer_axis'] for a in rows)==('XYXY' if kind=='swap' else 'YXYX')
    return [dict(M=M,N=N,variation=kind,condition=['S','P','D','H10','d5','d10'][i],mark=mark,H_nm=H,film_nm=d,wl_nm=a['wavelength_nm'],axis=a['wafer_axis'],WQ=a['WQ']) for a in rows]
if __name__=='__main__':
    tasks=[(M,N,kind,i) for M,N in [(20,4),(28,6)] for kind in ('check','pr','swap') for i in range(1 if kind=='check' else 6)]
    with ProcessPoolExecutor(4) as pool,(HERE/'extra.csv').open('w',newline='') as f:
        for ix,out in enumerate(pool.map(solve_extra,tasks)):
            if ix==0:
                writer=csv.DictWriter(f,list(out[0]))
                writer.writeheader()
            writer.writerows(out)
            f.flush()
            print(ix+1, 'of',len(tasks),flush=True)
