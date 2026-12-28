"""Run the teaching stack from Mark-WQ-3.0 at matched physical conditions.
From the workspace root, with Meridian's Python, run this script with -X utf8 -B.
No inline readings enter these simulations.
"""
from pathlib import Path
import sys,os
os.environ['PYTHONUTF8']='1'
HERE=Path(__file__).resolve().parent
os.environ.setdefault("MERIDIAN_SOURCE", str(HERE.parent.parent/"Meridian"))
sys.path.insert(0,str(HERE/"case"))
from solve import execute,colors
def cases():
    for M,N in [(20,4),(28,6)]:
        for name,n,k in [('ref',1.8,1.2),('k',1.8,1.05),('n',1.95,1.2)]:
            for mark,H,d in [('S',280,100),('P',280,100),('D',280,100),('S',290,100),('S',280,110),('S',280,105)]:
                label=f'{M}x{N}_{name}_H{H}_d{d}'
                yield (label,mark,H,d,M,N,{w:(n,k) for w in colors})
if __name__=='__main__':
    execute(cases(),HERE/'rcwa.csv',4)

