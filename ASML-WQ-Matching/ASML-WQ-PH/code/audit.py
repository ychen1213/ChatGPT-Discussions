"""Teaching-only diagnostics on the cached perturbations. Run after ph.py."""
from ph import *
import itertools,sys
D=Path(__file__).resolve().parents[1]
data=D/'data';out=Path(sys.argv[1]) if len(sys.argv)>1 else D/'results'
def load(files):
    dic={(r['case'],r['mark'],int(r['wl'])):float(r['WQ']) for n in files for r in read(data/(n+'.csv'))}
    return {k:np.array([[dic[k,m,w] for w in [635,780,850]] for m in 'SPD']) for k in {e[0] for e in dic}}
T=load(['fine','extra','angle']);H=load(['check','audit'])
def ort(A,k):return {0:A[k],1:A[k+'_Y']}
def mix(A,k,q):return A[k]+q*(A[k+'_Y']-A[k])
def residual(z):return z-z.mean(axis=-2,keepdims=True)
def align(x,y):return float(np.sum(x*y)/max(1e-12,np.linalg.norm(x)*np.linalg.norm(y)))
def pc(x,vec):return 100*np.linalg.norm(vec@x.ravel())**2/(x.ravel()@x.ravel())
def r100(x):return 100*np.linalg.norm(x)/math.sqrt(x.size)
def projections(z,J):
    coefficients=np.linalg.lstsq(J,z.T,rcond=None)[0].T
    fit=coefficients@J.T
    return coefficients,100*(1-np.sum((fit-z)**2)/np.sum(z*z)),r100(z-fit)
def main():
    tr,wt,yt,z=sample(data/'train.csv');y=yt.mean(0)
    ts,wv,yv,zv=sample(data/'test.csv');v=yv.mean(0)
    rep=matrix(read(data/'repeats.csv'),False).reshape(-1,9)
    cov=np.cov(rep.T)/2
    save(out/'noise.csv',['field','sigma_log100'],[[k,s] for k,s in zip(fields,np.sqrt(cov.diagonal()))])
    A=read(data/'interface.csv')
    for t in [-2,2,-1,1]:
        vals={(r['mark'],int(r['wl_nm'])):float(r['modified_WQ_pct'])/100 for r in A if int(r['M'])==28 and int(r['step_Si_minus_fill_nm'])==t}
        T['r'+str(t)]=np.array([[vals[m,w] for w in [635,780,850]] for m in 'SPD'])
    b=T['base']
    case={'height':('hm','hp',2.),'abs_d':('dm','dp',2.),'PR_d':('pm','pp',2.),'abs_k':('dkm','dkp',.12),'abs_t':('tiltM','tiltP',.10),'abs_n':('dnm','dnp',.12),'PR_n':('prnm','prnp',.05),'relief':('r-2','r2',2.),'relief_small':('r-1','r1',1.)}
    rows=[];directions={}; raw={}
    def add(k,l,r,scale,mode):
        j=(r-l)/2 if mode=='central' else r
        curvature=(l+r)/2 if mode=='central' else np.full_like(r,np.nan)
        pj=residual(j);directions[k]=pj;raw[k]=j
        rows.append([k,mode,scale,r100(j),r100(pj),100*r100(pj)/r100(j),r100(curvature) if mode=='central' else '',*j.flat])
    for key,(a,c,dx) in case.items():add(key,np.log(T[a]/b),np.log(T[c]/b),dx,'central')
    add('q_6pct',0,np.log(mix(T,'base',.06)/b),.06,'secant')
    add('wall_89',0,np.log(T['wall89']/b),-1.,'secant')
    save(out/'sensitivity.csv',['parameter','type','step','raw_log100_rms','contrast_log100_rms','retained_norm_pct','curvature_log100_rms',*fields],rows)
    save(out/'cosine.csv',['p1','p2','cos_raw','cos_after_gain'],[[a,b,align(raw[a],raw[b]),align(directions[a],directions[b])] for a,b in itertools.combinations(raw,2)])
    ugrid=np.linspace(0,.12,121)
    save(out/'single.csv',['tag','train_log_rms','train_peak_pct','test_log_rms','test_peak_pct'],[[tag,f['loss'],peak(f['e']),rms(v-f['pred']),peak(v-f['pred'])] for tag,r in sorted(T.items()) if not tag.startswith('sl_') and not tag.endswith('_Y') for f in [profile(y,{0:r},[0.])]])
    contrast=np.stack([directions[k].ravel() for k in raw if k!='relief_small'],axis=1)
    save(out/'spectrum.csv',['mode','singular_scaled_log'],enumerate(np.linalg.svd(contrast,compute_uv=False),1))
    rows=[]
    for key in ('base','tiltM','tiltP'):
        f=profile(y,ort(T,key),ugrid)
        g=profile(y,ort(H,key),ugrid)
        for stage,qq,gains in [('fix',f['q'],f['lg']),('fit_g',f['q'],(y-np.log(mix(H,key,f['q']))).mean(0)),('fit_qg',g['q'],g['lg'])]:
            pred=np.log(mix(H,key,qq))+gains
            rows.append([key,stage,qq,*np.exp(gains),peak(v-f['pred']),peak(v-pred),rms(v-pred)])
    save(out/'truncation.csv',['stack','stage','q','G2','G3','G4','peak_28_pct','peak_32_pct','rms_32'],rows)
    saved=next(r for r in read(out/'locked.csv') if r['model']=='grid')
    if (float(saved['t']),float(saved['dd']))!=(.10,0.):raise ValueError('Specialized gradient audit only for included case')
    q=float(saved['q'])
    vt=np.linalg.svd(z,full_matrices=False)[2]
    deriv={key:np.log(mix(T,'sl_'+key+'p',q)/mix(T,'sl_'+key+'m',q)).ravel()/4 for key in 'hdp'}
    save(out/'directions.csv',['name','PC1_cos_abs','PC2_cos_abs','PC12_energy_pct',*fields],[[a,abs(align(vt[0],vec)),abs(align(vt[1],vec)),pc(vec,vt[:2]),*vec] for a,vec in deriv.items()])
    rows=[];estimates={}
    for group in ['h','d','p','hd','hp','dp','hdp']:
        J=np.stack([deriv[k] for k in group],axis=1)
        _,fr,rr=projections(z,J)
        x,fv,rv=projections(zv,J);estimates[group]=x
        rows.append([group,np.linalg.cond(J),fr,fv,rr,rv])
    save(out/'space.csv',['basis','cond','train_energy_pct','test_energy_pct','train_log100_res','test_log100_res'],rows)
    ref={(r['wafer'],r['field']):np.array([float(r[k]) for k in ('dh_nm','dd_nm','dpr_nm')]) for r in read(data/'latent.csv')}
    actual=np.array([ref[r['wafer'],r['site']] for r in ts])
    for w in wv:
        idx=np.array([r['wafer']==w for r in ts])
        actual[idx]-=actual[idx].mean(0)
    comp=[]
    for tag,X in estimates.items():
        for i,k in enumerate(tag):
            act=actual[:, 'hdp'.index(k)];est=X[:,i]
            comp.append([tag,k,np.std(act),np.std(est),np.sqrt(np.mean((act-est)**2)),np.corrcoef(act,est)[0,1]])
    save(out/'reveal.csv',['basis','p','true_sd_nm','est_sd_nm','rmse_nm','correlation'],comp)
    save(out/'compare_sites.csv',['wafer','site','h_true','d_true','pr_true','h_est','d_est','pr_est'],[[r['wafer'],r['site'],*w,*a,*b] for r,w,a,b in zip(ts,actual,estimates['hd'],estimates['hdp'][:,2:])])
    print('Noise scale',np.median(np.sqrt(cov.diagonal())), 'PC support',np.linalg.svd(contrast,compute_uv=False))
if __name__=='__main__':main()
