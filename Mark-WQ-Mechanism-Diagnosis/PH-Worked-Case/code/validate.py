"""Replay unchanged predictions against V. All settings and the noise estimate come from T."""
from fit import *
import hashlib
def props():
    F=group(extract('fine.csv'));U=group(extract('extra.csv'))
    locked={r['grid'][0]:r['grid'] for r in read(res/'locked.csv')[1:]}
    out=[];Js={}
    for family,prefix,lookup,pct in [('nom','',F,0),('A','',F,int(locked['A'][1:])),('B','sl_',U,int(locked['B'][1:]))]:
        for modes in (['d','h','p','dh','dp','hp','dhp'] if family!='nom' else ['dhp']):
            key=family+'_'+modes;j=[]
            for mode in modes:
                pair=[]
                for side in ['minus','plus']:
                    f=mix(lookup,prefix+mode+side[0],pct/100).ravel()
                    out.append([key,mode,side,*f]);pair.append(f)
                j.append(25*np.log(pair[1]/pair[0]))
            Js[key]=np.stack(j,axis=1)
    write(res/'responses.csv',['model','mode','side',*cols],out)
    write(res/'derivatives.csv',['model','mode',*cols],[[k,t,*v] for k,J in Js.items() for t,v in zip(k.split('_')[1],J.T)])
    return Js
def spatial(p,Js):
    A,Y=obs(p)
    rows=[];point=[];resid=[]
    means=np.log(A).mean(1,keepdims=True)
    X=100*(np.log(A)-means)
    cov=np.array([[float(r[c]) for c in cols] for r in read(cal/'repeat_cov.csv')])
    names=read(p/'sites.csv')
    write(p/'z.csv',['wafer','site',*cols],[[r['wafer'],r['site'],*z] for r,z in zip(names,X.reshape(-1,9))])
    for label in ['C2','C3','C4','S','P','D']:
        ix=np.array([(c[1]==label[1]) if label.startswith('C') else (c[0]==label) for c in cols])
        target=X[:,:,ix];train=X[:,:,~ix]
        rms=lambda u:np.sqrt((u*u).mean())
        base=rms(target)
        for name,J in Js.items():
            jt=J[~ix];test=J[ix]
            if np.linalg.matrix_rank(jt)<J.shape[1]:raise ValueError(label+name)
            W=test@np.linalg.pinv(jt)
            pred=train@W.T
            loss=((target-pred)**2).mean((1,2))
            err=rms(target-pred)
            amp=rms(W)*np.sqrt(W.shape[1])
            B=np.eye(9)[ix]-W@np.eye(9)[~ix]
            noise=(1-1/A.shape[1])*np.trace(B@cov@B.T)/3
            rows.append([label,name,base,err,err/base,amp,np.linalg.cond(jt),noise,err**2-noise])
            for i,e in enumerate(loss):resid.append([names[i*X.shape[1]]['wafer'],label,name,e])
            if name=='B_dhp':
                for k,(y,pr) in enumerate(zip(target.reshape(-1,3),pred.reshape(-1,3))):
                    for c,v,w in zip(np.array(cols)[ix],y,pr):point.append([names[k]['wafer'],names[k]['site'],label,c,v,w,v-w])
    write(p/'spatial.csv',['hold','model','baseline','rmse','relative','amp','cond','repeat_mse','excess_mse'],rows)
    write(p/'predicted.csv',['wafer','site','hold','signal','z','pred','difference'],point)
    write(p/'loss.csv',['wafer','hold','model','mse'],resid)
def validate():
    F=wide(res/'frozen.csv')
    print('lock',hashlib.sha256((res/'frozen.csv').read_bytes()).hexdigest())
    Y=statistics(val,F['base'],F);A,_=obs(val)
    rows=[]
    for name,model in F.items():
        rr=100*(Y/model-1)
        ew=100*np.expm1(abs(np.log(A.mean(1)/model.ravel())).max(1))
        print(name,'direct, worst wafer, pass',round(score(Y,model)[2],3),round(max(ew),3),int((ew<=5).sum()))
        rows.append([name,*rr.ravel(),score(Y,model)[2],*ew])
    write(val/'direct.csv',['model',*cols,'direct_pct',*['V%02d'%(i+1) for i in range(len(A))]],rows)
    J=props()
    for part in (cal,val):spatial(part,J)
def mesh():
    rows=[];_,Y=obs(cal);ref=group(fromfile())
    for file,level,orth in [('pilot.csv','20/4','orth'),('fine.csv','28/6','base_Y'),('check.csv','32/7','base_Y')]:
        f=group(extract(file));base=f['base'];z=(.94*base+.06*f[orth])
        for name,model,R in [('base',base,ref['base']),('A06',z,mix(ref,'base',.06))]:
            e=score(Y,model)[1]
            im=abs(np.log(model/R)).argmax()
            rows.append([level,name,*e,score(R,model)[2],cols[im],max(score(R,model)[1])])
    write(res/'mesh.csv',['MN','model','E2','E3','E4','max_mult_change','channel','contrast_change'],rows)
def paired():
    cases=read(key/'optional_split.csv')
    def loads(s):
        return np.array([[[float(r['C'+str(i)]) for i in (2,3,4)] for r in cases if r['pair']==str(k) and r['state']==s] for k in range(1,9)])
    y=100*np.log(loads('B')/loads('A'))
    Q=y[:,:,0]-y[:,:,2]
    F=group(fromfile());G=group(extract('anchor.csv'))
    rows=[]
    for row,k,l in zip(read(res/'locked.csv')[1:],['base','tiltP','tiltM'],['ref','tilt','opposite']):
        name=row['grid'];q=int(name[1:])/100
        pred=100*np.log(mix(G,'a_'+l,q)/mix(F,k,q))
        err=np.sqrt(np.mean((pred-y.mean(0))**2))
        for i,m in enumerate(marks):
            target=Q[:,i].mean();u=2.365*Q[:,i].std(ddof=1)/np.sqrt(8)
            z=pred[i,0]-pred[i,2]
            rows.append([name,m,target,u,z,z-target,err,*y[:,i].mean(0),*pred[i]])
    write(key/'test.csv',['model','mark','Q_obs','half_t7','Q_pred','Q_error','nine_RMS','Y2','Y3','Y4','P2','P3','P4'],rows)
if __name__=='__main__':validate();mesh()

