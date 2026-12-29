"""Counterexample only: can a toy absorption spectrum mimic three common gains?
C1 stays fixed. This is NOT a material extraction. Requires the PH-Worked-Case code.
"""
from interface import BASE,CASEDIR,ModeCache,csv
from forward import solve,W,baseK
from math import log
from concurrent.futures import ProcessPoolExecutor
T=[1.0,0.6,1.875,1.875]
def simulate(m,dk,cache=None):
    if cache is None:cache=ModeCache(max_mb=540,workers=1)
    r=solve(m,"mimic",28,6,cache,dict(dk=dk))
    out={a["wl"]:a["WQ"] for a in r}
    return [out[w] for w in W]
def main():
    with open(CASEDIR/'02-rcwa'/'fine.csv',encoding='utf-8-sig') as f:
        ref={(r['case'],r['mark'],int(r['wl'])):float(r['WQ']) for r in csv.DictReader(f)}
    def base(m,i):return ref['base',m,W[i]]
    def resid(m,y):return [log(t/base(m,i)/T[i]) for i,t in enumerate(y)]
    prev=[0.,.12,-.12,-.12]
    ep=resid('S',[ref[c,'S',w] for c,w in zip(['base','dkp','dkm','dkm'],W)])
    x=[0.]*4;e=[-log(g) for g in T]
    cache=ModeCache(max_mb=650,workers=1)
    for j in range(5):
        y=[0.]+[x[i]-e[i]*(x[i]-prev[i])/(e[i]-ep[i]) if abs(e[i])>1e-5 else x[i] for i in range(1,4)]
        prev,ep=x,e
        x=y;seg=simulate("S",x,cache);e=resid("S",seg)
        print("iteration",j+1, x,e,flush=True)
        if max(abs(u) for u in e)<1e-5:break
    assert max(abs(u) for u in e)<1e-4
    with ProcessPoolExecutor(2) as pool:
        result=dict(zip('SPD',[seg,*pool.map(simulate,'PD',[x,x])]))
    with (BASE/'mimic.csv').open('w',encoding='utf8',newline='') as f:
        a=csv.writer(f);a.writerow("mark,wl_nm,fit_channel,k0,k_trial,gain_model_ratio,k_model_ratio,between_models_pct,baseline_WQ_pct,k_trial_WQ_pct".split(','))
        for m,vals in result.items():
            for i,v in enumerate(vals):
                ratio=v/base(m,i)
                row=[m,W[i],int(i>0 and m=='S'),baseK[i],baseK[i]+x[i],T[i],ratio,100*(ratio/T[i]-1),100*base(m,i),100*v]
                print(row,flush=True);a.writerow(row)
if __name__=="__main__":main()
