"""Tabulate how changes in a teaching film can be distinguished from a common gain."""
from pathlib import Path
import json,csv,math
root=Path(__file__).resolve().parent
with (root/'rcwa.csv').open(newline='') as f:
    rows=list(csv.DictReader(f))
conditions=[('S',280,100),('P',280,100),('D',280,100),('S',290,100),('S',280,105),('S',280,110)]
ids=['S','P','D','H10','d5','d10']
wavelengths=(532,635,780,850)
W={}
for a in rows:
    M=int(a['M_order'])
    j=a['run'].split('_')[1]
    w=int(a['wl_nm'])
    i=conditions.index((a['mark'],int(a['H_nm']),int(a['film_nm'])))
    key=M,j,w,i
    assert key not in W and float(a['WQ'])>0 and math.isfinite(float(a['WQ']))
    W[key]=float(a['WQ'])
assert len(W)==144,len(W)
table={}; results=[]
for M in [20,28]:
    table[M]={}
    for j in ['ref','k','n']:
        table[M][j]=[[W[M,j,w,i] for w in wavelengths] for i in range(6)]
        if j=='ref':continue
        for w in wavelengths:
            ratios=[W[M,j,w,i]/W[M,'ref',w,i] for i in range(6)]
            pct=[(z/ratios[0]-1)*100 for z in ratios]
            print(M,j,w,'WQ factors',*[f'{x:.4f}' for x in ratios[:3]],'P,D,H10,d5,d10 vs S (%)',*[f'{z:+.3f}' for z in pct[1:]])
            for i,z in enumerate(ratios):
                results.append(dict(M=M,N=4 if M==20 else 6,variation=j,wl_nm=w,condition=ids[i],wq_base=W[M,'ref',w,i],wq_changed=W[M,j,w,i],change_factor=z,gain_relative_to_S_pct=pct[i]))
orig=root.parent/'Mark-WQ-3.0'/'case'/'results'/'grid.csv'
if orig.exists():
    with orig.open(newline='') as f:
        ref={(float(x['n']),float(x['k']),x['mark'],int(x['wl_nm'])):float(x['WQ']) for x in csv.DictReader(f)}
    diffs=[abs(float(x['WQ'])/ref[float(x['n']),float(x['k']),x['mark'],int(x['wl_nm'])]-1) for x in rows if int(x['M_order'])==20 and int(x['H_nm'])==280 and int(x['film_nm'])==100]
    print('Check against V3 grid',len(diffs),max(diffs))
with (root/'extra.csv').open(newline='') as f:
    controls=list(csv.DictReader(f))
assert len(controls)==104
for M in [20,28]:
    for t in ['pr','mix']:
        work=[[0]*4 for _ in range(6)]
        for line in controls:
            if int(line['M'])!=M:continue
            a=ids.index(line['condition']);w=int(line['wl_nm']);b=wavelengths.index(w);v=float(line['WQ'])
            b0=table[M]['ref'][a][b]
            if line['variation']=='check':
                assert abs(v/b0-1)<1e-10
            if t=='pr' and line['variation']=='pr':work[a][b]=v
            if t=='mix' and line['variation']=='swap':work[a][b]=.9*b0+.1*v
        assert min(min(r) for r in work)>0
        table[M][t]=work
        for b,w in enumerate(wavelengths):
            z=[work[i][b]/table[M]['ref'][i][b] for i in range(6)]
            pct=[(u/z[0]-1)*100 for u in z]
            print(M,t,w,'WQ factors',*[f'{x:.4f}' for x in z[:3]],'P,D,H10,d5,d10 vs S (%)',*[f'{v:+.3f}' for v in pct[1:]])
            for i,q in enumerate(z):
                results.append(dict(M=M,N=4 if M==20 else 6,variation=t,wl_nm=w,condition=ids[i],wq_base=table[M]['ref'][i][b],wq_changed=work[i][b],change_factor=q,gain_relative_to_S_pct=pct[i]))
with (root/'response.csv').open('w',newline='') as f:
    g=csv.DictWriter(f,list(results[0]));g.writeheader();g.writerows(results)
(root/'data.json').write_text(json.dumps(table,separators=(',',':')),encoding='utf-8')
