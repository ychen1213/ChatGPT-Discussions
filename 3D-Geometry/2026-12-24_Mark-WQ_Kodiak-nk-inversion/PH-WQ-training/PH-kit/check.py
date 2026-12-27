from pathlib import Path
import tempfile,csv,copy
from triage import *
base=Path(__file__).resolve().parent/'demo'
a=list(read(base/'observations.csv',OBS));b=list(read(base/'grid.csv',GRID))
def run(an,bn,mode='color',hold=''):
    with tempfile.TemporaryDirectory() as d:
        p=Path(d);write(p/'a.csv',an);write(p/'b.csv',bn)
        rep=evaluate(p/'a.csv',p/'b.csv',p/'out',hold,mode)
        r=list(read(p/'out/ranking.csv',['candidate','train_log_RMS']))
        return rep,{v['candidate']:float(v['train_log_RMS']) for v in r}
for hold in ['','P','S','D']:
    rep,q=run(a,b,hold=hold)
    assert rep['selected_by_training_only']=='mixture' and abs(q['k_like']-q['d_like'])<1.e-12
    assert abs(rep['subsets']['test']['log_RMS']-math.sqrt(14/3)*.001)<1.e-10
for mode in ['fixed','one']:run(a,b,mode)
for issue in ['duplicate','invalid','mixedlot','wavelength','unverified','axis','badkey']:
    aa=copy.deepcopy(a);bb=copy.deepcopy(b)
    if issue=='duplicate':aa.append(aa[0])
    if issue=='invalid':aa[0]['wq']='nan'
    if issue=='mixedlot':
        for v in aa:
            if v['split']=='test':v['lot']='A';v['wafer']='02'
    if issue=='wavelength':aa[0]['wavelength_nm']='840'
    if issue=='unverified':bb[0]['status']='unconverged'
    if issue=='axis':aa[0]['axis']='other'
    if issue=='badkey':bb.pop()
    try:run(aa,bb)
    except ValueError:continue
    raise AssertionError(issue)
aa=copy.deepcopy(a);aa[0]['status']='failed';aa[1]['wq']='0.000001'
rep,_=run(aa,b);assert rep['dropped_triplets']==1 and rep['rejected_readings']==2
aa=copy.deepcopy(a)
for r in aa:
    if r['split']=='test':r['wq']='0.001'
assert run(aa,b)[1]==run(a,b)[1]
print("Passed: 4 validation splits, 3 gain settings, 7 invalid input types, exclusions and test isolation.")
