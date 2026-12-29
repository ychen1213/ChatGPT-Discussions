"""Convert the teaching long-format RCWA scans to a wide grid. This checks channel mappings."""
from pathlib import Path
from ph import read,save,fields
D=Path(__file__).resolve().parents[1]/'data'
raw=read(D/'rcwa.csv')
look={}
for r in raw:
    c=(532,635,780,850).index(int(r['wl']))
    key=(float(r['t']),float(r['dd']),int(r['orth']))
    assert r['axis']==('YXYX','XYXY')[key[2]][c]
    field=r['mark']+str(c+1)
    assert field not in look.get(key,{})
    look.setdefault(key,{})[field]=float(r['WQ'])
assert len(look)==42 and all(len(v)==12 and min(v.values())>0 for v in look.values())
save(D/'nodes.csv',['t','dd','orth',*fields],[[*k,*[r[x] for x in fields]] for k,r in sorted(look.items())])
chosen=[(0.,0.),(-.15,-2.),(.15,2.),(-.15,2.),(.15,-2.)]
grid=chosen+sorted(set(k[:2] for k in look)-set(chosen))
save(D/'plan.csv',['t','dd'],grid)
