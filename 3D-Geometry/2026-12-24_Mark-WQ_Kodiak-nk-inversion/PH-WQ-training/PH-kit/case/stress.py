"""A controlled four-hypothesis injection experiment with equal log errors.
Uses only a single complete PH triplet at a time. Not a confidence interval.
"""
from walk import *
def stress(src,out):
    raw=load(src)
    db={(int(r["wl"] if 'wl' in r else r['wavelength_nm']),r["mark"],float(r["H"]),float(r["k"]),float(r["d"])):math.log(float(r["WQ"])) for r in raw if int(r["M"])==20 and float(r["n"])==1.8 and int(r["pr"])==70 and float(r['angle'])==90}
    def vector(h,k,d):return [db[c,m,h,k,d] for c in W for m in MARK]
    def strip(z):
        g=[sum(z[i:i+3])/3 for i in range(0,12,3)]
        return [x-g[j//3] for j,x in enumerate(z)]
    choices={'base':vector(280,1.2,100),'H':vector(284,1.2,100),'k':vector(280,1.23,100),'d':vector(280,1.2,102.24)}
    pred={x:strip(v) for x,v in choices.items()}
    rng=random.Random(703)
    res=[]
    for err in (.01,.03,.05):
        for tag,q in choices.items():
            counter=collections.Counter();strict=collections.Counter()
            for rep in range(200):
                y=strip([v+math.log(G[j//3])+rng.gauss(0,err) for j,v in enumerate(q)])
                loss=sorted((sum(((u-v)/err)**2 for u,v in zip(x,y)),m) for m,x in pred.items())
                counter[loss[0][1]]+=1
                strict[loss[0][1] if loss[1][0]-loss[0][0]>4 else 'unclear']+=1
            for key,r in [('nearest',counter),('with_abstention',strict)]:
                res.append(dict(noise=err,true=tag,rule=key,N=200,**{a:r[a] for a in [*choices,'unclear']}))
    write(out,res)
if __name__=='__main__':
    pa=argparse.ArgumentParser()
    pa.add_argument('--input',type=Path,default=HERE/'rcwa.csv')
    pa.add_argument('--out',type=Path,default=HERE/'injection_new.csv')
    a=pa.parse_args()
    if a.out.exists():sys.exit('Choose a new output file')
    stress(a.input,a.out)
    print(a.out)
