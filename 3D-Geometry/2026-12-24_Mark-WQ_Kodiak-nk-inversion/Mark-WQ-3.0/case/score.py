"""Independent scoring of saved output from both hold-out probes."""
from study import *
def computations(raw,run,branches,out):
    ref=Path(run);hold=np.array([float(v['WQ']) for v in read(ref/'hold.csv') if int(v['wl_nm'])==780])
    assert len(hold)==3
    scores=[]
    for t in read(Path(branches)/'frozen.csv'):
        if int(t['step'])!=4:continue
        p=np.array([float(t[m]) for m in M]);r=p/hold;e=(r-1)*100
        scores.append(dict(branch=t['branch'],n=t['n'],k=t['k'],G=t['G'],P_error=e[0],S_error=e[1],D_error=e[2],RMS100_centered=100*rms(center(np.log(r))),worst_abs=max(abs(e))))
    save(out/'branches.csv',scores)
    print('780 hold',[[v['branch']]+[round(v[z],6) for z in ['P_error','S_error','D_error','RMS100_centered']] for v in scores])
    A,B,Ah,Bh,Bd,A2,B2,T,Y=matrices(raw)
    tgt=Bh*gain[:,None]
    base=100*(Ah/tgt-1);frozen=100*(Ah*np.exp(np.log(Y/A).mean(1,keepdims=True))/tgt-1)
    models={'library':base.flatten(),'library_gain':frozen.flatten()}
    for tag in ['obs','noise']:
        models[tag]=np.array([float(r['error_pct']) for r in read(ref/'recheck.csv') if r['geometry']=='hold' and r['input']==tag])
    metrics=[]
    for model,u in models.items():
        assert len(u)==12
        metrics.append(dict(model=model,N=12,median=np.median(abs(u)),p90=np.sort(abs(u))[10],max=max(abs(u))))
    save(out/'models.csv',metrics);print(metrics)
    return scores,metrics
if __name__=='__main__':
    dest=Path(sys.argv[3]);dest.mkdir(exist_ok=False)
    computations(read('raw.csv'),sys.argv[1],sys.argv[2],dest)
