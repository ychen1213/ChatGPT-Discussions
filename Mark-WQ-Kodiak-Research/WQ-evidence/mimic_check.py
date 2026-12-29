"""Re-evaluate the already chosen toy spectrum on a different truncation without fitting again."""
from interface import BASE,CASEDIR,csv,ModeCache
from forward import solve,W,baseK
from concurrent.futures import ProcessPoolExecutor
def calc(args):
    m,dk=args
    r=solve(m,'recheck',32,7,ModeCache(max_mb=640,workers=1),dict(dk=dk))
    return {a['wl']:a['WQ'] for a in r}
if __name__=="__main__":
    with open(CASEDIR/'02-rcwa'/'check.csv',encoding='utf-8-sig') as f:
        ref={(r['mark'],int(r['wl'])):float(r['WQ']) for r in csv.DictReader(f) if r['case']=='base'}
    with (BASE/'mimic.csv').open(encoding='utf-8-sig') as f:
        orig={(r['mark'],int(r['wl_nm'])):r for r in csv.DictReader(f)}
    dk=[float(orig['S',w]['k_trial'])-baseK[i] for i,w in enumerate(W)]
    with ProcessPoolExecutor(2) as pool, (BASE/'mimic_check.csv').open('w',encoding='utf8',newline='') as f:
        a=csv.writer(f);a.writerow("mark,wl_nm,M,N,gain_model_ratio,k_model_ratio,between_models_pct,base_WQ_pct,k_trial_WQ_pct".split(','))
        for m,t in zip("SPD",pool.map(calc,[(m,dk) for m in 'SPD'])):
            for w in W:
                g=float(orig[m,w]['gain_model_ratio']);ratio=t[w]/ref[m,w]
                row=[m,w,32,7,g,ratio,100*(ratio/g-1),100*ref[m,w],100*t[w]]
                a.writerow(row);print(row,flush=True)
            f.flush()
