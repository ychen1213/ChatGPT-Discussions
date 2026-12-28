"""Convert the teaching log to matched triples without reading hidden truth."""
from core import *
from collections import Counter
def clean(part):
    rows=read(part/'raw.csv')
    by={};log=[];low=[];reject=[];good=[];duplicates=0
    for r in rows:
        w,s,rp,m,c=r['wafer'],r['field'],r['rep'],r['mark'],r['channel']
        j=int(c[1:])-1
        assert 0<=j<4 and r['wl_nm']==str(waves[j]) and r['axis']=='YXYX'[j]
        assert r['tool']=='A' and r['recipe']=='PH-01' and rp in ['1','2'] and m in list(marks)
        k=(w,s,rp,m,c)
        if k in by:
            if by[k]!=r:raise ValueError('Conflicting duplicate '+str(k))
            duplicates+=1
        else:by[k]=r
    prim=sorted(set(k[:2] for k in by if k[2]=='1'))
    low=[[w,s,m,r['flag'],r['wq_pct']] for (w,s,rp,m,c),r in by.items() if rp=='1' and c=='C1']
    reps=[];rows4=[];first=None
    def group(w,s,rp):
        g=[by.get((w,s,rp,k[0],'C'+k[1])) for k in cols]
        if any(r is None for r in g):return 'missing',None
        if any(r['flag']!='OK' or not math.isfinite(float(r['wq_pct'])) or float(r['wq_pct'])<=0 for r in g):return 'invalid',None
        xy=np.array([[float(r['x_mm']),float(r['y_mm'])] for r in g])
        if np.linalg.norm(xy-xy[0],axis=1).max()>.30:return 'coordinate',None
        if any(np.ptp(t,axis=0).max()>1e-6 for t in np.split(xy,3)):return 'coordinate',None
        return 'ok',[*xy[0],*[float(r['wq_pct'])/100 for r in g]]
    repeated={(w,s) for (w,s,rp,m,c) in by if rp=='2'}
    for w,s in prim:
        status,r=group(w,s,'1')
        if status!='ok':reject.append([w,s,status]);continue
        good.append([w,s,*r])
        if (w,s) in repeated:
            st,r2=group(w,s,'2')
            if st=='ok' and np.linalg.norm(np.array(r[:2])-r2[:2])<1e-6:
                reps.append([w,s,*list(100*np.log(np.array(r[2:])/r2[2:]))])
    write(part/'sites.csv',['wafer','site','x','y',*cols],good)
    write(part/'rejected.csv',['wafer','site','cause'],reject)
    write(part/'weak.csv',['wafer','site','mark','flag','wq_pct'],sorted(low))
    write(part/'repeats.csv',['wafer','site',*cols],reps)
    samples=np.array([r[2:] for r in reps])
    cov=np.cov(samples.T)/2
    write(part/'repeat_cov.csv',['signal',*cols],[[m,*row] for m,row in zip(cols,cov)])
    write(part/'summary.csv',['metric','value'],[['raw',len(rows)],['dupe',duplicates],['unique_rows',len(by)],['R1',sum(rp=='1' for w,s,rp,m,c in by)],['R2',sum(rp=='2' for w,s,rp,m,c in by)],['primary_sites',len(prim)],['C1',len(low)],['C1LT',sum(l[3]=='LT' for l in low)],*sorted(Counter(x[2] for x in reject).items()),['complete',len(good)],['repeat_pairs',len(reps)],['sigma_median',np.median(np.sqrt(cov.diagonal()))]])
    print(part.name,len(rows),duplicates,len(prim),len(good),len(reps),len(low),sum(l[3]=='LT' for l in low),np.sqrt(cov.diagonal()).round(3))
if __name__=='__main__':
    import sys
    for part in (cal,val):
        if len(sys.argv)==1 or part.name.startswith(sys.argv[1]):clean(part)

