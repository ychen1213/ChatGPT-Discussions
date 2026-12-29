"""Wavelength-only sensitivity check, holding material n,k at the teaching channel values."""
from interface import BASE,CASEDIR,ProcessPoolExecutor,TemporaryDirectory,ModeCache,job,Path,csv,calculate
import json
def sim(args):
    m,M,N=args
    cache=ModeCache(max_mb=400,workers=1)
    refpath=CASEDIR/'02-rcwa'/('fine.csv' if M==28 else 'pilot.csv')
    with refpath.open(encoding='utf-8-sig') as f: base={int(r['wl']):100*float(r['WQ']) for r in csv.DictReader(f) if r['case']=='base' and r['mark']==m}
    with TemporaryDirectory() as folder:
        root=Path(folder)/'sim';p,_=job(m);p.export(root,lean=True,z_mode='fast',representation='vector',last=850,swap=False)
        cfg=json.loads((root/'simulation.json').read_text(encoding='utf-8-sig'))
        cfg['illumination']=[dict(wavelength_nm=w,axis="X") for w in (633,852)]
        (root/'simulation.json').write_text(json.dumps(cfg),encoding='utf8')
        with (root/'nk.csv').open(encoding='utf-8-sig') as f:raw=list(csv.reader(f))
        with (root/'nk.csv').open('w',newline='') as f:
            w=csv.writer(f);w.writerow(raw[0])
            for row in raw[1:]:
                if row[0] in ('635','850'):w.writerow([{'635':633,'850':852}[row[0]],*row[1:]])
        ans=calculate(root,M,N,basis='rectangle',window='rect',factorization='normal',normal_step_nm=2.,cache=cache)
        rows=[]
        for a in ans:
            u=a['wavelength_nm'];v=635 if u==633 else 850
            assert u in [633,852] and a['wafer_axis']=='X'
            val=a['WQ']*100
            rows.append([m,M,N,v,u,base[v],val,100*(val/base[v]-1)])
        return rows
if __name__=='__main__':
    with ProcessPoolExecutor(2) as pool,(BASE/'wavelength.csv').open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f);w.writerow('mark,M,N,wl_ref_nm,wl_new_nm,baseline_WQ_pct,modified_WQ_pct,change_pct'.split(','))
        for r in pool.map(sim,[(m,M,N) for M,N in [(20,4),(28,6)] for m in 'SPD']):
            w.writerows(r);f.flush();print(r,flush=True)
