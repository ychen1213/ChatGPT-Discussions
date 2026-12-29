"""Rebuild the paired teaching tables only. Flags, distances, axes and units are case specific."""
from pathlib import Path
import csv, math, sys
import numpy as np
from collections import Counter
from ph import save,read,fields
def prepare(src,out,part):
    table=read(src/(part+'_raw.csv')); idx={};keep=[];reps=[];reject=[];bad=[]; weak=[]
    for r in table:
        w,s,j,m,c=(r[k] for k in ('wafer','field','rep','mark','channel'))
        if any((r['recipe']!='PH-01',r['tool']!='A',j not in ('1','2'),m not in ('S','P','D'),c not in ('C1','C2','C3','C4'))):
            raise ValueError('Unexpected recipe, mark, measurement or channel. Edit the teaching checks for your export.')
        ci=int(c[-1])-1
        if float(r['wl_nm'])!=[532,635,780,850][ci] or r['axis']!='YXYX'[ci]:raise ValueError('Source channel changed')
        key=(w,s,j,m,c)
        if key in idx and idx[key]!=r:raise ValueError('Conflicting duplicate '+str(key))
        idx[key]=r
    def one(w,s,j):
        items=[idx.get((w,s,j,c[0],'C'+c[1])) for c in fields]
        if None in items:return 'missing',[]
        v=np.array([float(r['wq_pct']) for r in items])/100
        if not np.isfinite(v).all() or min(v)<=0 or any(r['flag']!='OK' for r in items):return 'invalid',[]
        xy=np.array([[float(r['x_mm']),float(r['y_mm'])] for r in items])
        if not np.isfinite(xy).all() or np.linalg.norm(xy-xy[0],axis=1).max()>.30 or max(np.ptp(block,axis=0).max() for block in np.split(xy,3))>1e-6:return 'coordinate',[]
        return 'ok',[*xy[0],*v]
    for w,s in sorted(set(k[:2] for k in idx if k[2]=='1')):
        for m in 'SPD':
            z=idx.get((w,s,'1',m,'C1'))
            if z:weak.append([w,s,m,z['flag'],z['wq_pct']])
        cause,a=one(w,s,'1')
        if cause!='ok':reject.append([w,s,cause]);continue
        keep.append([w,s,*a])
        if (w,s) in {(u,t) for u,t,j,_,_ in idx if j=='2'}:
            cause,b=one(w,s,'2')
            if cause=='ok' and np.linalg.norm(np.subtract(a[:2],b[:2]))<1e-6:
                reps.append([w,s,*list(100*np.log(np.divide(a[2:],b[2:])))])
            else:bad.append([w,s,cause if cause!='ok' else 'repeat coordinate'])
    save(out/(part+'.csv'),['wafer','site','x','y',*fields],keep)
    save(out/(('' if part=='train' else 'test_')+'repeats.csv'),['wafer','site',*fields],reps)
    save(out/(part+'_reject.csv'),['wafer','site','cause'],reject+bad)
    save(out/(part+'_weak.csv'),['wafer','site','mark','flag','wq_pct'],weak)
    print(part,len(table),'rows,',len(table)-len(idx),'duplicates,',len(keep),'usable sites,',len(reps),'pairs,',dict(Counter(a[2] for a in reject)))
if __name__=='__main__':
    src,out=map(Path,sys.argv[1:3]);out.mkdir(parents=True,exist_ok=False)
    for p in ('train','test'):prepare(src,out,p)
