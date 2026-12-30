"""Optional geometric derivatives at additional spectral settings, with Meridian and the archived PH teaching case."""
from pathlib import Path
import sys, os
folder = Path(__file__).resolve().parents[1]
root = folder.parents[1]
case = Path(os.environ.get('PH_WORKED_CASE',root/'output'/'PH-Worked-Case'))
os.environ.setdefault('MERIDIAN_SOURCE',str(root/'Meridian'))
sys.path.insert(0, str(case/'code'))
from forward import run

def extra():
    for z in [-10,5,-5,15,-15]:
        t=z/100
        for m in 'SPD':
            yield (m,28,6,[('t%+d_h%s'%(z,s),dict(dk=[t,t,-.35*t,-t],h=h,switch=pol))
                for h,s in [(-2,'m'),(2,'p')] for pol in (False,True)])
if __name__=='__main__':
    run(list(extra()),folder/'data'/'height_grid.csv',4)
