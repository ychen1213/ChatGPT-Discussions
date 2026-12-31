"""Replay from the included numerical outputs in a new directory. Python and NumPy only."""
import os,sys
from pathlib import Path
for k in ['MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS']:os.environ[k]='1'
if len(sys.argv)!=2:raise SystemExit('python code/replay.py new_result_directory')
out=Path(sys.argv[1]).resolve()
out.mkdir(parents=True,exist_ok=False)
os.environ["OP_OUT"]=str(out)
from model import *
from design import select,budget,completeness
from stress import demos,scale_proof,pca
from edge_test import calc
from field import audit
printdir();blind();bands()
demos();scale_proof();pca()
select();budget();completeness()
calc()
audit(DATA/'teaching_sites.csv',out/'field')
for row in rows(DATA/'estimates.csv'):
    if not row['method'].startswith('spatial'):continue
    target=[x for x in rows(out/'field/scale.csv') if x['lot']=='old_'+row['part'] and x['radius']==row['method'].split('_')[1]][0]
    np.testing.assert_allclose([float(row[k]) for k in ['a3_A','b4_B']],[float(target[k]) for k in ['alpha','beta']],atol=1e-11)
print("All former spatial slope checks passed")
