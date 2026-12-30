"""Leave one Mark out of candidate selection, gain estimation and inversion."""
from shared import *
from scan import cand,derivatives
def blind(src,out,external=None,demo=False):
    tr,te=readsets(src)
    out.mkdir(parents=True,exist_ok=False)
    opts=[];res=[];details=[];stress=[]
    mu=tr.mu.mean(0).reshape(3,-1)
    test=te.mu.mean(0).reshape(3,-1)
    models=list(cand(src,tr.keys,external))
    if len({r[0] for r,m in models})!=len(models):raise ValueError('Duplicate candidate')
    for i,j in combinations(range(3),2):
        h=3-i-j
        pair='SPD'[i]+'SPD'[j];target='SPD'[h]
        a,b=np.hsplit(tr.z,3)[i],np.hsplit(tr.z,3)[j]
        p,q,_=cfit(a,b)
        p=p[:,:2];q=q[:,:2]
        X,Y=a@p,b@q
        known=np.hstack([a,b])
        testx,testy=[np.hsplit(te.z,3)[k] for k in [i,j]]
        obs=np.hsplit(te.z,3)[h]
        choices=[]
        for desc,m in models:
            J=np.vsplit(derivatives(m),3)
            Jk=np.vstack([J[i],J[j]])
            logb=np.log(m['base']).reshape(3,-1)
            f=p.T@J[i];g=q.T@J[j]
            if max(np.linalg.cond(f),np.linalg.cond(g))>1e6:continue
            T=g@np.linalg.inv(f)
            score=np.sqrt((np.mean((X@T.T-Y)**2)+np.mean((Y@np.linalg.inv(T).T-X)**2))/2)
            # All training quantities are restricted to the visible Marks.
            gap=mu[[i,j]]-logb[[i,j]]
            gain=gap.mean(axis=0)
            cm=rms(gap-gain)
            fit=rms(known-known@Jk@np.linalg.pinv(Jk))
            choices.append(([pair,target,desc[0],score,cm,fit],gain,logb[h],Jk,J[h]))
        if not choices:raise ValueError('No transferable candidate for '+pair)
        opts.extend(t[0] for t in choices)
        for method,n in [('cca',3),('mean',4),('local',5)]+([('default',None),('near',None)] if demo else []):
            if n is not None:
                rec,gain,base,Jk,Jt=min(choices,key=lambda t:t[0][n])
            else:
                key='t+0_n+0_q000' if method=='default' else 't+10_n+0_q064'
                rec,gain,base,Jk,Jt=next(t for t in choices if t[0][2]==key)
            py=base+gain
            wave=np.hstack([testx,testy])@np.linalg.pinv(Jk).T@Jt.T
            me=rms(py-test[h]);we=rms(wave-obs)
            res.append([method,*rec,me,we,rms(py-te.mu.reshape(-1,3,tr.k)[:,h])])
            for c,s,t,v,raw in zip(tr.c,py,test[h],gain,base):
                details.append([method,pair,target,rec[2],c,np.exp(raw),np.exp(v),np.exp(s),np.exp(t),100*np.expm1(s-t)])
            if demo:
                # Same multipliers applied to both data splits. Fixed candidates used for this stress test.
                for mode in ['all_marks','S_only']:
                    add=np.log(np.array([.60,1.875,1.875]))[None,:]*np.array([1,1,1] if mode=='all_marks' else [1,0,0])[:,None]
                    off=add[[i,j]].mean(axis=0)-add[h]
                    now=rms(py-test[h]+off)
                    stress.append([method,target,mode,me,now,rms(off),*np.exp(off)])
    write(out/'candidates.csv','known held case cca_score mean_score residual_visible',opts)
    write(out/'selection.csv','selection known held case cca_score mean_score residual_visible held_mean held_wave held_by_wafer',res)
    write(out/'predictions.csv','selection known held case color nominal gain prediction observed err_pct',details)
    if demo:write(out/'fixed_gain_control.csv','selection held applied old_mean new_mean change_in_prediction_log100 rel2 rel3 rel4',stress)
    agg=[]
    for method in dict.fromkeys(t[0] for t in res):
        a=np.array([r[-3:] for r in res if r[0]==method])
        agg.append([method,*np.sqrt((a*a).mean(axis=0))])
    write(out/'summary.csv','selection held_mean held_wave held_by_wafer',agg)
    print('Blind held-Mark predictions',agg)
if __name__=='__main__':blind(*map(Path,sys.argv[1:4]))
