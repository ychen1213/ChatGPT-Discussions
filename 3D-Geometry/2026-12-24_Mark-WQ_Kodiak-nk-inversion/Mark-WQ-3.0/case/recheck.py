"""Run the frozen candidates at both geometries using Meridian. Input summary files only."""
from solve import *
if __name__=='__main__':
    folder=Path(sys.argv[1]);tasks=[]
    for tag in ['obs','noise']:
        with (folder/tag/'summary.csv').open(encoding='utf-8-sig',newline='') as f:
            Z={int(float(r['wl_nm'])):(float(r['n']),float(r['k'])) for r in csv.DictReader(f)}
        for group,h in [('train',280),('hold',284)]:
            for m in marks:tasks.append((tag+group,m,h,100,20,4,Z))
    out=Path(sys.argv[2]) if len(sys.argv)>2 else Path('recheck_new.csv')
    execute(tasks,out,4)
