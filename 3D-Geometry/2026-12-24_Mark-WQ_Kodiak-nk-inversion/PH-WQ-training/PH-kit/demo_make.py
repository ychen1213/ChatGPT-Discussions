"""Deliberately artificial math exercise. No RCWA and no fab data."""
from pathlib import Path
from triage import OBS,GRID,write
import math,itertools
D=Path(__file__).resolve().parent
for p in ['templates','demo']:(D/p).mkdir(exist_ok=True)
write(D/'templates/observations.csv',[],OBS)
write(D/'templates/grid.csv',[],GRID)
write(D/'templates/manifest.csv',[],'block candidate mark stack_tag geometry_tag solver_tag H_nm wall_deg fill_dn cap_nm PR_nm cap_n532 cap_k532 cap_n635 cap_k635 cap_n780 cap_k780 cap_n850 cap_k850 notes'.split())
mats={'P':[.012,.062,.035,.081],'S':[.021,.085,.044,.072],'D':[.028,.045,.080,.122]}
v={'P':[.07,-.05,.032,.039],'S':[-.04,.03,.018,.054],'D':[.018,.04,-.02,-.032]}
c={'P':[0,0,0,0],'S':[.006,-.003,.004,.005],'D':[-.004,.005,-.006,-.002]}
g=[1.11,.92,1.06,1.02]
def calc(m,i,name):
    a=math.log(mats[m][i])
    if name in ('height','mixture'):a+=2*v[m][i]
    if name in ('k_like','mixture','d_like'):a+=[-.15,-.12,-.10,-.09][i]+c[m][i]
    if name=='d_like':a+=.002*(i+1)
    return math.exp(a)
obs=[];grid=[]
for mark,(i,(wl,pol)) in itertools.product('PSD',enumerate(zip([532,635,780,850],'YXYX'))):
    common=dict(block='synthetic',mark=mark,wavelength_nm=wl,axis=pol,order='plus1',status='ok')
    for cand in ['base','height','k_like','d_like','mixture']:
        grid.append(dict(**common,candidate=cand,wq=calc(mark,i,cand)))
    for j,lot in enumerate(['A','B']):
        for s in range(1,4):
            for rep in (1,2):
                value=g[i]*calc(mark,i,'mixture')*math.exp((rep-1.5)*.004+(s-2)*.001+j*.002)
                obs.append(dict(**common,lot=lot,wafer='01',pair='site'+str(s),tool='T01',recipe='R',stack='F',repeat=rep,split='cal' if not j else 'test',wq=value,floor=.00001))
write(D/'demo/observations.csv',obs,OBS)
write(D/'demo/grid.csv',grid,GRID)
