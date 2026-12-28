"""Instructor only. Generates the raw logs, not used in inference. All WQs here are synthetic."""
from core import *
from hidden import K,P
T=extract('gen.csv')
def F(label):return mix(T,label,P)
B=F('truth')
def perturb(h,d,p):
    z=np.log(B)
    for tag,x in [('h',h),('d',d),('p',p)]:
        l=np.log(F('tr_'+tag+'m')/B)
        r=np.log(F('tr_'+tag+'p')/B)
        z+=x*(r-l)/4+x*x*(r+l)/8
    return np.exp(z)
def check():
    audit=[]
    for label,h,d,p in [('test1',1.2,-1.4,.9),('test2',-.9,1.,-1.1),('test3',.5,1.3,1.4)]:
        est=perturb(h,d,p);real=F(label)
        for i,m in enumerate(marks):
            for c,w in enumerate(waves):
                audit.append([label,m,w,h,d,p,est[i,c],real[i,c],100*(est[i,c]/real[i,c]-1)])
    write(key/'joint_checks.csv',['case','mark','wl','h','d','pr','surrogate','direct','diff_pct'],audit)
def create():
    xy=np.array([(x,y) for y in range(3,-4,-1) for x in range(-3,4) if x*x+y*y<=10])
    assert len(xy)==37
    x,y=xy.T/3
    feats=np.array([x,y,x**2+y**2,x*y,x*x-y*y]).T
    rng=np.random.default_rng(425621)
    header=['wafer','field','mark','x_mm','y_mm','rep','channel','wl_nm','axis','tool','recipe','flag','wq_pct']
    latent=[]
    for nm,nw,part in [('T',12,cal),('V',6,val)]:
        out=[]
        for i in range(1,nw+1):
            w=f'{nm}{i:02}'
            maps=feats@rng.normal(size=(5,3))+rng.normal(0,.08,size=(37,3))
            maps-=maps.mean(0)
            maps=maps/np.max(abs(maps),axis=0)*[1.25,1.65,1.4]
            idx=rng.choice(np.arange(1,37),size=8,replace=False)
            fail=idx[:3];repeat=set(idx[3:])|{0}
            for t,((xx,yy),(h,d,p)) in enumerate(zip(xy,maps)):
                site=f'F{t+1:02}'
                latent.append([w,site,h,d,p])
                ideal=perturb(h,d,p)
                for rep in ([1,2] if t in repeat else [1]):
                    noisy=100*ideal*np.exp(rng.normal(0,.003)+rng.normal(0,.0075,(3,4)))
                    for mi,(m,ox,oy) in enumerate([('S',0.,0.),('P',.16,-.12),('D',-.12,.15)]):
                        for j,lam in enumerate(waves):
                            X,Y=39*xx+ox,39*yy+oy;flag='OK'
                            if t==fail[0] and m=='S' and j==2:flag='UNLOCK'
                            if t==fail[1] and m=='P' and j==3:continue
                            if t==fail[2] and m=='D':X+=1.2
                            val0=noisy[mi,j]
                            if val0<.005:flag='LT'
                            out.append([w,site,m,f'{X:.3f}',f'{Y:.3f}',rep,'C'+str(j+1),lam,'YXYX'[j],'A','PH-01',flag,f'{val0:.9f}'])
            out.append(out[-1].copy())
        rng.shuffle(out)
        write(part/'raw.csv',header,out)
        print(nm,nw,len(out))
    write(key/'latent.csv',['wafer','field','dh_nm','dd_nm','dpr_nm'],latent)
    # Optional independent paired thickness intervention. Separate from the main PH evidence.
    rows=[]
    for i in range(1,9):
        for cond,f in [('A',F('truth')),('B',F('extraPH'))]:
            for m,z in zip(marks,f):
                rows.append([i,cond,m,*z[1:]*np.exp(rng.normal(0,.0075,3))])
    write(key/'optional_split.csv',['pair','state','mark','C2','C3','C4'],rows)
if __name__=='__main__':check();create()

