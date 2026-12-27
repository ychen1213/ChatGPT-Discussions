"""Rebuild a completely synthetic PH study. Python >=3.10, standard library only.
Input rcwa.csv is produced by rcwa_run.py in Meridian. No company observations.
"""
import argparse,csv,sys,json,math,random,statistics,collections
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from triage import evaluate,write
W=(532,635,780,850)
MARK='PSD'
G=[1.12,.92,.96,1.04]
K=(1.17,1.185,1.2,1.215,1.23)
H=(278,280,282,284,286)
D=(97.76,98.88,100.,101.12,102.24)
def load(path):
    with Path(path).open(encoding="utf-8-sig",newline='') as f:return list(csv.DictReader(f))
def code(h,k,d):return f'H{int(h)}_K{round(1000*k):04d}_D{round(100*d):05d}'
def make(source,out):
    raw=load(source)
    def key(r):
        return (r['mark'],int(r['wavelength_nm']),*[float(r[a]) for a in ('H','k','d','n','pr','angle','M','N')])
    table={key(r):r for r in raw}
    if len(table)!=1800 or len(table)!=len(raw):raise ValueError("Expected 450 different solves times 4 colours")
    def get(m,c,h,k=1.2,d=100,n=1.8,pr=70,angle=90,M=20,N=4):
        return table[m,c,h,k,d,n,pr,angle,M,N]
    grid=[];man=[]
    for h in H:
        for k in K:
            for d in D:
                tag=code(h,k,d)
                for m in MARK:
                    man.append(dict(candidate=tag,mark=m,H_nm=h,n=1.8,k=k,d_nm=d,wall_deg=90,PR_nm=70,
                                    M=20,N=4,scope='teaching_only'))
                    for c in W:
                        v=get(m,c,h,k,d)
                        grid.append(dict(block='SYN',candidate=tag,mark=m,wavelength_nm=c,axis=v['wafer_axis'],order='p10',wq=v['WQ'],status='ok'))
    write(out/'grid.csv',grid);write(out/'candidates.csv',man)
    rng=random.Random(171206);obs=[];truth=[];pairs=[]
    loc=[(0,0),(.45,0),(0,.45),(-.45,0),(0,-.45),(.6,.6),(-.6,.6),(-.6,-.6),(.6,-.6)]
    for lot,delta in zip(('A','B','C','D'),[-.003,0,.003,.006]):
        for wf in (1,2):
            for ix,(x,y) in enumerate(loc,1):
                u=(lot,'W'+str(wf),f'E{ix:02d}')
                meta=dict(lot=lot,wafer=u[1],pair=u[2])
                ht=283.75 if ix in (3,4,7) else (284.25 if ix in (2,5,9) else 284.)
                pairs.append(dict(**meta,center_x_R=x,center_y_R=y,offset_P_um=0,offset_S_um=60,offset_D_um=120))
                for m in MARK:
                    for ci,c in enumerate(W):
                        sim=get(m,c,ht,1.227)
                        bias=delta+(.0015 if wf==2 else -.0015)
                        sd=.012 if (m,c) in [('P',532),('S',780)] else .006
                        truth.append(dict(**meta,mark=m,wl=c,H_nm=ht,n=1.8,k=1.227,d_nm=100,g=G[ci],log_bias=bias,log_sigma=sd,rcwa=sim['WQ']))
                        for j in range(1,4):
                            status='ok';floor=.00004
                            y=float(sim['WQ'])*G[ci]*math.exp(bias+rng.gauss(0,sd))
                            if (u,m,c)==(('A','W1','E07'),'P',532):status='floor';y=floor
                            if (u,m,c)==(('D','W2','E05'),'S',780):status='missing';y=''
                            if (u,m,c,j)==(('B','W2','E04'),'D',635,2):status='failed';y=''
                            if (u,m,c,j)==(('C','W1','E06'),'S',850,1):status='saturated';y=''
                            obs.append(dict(block='SYN',**meta,tool='T01',recipe='Q01',stack='PH01',mark=m,wavelength_nm=c,
                                            axis=sim['wafer_axis'],order='p10',repeat=j,split='test' if lot=='D' else 'cal',
                                            status=status,wq=y,floor=floor))
    write(out/'observations.csv',obs);write(out/'truth.csv',truth);write(out/'pairs.csv',pairs)
    write(out/'training_only.csv',[r for r in obs if r['split']=='cal'])
    def run(name,cols='grid.csv',hold='D',gain='color',train=False):
        return evaluate(out/('training_only.csv' if train else 'observations.csv'),out/cols,out/name,hold,gain)
    plan=[('base',lambda h,k,d:h==280 and k==1.20 and d==100),
          ('height',lambda h,k,d:k==1.2 and d==100),('Hd',lambda h,k,d:k==1.20),('Hk',lambda h,k,d:d==100)]
    ans=[]
    for name,cond in plan:
        ids={code(h,k,d) for h in H for k in K for d in D if cond(h,k,d)}
        file=name+'.csv';write(out/file,[v for v in grid if v['candidate'] in ids])
        ans.append((name,run(name,file)))
    run('freezeD',train=True)
    for name,gain,held in [('holdD','color','D'),('fixed','fixed','D'),('one','one','D'),('holdP','color','P'),('holdS','color','S'),('all','color','')]:
        ans.append((name,run(name,hold=held,gain=gain)))
    assert (out/'freezeD/ranking.csv').read_bytes()==(out/'holdD/ranking.csv').read_bytes()
    results=[dict(run=n,winner=v['selected_by_training_only'],**{f'{a}_RMS':v['subsets'].get(a,{}).get('log_RMS','') for a in ['cal','cal_held','test','test_held']}) for n,v in ans]
    write(out/'models.csv',results)
    rows=load(out/'holdD/predictions.csv')
    def stats(a):
        e=[float(r['log_pred_over_obs']) for r in a]
        y=sorted(abs(float(r['relative_error_pct'])) for r in a)
        return dict(N=len(y),log_RMS=math.sqrt(statistics.fmean(x*x for x in e)),median_abs_pct=statistics.median(y),P90_abs_pct=y[math.ceil(.9*len(y))-1],max_abs_pct=max(y))
    metrics=[]
    for r in ['base','height','Hd','Hk','holdD']:
        comp=load(out/r/'predictions.csv')
        for typ in ['cal','cal_held','test','test_held']:
            f=[v for v in comp if v['subset']==typ]
            metrics.append(dict(model=r,subset=typ,wl='all',**stats(f)))
            for c in W:metrics.append(dict(model=r,subset=typ,wl=c,**stats([x for x in f if int(x['wl'])==c])))
    write(out/'metrics.csv',metrics)
    means=[]
    for m in MARK:
        for c in W:
            v=[q for q in rows if q['split']=='cal' and q['mark']==m and int(q['wl'])==c]
            modeled=get(m,c,280)
            gm=math.exp(statistics.fmean(math.log(float(q['gm'])) for q in v))
            sd=(sum((int(q['n'])-1)*float(q['log_sd'])**2 for q in v)/sum(int(q['n'])-1 for q in v))**.5
            means.append(dict(mark=m,wl=c,n=len(v),pooled_log_sd=sd,gm=gm,baseline=modeled['WQ'],obs_over_base=gm/float(modeled['WQ'])))
    write(out/'means.csv',means)
    conv=[]
    for m in MARK:
        for c in W:
            def val(h,k,d,M):
                return float(get(m,c,h,k,d,M=M,N=4 if M==20 else 6)['WQ'])
            b,a=val(284,1.2,100,20),val(284,1.2,100,28)
            conv.append(dict(mark=m,wl=c,drift_pct=(a/b-1)*100,
                       H_change_pp=(a/val(280,1.2,100,28)-b/val(280,1.2,100,20))*100,
                       k_change_pp=(val(284,1.23,100,28)/a-val(284,1.23,100,20)/b)*100,
                       d_change_pp=(val(284,1.2,102.24,28)/a-val(284,1.2,102.24,20)/b)*100))
    write(out/'convergence.csv',conv)
    print('Rebuilt synthetic study in',out)
    print('Check models.csv, metrics.csv, holdD/summary.json and convergence.csv.')
if __name__=='__main__':
    pa=argparse.ArgumentParser()
    pa.add_argument('--input',type=Path,default=HERE/'rcwa.csv')
    pa.add_argument('--out',type=Path,default=HERE/'rerun')
    a=pa.parse_args()
    if a.out.exists() and any(a.out.iterdir()):sys.exit('Choose an empty --out folder')
    a.out.mkdir(exist_ok=True,parents=True)
    make(a.input,a.out)
