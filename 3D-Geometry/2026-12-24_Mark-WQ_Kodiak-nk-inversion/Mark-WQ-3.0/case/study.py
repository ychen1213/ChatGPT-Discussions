"""Recreate the teaching exercise with the supplied RCWA power data. Usage python study.py new_folder"""
from invert import *
gain=np.array([1.13,.91,1.06,.96])
dlog=np.array([[.002,-.003,.001],[-.002,.001,.001],[.003,0,-.003],[-.001,.003,-.002]])
CW=[532,635,780,850]
def matrix(data,tag,col='WQ'):
    z=[r for r in data if r['run']==tag]
    assert len(z)==12
    t={(int(float(r['wl_nm'])),r['mark']):float(r[col]) for r in z}
    return np.array([[t[c,m] for m in M] for c in CW])
def obs_from(base,Y):
    b={(int(float(r['wl_nm'])),r['mark']):r for r in base if r['run']=='base'}
    return [dict(mark=m,wl_nm=c,**{q:b[c,m][q] for q in ['axis','order_m','order_n']},WQ=y) for c,w in zip(CW,Y) for m,y in zip(M,w)]
def matrices(raw):
    A,B,Ah,Bh,Bd,A2,B2=[matrix(raw,t) for t in ['base','injected','baseHold','hold','thickness','baseFine','injFine']]
    T=np.stack([matrix(raw,'injected',i)[:,0] for i in ['n','k']],axis=-1)
    Y=B*gain[:,None]
    return A,B,Ah,Bh,Bd,A2,B2,T,Y
def split(D):
    mu=D.mean();a=D.mean(0)-mu;b=D.mean(1)-mu;r=D-mu-b[:,None]-a
    assert np.allclose(center(D),a+r)
    return mu,a,b,r
def diagnose(raw,folder):
    A,B,Ah,Bh,Bd,A2,B2,T,Y=matrices(raw);L=np.log(Y/A)
    mu,a,b,R=split(L)
    name='nm   baseGain  e100   deltaK/geometry  baseFineRMS  injFineRMS F_drift  ratio1 ratio2'
    details=[];summary=[]
    print(name)
    for p,c in enumerate(CW):
        a1=np.log(A2[p]/A[p]);b1=np.log(B2[p]/B[p]);e=rms(center(L[p]))
        z=[e,*[rms(center(r)) for r in [np.log(Bd[p]/B[p]),a1,b1,b1-a1]]]
        v=ratios(np.log(Y[p]))
        summary.append(dict(wl_nm=c,mean_G=np.exp(L[p].mean()),res100=e*100,d2_effect=100*z[1],baseline_drift=100*z[2],inj_drift=100*z[3],response_drift=100*z[4],PS=np.exp(v[0]),DS=np.exp(v[1])))
        print(c,np.round([np.exp(L[p].mean()),*(100*t for t in z),*np.exp(v)],6))
        for j,m in enumerate(M):
            details.append(dict(wl_nm=c,mark=m,F0=A[p,j],F1=B[p,j],Y=Y[p,j],C=Y[p,j]/A[p,j],lnC=L[p,j],common=mu,mark_term=a[j],color_term=b[p],interaction=R[p,j],r100=100*center(L)[p,j],fine0_pct=100*np.expm1(a1[j]),fine1_pct=100*np.expm1(b1[j]),H4_pct=100*(Bh[p,j]/B[p,j]-1),film2_pct=100*(Bd[p,j]/B[p,j]-1)))
    save(folder/'channels.csv',details);save(folder/'diagnosis.csv',summary)
    frac=np.array([12*mu**2,4*(a@a),3*(b@b),(R**2).sum()])/(L**2).sum()
    print('components mu, a, b, energy percent',mu,a,b,100*frac)
    print('C',Y/A,'res',center(L)*100,'max',abs(A2/A-1).max(),abs(B2/B-1).max())
    for key,Z in [('obs',Y),('noise',Y*np.exp(dlog)),('fine',B2*gain[:,None]),('plus2',Bd*gain[:,None]),('hold',Bh*gain[:,None])]:
        save(folder/(key+'.csv'),obs_from(raw,Z))
    return details
def results(raw,folder):
    folder=Path(folder);folder.mkdir(exist_ok=True,parents=True)
    diagnose(raw,folder)
    grid=sorted([r for r in raw if r['run'].startswith('grid')],key=lambda r:(r['run'],r['mark'],int(r['wl_nm'])))
    if len(grid)!=13**2*12:return
    save(folder/'grid.csv',grid)
    for key in ['obs','noise','fine','plus2']:
        t=run(grid,read(folder/(key+'.csv')),folder/key)
        print(key,'  wl,roots,n,k,G,e100,k-only score,num_ok,smin')
        for q in t:print(np.round([q[0][m] for m in ['wl_nm','isolated','n','k','G','e100','k_only_e','accepted','smin']],6))
def compare(raw,folder,verify):
    A,B,Ah,Bh,Bd,A2,B2,T,Y=matrices(raw)
    rows=[]
    for tag in ['obs','noise']:
        summ=read(folder/tag/'summary.csv')
        G=np.array([float(r['G']) for r in summ])
        for group in ['train','hold']:
            pred=matrix(verify,tag+group)*G[:,None]
            target=matrix(read_obs(raw,folder,tag),'obs') if group=='train' else Bh*gain[:,None]
            errors=100*(pred/target-1)
            print(tag,group,'absmed,max',np.median(abs(errors)),abs(errors).max(),'\n',errors)
            for i,c in enumerate(CW):
                for j,m in enumerate(M):rows.append(dict(input=tag,geometry=group,wl_nm=c,mark=m,target=target[i,j],frozen_prediction=pred[i,j],error_pct=errors[i,j]))
    save(folder/'recheck.csv',rows)
def read_obs(raw,folder,tag):return [dict(r,run='obs') for r in read(folder/(tag+'.csv'))]
if __name__=='__main__':
    folder=Path(sys.argv[1] if len(sys.argv)>1 else 'study_out')
    require(not folder.exists() or '--refresh' in sys.argv,'Please choose a fresh folder')
    raw=read('raw.csv')
    results(raw,folder)
    if Path('recheck_raw.csv').exists() and (folder/'obs').exists():compare(raw,folder,read('recheck_raw.csv'))
