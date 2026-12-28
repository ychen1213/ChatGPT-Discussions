"""Require MERIDIAN_SOURCE and a working Meridian environment. Run from the case directory."""
from forward import one,ROOT
from concurrent.futures import ProcessPoolExecutor,as_completed
from pathlib import Path
import os,csv,sys,time,argparse
marks='PSD'
colors=[532,635,780,850]
truth={532:(2.34,.92),635:(2.16,.83),780:(1.96,.72),840:(1.9,.66),850:(1.89,.65)}
default={w:(1.80,1.20) for w in colors}
def workloads():
    for t,h,ds,cond,m,n in [
        ('base',280,100,default,20,4),('injected',280,100,truth,20,4),('hold',284,100,truth,20,4),
        ('baseHold',284,100,default,20,4),('thickness',280,102,truth,20,4),
        ('baseFine',280,100,default,28,6),('injFine',280,100,truth,28,6)]:
        for mark in marks:yield (t,mark,h,ds,m,n,cond)
    for i in range(13):
        for j in range(13):
            for mark in marks:
                yield ('grid%02d%02d'%(i,j),mark,280,100,20,4,{w:(round(1.2+.15*i,6),round(.3+.15*j,6)) for w in colors})
def work(a):
    tag,mark,h,d,m,b,T=a
    data=one(mark,H=h,d=d,M=m,N=b,spectrum=T)
    out=[]
    for v in data:
        c=int(v['wavelength_nm']);n,k=T[c]
        assert v['WQ']>0 and abs(v['WQ']-2*v['R_plus']/.29)<1e-10
        out.append(dict(run=tag,mark=mark,H_nm=h,film_nm=d,M_order=m,N_order=b,wl_nm=c,axis=v['wafer_axis'],order_m=v['m'],order_n=v['n'],n=n,k=k,WQ=v['WQ'],R_plus=v['R_plus'],R_minus=v['R_minus']))
    assert sorted(v['wl_nm'] for v in out)==colors
    return out
def execute(tasks,file,workers):
    start=time.time();seen=set();path=Path(file)
    if path.is_file():
        with path.open(newline='') as f:seen={(r['run'],r['mark']) for r in csv.DictReader(f)}
    tasks=[t for t in tasks if t[:2] not in seen]
    if not tasks:return
    assert (ROOT/'markstudio').is_dir()
    with ProcessPoolExecutor(workers) as pool,path.open('a',newline='') as f:
        w=None
        for i,job in enumerate(as_completed([pool.submit(work,t) for t in tasks]),1):
            out=job.result()
            if w is None:
                w=csv.DictWriter(f,fieldnames=list(out[0]))
                if not seen:w.writeheader()
            w.writerows(out);f.flush()
            if i%10==0 or i in (1,len(tasks)):print(i,len(tasks),round(time.time()-start,1),out[0]['run'],flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--workers',type=int,default=4)
    ap.add_argument('--out',default='rerun.csv')
    o=ap.parse_args()
    execute(workloads(),o.out,o.workers)
