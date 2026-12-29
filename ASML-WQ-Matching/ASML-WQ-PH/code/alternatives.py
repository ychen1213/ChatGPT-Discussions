"""Spatial prediction using other Marks on the same site. No labels used in fitting."""
from audit import *
A=load(['extra','kalt'])
q=float(next(r for r in read(out/'locked.csv') if r['model']=='grid')['q'])
J={k:np.log(mix(A,tag+'p',q)/mix(A,tag+'m',q)).ravel()/(2*step) for k,tag,step in [('h','sl_h',2),('d','sl_d',2),('p','sl_p',2),('k','uniform',.04),('s','scale',.04)]}
rows=[];fold=[]
for part in ('train','test'):
    r,ws,y,Z=sample(data/(part+'.csv'))
    for tag in ('h','d','p','hd','hk','hs','hdp','hdk','hds'):
        j=np.stack([J[k] for k in tag],axis=1)
        sols,eff,err=projections(Z,j)
        preds=np.zeros_like(Z)
        for leave in range(3):
            held=np.arange(9)//3==leave
            rest=~held
            fit=np.linalg.lstsq(j[rest],Z[:,rest].T,rcond=None)[0].T
            preds[:,held]=fit@j[held].T
            fold.append([part,tag,'SPD'[leave],np.linalg.cond(j[rest]),r100(Z[:,held]-preds[:,held])])
        # Condition number after column norm scaling for comparability across units
        rows.append([part,tag,eff,err,100*(1-np.sum((Z-preds)**2)/np.sum(Z**2)),r100(Z-preds),np.linalg.cond(j/np.linalg.norm(j,axis=0)),*list(np.std(sols,axis=0))+['']*(3-len(tag))])
save(out/'spatial_alternatives.csv',['part','basis','in_energy_pct','in_res_log100','other_marks_energy_pct','other_marks_res_log100','cond_unitcols','est_sd_1','est_sd_2','est_sd_3'],rows)
save(out/'spatial_folds.csv',['part','basis','held','cond','rms_log100'],fold)
save(out/'alternatives_j.csv',['basis','cos_d',*fields],[[k,align(J['d'],v),*v] for k,v in J.items()])
# Candidate sensitivity to receiver mixture, exploiting the known intensity response.
ms=[]
for T0,tag in ((T,'base'),(T,'tiltP'),(H,'base'),(H,'tiltP')):
    _,_,t,_=sample(data/'train.csv');_,_,v,_=sample(data/'test.csv')
    for qset in ([0],np.linspace(0,.12,121)):
        c=profile(t.mean(0),ort(T0,tag),qset)
        ms.append([28 if T0 is T else 32,tag,len(qset),c['q'],*np.exp(c['lg']),c['loss'],peak(v.mean(0)-c['pred'])])
save(out/'orth_check.csv',['M','tag','q_count','q','G2','G3','G4','train_rms','test_peak_pct'],ms)
print('Done')
