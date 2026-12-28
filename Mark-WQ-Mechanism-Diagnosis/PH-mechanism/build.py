"""Generate teaching model tables only from local RCWA results. Python 3.10+."""
import math,csv,random,json
from pathlib import Path
from statistics import mean
p=Path(__file__).resolve().parent
src=p/'rcwa'
cols=[e+str(k) for e in 'SPD' for k in (2,3,4)]
keys=[(m,w) for m in 'SPD' for w in (635,780,850)]
def read(name):
    with (src/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write(name,header,rows):
    with (p/name).open('w',encoding='utf-8',newline='') as f:
        t=csv.writer(f);t.writerow(header);t.writerows(rows)
def cases(M):
    raw={(r['mark'],int(r['wl_nm']),r['level'],r['shift']):float(r['WQ']) for r in read('library.csv') if int(r['M'])==M}
    extra={(r['mark'],int(r['wl_nm']),r['variation']):float(r['WQ']) for r in read('extra.csv') if int(r['M'])==M and r['condition'] in 'SPD'}
    def det(lev='ref',v='zero'):return [raw[m,w,lev,v] for m,w in keys]
    ref=det()
    ort=[extra[m,w,'swap'] for m,w in keys]
    assert all(abs(extra[m,w,'check']/ref[i]-1)<1e-10 for i,(m,w) in enumerate(keys) if m=='S')
    table={'base':ref, 'orth':ort,'k_low':det('minus'),'n_high':det('nplus'),
      'PR_n_high':[extra[m,w,'pr'] for m,w in keys],
      'pol10':[.9*b+.1*r for b,r in zip(ref,ort)],'depth_plus':det(v='h+'),
      'depth_minus':det(v='h-'),'depth_spread':[(a+b)/2 for a,b in zip(det(v='h+'),det(v='h-'))]}
    return table
def score(F,Y):
    a=[math.log(b/q) for q,b in zip(F,Y)]
    return [100*math.expm1((max(a[i::3])-min(a[i::3]))/2) for i in range(3)]
def kit():
    write('model_template.csv',['model']+cols,[[n]+['']*9 for n in ('base','orth')])
    rows=[]
    for m in (20,28):
        M=cases(m)
        for name,f in M.items():rows.append([m,name,*score(M['base'],f)])
    write('resolution.csv',['M','model','min_percent_C2','min_percent_C3','min_percent_C4'],rows)
    write('demo_models.csv',['model']+cols,[[n,*v] for n,v in M.items()])
    for category in ['base','k_low','pol10','depth_plus','depth_spread','unknown']:
        data=[]
        rng=random.Random(1209)
        for wi in range(10):
            scales=[v*math.exp(rng.gauss(0,.012)) for v in [.82,1.24,1.16]]
            for j in range(24):
                chosen=('depth_minus','depth_plus')[j%2] if category=='depth_spread' else ('base' if category=='unknown' else category)
                values=[v*scales[i%3]*math.exp(rng.gauss(0,.012)) for i,v in enumerate(M[chosen])]
                if category=='unknown':
                    values[0]*=.65
                    values[4]*=1.28
                data.append(['W%02d'%(wi+1),'p%02d'%(j+1),j%6,j//6,*values])
        write('demo_'+category+'.csv',['wafer','site','x','y']+cols,data)
    payload={f.stem[5:]:f.read_text(encoding='utf8') for f in sorted(p.glob('demo*.csv'))}
    h=(p/'app.txt').read_text(encoding='utf8')
    assert h.count('__DATA__')==1
    (p/'PH-first.html').write_text(h.replace('__DATA__',json.dumps(payload).replace('<','\\u003c')),encoding='utf8')
if __name__=='__main__':kit()
