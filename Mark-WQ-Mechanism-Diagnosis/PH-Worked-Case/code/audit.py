"""Additional numerical and falsification checks. No re-selection on validation wafers."""
from validate import *
def stress():
    Z=cands()
    N=group(extract('height.csv'));N.update(group(extract('angle.csv')))
    _,Y=obs(cal);_,V=obs(val)
    write_score(res/'extended.csv',Y,{**N,**{k:Z[k] for k in ('base','hp','hm')}})
    G=group(extract('audit.csv'));G.update(group(extract('check.csv')))
    center=group(extract('fine.csv'));A=group(extract('anchor.csv'))
    rows=[]
    for pick,k,l in zip(read(res/'locked.csv')[1:],['base','tiltP','tiltM'],['ref','tilt','opposite']):
        name=pick['grid'];p=int(name[1:])/100
        for mesh,f,a in [('28/6',center,A),('32/7',G,G)]:
            z=mix(f,k,p)
            g=np.array([float(pick[c]) for c in ['G2','G3','G4']])
            sig=100*np.log(mix(a,'a_'+l,p)/z)
            rows.append([mesh,name,max(score(Y,z)[1]),score(V,z*g)[2],score(V,z)[2],*list(sig[:,0]-sig[:,2])])
    write(res/'stress.csv',['mesh','model','E_T','V_with_fixed_G','V_noG','Q_S','Q_P','Q_D'],rows)
    base=Z['base']
    hcurve={h:(Z[{-2:'hm',0:'base',2:'hp'}[h]] if abs(h)<=2 else N['h%+d'%h]) for h in range(-6,8,2)}
    def out(u):
        a=np.log(u/base);return 100*(a-a.mean(0)).ravel()
    r=out(Y);dh=(out(Z['hp'])-out(Z['hm']))/4
    def fit_h(u):
        z=out(u);h=z@dh/(dh@dh)
        return [h,np.sqrt(np.mean(z*z)),np.sqrt(np.mean((z-h*dh)**2)),max(abs(z-h*dh))]
    write(res/'height_projection.csv',['test','h_nm','rms','orthogonal_rms','largest'],[[name,*fit_h(u)] for name,u in [('observed',Y),('k_up',Z['dkp']),('A06',Z['A06']),('d+2',Z['dp']),('PR+2',Z['pp']),('wall89',N['wall89'])]])
    write(res/'height_scan.csv',['height_shift','maxE',*cols],[[h,max(score(Y,m)[1]),*out(m)] for h,m in hcurve.items()])
    # Stronger counterexample: let S,P,D each have their own height offset; use actual computed 7-point grid.
    import itertools
    allh=[]
    for v in itertools.product(hcurve,repeat=3):
        f=np.stack([hcurve[t][i] for i,t in enumerate(v)])
        e=score(Y,f)[1];allh.append([*v,*e,max(e)])
    write(res/'independent_heights.csv',['S','P','D','E2','E3','E4','maxE'],sorted(allh,key=lambda r:r[-1]))
    test=wide(res/'frozen.csv')
    write(res/'controls.csv',['control','direct_base','E_base','E_A06','E_B06'],[[label,score(z,base)[2],*[max(score(z,Z[m])[1]) for m in ('base','A06','B06')]] for label,z in [('onlyG',base*[.6,1.875,1.875]),('k_changed',Z['tiltP']),('h_up',Z['hp']),('mix',Z['A06']),('train',Y)]])
    for f in ('stress','extended','controls','height_projection'):
        print(f)
        for i in read(res/(f+'.csv')):print(' '.join(str(round(float(v),3)) if '/' not in v and k not in ['test','model','control'] else v for k,v in i.items()))
    print('best separate',min(allh,key=lambda r:r[-1]))
def verify():
    for nm,n in dict(pilot=6,screen=42,fine=72,check=6,extra=36,anchor=18,gen=66,audit=30,angle=6,height=12).items():
        rs=read(sol/(nm+'.csv'));assert len(rs)==4*n
        for r in rs:
            assert r['order_m']=='1' and r['order_n']=='0'
            assert abs(float(r['Rp'])-float(r['WQ'])*.145)<1e-11
    assert len(read(cal/'sites.csv'))==408 and len(read(val/'sites.csv'))==204
    assert all(r['wafer'].startswith('T') for r in read(cal/'sites.csv'))
    assert all(r['wafer'].startswith('V') for r in read(val/'sites.csv'))
    assert len(read(val/'spatial.csv'))==90
    print('Checks passed')
if __name__=='__main__':stress();verify()

