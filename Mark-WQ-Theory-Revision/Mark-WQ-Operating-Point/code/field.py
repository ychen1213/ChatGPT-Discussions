"""No solver or confidential inputs required. Audit a single anchor and contrast by lot.
Example: python code/field.py file.csv newdir --pair SP --anchor 2 --aout 3 --bout 4
"""
import numpy as np,csv,sys,argparse
from pathlib import Path
def save(d,n,cols,recs):
    with (d/n).open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f);w.writerow(cols.split());w.writerows(recs)
def cen(x):return x-x.mean(0)
def part(x,b):
    return x-b*((x@b)/(b@b)) if b@b>1e-19 else x*np.nan
def slopes(x,y):
    # Exact sample median of pair slopes up to 700 observations, fixed random pairs above.
    if len(x)<=700:i,j=np.triu_indices(len(x),1)
    else:i,j=np.random.default_rng(769).integers(len(x),size=(2,200000))
    dx=x[i]-x[j];dy=y[i]-y[j]
    v=np.abs(dx)>1e-12*max(1e-20,np.nanmax(np.abs(x)))
    return np.median(dy[v]/dx[v]) if v.any() else np.nan
def diagnostic(M):
    x,b,y=M[:,:3].T
    X=part(x,b);Y=part(y,b)
    c=X@X
    if not np.isfinite(c) or c<1e-19:raise ValueError('Control or conditional anchor has no variation')
    ols=(X@Y)/c;wt=X*X/c
    den=c-X*X
    delta=np.divide(X*(ols*X-Y),den,out=np.full(len(X),np.nan),where=den>1e-19)
    # Fixed centering and residual variables, not full refit leave-one-point-out.
    return [ols,slopes(x,y),slopes(X,Y),100*np.sqrt(c/len(x)),wt.max(),wt[np.argsort(-wt)[:max(1,int(np.ceil(.01*len(x))))]].sum(),np.nanmax(abs(delta))]
def score(C):
    Q=C[:2,:2]
    det=np.linalg.det(Q)
    num=C[2,0]*Q[1,1]-C[2,1]*Q[0,1]
    c=np.linalg.cond(Q)
    H=np.full((2,2),np.nan) if c>1e10 else np.linalg.solve(Q,C[:2,2:]).T
    return [H[0,0],H[1,1],H[0,1],H[1,0],num,det,c,*np.linalg.eigvalsh(Q)]
def moments(x,z,scale):
    n=len(x)
    if scale==0:return z.T@z/(n-1),n
    # Row-balanced zero-diagonal signed cross-moment, not a PSD covariance.
    if n<6:return None
    d=np.linalg.norm(x[:,None]-x[None,:],axis=2);np.fill_diagonal(d,np.inf)
    v=d.min(axis=1)
    if v.min()<=0:raise ValueError("duplicate site coordinates")
    K=(d<=scale*np.median(v)).astype(float)
    w=K.sum(1);a=(w-w.sum()/(2*n-2))/(n-2)
    W=(K-a[:,None]-a[None,:])*(1-np.eye(n))
    if not K.sum() or np.linalg.norm(W)<1e-12:return None
    return z.T@W@z/K.sum(),int(K.sum()/2)
def audit(file,out,pair='SP',anchor='2',aout='3',bout='4'):
    if len(pair)!=2 or len(set(pair))!=2 or not set(pair)<=set('SPD'):raise ValueError('Use SP, SD, PD or reverse')
    if anchor in (aout,bout):raise ValueError('The output must differ from anchor')
    with Path(file).open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f)
        if len(reader.fieldnames)!=len(set(reader.fieldnames)):raise ValueError('duplicate column')
        data=list(reader)
    cols=[m+anchor for m in 'SPD']+[m+aout for m in pair]+[m+bout for m in 'SPD']
    if not data or not set(['lot','wafer','site','x','y']+cols)<=set(data[0]):raise ValueError('missing identifiers or WQ columns')
    seen=set();sets={};check=[];vals=[];partial=[];lag=[];delw=[];diff=[]
    for row in data:
        id0=tuple(row[k].strip() for k in ['lot','wafer','site'])
        if not all(id0) or id0 in seen:raise ValueError('missing/duplicate ID')
        seen.add(id0);lot,wafer,site=id0
        xy=np.array([float(row['x']),float(row['y'])])
        if not np.isfinite(xy).all():raise ValueError('bad coordinate')
        # Optional state label must be defined independently of these two outcome channels.
        lab=row.get('state','').strip()
        groups=['all']+(['state='+lab] if lab else [])
        v=np.array([float(row[k]) if row[k].strip() else np.nan for k in cols])
        ok=(np.isfinite(v)&(v>0)).all() and row.get('use','1').strip()=='1'
        for grp in groups:
            item=sets.setdefault((lot,grp),{}).setdefault(wafer,[0,[],[]]);item[0]+=1
            if not ok:continue
            t=np.log(v)
            z=[t['SPD'.index(pair[0])]-t['SPD'.index(pair[1])],np.mean(t[:3]),t[3]-t[4],np.mean(t[5:])]
            item[1].append(xy);item[2].append(z)
    rng=np.random.default_rng(6107)
    for (lot,grp),members in sorted(sets.items()):
        units={}
        for w,(num,x,z) in sorted(members.items()):
            check.append([lot,grp,w,num,len(x),int(len(x)>=4)])
            if len(x)>=4:units[w]=(np.array(x),cen(np.array(z)))
        if not units:continue
        x=np.vstack([z for _,z in units.values()])
        try:partial.append([lot,grp,len(units),len(x),*diagnostic(x)])
        except ValueError:partial.append([lot,grp,len(units),len(x)]+[np.nan]*7)
        if len(units)>1:
            for w in units:
                a=np.vstack([z for k,(_,z) in units.items() if k!=w])
                delw.append([lot,grp,w,*score(a.T@a/len(a))[:2]])
        for h in (0,1.05,1.45,2.05):
            m=[moments(x,z,h) for x,z in units.values()]
            if any(v is None for v in m):continue
            c=np.stack([v[0] for v in m]);k=len(c);avg=c.mean(0);r=score(avg)
            q=[np.nan]*5
            if k>1:
                weights=rng.multinomial(k,np.ones(k)/k,size=1000)/k
                draws=(weights@c.reshape(k,-1)).reshape(-1,4,4)
                Q=draws[:,:2,:2];det=np.linalg.det(Q)
                keep=(np.linalg.cond(Q)<1e10)
                al=(np.linalg.solve(Q[keep],draws[keep,:2,2:]))[:,0,0] if keep.any() else [np.nan]
                q=[*np.percentile(det,[2.5,97.5]),*np.percentile(al,[2.5,97.5]),np.mean(keep)]
            lag.append([lot,grp,h,k,sum(a[1] for a in m),*r,*q])
            if grp=='all':vals.append((lot,h,avg,r))
    for lot,h,c,v in vals:
        for second,b,d,w in vals:
            if h!=b or lot==second or not np.isfinite(v[:4]).all():continue
            H=np.array([[v[0],v[2]],[v[3],v[1]]])
            E=d[2:,:2]-H@d[:2,:2]
            diff.append([lot,second,h,*E.ravel(),np.linalg.norm(E),np.linalg.norm(E)/max(np.linalg.norm(d),1e-20)])
    out=Path(out);out.mkdir(parents=True,exist_ok=False)
    save(out,'coverage.csv','lot group wafer raw valid used',check)
    save(out,'robustness.csv','lot group wafers sites partial_ols raw_TS FWL_TS sd_X_log100 max_partial_leverage top_1pct_share max_fixed_resid_delete_shift',partial)
    save(out,'scale.csv','lot group radius wafers sites_or_pairs alpha beta gamma delta numerator determinant cond min_eig max_eig det_p025 det_p975 alpha_p025 alpha_p975 solved_fraction',lag)
    save(out,'drop_wafer.csv','lot group excluded alpha beta',delw)
    save(out,'transport.csv','from_lot to_lot radius e11 e12 e21 e22 norm relative',diff)
    save(out,'definition.csv','pair anchor aout bout',[[pair,anchor,aout,bout]])
    print('field audit:',len(check),'wafer/group entries,',len(lag),'scale rows,',out)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('file');ap.add_argument('out');ap.add_argument('--pair',default='SP')
    for i,k in enumerate(['anchor','aout','bout']):ap.add_argument('--'+k,default=str(i+2))
    audit(**vars(ap.parse_args()))
