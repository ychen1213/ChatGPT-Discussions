"""Offline analysis and teaching replication. Only NumPy is required."""
from pathlib import Path
import argparse,os
for k in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']: os.environ[k]='1'
import inline as w
import shared,isomap,link,surface,experiments,wide,blind,scan,design_check
import numpy as np
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    mode=ap.add_mutually_exclusive_group(required=True)
    mode.add_argument('--demo',action='store_true',help='Replay all included teaching data without a solver')
    mode.add_argument('--src',type=Path,help='Directory containing your train.csv and test.csv')
    ap.add_argument('--out',type=Path,required=True,help='A new directory')
    ap.add_argument('--isomap',action='store_true',help='Also run dense Isomap, <=1000 paired training sites')
    ap.add_argument('--cases',type=Path,help='Your five-state candidates.csv')
    ap.add_argument('--surfaces',type=Path,help='Your rectangular surface bank')
    a=ap.parse_args()
    if a.demo and (a.cases or a.surfaces):ap.error('Supply your own models with --src only')
    src=Path(__file__).resolve().parents[1]/'data' if a.demo else a.src
    out=a.out
    tr,te=w.readsets(src)
    out.mkdir(parents=True,exist_ok=False)
    (out/'cca').mkdir()
    overview=[]
    for part,ds in [('train',tr),('test',te)]:
        for wafer,ix,mu in zip(ds.ws,ds.groups,ds.mu):overview.append([part,wafer,len(ix),*np.exp(mu)])
    w.write(out/'geometric_means.csv',['set','wafer','sites',*tr.keys],overview)
    shared.run(tr,te,out/'cca')
    if a.demo or a.cases:
        link.run(src,out/'link',a.cases,a.demo)
        blind.blind(src,out/'blind',a.cases,a.demo)
        scan.score(src,out/'scan',a.cases)
    if a.demo:
        blind.blind(src,out/'small_bank',out/'scan/candidates.csv')
        cov=w.noise(src,tr)
        w.write(out/'repeat_noise.csv','channel log100_sigma',zip(tr.keys,100*np.sqrt(np.diag(cov))))
        lib=out/'library';lib.mkdir()
        surface.export(src,lib)
        surface.main(src,lib/'surfaces.csv',out/'physics')
        experiments.stress(src,lib,out/'challenges')
        wide.wide(src,lib,out/'extension')
        design_check.design(src,lib/'surfaces.csv',out/'design',out/'extension/wide.csv')
    elif a.surfaces:
        surface.main(src,a.surfaces,out/'physics')
    if a.demo or a.isomap:isomap.infer(tr,te,out/'isomap')
    print('Finished',out)
if __name__=='__main__':main()
