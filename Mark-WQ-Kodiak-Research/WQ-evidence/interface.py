"""Sensitivity experiment for the PH-Worked-Case synthetic stack only. No wafer measurements."""
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np,sys,os,csv
from concurrent.futures import ProcessPoolExecutor
BASE=Path(__file__).resolve().parent
WORK=BASE.parents[1]
os.environ.setdefault("MERIDIAN_SOURCE",str(WORK/'Meridian'))
CASEDIR=Path(os.environ.get("PH_WORKED_CASE",WORK/'ChatGPT-Discussions'/'Mark-WQ-Mechanism-Diagnosis'/'PH-Worked-Case'))
sys.path.insert(0,str(CASEDIR/'code'))
from forward import job,calculate,ModeCache
def relief(t,step):
    # Below cap/PR: use the actual highest Si/oxide in-plane pattern from the example.
    i=len(t['column_materials'])-4
    assert list(t['materials'])==['Air','Si','SiO2','Trial100','PR'] and t['z_edges_nm'][-2]==110
    if step==0:return t,0.0
    start,end=t['slice_offsets'][i:i+2]
    assert list(t['column_materials'][i])==[1,2]
    ar=t['edges_uv_nm']
    ea,eb,ec=t['edge_offsets'][start:end+1]
    frac=np.linalg.det(ar[ea:eb]).sum()/2/np.linalg.det(t['lattice_vectors_nm'])
    assert 0<frac<1 and abs(np.linalg.det(ar[ea:ec]).sum()/2/np.linalg.det(t['lattice_vectors_nm'])-1)<1e-6
    hh=step*(1-frac);ll=-step*frac
    assert abs(frac*hh+(1-frac)*ll)<1e-10
    z=t['z_edges_nm'];t=t.copy();t['z_edges_nm']=np.r_[z[:-2],110+min(hh,ll),110+max(hh,ll),z[-1]]
    sequence=list(range(len(z)-2))+[i,len(z)-2]
    geos=[];off=[0];soff=[0];labels=[]
    for ii,old in enumerate(sequence):
        a,b=t['slice_offsets'][old:old+2]
        for j in range(a,b):
            s,e=t['edge_offsets'][j:j+2];geos.append(ar[s:e]);off.append(off[-1]+e-s)
        soff.append(soff[-1]+b-a)
        labels.append(([3,4] if step>0 else [4,3]) if ii==len(sequence)-2 else t['column_materials'][old])
    t.update(edges_uv_nm=np.vstack(geos),column_materials=np.array(labels,dtype='int32'),edge_offsets=np.array(off),slice_offsets=np.array(soff))
    return t,frac
def solve(args):
    m,M,N=args
    cache=ModeCache(max_mb=730,workers=1)
    rows=[]
    with TemporaryDirectory() as folder:
        p=Path(folder)/'sim'
        project,_=job(m)
        project.export(p,lean=True,z_mode='fast',representation='vector',last=850,swap=False)
        file=p/'rcwa-vector.npz'
        with np.load(file) as data: original=dict(data)
        for step in [0,2,-2,1,-1,5,-5]:
            updated,frac=relief(original,step)
            np.savez_compressed(file,**updated)
            ans=calculate(p,M,N,basis='rectangle',window='rect',factorization='normal',normal_step_nm=2.,cache=cache)
            if not step: ref={r['wavelength_nm']:r['WQ'] for r in ans}
            for r in ans:
                wl=r['wavelength_nm'];a=r['WQ'];b=ref[wl]
                assert a>0
                rows.append([m,M,N,step,wl,r['wafer_axis'],b*100,a*100,(a-b)*100,(a/b-1)*100,r['R_plus'],r['R_minus']])
    return rows
if __name__=="__main__":
    with ProcessPoolExecutor(3) as pool,(BASE/'interface.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f);w.writerow('mark,M,N,step_Si_minus_fill_nm,wl_nm,axis,baseline_WQ_pct,modified_WQ_pct,delta_pp,change_pct,Rplus,Rminus'.split(','))
        for rows in pool.map(solve,[(m,M,N) for M,N in [(20,4),(28,6),(32,7)] for m in 'SPD']):
            w.writerows(rows);f.flush()
            print(rows[0][:3],[(r[4],round(r[9],1)) for r in rows[4:8]],flush=True)
