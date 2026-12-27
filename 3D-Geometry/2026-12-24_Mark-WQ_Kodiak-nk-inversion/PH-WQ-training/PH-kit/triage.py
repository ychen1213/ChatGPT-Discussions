"""Offline PH screen for a finite, precomputed grid. Python 3.10+, standard library.
The script never calls a solver or estimates an intrinsic material spectrum.
"""
import argparse,csv,math,statistics,collections,json
from pathlib import Path
import sys
OBS="block lot wafer pair tool recipe stack mark wavelength_nm axis order repeat split status wq floor".split()
GRID="block candidate mark wavelength_nm axis order wq status".split()
MARKS="PSD"
def read(path,cols):
    with open(path,encoding="utf-8-sig",newline="") as file:
        r=csv.DictReader(file)
        if not r.fieldnames or not set(cols)<=set(r.fieldnames):raise ValueError(f"Check header {path}. Required {cols}")
        if len(set(r.fieldnames))!=len(r.fieldnames):raise ValueError("Repeated column name")
        for i,x in enumerate(r,2):
            if None in x or None in x.values():raise ValueError(f"Malformed row {path} {i}")
            yield {a:b.strip() for a,b in x.items()}
def write(path,rows,cols=None):
    with path.open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=cols or list(rows[0])); w.writeheader();w.writerows(rows)
def num(x,zero=False):
    v=float(x)
    if not math.isfinite(v) or (v<0 if zero else v<=0): raise ValueError("Invalid WQ or floor "+x)
    return v
def rms(x):return math.sqrt(statistics.fmean(v*v for v in x))
def evaluate(obs,grid,out,omit="",gain="color",block=None):
    if omit not in ["","P","S","D"] or gain not in ("color","one","fixed"):raise ValueError("Bad options")
    db=collections.defaultdict(list);log=[];seen=set();byunit={}; metadata=set()
    for a in read(obs,OBS):
        if block and a["block"]!=block:continue
        if any(not a[k] for k in OBS if k not in ("wq","floor")):raise ValueError("Missing label")
        if a['mark'] not in list(MARKS) or a['split'] not in ('cal','test') or a['status'] not in ('ok','floor','failed','saturated','missing'):raise ValueError("Bad mark, split or status")
        metadata.add(tuple(a[k] for k in ('block','tool','recipe','stack')))
        unit=(a["lot"],a["wafer"],a["pair"])
        if byunit.setdefault(unit,a["split"])!=a["split"]:raise ValueError("Pair appears on both splits")
        k=(unit,a["mark"],int(a["wavelength_nm"]),a["axis"],a["order"])
        uid=k+(a["repeat"],)
        if uid in seen:raise ValueError(f"Duplicate observation {uid}")
        seen.add(uid)
        floor=num(a["floor"],True) if a["floor"] else None
        why=a['status']
        if why=='ok':
            val=num(a['wq'])
            if floor is not None and val<=floor:why='floor'
            else:db[k].append(math.log(val))
        if why!='ok':log.append(dict(lot=unit[0],wafer=unit[1],pair=unit[2],reason=why,mark=k[1],wl=k[2],repeat=a['repeat']))
    if len(metadata)!=1:raise ValueError("Run one tool, stack, recipe and block at a time")
    tag=next(iter(metadata))[0]
    lookup=collections.defaultdict(dict);bad=set()
    for a in read(grid,GRID):
        if a["block"]!=tag:continue
        c=a["candidate"];k=(a["mark"],int(a["wavelength_nm"]),a["axis"],a["order"])
        if not c or not k[2] or not k[3] or k[0] not in list(MARKS) or k in lookup[c]:raise ValueError(f"Bad or duplicate grid {c}, {k}")
        if a["status"]!='ok':bad.add(c);lookup[c][k]=None
        else:lookup[c][k]=math.log(num(a["wq"]))
    if not lookup or bad:raise ValueError("Missing simulations or unapproved candidates. Review before use: "+str(sorted(bad)))
    keys=set(next(iter(lookup.values())))
    waves=sorted({k[1] for k in keys})
    if len(waves)!=4 or len(keys)!=12 or len({(k[0],k[1]) for k in keys})!=12 or any(set(x)!=keys for x in lookup.values()):raise ValueError("Each candidate must contain same 3 marks x 4 wavelengths")
    if any(x[1:] not in keys for x in seen_no_rep(seen)):raise ValueError("Measurement and grid keys disagree. Check wavelength, axis and order")
    grouped=[];units=[]
    for u in sorted(byunit):
        if any(not db[(u,)+k] for k in keys):
            log.append(dict(lot=u[0],wafer=u[1],pair=u[2],reason='incomplete_12',mark='',wl='',repeat=''));continue
        units.append(u)
        for k in sorted(keys):
            v=db[(u,)+k]
            grouped.append(dict(lot=u[0],wafer=u[1],pair=u[2],split=byunit[u],mark=k[0],wl=k[1],axis=k[2],order=k[3],n=len(v),gm=math.exp(statistics.fmean(v)),log_sd=statistics.stdev(v) if len(v)>1 else ''))
    if not any(byunit[u]=='cal' for u in units):raise ValueError("No complete calibration triplets. Check rejected values")
    if {u[0] for u in byunit if byunit[u]=='cal'} & {u[0] for u in byunit if byunit[u]=='test'}:raise ValueError("Lot overlap across splits")
    train=[(u,k,statistics.fmean(db[(u,)+k])) for u in units if byunit[u]=='cal' for k in sorted(keys) if k[0]!=omit]
    def axis(k):return k[1] if gain=="color" else 0
    def fit(c):
        v=collections.defaultdict(list)
        for u,k,y in train:v[axis(k)].append(y-lookup[c][k])
        g={a:statistics.fmean(seq) if gain!='fixed' else 0 for a,seq in v.items()}
        r=[y-lookup[c][k]-g[axis(k)] for u,k,y in train]
        return dict(candidate=c,train_n=len(r),train_log_RMS=rms(r),**{f'g_{w}':math.exp(g[axis((None,w))]) for w in waves})
    ranks=sorted([fit(c) for c in sorted(lookup)],key=lambda d:d['train_log_RMS'])
    top=ranks[0];winner=top['candidate'];pred=[];res=collections.defaultdict(list)
    for row in grouped:
        k=(row['mark'],row['wl'],row['axis'],row['order'])
        y=math.exp(lookup[winner][k])*top[f'g_{k[1]}']
        e=math.log(y/row['gm'])
        subset=row['split']+('_held' if k[0]==omit else '')
        pred.append(dict(**row,subset=subset,candidate=winner,predicted=y,log_pred_over_obs=e,relative_error_pct=100*math.expm1(e)))
        res[subset].append(e)
    scores={n:dict(n=len(a),log_RMS=rms(a),median_abs_pct=statistics.median(abs(math.expm1(x))*100 for x in a),max_abs_pct=max(abs(math.expm1(x))*100 for x in a)) for n,a in res.items()}
    report=dict(block=tag,mode=gain,held_mark=omit,selected_by_training_only=winner,second=ranks[1]['candidate'] if len(ranks)>1 else None,
       complete_triplets=len(units),dropped_triplets=len(byunit)-len(units),rejected_readings=sum(z['reason']!='incomplete_12' for z in log),
       subsets=scores,note="Exploratory scores. A small difference in rank is not evidence of unique optical constants.")
    out=Path(out)
    if out.exists() and any(out.iterdir()):raise ValueError('Choose an empty output directory')
    out.mkdir(parents=True,exist_ok=True)
    write(out/'ranking.csv',ranks);write(out/'predictions.csv',pred);write(out/'exclusions.csv',log,'lot wafer pair reason mark wl repeat'.split())
    (out/'summary.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    return report
def seen_no_rep(seen):return {v[:-1] for v in seen}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('observations');p.add_argument('grid');p.add_argument('out')
    p.add_argument('--hold',choices=list(MARKS),default='')
    p.add_argument('--gain',choices=['fixed','one','color'],default='color')
    p.add_argument('--block',default=None)
    args=p.parse_args()
    try:print(json.dumps(evaluate(args.observations,args.grid,args.out,args.hold,args.gain,args.block),ensure_ascii=False,indent=2))
    except (ValueError, OSError, OverflowError) as e:sys.exit(str(e))
