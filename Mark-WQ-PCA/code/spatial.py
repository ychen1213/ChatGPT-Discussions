"""Reusable PH run. Derivatives on a fresh stack supplied as finite-difference pairs in deltas.csv."""
from ph import *
import itertools,sys
def main(src,out):
    out.mkdir(parents=True,exist_ok=False)
    diffs={}
    for r in read(src/'deltas.csv'):
        k=r['parameter'];side=r['side']
        if side not in ('plus','minus') or side in diffs.get(k,{}) or not k:raise ValueError('Non-unique side or invalid parameter')
        diffs.setdefault(k,{})[side]=(float(r['step']),matrix([r])[0])
    vec={};ar=[]
    for k,p in diffs.items():
        a,x=p['plus'];b,y=p['minus']
        if not (np.isfinite(a) and a==b and a>0):raise ValueError('Expected a symmetric positive step size')
        j=np.log(x/y)/2;pj=j-j.mean(0)
        ar.append([k,a,100*rms(j),100*rms(pj),np.linalg.norm(pj)/max(1.e-20,np.linalg.norm(j)),*(j/a).flat])
        vec[k]=j.ravel()/a
    save(out/'directions.csv',['parameter','step','response_log100','after_gain_log100','retained_fraction',*fields],ar)
    def unit(v):return v/max(1e-16,np.linalg.norm(v))
    def proj(v):
        x=v.reshape(3,3);return (x-x.mean(0)).ravel()
    save(out/'cosine.csv',['first','second','raw','contrast'],[[a,b,unit(x)@unit(y),unit(proj(x))@unit(proj(y))] for (a,x),(b,y) in itertools.combinations(vec.items(),2)])
    groups=[tuple(r['parameters'].split('+')) for r in read(src/'groups.csv')]
    if not groups or any(len(g)>5 or len(g)!=len(set(g)) or any(k not in vec for k in g) for g in groups):raise ValueError('Basis not listed or too large')
    rows=[];scores=[];params=[];ids=set()
    for part in ('train','test'):
        if part=='test' and not (src/'test.csv').exists():continue
        a,w,_,zz=sample(src/(part+'.csv'))
        if set(w)&ids:raise ValueError('Wafer leakage')
        ids.update(w);widx=np.array([r['wafer'] for r in a])
        for g in groups:
            name='+'.join(g)
            j=np.stack([vec[k] for k in g],axis=1)
            cond=np.linalg.cond(np.stack([unit(vec[k]) for k in g],axis=1))
            est=np.linalg.lstsq(j,zz.T,rcond=None)[0].T
            for row,x in zip(a,est):
                params.extend([[part,name,row['wafer'],row['site'],p,h] for p,h in zip(g,x)])
            pred=np.zeros_like(zz);s=[];rank=min(np.linalg.matrix_rank(j),len(g))
            for m in range(3):
                mask=np.arange(9)//3==m
                xx=np.linalg.lstsq(j[~mask],zz[:,~mask].T,rcond=None)[0].T
                rank=min(rank,np.linalg.matrix_rank(j[~mask]))
                pred[:,mask]=xx@j[mask].T
                s.append(100*np.sqrt(np.mean((zz[:,mask]-pred[:,mask])**2)))
            e=zz-pred
            for wafer in w:
                scores.append([part,name,wafer,100*np.sqrt(np.mean(e[widx==wafer]**2))])
            rows.append([part,name,cond,rank,len(g),100*np.sqrt(np.mean((zz-est@j.T)**2)),100*np.sqrt(np.mean(e*e)),*s])
    save(out/'prediction.csv',['set','basis','unit_cond','min_train_rank','n_cols','in_log100','holdout_log100','hold_S','hold_P','hold_D'],rows)
    save(out/'by_wafer.csv',['set','basis','wafer','held_log100'],scores)
    save(out/'relative_estimates.csv',['set','basis','wafer','site','parameter','deviation'],params)
if __name__=='__main__':main(*map(Path,sys.argv[1:3]))
