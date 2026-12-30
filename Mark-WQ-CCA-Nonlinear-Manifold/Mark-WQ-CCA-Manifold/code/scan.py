"""Build teaching finite differences, then score candidate responses using only paired WQs.
Usage: python -B code/scan.py data my_scan 
or python -B code/scan.py site my_scan site/candidates.csv
For your data each candidate needs rows case,side,S2,S3,... with side in base,hm,hp,dm,dp.
"""
from inline import *

def axis_read(file):
    a={}
    for r in load(file):
        m=r['mark'];w=int(r['wl']);ax=r['axis']
        c=[532,635,780,850].index(w)
        if ax not in 'XY' or int(r['M_cut'])!=28 or int(r['N_cut'])!=6:raise ValueError('channel order')
        o=int(ax!='YXYX'[c])
        key=(r['case'].removesuffix('_Y'),o,m,w)
        if key in a:raise ValueError('collision '+str(key))
        a[key]=float(r['WQ'])
    return a
def library(src):
    cache={}
    for fn in ['height_grid','n_grid','fine','extra','kalt']:cache.update(axis_read(src/(fn+'.csv')))
    def axis(name):return np.array([[cache[name,o,m,l] for m in 'SPD' for l in (635,780,850)] for o in (0,1)])
    nodes={(float(r['t']),int(float(r['dd'])),int(r['orth'])):np.array([float(r[m+c]) for m in 'SPD' for c in '234']) for r in load(src/'nodes.csv')}
    for z in (-15,-10,-5,0,5,10,15):
        def node(dd):return np.stack([nodes[z/100,dd,o] for o in (0,1)])
        hpref={0:'',10:'sl_'}.get(z,'t%+d_'%z)
        a={'base':node(0),'hm':axis(hpref+'hm'),'hp':axis(hpref+'hp'),'dm':node(-2),'dp':node(2)}
        if z in (0,10):
            for k in ['dm','dp']:
                np.testing.assert_allclose(a[k],axis(hpref+k),rtol=1e-10,atol=0)
        yield (z,0),a
        if z in (0,10):
            for dn in (-8,8):
                names=['b','hm','hp','dm','dp']
                b={('base' if k=='b' else k):axis('t%+d_n%+d_%s'%(z,dn,k)) for k in names}
                yield (z,dn),b
def mix(a,q):return a[0]+q*(a[1]-a[0])
def cand(src,keys,external):
    if external:
        lib={}
        for row in load(external):
            d=lib.setdefault(row['case'],{})
            if row['side'] in d:raise ValueError('Duplicate row')
            d[row['side']]=arr([row],keys)[0]
        for key,m in lib.items():
            if not key or set(m)!={'base','hm','hp','dm','dp'}: raise ValueError('Incomplete five-state candidate')
            yield [key,'','',''],m
    else:
        if keys!=[m+c for m in 'SPD' for c in '234']:raise ValueError('The teaching grid needs S,P,D 234')
        for (z,n),a in library(src):
            for k in range(0,121,2):
                q=k/1000
                yield ['t%+d_n%+d_q%03d'%(z,n,k),z/100,n/100,q],{side:mix(x,q) for side,x in a.items()}
def derivatives(m):
    if any(np.any(v<=0) or not np.isfinite(v).all() for v in m.values()):raise ValueError('Nonpositive WQ')
    return np.stack([np.log(m[c+'p']/m[c+'m'])/2 for c in 'hd'],axis=1)
def overlap(X,z):return 100*energy(z@X@np.linalg.pinv(X))/energy(z)
def marks(z,pred):
    return [rms(x) for x in np.hsplit(z-pred,3)]
def score(src,out,external=None):
    tr,te=readsets(src)
    D=tr.D;P=tr.P
    trainmu=tr.mu.mean(0);testmu=te.mu.mean(0)
    a,b=[contrast(tr,c) for c in tr.c[:2]]
    rows=[];cv=[];sims=[];work=[];holdmean=[]
    for labels,m in cand(src,tr.keys,external):
        J=derivatives(m)
        h=J[:,0];d=J[:,1]
        if np.linalg.norm(D@h)<1e-11 or abs(h@a)<1e-11:
            slope=np.nan
        else:slope=(h@b)/(h@a)
        try:
            f=cvj(tr.z,J);g=cvj(te.z,J)
        except ValueError:
            print('Skipped rank-deficient case',labels[0]);continue
        logW=np.log(m['base'])
        L=(trainmu-logW)@P
        trainerr=tr.z-f;testerr=te.z-g
        mu1=rms(trainmu-logW-L)
        mu2=rms(testmu-logW-L)
        # Per color, calibrate each held Mark using ONLY the other two training Marks.
        train_gap=(trainmu-logW).reshape(3,-1)
        held_gain=((train_gap.sum(0)-train_gap)/2).ravel()
        held_err=logW+held_gain-testmu
        holdmean.append([labels[0],rms(held_err),*list(100*np.expm1(held_err))])
        ratios=[100*np.linalg.norm(D@v)**2/(v@v) for v in (h,d)]
        rows.append([*labels,mu1,mu2,rms(trainerr),rms(testerr),*marks(te.z,g),slope,
          overlap(D@J[:,0:1],tr.z@D),overlap(D@J[:,0:1],te.z@D),
          *ratios,np.linalg.cond(J/np.linalg.norm(J,axis=0)),*np.exp(L[:tr.k])])
        work.append([energy(trainerr[k])/len(k) for k in tr.groups])
        cv.extend([[labels[0],w,rms(testerr[k])] for w,k in zip(te.ws,te.groups)])
        if not external and labels[-1] in (0,.064):sims.extend([[labels[0],side,*v] for side,v in m.items()])
    if not rows: raise ValueError('No usable cases')
    out.mkdir(exist_ok=False,parents=True)
    header='case t dn q mu_train mu_test wave_train wave_test errS errP errD slope_h contrast_h_train_pct contrast_h_test_pct h_after_D_pct d_after_D_pct condition'.split()+['G'+k for k in tr.c]
    write(out/'grid.csv',header,rows)
    write(out/'held_mean.csv',['case','mean_log100',*['pct_'+k for k in tr.keys]],holdmean)
    write(out/'by_wafer.csv','case wafer rms_log100',cv)
    if sims:write(out/'candidates.csv',['case','side',*tr.keys],sims)
    rng=np.random.default_rng(318)
    pick=rng.integers(0,len(tr.ws),size=(2000,len(tr.ws)))
    # Resample whole wafers, holding candidate library and wafer preprocessing fixed.
    probs=np.stack([(pick==i).sum(1) for i in range(len(tr.ws))])/len(tr.ws)
    s=np.asarray(work)@probs
    wins=np.bincount(np.argmin(s,axis=0),minlength=len(rows))
    write(out/'bootstrap.csv','case t dn q wins draws',[[*r[:4],n,len(pick)] for r,n in zip(rows,wins) if n])
    summary=[]
    for title,k in [('mean',4),('wave',6),('differential_h',12)]:
        idx=min(range(len(rows)),key=lambda i:rows[i][k]*(-1 if k==12 else 1))
        summary.append([title,*rows[idx]])
        print(title,rows[idx][0],np.round(rows[idx][4:16],4))
    write(out/'selected.csv',['criterion',*header],summary)
    if not external:
        best=[min([r for r in rows if tuple(r[1:3])==key],key=lambda r:r[6]) for key in sorted(set(tuple(x[1:3]) for x in rows))]
        write(out/'profile.csv',header,best)
        print('Training q selected by fluctuation, profile over t & dn')
        for r in best:print(r[0],np.round([r[n] for n in [5,6,7,11,13]],5))
if __name__=='__main__':
    score(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]) if len(sys.argv)>3 else None)
