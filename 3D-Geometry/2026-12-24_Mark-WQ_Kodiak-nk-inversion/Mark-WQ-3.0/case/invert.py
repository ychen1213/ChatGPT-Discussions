"""Log-WQ bilinear surfaces and colour gain profiling. Python 3.10+, NumPy.
Input per calibrated matched unit: three marks x four colours. See the guide.
No claim of uniqueness between RCWA nodes. This script does not change any material file."""
from pathlib import Path
import numpy as np
import csv,sys,itertools,argparse
M='PSD'
def read(path):
    with Path(path).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def save(path,rows):
    if not rows:return
    with Path(path).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def require(cond,msg):
    if not cond:raise ValueError(msg)
def number(x):
    v=float(x);require(np.isfinite(v),'Non-finite number');return v
def ln(x):
    v=number(x);require(v>0,'Positive WQ required');return np.log(v)
def channel(v):
    require(v['mark'] in list(M),'Unknown mark');return (number(v['wl_nm']),v['mark'])
def parse(grid,obs):
    y={};g={};meta={}
    for r in obs:
        t=channel(r);require(t not in y,'Duplicate observation. Aggregate valid repeats first');y[t]=ln(r['WQ'])
        meta[t]=[r[c] for c in ['axis','order_m','order_n']]
        require(all(meta[t]),'Check channel metadata')
    colors=sorted(set(t[0] for t in y))
    require(len(colors)==4 and len(y)==12,'Exactly four matched wavelengths and P,S,D required')
    for r in grid:
        t=channel(r);i,j=number(r['n']),number(r['k'])
        require(t in meta and meta[t]==[r[c] for c in ['axis','order_m','order_n']],'Wavelength, axis or order mismatch')
        require(i>0 and j>=0,'Bad optical constants');key=(t,i,j)
        require(key not in g,'Duplicate grid channel');g[key]=ln(r['WQ'])
    n=np.array(sorted(set(k[1] for k in g)));k=np.array(sorted(set(k[2] for k in g)))
    require(len(n)>=2 and len(k)>=2 and len(g)==len(n)*len(k)*12,'Complete rectangular product grid required')
    X=np.array([[[[g[(c,m),i,j] for m in M] for j in k] for i in n] for c in colors])
    Y=np.array([[y[c,m] for m in M] for c in colors])
    return np.array(colors).astype(float),n,k,X,Y
def center(a):return a-np.mean(a,axis=-1,keepdims=True)
def ratios(a):return a[...,[0,2]]-a[...,[1]]
def rms(a):return np.sqrt(np.mean(a**2,axis=-1))
def mesh(n,k,X,x,y):
    # x and y are broadcastable and inside the rectangle.
    require(np.min(x)>=n[0]-1e-10 and np.max(x)<=n[-1]+1e-10 and np.min(y)>=k[0]-1e-10 and np.max(y)<=k[-1]+1e-10,'No extrapolation')
    i=np.clip(np.searchsorted(n,x,side='right')-1,0,len(n)-2);j=np.clip(np.searchsorted(k,y,side='right')-1,0,len(k)-2)
    a=((x-n[i])/(n[i+1]-n[i]))[...,None];b=((y-k[j])/(k[j+1]-k[j]))[...,None]
    return ((1-a)*X[i,j]+a*X[i+1,j])*(1-b)+((1-a)*X[i,j+1]+a*X[i+1,j+1])*b
def jac(n,k,Z,x,y):
    i=np.clip(np.searchsorted(n,x,side='right')-1,0,len(n)-2);j=np.clip(np.searchsorted(k,y,side='right')-1,0,len(k)-2)
    dn=n[i+1]-n[i];dk=k[j+1]-k[j]
    u=(x-n[i])/dn;v=(y-k[j])/dk
    b=Z[i+1,j]-Z[i,j];c=Z[i,j+1]-Z[i,j];d=Z[i+1,j+1]-Z[i+1,j]-Z[i,j+1]+Z[i,j]
    return np.stack([(b+d*v)/dn,(c+d*u)/dk],axis=1)
def crosses(n,k,X,Y):
    # Bilinear system A+B*u+C*v+D*u*v=0, coordinates in [0,1]^2.
    # Singular cells are reported separately, never certified as root-free.
    Z=ratios(X-Y);out=[];flag=[]
    for i,j in itertools.product(range(len(n)-1),range(len(k)-1)):
        block=Z[i:i+2,j:j+2]
        if np.any(block.min(axis=(0,1))>1e-10) or np.any(block.max(axis=(0,1))< -1e-10):continue
        A=Z[i,j];B=Z[i+1,j]-A;C=Z[i,j+1]-A;D=Z[i+1,j+1]-A-B-C
        det=lambda a,b:a[0]*b[1]-a[1]*b[0]
        coef=np.array([det(B,D),det(A,D)+det(B,C),det(A,C)])
        if max(abs(coef))<1e-15:flag.append((i,j));continue
        for z in np.roots(coef):
            if abs(z.imag)>1e-8 or not -1e-8<=z.real<=1+1e-8:continue
            u=np.clip(z.real,0,1);r=A+B*u;s=C+D*u
            if max(abs(s))<1e-12:flag.append((i,j));continue
            v=-r.dot(s)/s.dot(s)
            if not -1e-8<=v<=1+1e-8 or max(abs(r+s*v))>1e-8:continue
            x=n[i]+u*(n[i+1]-n[i]);y=k[j]+np.clip(v,0,1)*(k[j+1]-k[j])
            if not any(np.hypot(x-x1,y-y1)<1e-7 for x1,y1 in out):out.append((x,y))
    return sorted(out),flag
def analyse(c,n,k,X,Y,eps=.50,steps=361,n0=1.8,k0=1.2):
    nn=np.linspace(n[0],n[-1],steps);kk=np.linspace(k[0],k[-1],steps)
    dense=mesh(n,k,X,nn[:,None],kk[None,:]);diff=Y-dense;E=100*rms(center(diff))
    roots,unclear=crosses(n,k,X,Y)
    ij=np.unravel_index(E.argmin(),E.shape);mask=E<=eps
    selected=min(roots,key=lambda t:((t[0]-n0)**2+(t[1]-k0)**2,t)) if roots else (nn[ij[0]],kk[ij[1]])
    x,y=selected
    def info(x,y):
        r=Y-mesh(n,k,X,x,y);H=jac(n,k,center(X),x,y);sv=np.linalg.svd(H,compute_uv=False)
        V=jac(n,k,ratios(X),x,y);den=np.prod(np.linalg.norm(V,axis=1))
        theta=np.degrees(np.arccos(np.clip(abs(V[0].dot(V[1]))/den,0,1))) if den>0 else None
        return dict(wl_nm=c,n=x,k=y,G=np.exp(r.mean()),e100=100*rms(center(r)),smax=sv[0],smin=sv[1],angle_deg=theta)
    A=info(x,y);B=info(n0,k0)
    ne=100*rms(center(Y-mesh(n,k,X,nn,np.array(k0))));minN=ne.argmin()
    H=mesh(n,k,X,np.array(n0),kk)
    ke=100*rms(center(Y-H));minK=ke.argmin()
    def rng(arr,m,start):return arr[m][0 if start else -1] if np.any(m) else ''
    s=dict(**A,n0=n0,k0=k0,n_only=nn[minN],n_only_e=ne[minN],default_e=B['e100'],default_G=B['G'],k_only=kk[minK],k_only_e=ke[minK],isolated=len(roots),flagged=len(unclear),screen=eps,accepted=int(mask.sum()),total=mask.size,
      n_low=rng(nn,mask.any(1),1),n_high=rng(nn,mask.any(1),0),k_low=rng(kk,mask.any(0),1),k_high=rng(kk,mask.any(0),0),
      edge=int(mask[[0,-1]].any() or mask[:,[0,-1]].any()),grid_min=E.min())
    s['status']='singular_cells' if unclear else ('multiple_roots' if len(roots)>1 else ('one_interpolated_root' if roots else 'no_isolated_root'))
    profile=[dict(wl_nm=c,n=a,min_over_k=b,at_k=kk[d]) for a,b,d in zip(nn,E.min(1),E.argmin(1))]
    return s,[info(*r) for r in roots],profile,E,dense,nn,kk,mask
def run(grid,obs,dest,eps=.5,steps=361,n0=1.8,k0=1.2,refs=None):
    require(0<eps and np.isfinite(eps) and 3<=steps<=1001,'Check screen and steps')
    C,n,k,X,Y=parse(grid,obs)
    require(np.all(C==np.round(C)),'Use four integer wavelengths in nm')
    ref={number(t['wl_nm']):(number(t['n0']),number(t['k0'])) for t in refs} if refs is not None else {c:(n0,k0) for c in C}
    require(set(ref)==set(C) and (refs is None or len(refs)==4),'The reference needs one row per color')
    study=[analyse(int(c),n,k,U,V,eps,steps,*ref[c]) for c,U,V in zip(C,X,Y)]
    dest=Path(dest);dest.mkdir(parents=True,exist_ok=True)
    diag=[]
    for c,U,V,t in zip(C,X,Y,study):
        u,v=ref[c];base=mesh(n,k,U,u,v);delta=V-base
        for m,y,z,r,q in zip(M,V,base,delta,center(delta)):
            diag.append(dict(wl_nm=int(c),mark=m,observed=np.exp(y),F0=np.exp(z),C=np.exp(r),r100=100*q))
    save(dest/'corrections.csv',diag)
    save(dest/'summary.csv',[t[0] for t in study])
    roots=[d for q in study for d in q[1]]
    if roots:save(dest/'roots.csv',roots)
    else:(dest/'roots.csv').write_text('wl_nm,n,k,G,e100,smax,smin,angle_deg\n')
    save(dest/'profile.csv',[d for q in study for d in q[2]])
    return study
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('grid');p.add_argument('obs');p.add_argument('out');p.add_argument('--screen',type=float,default=.5);p.add_argument('--steps',type=int,default=361)
    p.add_argument('--n0',type=float,default=1.8);p.add_argument('--k0',type=float,default=1.2)
    p.add_argument('--refs',help='Optional CSV with wl_nm,n0,k0. Overrides n0 and k0.')
    a=p.parse_args();require(not Path(a.out).exists(),'Use a new output folder')
    for z in run(read(a.grid),read(a.obs),a.out,a.screen,a.steps,a.n0,a.k0,read(a.refs) if a.refs else None):
        t=z[0];print(int(t['wl_nm']),t['status'],'illustrative only',round(t['n'],5),round(t['k'],5),'screened',t['accepted'],'touches edge',t['edge'])
