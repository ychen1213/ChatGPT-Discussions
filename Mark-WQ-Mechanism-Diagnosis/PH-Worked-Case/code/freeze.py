"""Lock user-selected predictions from a training sites.csv with unequal wafer counts.
Reads no validation data. Compatible with PH-first's wafer and optional block weighting.
"""
import argparse,hashlib
from core import *
def target(path):
    blocks={};by=defaultdict(list);ids=set()
    for r in read(path):
        w=r['wafer'].strip();s=r['site'].strip();b=r.get('block',w).strip()
        if not (w and s and b) or (w,s) in ids:raise ValueError('Missing/repeated identifier')
        ids.add((w,s))
        if w in blocks and blocks[w]!=b:raise ValueError('Wafer in several blocks')
        blocks[w]=b
        v=np.array([float(r[k]) for k in cols])
        if not np.isfinite(v).all() or (v<=0).any():raise ValueError('Clean all nine signals first')
        by[w].append(v)
    if not by:raise ValueError('Empty input')
    groups=defaultdict(list)
    for w,a in by.items():groups[blocks[w]].append(np.log(np.mean(a,axis=0)))
    print('Sites / wafers / blocks',len(ids),len(by),len(groups))
    return np.exp(np.mean([np.mean(q,axis=0) for q in groups.values()],axis=0)).reshape(3,3)
def main():
    a=argparse.ArgumentParser()
    a.add_argument('train',type=Path)
    a.add_argument('library',type=Path)
    a.add_argument('output',type=Path)
    a.add_argument('model',nargs='*',help='Additional preselected model names, excluding base')
    args=a.parse_args()
    if len(set(['base',*args.model]))!=1+len(args.model):raise ValueError('Do not repeat model names')
    Y=target(args.train);lib=wide(args.library)
    if len(lib)!=len(read(args.library)):raise ValueError('Duplicate in library')
    locked={'base':lib['base']};details=[]
    for name in ['base',*args.model]:
        f=lib[name]
        if not np.isfinite(f).all() or (f<=0).any():raise ValueError('Invalid predictions '+name)
        g,e,raw=score(Y,f)
        label='G_only' if name=='base' else 'lock_'+name
        locked[label]=f*g
        if name!='base':locked['noG_'+name]=f
        details.append([label,name,*g,*e,max(e),raw])
    args.output.mkdir(parents=True,exist_ok=False)
    models(args.output/'frozen.csv',locked)
    write(args.output/'locked.csv',['frozen','grid','G2','G3','G4','E2','E3','E4','maxE','direct'],details)
    print('SHA256',hashlib.sha256((args.output/'frozen.csv').read_bytes()).hexdigest())
if __name__=='__main__':main()
