"""Optional RCWA for the spatial alternative. Same software requirements as rebuild_grid."""
from rebuild_grid import *
from forward import baseK
def new(m):
    out=[];cache=ModeCache(max_mb=750,workers=1)
    tilt=[.10,.10,-.035,-.10]
    for sign,label in [(-1,'m'),(1,'p')]:
        for name,deltas in [('uniform',[sign*.04]*4),('scale',[(k+t)*sign*.04 for k,t in zip(baseK,tilt)])]:
            for pol in (0,1):
                tag=name+label+('_Y' if pol else '')
                out.extend(solve(m,tag,28,6,cache,dict(dk=[t+x for t,x in zip(tilt,deltas)],switch=bool(pol))))
    return out
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool,(D/'data'/'kalt.csv').open('x',encoding='utf-8',newline='') as f:
        for i,rows in enumerate(pool.map(new,'SPD')):
            if not i:
                w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader()
            w.writerows(rows);f.flush();print(i,len(rows),flush=True)
