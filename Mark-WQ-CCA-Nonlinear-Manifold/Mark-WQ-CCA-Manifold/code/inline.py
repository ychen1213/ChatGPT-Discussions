"""Standalone PH tool. Example: python -B code/inline.py data my_output.
train.csv and test.csv: wafer,site,x,y,S2,S3,S4,P2,P3,P4,D2,D3,D4. 
Use the same set of reliable positive channels for S, P and D (two or more).
repeats.csv optional: train wafer,site and 100*log(first/second) for those channels.
"""
from pathlib import Path
import csv,sys
import numpy as np

def load(path):
    with Path(path).open(encoding='utf-8-sig',newline='') as f:
        r=csv.DictReader(f)
        if len(set(r.fieldnames))!=len(r.fieldnames): raise ValueError("Duplicate column")
        return list(r)
def write(file,cols,rows):
    with file.open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f);w.writerow(cols.split() if isinstance(cols,str) else cols);w.writerows(rows)
def rms(z):
    return 100*np.sqrt(np.mean(z**2))
def energy(z):
    return np.sum(z*z)
def fraction(z,coeff):
    return energy(z@coeff)/energy(z)
def arr(r,c):
    a=np.array([[float(q[k]) for k in c] for q in r])
    if not len(r) or not np.isfinite(a).all():raise ValueError("Empty or non-finite matrix")
    return a
class Data:
    def __init__(self,src,cols=None):
        r=load(src)
        if not r:raise ValueError("No rows")
        self.ids=[(a['wafer'],a['site']) for a in r]
        if any(not w or not k for w,k in self.ids) or len(set(self.ids))!=len(r):raise ValueError('Duplicate or missing wafer / site')
        self.w=np.array([w for w,_ in self.ids])
        self.ws=sorted(set(self.w))
        self.groups=[np.flatnonzero(self.w==w) for w in self.ws]
        if min(map(len,self.groups))<3:raise ValueError("Need at least three sites per wafer")
        self.xy=arr(r,['x','y'])
        self.c=sorted(k[1:] for k in r[0] if k.startswith('S') and k[1:].isdigit())
        if len(self.c)<2:raise ValueError("Need at least two usable colors")
        self.keys=[m+c for m in 'SPD' for c in self.c]
        if cols is not None and self.keys!=cols:raise ValueError('Different channels')
        self.x=arr(r,self.keys)
        if self.x.min()<=0:raise ValueError('Nonpositive WQ. Use only reliable positive channels')
        self.y=np.log(self.x)
        self.mu=np.stack([self.y[g].mean(0) for g in self.groups])
        self.z=self.center(self.y)
        self.k=len(self.c)
        self.dimension=len(self.keys)
        self.P=np.kron(np.ones((3,3))/3,np.eye(self.k))
        self.D=np.eye(self.dimension)-self.P
        if len(self.z)-len(self.groups)<self.dimension or energy(self.z)<=0: raise ValueError("Insufficient variable sites")
    def center(self,x):
        z=x.copy()
        for g in self.groups:z[g]-=z[g].mean(axis=0)
        return z
    def idx(self,channels):
        return [self.keys.index(k) for k in channels]
def readsets(src):
    tr=Data(src/'train.csv')
    te=Data(src/'test.csv',tr.keys)
    if set(tr.ws)&set(te.ws):raise ValueError("Disjoint wafer IDs required")
    return tr,te
def noise(src,tr):
    if not (src/'repeats.csv').exists():return None
    rep=load(src/'repeats.csv')
    ids=[(a['wafer'],a['site']) for a in rep]
    if not set(ids)<=set(tr.ids) or len(set(ids))!=len(rep) or len(ids)<2:raise ValueError('Check train-only repeats')
    return np.cov((arr(rep,tr.keys)/100).T)/2
def pc(z):return np.linalg.svd(z,full_matrices=False)[2]
def pred_empirical(train,z):
    pred=np.zeros_like(z)
    for held in np.array_split(np.arange(z.shape[1]),3):
        keep=np.setdiff1d(np.arange(z.shape[1]),held)
        coef=np.linalg.lstsq(train[:,keep],train[:,held],rcond=None)[0]
        pred[:,held]=z[:,keep]@coef
    return pred
def cvj(z,j):
    pred=np.zeros_like(z)
    for held in np.array_split(np.arange(z.shape[1]),3):
        keep=np.setdiff1d(np.arange(z.shape[1]),held)
        if np.linalg.matrix_rank(j[keep])<j.shape[1]:raise ValueError('Unidentifiable fold')
        pred[:,held]=z[:,keep]@np.linalg.pinv(j[keep]).T@j[held].T
    return pred
def contrast(dat,c):
    i,j=dat.idx(['S'+c,'P'+c])
    return np.eye(dat.dimension)[i]-np.eye(dat.dimension)[j]
def spatial(dat,score):
    # LOOCV with fixed channels, no spatial basis learned outside each wafer.
    # Compare against leave-one-out intercept. Centering of the response cancels in both residuals.
    tot=np.zeros(score.shape[1]);base=tot.copy()
    for g in dat.groups:
        xy=dat.xy[g];scale=np.ptp(xy,axis=0)
        if np.any(scale==0) or len(g)<12:return np.full(score.shape[1],np.nan)
        x,y=((xy-xy.mean(0))/scale).T
        X=np.column_stack((np.ones(len(g)),x,y,x**2,y**2,x*y))
        H=X@np.linalg.pinv(X)
        h=1-np.diag(H)[:,None]
        if h.min()<1e-7:return np.full(score.shape[1],np.nan)
        r=score[g]
        tot+=np.sum(((r-H@r)/h)**2,axis=0)
        base+=np.sum(((r-r.mean(0))/(1-1/len(g)))**2,axis=0)
    return 1-tot/np.maximum(base,1e-30)
def run(src,out):
    tr,te=readsets(src);N=noise(src,tr)
    out.mkdir(parents=True,exist_ok=False)
    common=tr.P;diff=tr.D
    rows=[];eigen=[];loads=[];scores=[];curves=[]
    n=tr.dimension
    for mode,M,r in [('full',np.eye(n),n),('common',common,tr.k),('contrast',diff,n-tr.k)]:
        V=pc(tr.z@M)[:r].T
        for j,u in enumerate(V.T):loads.append([mode,j+1,*u])
        for part,a in [('train',tr),('test',te)]:
            z=a.z@M;s=z@V;e=np.sum(s*s,axis=0)
            fr=e/max(energy(z),1e-30)
            ss=spatial(a,s)
            rows.append([part,mode,len(a.ws),len(z),100*energy(z)/energy(a.z),rms(z),100*fr[0],100*sum(fr[:2])])
            for j,v in enumerate(V.T):
                nm=v@N@v if N is not None else None
                eigen.append([part,mode,j+1,100*fr[j],100*sum(fr[:j+1]),ss[j],
                       e[j]/(len(z)-len(a.ws))/nm if nm is not None and nm>0 else ''])
            if mode=='full':
                scores.extend([[part,*ids,*xy,*vals] for ids,xy,vals in zip(a.ids,a.xy,s)])
    write(out/'split.csv','part mode wafers sites energy_pct rms_log100 first_pct first2_pct',rows)
    write(out/'modes.csv','part mode PC energy_pct cumulative_pct spatial_LOO_R2 variance_over_repeat_noise',eigen)
    write(out/'loadings.csv',['mode','PC',*tr.keys],loads)
    write(out/'scores.csv',['part','wafer','site','x','y',*['PC'+str(j+1) for j in range(n)]],scores)
    write(out/'wafer_geom_means.csv',['part','wafer',*tr.keys],[[p,w,*np.exp(m)] for p,b in [('train',tr),('test',te)] for w,m in zip(b.ws,b.mu)])
    if N is not None:write(out/'noise_cov.csv',['field',*tr.keys],[[k,*z] for k,z in zip(tr.keys,N)])
    for i,c in enumerate(tr.c):
        for l in tr.c[i+1:]:
            a,b=contrast(tr,c),contrast(tr,l)
            for name,ds in [('train',tr),('test',te)]:
                x,y=ds.z@a,ds.z@b
                cov=np.stack([x,y])@np.stack([x,y]).T/(len(x)-len(ds.ws))
                C=np.stack([a,b])
                var=cov-C@N@C.T if N is not None else None
                curves.append([name,'S/P_'+c,'S/P_'+l,np.corrcoef(x,y)[0,1],(x@y)/(x@x),
                       var[0,1]/var[0,0] if var is not None and var[0,0]>0 else ''])
    write(out/'slopes.csv','part x y correlation raw_slope repeat_adjusted_slope',curves)
    pred=pred_empirical(tr.z,te.z)
    W=[]
    for tag,y in [('empirical',pred),('same_color',(3*te.z@common-te.z)/2),('constant',np.zeros_like(pred))]:
        for w,g in [('ALL',np.arange(len(te.z))),*zip(te.ws,te.groups)]:
            rr=(y-te.z)[g]
            W.append([tag,w,rms(rr),*[rms(x) for x in np.hsplit(rr,3)]])
    write(out/'references.csv','model wafer rms_log100 S P D',W)
    print('Paired sites',len(tr.z),len(te.z),'Training directions applied to test')
    print('Test common/contrast %',100*fraction(te.z,common),100*fraction(te.z,diff),'Empirical RMS',rms(te.z-pred))
    print('Results in',out)
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]))
