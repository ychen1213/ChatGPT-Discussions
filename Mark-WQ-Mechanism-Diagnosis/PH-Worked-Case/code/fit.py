"""Fit on the T wafers only. This module does not read V, the hidden scenario or the optional split."""
from core import *
def fromfile(f='fine.csv'):
    return extract(f)
def group(X):
    return {k:v[:,1:] for k,v in X.items()}
def cands():
    F=group(fromfile())
    Z={'base':F['base'],'orth':F['base_Y']}
    for n in ['hm','hp','dm','dp','pm','pp','dkm','dkp','dnm','dnp','prnm','prnp','tiltM','tiltP']:Z[n]=F[n]
    for q in 'hdp':Z[q+'_spread']=(F[q+'m']+F[q+'p'])/2
    te=extract('fine.csv','TE')['base'][:,1:]
    tm=extract('fine.csv','TM')['base'][:,1:]
    rm=extract('fine.csv','Rm')['base'][:,1:]
    Z.update(te80=2*(.8*te+tm)/.29,tm80=2*(te+.8*tm)/.29,both=(te+tm+rm)/.29)
    for family,label in [('A','base'),('B','tiltP'),('C','tiltM')]:
        for i in range(13): Z[f'{family}{i:02}']=mix(F,label,i/100)
    return Z
def write_score(p,Y,Z):
    a=[]
    for k,f in Z.items():
        g,e,raw=score(Y,f)
        a.append([k,raw,*g,*e,max(e),max(score(Z['base'],f)[1])])
    write(p,['model','direct_pct','G2','G3','G4','E2','E3','E4','maxE','separation'],a)
def polar(Y,B,O):
    rows=[]
    for target in [1,2]:
        for c in range(3):
            held=3-target
            x=O[:,c]/B[:,c]-1
            z=Y[:,c]/B[:,c]
            slope=(z[0]-z[target])/(x[0]-x[target]);g=z[0]-slope*x[0];p=slope/g
            pred=B[held,c]*(g+slope*x[held])
            rows.append([marks[target],marks[held],c+2,*x,*z,p,g,pred,Y[held,c],(pred/Y[held,c]-1)*100,0<=p<=1 and g>0])
    write(res/'polar.csv',['fit_with_S','held','channel','xS','xP','xD','cS','cP','cD','p','g','pred','obs','err_pct','physical'],rows)
def receiver(Y):
    a=extract('fine.csv','TE')['base'][:,1:]
    b=extract('fine.csv','TM')['base'][:,1:]
    rows=[]
    for c in range(3):
        L=Y[:,c]
        # Every pair of ratios can exchange order only when adjacent curves cross.
        # The ratio of two positive affine functions is monotone on each interval.
        cand={0.,1.}
        for i,j in [(0,1),(0,2),(1,2)]:
            den=L[i]*(a[j,c]-b[j,c])-L[j]*(a[i,c]-b[i,c])
            if abs(den)>1e-20:
                v=(L[j]*b[i,c]-L[i]*b[j,c])/den
                if 0<v<1:cand.add(v)
        def obj(v):
            C=L/(v*a[:,c]+(1-v)*b[:,c])
            return 100*(np.sqrt(max(C)/min(C))-1)
        best=min(cand,key=obj)
        rows.append([c+2,best,obj(best),len(cand)])
    write(res/'detector.csv',['channel','best_te_weight','minE_pct','breakpoints'],rows)
def statistics(p,observed,freeze):
    A,Y=obs(p)
    C=Y/observed
    wnames=sorted(set(r['wafer'] for r in read(p/'sites.csv')))
    Z=np.log(A.mean(1))
    rng=np.random.default_rng(2301)
    samples=np.stack([Z[ix].mean(0).reshape(3,3) for ix in rng.integers(len(A),size=(10000,len(A)))])
    margin=np.quantile(np.ptp(samples-np.log(Y),axis=1).max(1),.95)/2
    rec=[]
    for tag,f in freeze.items():
        g,e,raw=score(Y,f)
        top=np.log1p(max(e)/100)
        rec.append([tag,*g,*e,raw,*[100*math.expm1(max(0,top+d)) for d in (-margin,margin)],*np.max(abs(np.log(Y/f)),axis=0)])
    write(p/'comparison.csv',['model','G2','G3','G4','E2','E3','E4','raw_pct','lo_E','hi_E','directlog2','directlog3','directlog4'],rec)
    write(p/'perwafer.csv',['wafer',*cols,'E2','E3','E4'],[[w,*A[i].mean(0),*score(A[i].mean(0).reshape(3,3),observed)[1]] for i,w in enumerate(wnames)])
    write(p/'means.csv',['mark','channel','observed','default','C'],[[m,c+2,Y[i,c],observed[i,c],C[i,c]] for i,m in enumerate(marks) for c in range(3)])
    return Y
def train():
    _,Y=obs(cal); Z=cands()
    models(sol/'step1.csv',{'base':Z['base']})
    models(sol/'step2.csv',{'base':Z['base'],'orth':Z['orth']})
    models(sol/'all.csv',Z)
    write_score(res/'ranking.csv',Y,Z)
    polar(Y,Z['base'],Z['orth']);receiver(Y)
    frozen={'base':Z['base']}
    picks=[]
    for tag in ['base','A','B','C']:
        k=tag if tag=='base' else min((a for a in Z if len(a)==3 and a.startswith(tag)),key=lambda a:max(score(Y,Z[a])[1]))
        g,e,r=score(Y,Z[k])
        name='G_only' if k=='base' else 'lock_'+k
        frozen[name]=Z[k]*g
        picks.append([name,k,*g,*e,max(e),r])
        if tag!='base':frozen['noG_'+k]=Z[k]
    write(res/'locked.csv',['frozen','grid','G2','G3','G4','E2','E3','E4','maxE','direct'],picks)
    models(res/'frozen.csv',frozen)
    keep=['base','orth','hp','hm','h_spread','dkm','dkp','tiltP','tiltM','dnm','dnp','prnm','prnp','te80','tm80','both']+[r[1] for r in picks[1:]]
    reduced={k:Z[k] for k in keep}
    models(sol/'short.csv',reduced)
    statistics(cal,Z['base'],reduced)
    print('T',Y,Y/Z['base'])
    for r in picks:print(r[0],np.round(r[2:],5))
if __name__=='__main__':train()

