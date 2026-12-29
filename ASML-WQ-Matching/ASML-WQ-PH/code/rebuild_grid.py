"""Optional expensive RCWA refresh. Requires teaching PH-Worked-Case + Meridian source."""
import os,sys,csv
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
D=Path(__file__).resolve().parents[1]
wk=D.parents[2]
C=Path(os.environ.get('PH_WORKED_CASE',wk/'output/PH-Worked-Case'))
os.environ.setdefault('MERIDIAN_SOURCE',str(wk/'Meridian'))
sys.path.insert(0,str(C/'code'))
from forward import solve,ModeCache
def read(n):
    with (C/'02-rcwa'/n).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def worker(args):
    m,xs=args
    cache=ModeCache(max_mb=670,workers=1)
    rtn=[]
    for z,d in xs:
        t=z/100
        for pol in [0,1]:
            az=dict(dk=[t,t,-.35*t,-t],d=d,switch=bool(pol))
            ans=solve(m,'run',28,6,cache,az)
            rtn.extend([[t,d,pol,m,r['wl'],r['axis'],r['WQ'],'new'] for r in ans])
    return rtn
def main():
    f=read('fine.csv')+read('extra.csv')
    took={(-10,0):'tiltM',(10,0):'tiltP',(0,0):'base',(0,-2):'dm',(0,2):'dp',(10,-2):'sl_dm',(10,2):'sl_dp'}
    grid=[(z,d) for z in range(-15,16,5) for d in (-2,0,2)]
    rows=[]
    for (z,d),tag in took.items():
        for pol in [0,1]:
            for r in f:
                if r['case']==tag+('_Y' if pol else ''):
                    assert float(r['d_nm'])==100+d and int(r['M_cut'])==28 and int(r['N_cut'])==6
                    rows.append([z/100,d,pol,r['mark'],int(r['wl']),r['axis'],float(r['WQ']),tag])
    assert len(rows)==7*24
    path=D/'data'/'rcwa.csv'
    todo=[x for x in grid if x not in took]
    tasks=[(m,todo[i:i+3]) for i in range(0,len(todo),3) for m in 'PSD']
    with path.open('x',encoding='utf8',newline='') as out,ProcessPoolExecutor(5) as pool:
        wt=csv.writer(out);wt.writerow('t,dd,orth,mark,wl,axis,WQ,source'.split(','))
        wt.writerows(rows);out.flush()
        results=[pool.submit(worker,p) for p in tasks]
        for i,r in enumerate(as_completed(results)):
            outrows=r.result();wt.writerows(outrows);rows.extend(outrows);out.flush()
            print(i+1,len(tasks),len(rows),flush=True)
    assert len(rows)==len(set(tuple(x[:5]) for x in rows))==21*24
if __name__=='__main__':main()
