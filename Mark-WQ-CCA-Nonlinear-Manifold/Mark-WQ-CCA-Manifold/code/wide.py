"""Proportional k in percent, thickness in nm. Expand k and run a symmetric challenge."""
from experiments import *
def pairpredict(z,lib,curve=True):
    for tag in ('hd','hs8'):
        f=lib[tag]
        est=np.zeros_like(z);bounds=[]
        for held in np.array_split(np.arange(z.shape[1]),3):
            keep=np.setdiff1d(np.arange(z.shape[1]),held)
            x,p,b=fit(z,f,keep,curve=curve)
            est[:,held]=p[:,held]
            bounds.append(np.mean(np.abs(x)>=f.sc-1.e-6,axis=0))
        yield rms(est-z),*np.mean(bounds,axis=0)
def wide(src,bank,out,nruns=200):
    out.mkdir(parents=True,exist_ok=False)
    tr,te=readsets(src);keys=tr.keys
    raw=unpack(src,'extension.csv',26)
    rows=load(bank/'surfaces.csv')
    data=load(bank/'direct_check.csv')
    add=[dict(r,case='hs8') for r in rows if r['case']=='hs' and float(r['a'])==0]
    for n,m in sorted(raw.items()):
        tag,kind,h,a=n.split('_')
        assert kind=='s'
        v=(.936*m[:,0]+.064*m[:,1])[:,1:].ravel()
        d=dict(zip(keys,v),h=h,a=a)
        if tag=='wide':add.append(dict(d,case='hs8'))
        else:data.append(dict(d,tag=tag))
    for name,tab,header in [('wide',add,'case'),('mirror',data,'tag')]:
        cols=[header,'h','a',*keys]
        write(out/(name+'.csv'),cols,[[r[c] for c in cols] for r in tab])
    lib=surfaces(bank/'surfaces.csv',keys)
    lib['hs8']=Surface(add,keys)
    b=[r for r in rows if r['case']=='hs' and abs(float(r['a']))==4]
    y=lib['hs8'].f(arr(b,['h','a']))[0]-lib['hs'].f(arr(b,['h','a']))[0]
    write(out/'interpolation.csv','rms_log100 abs_max_log100',[[rms(y),np.max(np.abs(y))*100]])
    obs=[];ch=[];store=[];summary=[];planes=[]
    for tag in ['one','two','konly']:
        z=ctr(np.log(arr([a for a in data if a['tag']==tag],keys)))
        for k,(u,hits) in predict(z,lib).items():
            obs.append([tag,k,*evalrows(z,u),hits])
            ch.append([tag,k,*np.sqrt(np.mean((z-u)**2,axis=0))*100])
        if tag=='one':continue
        pair=[];rng=np.random.default_rng(129812)
        for j in range(nruns):
            y=ctr(addnoise(z,rng))
            v,w=list(pairpredict(y,lib,False))
            planes.append([tag,j,*v,*w,w[0]-v[0]])
            a,b=list(pairpredict(y,lib));diff=b[0]-a[0]
            pair.append([*a,*b,diff]);store.append([tag,j,*pair[-1]])
        a=np.array(pair);diff=a[:,-1]
        summary.append([tag,*np.median(a[:,[0,3]],axis=0),*np.percentile(diff,[2.5,50,97.5]),np.mean(diff>0),*a[:,[1,2,4,5]].mean(0)])
        print('wide, paired',summary[-1])
    for w,g in zip(te.ws,te.groups):
        a,b=list(pairpredict(te.z[g],lib))
        store.append(['old',w,*a,*b,b[0]-a[0]])
    a=np.array([r[2:] for r in store if r[0]=='old'])
    s=np.sqrt(np.mean(a[:,[0,3]]**2,0))
    print('wide, old',s)
    write(out/'direct.csv','source model log100 S P D energy_pct bound',obs)
    write(out/'channel.csv',['source','model',*keys],ch)
    write(out/'paired.csv','source trial hd hd_boundh hd_boundd hs8 hs8_boundh hs8_boundk hs8_minus_hd',store)
    write(out/'paired_plane.csv','source trial hd hd_boundh hd_boundd hs8 hs8_boundh hs8_boundk hs8_minus_hd',planes)
    write(out/'summary.csv','source median_hd median_hs8 diff_p025 diff_median diff_p975 fraction_hd_better hd_h hd_d hs8_h hs8_k',summary)
    evaluate(te,{'hd':lib['hd'],'hs8':lib['hs8']},out)
if __name__=='__main__':wide(*map(Path,sys.argv[1:4]))
