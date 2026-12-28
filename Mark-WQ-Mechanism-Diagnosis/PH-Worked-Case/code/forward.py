"""Reproduce the design library with the local Meridian checkout. See README."""
from pathlib import Path
from tempfile import TemporaryDirectory
from concurrent.futures import ProcessPoolExecutor,as_completed
import os,sys,csv,time,json,math,argparse
D=Path(__file__).resolve().parents[1]
os.environ.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1',PYTHONUTF8='1')
root=Path(os.environ.get('MERIDIAN_SOURCE',D.parents[1]/'Meridian'))
sys.path.insert(0,str(root))
from markstudio import Project,Material,calculate
from markstudio.rcwa import ModeCache
from markstudio.delivery import reference
W=[532,635,780,850]
baseH={'S':271.,'P':274.,'D':269.}
baseN=[2.1,2.0,1.9,1.85];baseK=[2.1,1.05,.90,.82]
def job(m,h=0.,d=0.,p=0.,dn=0.,dk=0.,pn=0.,switch=False,angle=90.):
    j=Project.open(D/'01-input/template.json')
    j.target.polar_zones=j.target.polar_bump='REF'
    if m!='P':
        j.target.kind='Segment' if m=='S' else 'PeriodicSegment'
        j.target.fine=200 if m=='S' else 260
        j.target.fill=.23
        j.target.segment_angle=0 if m=='S' else 45
        j.target.polar_zones=j.target.polar_bump='XY'
    j=j.with_step(10,nm=baseH[m]+h).with_step(14,nm=100.+d).with_step(15,nm=70.+p).with_profile(10,angle=angle)
    sp={w:(n+dn,k+(dk[i] if isinstance(dk,(list,tuple)) else dk)) for i,(w,n,k) in enumerate(zip(W,baseN,baseK))}
    sp[840]=sp[850]
    j=j.bind('Trial100',Material('trial','PH1','teaching',tuple((w,*sp[w]) for w in sorted(sp))))
    if pn:
        j=j.bind('PR',Material('pr_variant','PH1','teaching',tuple((w,reference('PR',w).real+pn,reference('PR',w).imag) for w in sorted(sp))))
    j.optics.update(last=850,swap=switch,representation='vector',z_mode='fast',window='rect',factorization='normal',normal_step_nm=2.)
    return j,sp
def solve(m,tag,M,N,cache,opts):
    sw=opts.get('switch',False)
    j,sp=job(m,**opts)
    with TemporaryDirectory() as tmp:
        f=Path(tmp)/'sim'
        j.export(f,lean=True,z_mode='fast',representation='vector',last=850,swap=sw)
        if tag=='base' and M==20:
            j.save(D/f'01-input/{m}.json')
            import shutil
            shutil.copyfile(f/'rcwa-vector.npz',D/f'01-input/{m}-geometry.npz')
            shutil.copyfile(f/'nk.csv',D/f'01-input/{m}-materials.csv')
        rr=calculate(f,M,N,basis='rectangle',window='rect',factorization='normal',normal_step_nm=2.,cache=cache)
    assert ''.join(r['wafer_axis'] for r in rr)==('XYXY' if sw else 'YXYX')
    arr=[]
    for r in rr:
        w=r['wavelength_nm']
        te=r['TE_real']**2+r['TE_imag']**2
        tm=r['TM_real']**2+r['TM_imag']**2
        assert abs(te+tm-r['R_plus'])<1e-11 and abs(r['WQ']-2*r['R_plus']/.29)<1e-10 and r['WQ']>0
        arr.append(dict(case=tag,mark=m,M_cut=M,N_cut=N,h_nm=baseH[m]+opts.get('h',0.),d_nm=100+opts.get('d',0.),pr_nm=70+opts.get('p',0.),dn_pr=opts.get('pn',0.),wl=w,axis=r['wafer_axis'],n=sp[w][0],k=sp[w][1],order_m=r['m'],order_n=r['n'],Rp=r['R_plus'],Rm=r['R_minus'],TE=te,TM=tm,WQ=r['WQ']))
    return arr
def group(args):
    m,M,N,items=args
    cache=ModeCache(max_mb=700,workers=1)
    return [r for name,opts in items for r in solve(m,name,M,N,cache,opts)]
def run(tasks,out,workers):
    t=time.time()
    if out.exists() and out.stat().st_size:raise FileExistsError('Use a fresh output path')
    rows=[]
    with ProcessPoolExecutor(workers) as pool,out.open('w',newline='') as f:
        for i,task in enumerate(as_completed([pool.submit(group,u) for u in tasks])):
            rs=task.result()
            if i==0:
                writer=csv.DictWriter(f,fieldnames=list(rs[0]));writer.writeheader()
            writer.writerows(rs);f.flush();rows+=rs
            print(i+1,'/',len(tasks),'groups',len(rows)//4,'cases',round(time.time()-t,1),'s',flush=True)
    return rows
def tasks(phase):
    if phase=='pilot':
        for m in 'SPD':yield (m,20,4,[('base',{}),('orth',dict(switch=True))])
    else:
        from plan import select
        yield from select(phase)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('phase')
    ap.add_argument('--workers',type=int,default=4)
    ap.add_argument('--out',type=Path)
    a=ap.parse_args()
    run(list(tasks(a.phase)),a.out or D/'02-rcwa'/(a.phase+'.csv'),a.workers)


