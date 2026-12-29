"""Optional paired thickness exercise; never called during fitting."""
from audit import *
rows=read(data/'optional_split.csv')
val={(r['pair'],r['state'],r['mark']):np.array([float(r[k]) for k in ('C2','C3','C4')]) for r in rows}
delta=np.array([[np.log(val[i,'B',m]/val[i,'A',m]) for m in 'SPD'] for i in sorted(set(k[0] for k in val))])
y=delta.mean(0)
C=load(['anchor'])
steps=[];diffs=[]
for name,tag in [('base','a_ref'),('tiltP','a_tilt'),('tiltM','a_opposite')]:
    q=float(next(r['q'] for r in read(out/'truncation.csv') if r['stack']==name and r['stage']=='fix'))
    a=np.log(mix(C,tag,q)/mix(T,name,q))
    b=np.log(mix(H,tag,q)/mix(H,name,q))
    steps.append([name,q,r100(a-y),peak(a-y),r100(b-y),peak(b-y),peak(b-a)])
    for ix,k in enumerate(fields):
        diffs.append([name,k,*[p.ravel()[ix] for p in (np.exp(y),np.exp(a),np.exp(b),100*delta.std(0,ddof=1))]])
save(out/'paired.csv',['model','q','RMS_28_log100','peak_28_pct','RMS_32_log100','peak_32_pct','num_peak_pct'],steps)
save(out/'paired_channels.csv',['model','channel','mean_BA','B_A_28','B_A_32','observed_SD_log100'],diffs)
