"""RCWA response surfaces. Interpolate log-WQ in h by cubic Hermite and a by a quadratic.
A local finite-difference tangent and all curved fits use the same nominal point and grid.
"""
from shared import *
def unpack(src,file='direct.csv',count=53):
    raw=load(src/file)
    if len(raw)!=count*24:raise ValueError(f'Expected {count} x 24 rows')
    blocks={}
    for r in raw:
        u=r['case'].removesuffix('_Y')
        s=int(r['case'].endswith('_Y'))
        c=(532,635,780,850).index(int(r['wl']))
        assert r['axis']==('YXYX','XYXY')[s][c]
        idx=('SPD'.index(r['mark']),s,c)
        a=blocks.setdefault(u,np.full((3,2,4),np.nan))
        assert np.isnan(a[idx])
        a[idx]=float(r['WQ'])
    assert len(blocks)==count and all(np.isfinite(m).all() for m in blocks.values())
    return blocks
def export(src,out,q=.064):
    raw=unpack(src)
    bank=[];obs=[]
    for n,m in sorted(raw.items()):
        tag,kind,h,a=n.split('_')
        v=((1-q)*m[:,0]+q*m[:,1])[:,1:].ravel()
        assert np.all(v>0) and np.isfinite(m).all()
        if tag=='grid':
            for k in (['hd','hs'] if kind=='h' else ['h'+kind]):
                bank.append([k,float(h),float(a),*v])
        else:
            obs.append([tag,float(h),float(a),*v])
    keys=[m+c for m in 'SPD' for c in '234']
    write(out/'surfaces.csv',['case','h','a',*keys],bank)
    write(out/'direct_check.csv',['tag','h','a',*keys],obs)

class Surface:
    def __init__(self,rows,keys):
        self.h=np.array(sorted(set(float(r['h']) for r in rows)))
        self.a=np.array(sorted(set(float(r['a']) for r in rows)))
        self.dh=self.h[1]-self.h[0]
        self.da=self.a[-1]
        if len(self.h)<5 or not np.allclose(np.diff(self.h),self.dh) or self.h[len(self.h)//2]!=0 or len(self.h)%2==0:
            raise ValueError('Need 5+ evenly spaced h values symmetric about 0')
        if len(self.a)!=3 or not np.allclose(self.a,[-self.da,0,self.da]):raise ValueError('Need a=-step,0,+step')
        table={(float(r['h']),float(r['a'])):arr([r],keys)[0] for r in rows}
        if len(table)!=len(rows) or len(table)!=len(self.h)*3 or any(min(a)<=0 for a in table.values()) or not np.isfinite(self.h).all() or not np.isfinite(self.a).all():raise ValueError('Incomplete or invalid surface')
        v=np.log(np.array([[table[h,a] for a in self.a] for h in self.h]))
        self.y=v-v[len(self.h)//2,1]
        self.m=np.gradient(self.y,self.dh,axis=0,edge_order=2)
        self.sc=np.array([self.h[-1],self.da])
        self.J=self.f(np.zeros((1,2)))[1][0]
    def f(self,x):
        h=x[:,0];u=x[:,1]/self.da
        j=np.clip(np.floor((h-self.h[0])/self.dh).astype(int),0,len(self.h)-2)
        t=((h-self.h[j])/self.dh)[:,None,None]
        y=self.y[j];m=self.m[j]*self.dh
        v=self.y[j+1]-y
        c=3*v-2*m-self.m[j+1]*self.dh
        d=-2*v+m+self.m[j+1]*self.dh
        a=y+t*(m+t*(c+t*d));dh=(m+2*c*t+3*d*t*t)/self.dh
        ww=np.column_stack([.5*u*(u-1),1-u*u,.5*u*(u+1)])
        dw=np.column_stack([u-.5,-2*u,u+.5])/self.da
        dot=lambda a,b:np.einsum('ijk,ij->ik',a,b)
        return dot(a,ww),np.stack([dot(dh,ww),dot(a,dw)],axis=2)
def surfaces(path,keys):
    rows=load(path)
    return {k:Surface([r for r in rows if r['case']==k],keys) for k in sorted(set(r['case'] for r in rows))}
def constraint(x,limit):
    # Euclidean projection onto zero-mean and box constraints. Axis centers are assumptions.
    m=x-x.mean(0)
    if np.all(abs(m)<=limit):return m
    lo=x.min(0)-limit;hi=x.max(0)+limit
    for _ in range(35):
        mid=(hi+lo)/2
        pos=np.clip(x-mid,-limit,limit).mean(0)>0
        lo=np.where(pos,mid,lo);hi=np.where(pos,hi,mid)
    return np.clip(x-(hi+lo)/2,-limit,limit)
def fit(z,surf,ix,r=2,curve=True,gain=False):
    # Always estimate local parameters using only known channels.
    # gain=True projects out a per-site, per-color term from the two visible Marks.
    def contrast(y):
        if not gain:return y
        a,b=np.split(y,2,axis=1)
        return a-b
    y=contrast(z[:,ix])
    y=y-y.mean(0)
    J=contrast(surf.J[None,ix,:r])[0]
    if np.linalg.matrix_rank(J)<r:raise ValueError('Rank loss on visible Marks')
    x=constraint(y@np.linalg.pinv(J).T,surf.sc[:r])
    def evaluate(x):
        if curve:
            w,j=surf.f(np.pad(x,((0,0),(0,2-r))))
        else:
            w=x@surf.J[:,:r].T
            j=np.broadcast_to(surf.J,(len(x),*surf.J.shape))
        w=w-w.mean(0)
        resid=y-contrast(w[:,ix])
        return w,contrast(j[:,ix,:r]),resid
    w,j,e=evaluate(x)
    if curve:
        for step in range(18):
            # Linearized update with nuisance offsets from centering, damped by a line search.
            upd=np.einsum('ijk,ik->ij',np.linalg.pinv(j),e)
            old=energy(e)
            for alpha in (1,.5,.25,.125,.0625):
                v=constraint(x+alpha*upd,surf.sc[:r])
                p,q,b=evaluate(v)
                if energy(b)<old:break
            if energy(b)>=old:break
            x,w,j,e=v,p,q,b
            if old-energy(e)<1e-13:break
    if gain:
        extra=np.mean(np.split(z[:,ix]-w[:,ix],2,axis=1),axis=0)
        w+=np.tile(extra,(1,3))
    return x,w,np.mean(np.any(np.abs(x)>=surf.sc[:r]-1.e-6,axis=1))
def variants(lib):
    for k,f in lib.items():
        for flag in [False,True]:
            end='_surface' if flag else '_plane'
            yield k+end,f,2,flag,False
    f=next(iter(lib.values()))
    for tag,c,gain in [('h_line',False,False),('h_curve',True,False),('h_curve_gain',True,True)]:
        yield tag,f,1,c,gain
def predict(z,lib):
    out={}
    for tag,f,r,curve,gain in variants(lib):
        est=np.zeros_like(z);hits=[]
        for j in range(3):
            held=np.array_split(np.arange(z.shape[1]),3)[j]
            keep=np.setdiff1d(np.arange(z.shape[1]),held)
            _,p,b=fit(z,f,keep,r,curve,gain)
            est[:,held]=p[:,held];hits.append(b)
        out[tag]=(est,float(np.mean(hits)))
    return out
def evalrows(z,est):
    a=est-z
    return [rms(a),*[rms(b) for b in np.hsplit(a,3)],100*(1-energy(a)/energy(z))]
def evaluate(ds,lib,out,tag='test'):
    scores=[];allpred={};hits={};surv=[]
    for w,g in zip(ds.ws,ds.groups):
        z=ds.z[g]
        for k,(pred,h) in predict(z,lib).items():
            scores.append([k,w,*evalrows(z,pred),h])
            allpred.setdefault(k,np.zeros_like(ds.z))[g]=pred
            hits.setdefault(k,[]).append(h)
    for k,pred in allpred.items():
        scores.append([k,'ALL',*evalrows(ds.z,pred),np.mean(hits[k])])
        print(tag,k,round(rms(ds.z-pred),5),'boundary %',round(100*np.mean(hits[k]),3))
    write(out/(tag+'_physical.csv'),'model wafer rms_log100 S P D energy_pct boundary_fraction',scores)
    return allpred
def point_errors(ds,lib,out):
    a=[]
    for label,s,r,curve,gain in variants(lib):
        if gain:continue
        for w,g in zip(ds.ws,ds.groups):
            z=ds.z[g]
            p,v,h=fit(z,s,np.arange(ds.dimension),r,curve)
            for k,(x,u,q) in enumerate(zip(p,z,v)):
                a.append([label,w,ds.ids[g[k]][1],x[0],x[1] if r>1 else '',rms(u-q)])
    write(out/'relative_fits.csv','model wafer site h second in_sample_log100',a)
def main(src,bank,out):
    tr,te=readsets(src)
    out.mkdir(parents=True,exist_ok=False)
    lib=surfaces(bank,tr.keys)
    evaluate(tr,lib,out,'train');evaluate(te,lib,out)
    point_errors(te,lib,out)
if __name__=='__main__':main(*map(Path,sys.argv[1:4]))
