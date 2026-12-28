"""Shared CSV and log-contrast helpers. NumPy only (no Meridian import)."""
from pathlib import Path
import csv, numpy as np, math
from collections import defaultdict
D=Path(__file__).resolve().parents[1]
cfg=D/'01-input';sol=D/'02-rcwa';cal=D/'03-calibration';val=D/'04-validation';res=D/'05-results';key=D/'06-reveal'
marks='SPD';waves=[532,635,780,850]; cols=[m+str(i) for m in marks for i in range(2,5)]
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write(p,head,rows):
    with p.open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f);w.writerow(head);w.writerows(rows)
def extract(file,axis='WQ'):
    rows=read(sol/file)
    a={(r['case'],r['mark'],int(r['wl'])):float(r[axis]) for r in rows}
    assert len(a)==len(rows)
    return {k:np.array([[a[k,m,w] for w in waves] for m in marks]) for k in sorted({r['case'] for r in rows})}
def mix(T,label,q):
    return (1-q)*T[label]+q*T[label+'_Y']
def flat(a):return np.array(a)[:,1:].ravel()
def score(Y,F):
    v=np.log(Y/F).reshape(3,3)
    b=(v.max(0)+v.min(0))/2
    e=np.expm1(np.ptp(v,axis=0)*.5)
    return np.exp(b),100*e,100*np.expm1(abs(v).max())
def wide(p):return {r['model']:np.array([float(r[k]) for k in cols]).reshape(3,3) for r in read(p)}
def obs(p):
    t=defaultdict(list)
    for r in read(p/'sites.csv'):
        t[r['wafer']].append([float(r[k]) for k in cols])
    A=np.stack(list(t.values()))
    return A,np.exp(np.log(A.mean(1)).mean(0)).reshape(3,3)
def models(p,a):write(p,['model',*cols],[[k,*v.ravel()] for k,v in a.items()])

