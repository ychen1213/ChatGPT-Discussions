"""Optional regeneration of the new teaching RCWA library. Uses the earlier forward.py."""
from pathlib import Path
import sys,os
D=Path(__file__).resolve().parents[1]
root=D.parents[1]
os.environ.setdefault('MERIDIAN_SOURCE',str(root/'Meridian'))
case=Path(os.environ.get('PH_WORKED_CASE',D/'rcwa'))
rawdir=Path(os.environ.get('RCWA_OUTPUT',D/'data'))
sys.path.insert(0,str(case/'code'))
from forward import run,baseK

def design():
    # Reference t=0.10, height in nm. 's' means a relative shift of 1% per grid unit.
    for h in (-6,-4,-2,0,2,4,6):
        for kind,a in [('h',0),('d',-4),('d',4),('s',-4),('s',4)]:
            yield 'grid',kind,h,a,.10
    # New direct off-grid challenges at the original generator's t. Symmetric, zero mean.
    for h in (-5,-3,-1,1,3,5):
        yield 'one','h',h,0,.105
    for h,d in [(.5,3.5),(1.5,-1.5),(2.5,2.5),(3.5,-3.5),(4.5,1.5),(5.5,-.5)]:
        for sign in (-1,1):
            yield 'two','d',h*sign,d*sign,.105

def groupjobs():
    setups=list(design())
    for start in range(0,len(setups),4):
        jobs=[]
        for tag,kind,h,a,t in setups[start:start+4]:
            name='%s_%s_%+.1f_%+.1f'%(tag,kind,h,a)
            tilt=[t,t,-.35*t,-t]
            dk=[u+(k+u)*(a/100 if kind=='s' else 0) for u,k in zip(tilt,baseK)]
            for sw in (False,True):
                jobs.append((name+('_Y' if sw else ''),dict(dk=dk,h=h,d=a if kind=='d' else 0,switch=sw)))
        for m in 'SPD':yield m,28,6,jobs
if __name__=='__main__':
    run(list(groupjobs()),rawdir/'direct.csv',5)
