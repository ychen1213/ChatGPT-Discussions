from pathlib import Path
import os,sys,tempfile,time,json,csv
os.environ.update(OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1",OMP_NUM_THREADS="1")
ROOT=Path(os.environ.get('MERIDIAN_SOURCE','Meridian'))
sys.path.insert(0,str(ROOT))
from markstudio import Project,Material,calculate
def one(mark='P',H=280,n=1.80,k=1.20,d=100,M=20,N=4,pr=70,angle=90,spectrum=None):
    j=Project.open(ROOT/'research/BF-Polar-convergence/Polar-WQ-Check/Polar-115-70-control.json')
    j.target.polar_zones=j.target.polar_bump='REF'
    if mark!='P':
        j.target.kind='Segment' if mark=='S' else 'PeriodicSegment'
        j.target.fine=200 if mark=='S' else 260
        j.target.fill=.23
        j.target.segment_angle=0 if mark=='S' else 45
        j.target.polar_zones=j.target.polar_bump="XY"
    j=j.with_step(10,nm=float(H)).with_step(14,nm=float(d)).with_step(15,nm=float(pr)).with_profile(10,angle=float(angle))
    j=j.bind('Trial100',Material('trial','v1','example',tuple((w,*spectrum.get(w,(n,k))) for w in (532,635,780,840,850)) if spectrum else tuple((w,n,k) for w in (532,635,780,840,850))))
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/'sim'
        j.export(p,lean=True,z_mode='fast',representation='vector',last=850)
        cfg=json.loads((p/'simulation.json').read_text())
        rows=calculate(p,M,N,basis="rectangle",window="rect",factorization="normal",normal_step_nm=2.)

        return rows
from itertools import product
from concurrent.futures import ProcessPoolExecutor
import argparse
