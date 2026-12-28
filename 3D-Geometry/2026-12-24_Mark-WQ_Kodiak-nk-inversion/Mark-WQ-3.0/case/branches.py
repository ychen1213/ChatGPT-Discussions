"""Optional full-wave refinement of the three teaching branches at 780 nm.
Never reads the hidden geometry's targets. Solve each training branch with fixed initial Jacobian."""
from solve import *
from invert import parse,read,save,ratios,jac,require,np
def refine(folder,out):
    folder=Path(folder);out=Path(out);out.mkdir(exist_ok=True)
    grid=read(folder/'grid.csv');obs=read(folder/'obs.csv')
    C,n,k,X,Y=parse(grid,obs);c=2
    assert C[c]==780
    points=[r for r in read(folder/'obs/roots.csv') if int(float(r['wl_nm']))==780]
    assert len(points)==3
    xy=np.array([[float(r['n']),float(r['k'])] for r in points])
    J=np.array([jac(n,k,ratios(X[c]),x,y) for x,y in xy])
    rows=[];gains=None
    for i in range(5):
        todo=[];ho=i==4
        for z,(x,y) in enumerate(xy):
            for m in marks:
                todo.append(('r%d_%s'%(i,'ABC'[z]),m,284 if ho else 280,100,20,4,{w:((x,y) if w==780 else default[w]) for w in colors}))
        execute(todo,out/'branch_raw.csv',5)
        r=read(out/'branch_raw.csv')
        changes=[]
        if not ho:gains=[]
        for z,(x,y) in enumerate(xy):
            b='ABC'[z];q=[v for v in r if v['run']=='r%d_%s'%(i,b) and int(v['wl_nm'])==780]
            f=np.array([float(next(v['WQ'] for v in q if v['mark']==m)) for m in 'PSD'])
            if not ho:
                gain=np.exp(np.mean(Y[c]-np.log(f)));gains.append(gain)
                changes.append(np.linalg.solve(J[z],ratios(Y[c])-ratios(np.log(f))))
            else:gain=gains[z]
            pred=gain*f
            rows.append(dict(step=i,branch=b,H_nm=284 if ho else 280,n=x,k=y,G=gain,P=pred[0],S=pred[1],D=pred[2],res100='' if ho else 100*np.sqrt(np.mean((np.log(pred)-Y[c])**2))))
        save(out/'frozen.csv',rows)
        if i<3:
            xy=xy+np.array(changes)
            require(np.all(xy>=[n[0],k[0]]) and np.all(xy<=[n[-1],k[-1]]),'Out of window')
if __name__=='__main__':refine(sys.argv[1],sys.argv[2])
