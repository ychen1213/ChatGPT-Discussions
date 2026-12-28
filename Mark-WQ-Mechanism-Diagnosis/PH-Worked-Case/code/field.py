"""Convert a normalized company long CSV to sites.csv for the two HTML tools, locally.
One tool + recipe + exchangeable stratum per run. The input must be normalized as documented.
No data from this helper are used by the case replay.
"""
from core import *
import argparse,collections
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('csv',type=Path);ap.add_argument('newfolder',type=Path)
    ap.add_argument('--unit',choices=['percent','fraction'],required=True)
    ap.add_argument('--radius-mm',type=float,required=True)
    ap.add_argument('--axes',required=True,help='four X or Y characters in channel order')
    ap.add_argument('--wavelengths',required=True,nargs=4,type=float)
    a=ap.parse_args()
    if not math.isfinite(a.radius_mm) or a.radius_mm<=0 or len(a.axes)!=4 or set(a.axes)-set('XY'):raise ValueError('Bad axes or radius')
    table=read(a.csv)
    if not table:raise ValueError('Empty table')
    head='wafer field mark x_mm y_mm rep channel wl_nm axis tool recipe flag'.split()+['wq_pct' if a.unit=='percent' else 'wq_frac']
    if set(head)-set(table[0]):raise ValueError('Missing '+str(set(head)-set(table[0])))
    if len({(r['tool'],r['recipe']) for r in table})!=1:raise ValueError('Split by tool and recipe first.')
    out={};n=0;weak=[]
    for i,r in enumerate(table,2):
        if any(not r[t].strip() or r[t].strip()!=r[t] for t in head[:-1]):raise ValueError('Missing or padded field at line '+str(i))
        w,s,m,rp,c=[r[t] for t in ('wafer','field','mark','rep','channel')]
        if any(',' in t or '\n' in t or '\t' in t or t[0] in '+-@=' for t in (w,s)):raise ValueError('Use simple pseudonymous IDs')
        if m not in ['S','P','D'] or c not in ['C1','C2','C3','C4'] or rp not in ['1','2']:raise ValueError('Bad mark/channel/rep '+str(i))
        j=int(c[1])-1
        if not math.isclose(float(r['wl_nm']),a.wavelengths[j]) or r['axis']!=a.axes[j]:raise ValueError('Optical identity mismatch '+str(i))
        k=w,s,rp,m+c[1]
        if k in out:
            if r!=out[k]:raise ValueError('Conflicting duplicate '+str(k))
            n+=1;continue
        out[k]=r
        if j==0:weak.append([w,s,rp,m,r['flag']])
    def point(w,s,rp):
        rows=[out.get((w,s,rp,z)) for z in cols]
        if any(r is None for r in rows):return None,'missing'
        if any(r['flag']!='OK' for r in rows):return None,'flag'
        try:
            v=np.array([float(r[head[-1]]) for r in rows])/(100 if a.unit=='percent' else 1)
            xy=np.array([[float(r['x_mm']),float(r['y_mm'])] for r in rows])
        except ValueError:return None,'parse'
        if not (np.isfinite(v).all() and (v>0).all() and np.isfinite(xy).all()):return None,'nonpositive_or_invalid'
        if any(np.ptp(t,axis=0).max()>1e-6 for t in np.split(xy,3)) or np.linalg.norm(xy-xy[0],axis=1).max()>a.radius_mm:return None,'coordinate'
        return [*xy[0],*v],'ok'
    y=[];rej=[];pairs=[]
    for w,s in sorted({k[:2] for k in out}):
        row,cause=point(w,s,'1')
        if row is None:rej.append([w,s,1,cause]);continue
        y.append([w,s,*row])
        if any((w,s,'2',k) in out for k in cols):
            v,why=point(w,s,'2')
            if v is None or np.linalg.norm(np.array(v[:2])-row[:2])>1e-6:rej.append([w,s,2,why if v is None else 'repeat_shift']);continue
            pairs.append([w,s,*list(100*np.log(np.array(row[2:])/v[2:]))])
    folder=a.newfolder
    folder.mkdir(exist_ok=False,parents=True)
    write(folder/'sites.csv',['wafer','site','x','y',*cols],y)
    write(folder/'rejected.csv',['wafer','site','rep','cause'],rej)
    write(folder/'C1_flags.csv',['wafer','site','rep','mark','flag'],weak)
    write(folder/'repeats.csv',['wafer','site',*cols],pairs)
    print('raw / exact duplicates / sites / rejected groups / repeats',len(table),n,len(y),len(rej),len(pairs))
    if len(pairs)>=2:
        cov=np.cov(np.array([p[2:] for p in pairs]).T)/2
        write(folder/'repeat_cov.csv',['signal',*cols],[[m,*row] for m,row in zip(cols,cov)])
        print('Median repeat SD [log points]',np.median(np.sqrt(cov.diagonal())))
    if not y:raise ValueError('No complete primary sites. Inspect rejected.csv')
if __name__=='__main__':main()
