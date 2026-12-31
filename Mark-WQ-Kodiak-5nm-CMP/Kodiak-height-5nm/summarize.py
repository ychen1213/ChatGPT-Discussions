from pathlib import Path
import csv
q=Path(__file__).parent
def table(p):
    with open(p,encoding='utf-8-sig') as f:return list(csv.DictReader(f))
allrows=[]
for f in sorted(q.glob('runs/*/*/done.csv')):
    base=table(f.parent.parent/'flat/done.csv')
    for a,b in zip(table(f),base,strict=True):
        assert a['wl_nm']==b['wl_nm'] and a['axis']==b['axis']
        x=float(a['WQ_pct']);x0=float(b['WQ_pct'])
        a.update(flat_WQ_pct=x0,delta_pp=x-x0,relative_pct=100*(x/x0-1),factor=x/x0,
                 orders=(f.parent/'diffraction-orders.csv').relative_to(q).as_posix())
        assert (q/a['orders']).is_file()
        allrows.append(a)
with (q/'WQ_comparison.csv').open('w',encoding='utf-8-sig',newline='')as f:
    w=csv.DictWriter(f,fieldnames=allrows[0].keys());w.writeheader();w.writerows(allrows)
arch=table(q/'inputs/interface.csv')
for a in allrows:
    if a['case']!='flat':continue
    b=next(r for r in arch if r['mark']==a['mark'] and r['M']==a['M'] and r['wl_nm']==a['wl_nm'])
    assert abs(float(a['WQ_pct'])-float(b['baseline_WQ_pct']))<1e-8
print(len(allrows),'rows, all archived baselines matched.')
for m in 'SPD':
 for M in (20,28,32):
    for c in ('both5_PR0','both5_PR5','CMP_dual','CMP_coarse','lower10_upper5'):
        rr=[a for a in allrows if a['mark']==m and int(a['M'])==M and a['case']==c]
        if rr:print(m,M,c,[round(float(r['relative_pct']),2) for r in rr],[round(float(r['WQ_pct']),6)for r in rr])
