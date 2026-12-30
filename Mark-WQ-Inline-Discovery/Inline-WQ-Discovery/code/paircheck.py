"""Subtract matched sites on disjoint pairs of wafers before spatial estimation.
Diagnostic for common wafer-fixed patterns, not a tool attribution test.
Optional pairs.csv columns left,right, containing disjoint wafer pairs split by train/test.
"""
from response import *

def pairmat(ds,z,pairs=None):
    if pairs is None:pairs=list(zip(ds.ws[::2],ds.ws[1::2]))
    if not pairs or len(set(i for p in pairs for i in p))!=2*len(pairs):raise ValueError('Need disjoint wafer pairs')
    lookup={w:{(ds.ids[i][1],*ds.xy[i]):i for i in g} for w,g in zip(ds.ws,ds.groups)}
    rows=[];counts=[]
    for w,v in pairs:
        common=sorted(set(lookup[w]) & set(lookup[v]))
        if len(common)<6:raise ValueError('Need at least 6 exactly matched (site,x,y) per wafer pair; use design coordinates')
        a=[lookup[w][k] for k in common];b=[lookup[v][k] for k in common]
        delta=(z[a]-z[b])/np.sqrt(2)
        W,n=pair_weights(ds.xy[a],1.05)
        rows.append(delta.T@W@delta)
        counts.append([w,v,len(a),n])
    return np.stack(rows),counts
def run(src,out,channels,stress=False):
    tr,te=readsets(src);R,Y=operators(tr,channels)
    custom=None
    if (src/'pairs.csv').exists():
        custom=[(i['left'],i['right']) for i in load(src/'pairs.csv')]
        if any(not any(u in ds.ws and w in ds.ws for ds in (tr,te)) for u,w in custom): raise ValueError('Invalid pairs')
    out.mkdir(parents=True,exist_ok=False)
    res=[];sizes=[]
    for tag,ds in [('train',tr),('test',te)]:
        pairs=None if custom is None else [(w,v) for w,v in custom if w in ds.ws]
        trials=[('unmodified',ds.y)]
        if stress:
            rho=np.linalg.norm(ds.xy,axis=1)**2
            rho=(rho-rho.mean())/rho.std()
            channel=np.tile(np.array([1.,0.,0.]),3)
            drift=.02*rho[:,None]*channel
            flip=np.ones_like(rho)
            for g in ds.groups[::2]:flip[g]*=-1
            trials.extend([('fixed_radial_C2_rms2pct',ds.y+drift),('changing_sign_C2_rms2pct',ds.y+drift*flip[:,None])])
        for label,z in trials:
            raw=matrices(ds,1.05,z)[0].mean(0)
            pair,counts=pairmat(ds,z,pairs)
            if label=='unmodified':sizes.extend([[tag,*row] for row in counts])
            for name,C in [('single',raw),('difference',pair.mean(0))]:
                H=fits(C,R,Y)[0]
                Q=R@C@R.T
                res.append([tag,label,name,*pack(H),np.linalg.cond(Q),min(np.linalg.eigvalsh(Q))])
                print(tag,label,name,np.round(pack(H)[:2],6))
    write(out/'paired.csv','part condition processing '+HEAD+' cond min_eig',res)
    write(out/'matching.csv','part left right sites undirected_pairs',sizes)
if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3:6] or ['2','3','4'])
