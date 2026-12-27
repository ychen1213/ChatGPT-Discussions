r"""Synthetic BF Polar height experiment, locally reproducible from the optical workspace.
Usage from workspace: .\Meridian\.venv\Scripts\python.exe -B output\Mark-height-sensitivity\scan.py
No external wafer measurements. The trial optical constants are arbitrary.
"""
from pathlib import Path
import os, sys, csv, argparse, time, tempfile, concurrent.futures
for var in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[var]='1'
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=Path(os.environ.get('MERIDIAN_SOURCE',HERE.parents[1]/'Meridian')).resolve()
STUDY=ROOT/'research'/'BF-Polar-convergence'
CHECK=STUDY/'Polar-WQ-Check'
sys.path.insert(0,str(CHECK/'source'))
import polar_check as pc
sys.path.insert(0,str(ROOT))
from markstudio import Project
old_upper=pc.upper
old_read=pc.rc.read_materials
old_co=pc.coefficients
WL=(532,635,780,850)
# Flat top film trials, same buried geometry. Only one of n, k, d, PR is changed.
BASE=(1.8,1.2,100.,70.)
TRIALS=dict(base=BASE,cap_n=(1.83,1.2,100.,70.),cap_k=(1.8,1.23,100.,70.),
            cap_d=(1.8,1.2,102.5,70.),pr=(1.8,1.2,100.,73.),
            cap_n_minus=(1.77,1.2,100.,70.),cap_k_minus=(1.8,1.17,100.,70.),
            cap_d_minus=(1.8,1.2,97.5,70.),pr_minus=(1.8,1.2,100.,67.),
            weak=(1.8,.05,100.,70.),weak_k=(1.8,.08,100.,70.))

def compute(task):
    H,angled,M,N,z,colors,fill,fit_d=task
    start=time.perf_counter()
    results=[]
    job=Project.open(CHECK/'Polar-115-70-control.json')
    job.target.polar_zones=job.target.polar_bump='REF'
    job=job.with_step(10,nm=float(H)).with_profile(10,angle=89.5 if angled else 90.)
    with tempfile.TemporaryDirectory(dir=HERE) as dirname, pc.threadpool_limits(1):
        folder=Path(dirname)/'cell'
        job.export(folder,lean=True,z_mode=z,representation='vector')
        # The harmonics of the structure do not vary with wavelength or index.
        const=old_co(folder,M,N,'normal',2.,'rect')
        pc.coefficients=lambda *args:const
        tbl=old_read(folder)
        assert np.isclose(const[1]['z_edges_nm'][1],-H)
        for s in ([0,.02] if (not angled and fill) else [0]):
            # Shift the refractive index of the groove fill only. Explicitly
            # restore the original oxide in the uniform 10 nm cap below.
            shifted={w:{**row,'SiO2':row['SiO2']+s} for w,row in tbl.items()}
            pc.rc.read_materials=lambda _:shifted
            trials={'wall':BASE} if angled else ({'fill_n':BASE} if s else TRIALS)
            if fit_d:
                trials={'base':BASE,'cap_k':TRIALS['cap_k'],'fit_d':(1.8,1.2,102.23,70.)}
            for w in colors:
                def upper(layers,g2,k0):
                    assert np.allclose([t for e,t in layers],[10.,100.,70.])
                    assert np.isclose(layers[0][0],shifted[w]['SiO2']**2)
                    assert np.isclose(layers[1][0],complex(cur[0],cur[1])**2)
                    return old_upper([(tbl[w]['SiO2']**2,10.),(layers[1][0],cur[2]),
                                      (layers[2][0],cur[3])],g2,k0)
                pc.upper=upper
                cur=None
                def options():
                    nonlocal cur
                    for tag,cur in trials.items():
                        yield tag,{'Trial100':complex(cur[0],cur[1])}
                data=pc.analyze(folder,M,N,dx=2.,wl=w,options=options(),fold=True)
                for row,_ in data:
                    tag=row['tag']
                    n,k,d,pr=trials[tag]
                    assert row['WQ']>0 and np.isclose(row['WQ'],row['minus'],rtol=1e-6,atol=1e-11)
                    results.append(dict(H_nm=H,case=tag,wl_nm=w,pol=row['wafer_axis'],WQ=row['WQ'],
                                   n=n,k=k,d_nm=d,PR_nm=pr,fill_n=shifted[w]['SiO2'].real,
                                   angle_deg=89.5 if angled else 90.,M_order=M,N_order=N,z=z,layers=row['z_layers']))
        pc.upper,pc.rc.read_materials,pc.coefficients=old_upper,old_read,old_co
    return H,angled,results,round(time.perf_counter()-start,2)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--mn',nargs=2,type=int,default=(20,4))
    ap.add_argument('--z',choices=['fast','auto','fine'],default='fast')
    ap.add_argument('--wl',nargs='+',type=int,default=WL)
    ap.add_argument('--jobs',type=int,default=5)
    ap.add_argument('--range',nargs=3,type=int,default=[230,330,5])
    ap.add_argument('--no-wall',action='store_true')
    ap.add_argument('--no-fill',action='store_true')
    ap.add_argument('--verify-d',action='store_true',
                    help='directly test d=102.23 nm against k=1.23 in the baseline film')
    ap.add_argument('--name',default='scan')
    args=ap.parse_args()
    if args.verify_d:
        args.no_fill=args.no_wall=True
        if args.name=='scan':args.name='verify_d'
    lo,hi,step=args.range
    heights=sorted(range(lo,hi+1,step),key=lambda h:abs(h-280))
    tasks=[(h,ang,*args.mn,args.z,args.wl,not args.no_fill,args.verify_d)
           for h in heights for ang in (False,True) if not ang or (not args.no_wall and 250<=h<=310)]
    now=time.perf_counter()
    rows=[]
    out=HERE/(args.name+'.csv')
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.jobs) as ex:
        todo=[ex.submit(compute,t) for t in tasks]
        for i,f in enumerate(concurrent.futures.as_completed(todo)):
            h,ang,r,seconds=f.result()
            print(i+1,'/',len(tasks),h,ang,seconds,'elapsed',round(time.perf_counter()-now,2),
                  [(x['wl_nm'],round(x['WQ']*100,8)) for x in r if x['case'] in ('wall','base')],flush=True)
            rows.extend(r)
            with out.open('w',newline='',encoding='utf-8-sig') as fp:
                w=csv.DictWriter(fp,fieldnames=list(rows[0]))
                w.writeheader()
                w.writerows(sorted(rows,key=lambda x:(x['H_nm'],x['wl_nm'],x['case'])))
    print(out)
if __name__=='__main__':main()
