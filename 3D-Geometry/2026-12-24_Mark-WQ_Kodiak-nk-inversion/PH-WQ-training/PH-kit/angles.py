"""Local derivative diagnostics on the documented synthetic height scan. NumPy only."""
import csv,numpy as np
from pathlib import Path
ROOT=Path(__file__).resolve().parent/'evidence'/'polar'
with (ROOT/'scan.csv').open(encoding='utf-8-sig') as f:
    T={(r['case'],int(r['H_nm']),int(r['wl_nm'])):float(r['WQ']) for r in csv.DictReader(f)}
W=[532,635,780,850]
H=np.arange(250,311,5)
def q(tag,h=H):return np.array([[T[tag,i,w] for w in W] for i in h])
def scalar(v,w):return np.sum(v*w)
def cos(v,w):return scalar(v,w)/np.sqrt(scalar(v,v)*scalar(w,w))
def project(v,w):return v-w*np.sum(w*v,axis=0)/np.sum(w*w,axis=0)
base=q('base');scale=np.sqrt(np.mean(base**2,axis=0))
dH=(q('base',H+5)-q('base',H-5))/10
dk=(q('cap_k')-q('cap_k_minus'))/.06
dd=(q('cap_d')-q('cap_d_minus'))/5
D={'H':dH,'k':dk*.03,'d':dd*2.5,'n':(q('cap_n')-q('cap_n_minus'))/2,
   'PR':(q('pr')-q('pr_minus'))/2,'fill':q('fill_n')-base,'angle':q('wall')-base}
def analyze():
    stats=[]
    for window in [0,5,10,15,20,25,30]:
        mask=abs(H-280)<=window
        s=np.sqrt(np.mean(base[mask]**2,axis=0))
        A={a:(b[mask]/s) for a,b in D.items()}
        y=base[mask]/s
        for a,v in A.items():
            rem=project(v,y)
            r=dict(half_window_nm=window,parameter=a,common_h_cos=cos(v,A['H']),k_cos=cos(v,A['k']),
              projected_fraction_norm=np.linalg.norm(rem)/np.linalg.norm(v),
              projected_k_cos=cos(rem,project(A['k'],y)) if window>0 else '',
              equiv_H_nm=scalar(v,A['H'])/scalar(A['H'],A['H']))
            stats.append(r)
    with (ROOT/'local_derivatives.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=stats[0]);w.writeheader();w.writerows(stats)
    for j,w in enumerate(W):
        print(w,'slope per nm',dH[6,j]/base[6,j], 'H equivalent',(q('cap_k')[6,j]-base[6,j])/dH[6,j])
    for r in stats:
        if r['half_window_nm']==30 or r['parameter']=='k':print(r)
    A=np.stack([(D[a]/scale).reshape(-1) for a in ['k','d']],axis=1)
    B=np.stack([project(D[a]/scale,base/scale).reshape(-1) for a in ['k','d']],axis=1)
    print('sigma raw, residual per RMS',np.linalg.svd(A,compute_uv=False)/np.sqrt(52),np.linalg.svd(B,compute_uv=False)/np.sqrt(52))
    print('slope k->d',scalar(dk/scale,dd/scale)/scalar(dd/scale,dd/scale))
if __name__=='__main__':analyze()
