from pathlib import Path
import os,sys,tempfile,time,json,csv
os.environ.update(OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1",OMP_NUM_THREADS="1")
ROOT=Path(os.environ.get('MERIDIAN_SOURCE','Meridian'))
sys.path.insert(0,str(ROOT))
from markstudio import Project,Material,calculate
def one(mark='P',H=280,n=1.80,k=1.20,d=100,M=20,N=4,pr=70,angle=90):
    j=Project.open(ROOT/'research/BF-Polar-convergence/Polar-WQ-Check/Polar-115-70-control.json')
    j.target.polar_zones=j.target.polar_bump='REF'
    if mark!='P':
        j.target.kind='Segment' if mark=='S' else 'PeriodicSegment'
        j.target.fine=200 if mark=='S' else 260
        j.target.fill=.23
        j.target.segment_angle=0 if mark=='S' else 45
        j.target.polar_zones=j.target.polar_bump="XY"
    j=j.with_step(10,nm=float(H)).with_step(14,nm=float(d)).with_step(15,nm=float(pr)).with_profile(10,angle=float(angle))
    j=j.bind('Trial100',Material('trial','v1','example',tuple((w,n,k) for w in (532,635,780,840,850))))
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/'sim'
        j.export(p,lean=True,z_mode='fast',representation='vector',last=850)
        cfg=json.loads((p/'simulation.json').read_text())
        rows=calculate(p,M,N,basis="rectangle",window="rect",factorization="normal",normal_step_nm=2.)

        return rows
from itertools import product
from concurrent.futures import ProcessPoolExecutor
import argparse
def params():
    sets=[]
    for m in 'PSD':
        for h in [279,281,277,288,290,274,276]:
            sets.append((m,h,1.8,1.2,100))
        for h in (283.75,284.,284.25):
            sets.append((m,h,1.8,1.227,100))
        for h in (280,284):
            for n in (1.77,1.83):
                sets.append((m,h,n,1.2,100))
            for pr,angle in [(67,90),(73,90),(70,89.5)]:
                sets.append((m,h,1.8,1.2,100,20,4,pr,angle))
        for h,k,d in product([280,284,278,282,286],[1.2,1.23,1.17,1.185,1.215],[100,102.24,97.76,98.88,101.12]):
            sets.append((m,h,1.8,k,d))
    for m in 'PSD':
        for h,k,d in [(280,1.2,100),(284,1.2,100),(284,1.23,100),(284,1.20,102.24),(284,1.227,100)]:
            sets.append((m,h,1.8,k,d,28,6))
    return sets
def worker(row):
    key,params=row
    mark,H,n,k,d,M,N,pr,angle=(params+(20,4,70,90)[len(params)-5:])
    rows=one(*params)
    assert all(abs(v['WQ']-2*v['R_plus']/.29)<1e-10 for v in rows)
    return [dict(job=key,mark=mark,H=H,n=n,k=k,d=d,M=M,N=N,pr=pr,angle=angle,**{c:w[c] for c in ('wavelength_nm','wafer_axis','m','R_plus','R_minus','WQ')},order_n=w['n']) for w in rows]
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--jobs',type=int,default=4)
    ap.add_argument('--out',type=Path,default=Path('rcwa_new.csv'))
    args=ap.parse_args()
    if not (ROOT/'markstudio').is_dir():raise ValueError("Set MERIDIAN_SOURCE to the Meridian directory")
    tasks=params()
    written=set()
    if args.out.exists():
        with args.out.open(newline='') as fp:written=set(int(q['job']) for q in csv.DictReader(fp))
    todo=[(i,v) for i,v in enumerate(tasks) if i not in written]
    t=time.time()
    with ProcessPoolExecutor(args.jobs) as e, args.out.open('a',newline='') as fp:
        w=None
        for j,rows in enumerate(e.map(worker,todo),1):
            if not w:
                w=csv.DictWriter(fp,fieldnames=list(rows[0]))
                if not written:w.writeheader()
            w.writerows(rows);fp.flush()
            if j%5==0 or j==1:print(j,'/',len(todo),round(time.time()-t,1),'s',flush=True)

