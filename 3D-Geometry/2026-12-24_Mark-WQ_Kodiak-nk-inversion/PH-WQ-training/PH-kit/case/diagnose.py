"""Synthetic finite-difference directions and nested k,d comparisons. Requires NumPy.
Run after walk.py, or read the bundled data calculated from the original CSVs.
"""
from walk import *
import numpy as np
raw=load(HERE/'rcwa.csv')
db={(r['mark'],int(r['wavelength_nm']),*[float(r[a]) for a in ('H','k','d','n','pr','angle','M')]):float(r['WQ']) for r in raw}
def f(h=280,k=1.2,d=100,n=1.8,pr=70,angle=90,M=20):
    return np.array([[db[m,c,h,k,d,n,pr,angle,M] for c in W] for m in MARK])
def strip(x):return x-x.mean(axis=0,keepdims=True)
sets=[f(284),f(k=1.23),f(d=102.24),f(n=1.83),f(pr=73),f(angle=89.5)]
labels=['H','k','d','n','PR','wall']
base=f()
change=np.array([100*(s/base-1) for s in sets])
logs=np.log(np.array(sets)/base)
centered=np.array([strip(s) for s in logs])
def flat(a):return a.reshape(len(a),-1)
def cos(x):
    a=flat(x);a=a/np.linalg.norm(a,axis=1,keepdims=True)
    return a@a.T
def energy(x):return np.linalg.norm(flat(x),axis=1)
def summary(a):
    return [dict(index=labels[i],log_norm=energy(logs)[i],resid_norm=energy(a)[i],fraction_pct=100*energy(a)[i]/energy(logs)[i],
            cos_k_before=cos(logs)[1,i],cos_k_after=cos(a)[1,i]) for i in range(len(a))]
def report(root):
    outside=root/'directions.csv'
    if outside.exists():raise ValueError('Use a folder without directions.csv')
    write(outside,summary(centered))
    write(root/'responses.csv',[dict(parameter=a,mark=m,wl=c,relative_change_pct=change[i,j,t],log_difference=logs[i,j,t],residual_log_difference=centered[i,j,t])
        for i,a in enumerate(labels) for j,m in enumerate(MARK) for t,c in enumerate(W)])
    out=[]
    for subset in [(0,1),(0,1,2)]:
        for count in (3,6):
            w=logs[:count,list(subset)]
            A=flat(np.array([strip(x) for x in w])).T
            s=np.linalg.svd(A,compute_uv=False)
            out.append(dict(marks=''.join(MARK[q] for q in subset),parameters=' '.join(labels[:count]),singular_values=' '.join(f'{v:.9g}' for v in s)))
    write(root/'singular.csv',out)
    rank=load(root/'holdD/ranking.csv');attrs={q['candidate']:q for q in load(root/'candidates.csv')}
    profile=[]
    for k in K:
        scores=[(float(x['train_log_RMS']),x['candidate']) for x in rank if float(attrs[x['candidate']]['k'])==k]
        val,c=min(scores)
        profile.append(dict(k=k,best=c,min_train_log_RMS=val,d100_min=min(x for x,c in scores if float(attrs[c]['d_nm'])==100)))
    write(root/'profile.csv',profile)
    print('Wrote diagnostics into',root)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--results',type=Path,default=HERE/'rerun')
    report(p.parse_args().results)
