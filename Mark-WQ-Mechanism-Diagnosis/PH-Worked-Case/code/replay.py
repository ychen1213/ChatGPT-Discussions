"""Offline replay on the packaged teaching data. Writes a NEW directory, leaves the source intact."""
from pathlib import Path
import shutil,sys,subprocess,hashlib
D=Path(__file__).resolve().parents[1]
def run(out):
    out=Path(out).resolve()
    if out==D or D in out.parents and out.relative_to(D).parts[0] in {p.name for p in D.iterdir()}:raise ValueError('Choose an empty new location')
    out.mkdir(exist_ok=False,parents=True)
    for nm in ['code','02-rcwa','03-calibration','04-validation','05-results','06-reveal']:(out/nm).mkdir()
    for name in ['fit','core','clean','validate','audit']:
        shutil.copyfile(D/f'code/{name}.py',out/f'code/{name}.py')
    def copy(n):shutil.copyfile(D/n,out/n)
    for n in ['fine','check','extra','pilot','screen','height','angle','audit','anchor']:copy('02-rcwa/'+n+'.csv')
    copy('03-calibration/raw.csv')
    def call(*args):subprocess.run([sys.executable,'-X','utf8','-B',*args],cwd=out/'code',check=True)
    call('clean.py','03');call('fit.py')
    frozen=out/'05-results/frozen.csv'
    print('T frozen SHA256',hashlib.sha256(frozen.read_bytes()).hexdigest(),flush=True)
    copy('04-validation/raw.csv')
    call('clean.py','04');call('validate.py')
    copy('06-reveal/optional_split.csv')
    # verify() also checks the held-out file gen.csv for formatting, after all scores are locked.
    copy('02-rcwa/gen.csv')
    call('audit.py');call('-c','from validate import paired;paired()')
    import csv,math
    cnt=0
    for p in out.glob('*/*.csv'):
        ref=D/p.relative_to(out)
        def data(path):
            with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.reader(f))
        x,y=data(ref),data(p)
        if x==y:cnt+=1;continue
        assert len(x)==len(y),p
        for a,b in zip(x,y):
            assert len(a)==len(b)
            for i,j in zip(a,b):
                if i!=j: assert math.isclose(float(i),float(j),rel_tol=1e-7,abs_tol=1e-7),(p,i,j)
        cnt+=1
    print('Replayed / checked',cnt,'CSV files including copied inputs.',out)
if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else D/'local-replay')
