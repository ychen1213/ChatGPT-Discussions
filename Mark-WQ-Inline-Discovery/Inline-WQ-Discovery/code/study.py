"""Run all requested modules in a new folder. Supply --demo only for the teaching case."""
from pathlib import Path
import argparse
import numpy as np
import inline,response,paircheck,scan,compare,checks

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('input',type=Path)
    ap.add_argument('output',type=Path)
    ap.add_argument('--channels',nargs=3,default=['2','3','4'])
    ap.add_argument('--cases',type=Path,help='Site simulation table, columns case,side,S2,...,D4')
    ap.add_argument('--demo',action='store_true')
    ap.add_argument('--pairs',action='store_true',help='Run common-site wafer differencing')
    a=ap.parse_args()
    src=a.input;out=a.output
    if a.demo and (a.cases or a.channels!=['2','3','4'] or src.resolve()!=Path(__file__).resolve().parents[1]/'data'):
        ap.error('Use --demo only with the included data, unmodified channel order and no --cases')
    if out.exists():ap.error('Use a fresh output directory')
    if not src.is_dir():ap.error('Missing input folder')
    inline.run(src,out/'inline')
    if a.demo or a.cases:scan.score(src,out/'scan',a.cases)
    # A named coefficient has physical meaning only if both coordinates are supported.
    response.run(src,out/'response',a.channels)
    if a.demo or a.pairs:paircheck.run(src,out/'pairs',a.channels,a.demo)
    if a.demo or a.cases:compare.run(src,out/'comparison',a.cases,a.channels)
    if a.demo:
        y=out/'checks';y.mkdir()
        checks.simulation(src,y,out/'comparison',out/'scan')
    print('Tables written locally in',out)
if __name__=='__main__':main()
