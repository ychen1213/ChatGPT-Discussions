"""Test a physics model in fixed CCA coordinates, without per-wafer h or d measurements."""
from shared import *
from scan import cand, derivatives
def run(src,out,external=None,demo=False):
    tr,te=readsets(src)
    out.mkdir(exist_ok=False,parents=True)
    pairs={}
    for i,j in combinations(range(3),2):
        k='SPD'[i]+'SPD'[j]
        a,b=np.hsplit(tr.z,3)[i],np.hsplit(tr.z,3)[j]
        p,q,_=cfit(a,b)
        p=p[:,:2];q=q[:,:2]
        sets=[]
        for ds in (tr,te):
            x,y=np.hsplit(ds.z,3)[i],np.hsplit(ds.z,3)[j]
            sets.append((x@p,y@q))
        pairs[k]=(i,j,p,q,sets)
    res=[];cross=[];channels=[];learn=[]
    for k,(i,j,p,q,sets) in pairs.items():
        x,y=sets[0];u,v=sets[1]
        learn.append([k,*np.linalg.lstsq(x,y,rcond=None)[0].T.flatten(),np.sqrt(np.mean((u-v)**2))])
    for desc,m in cand(src,tr.keys,external):
        J=derivatives(m)
        name=desc[0]
        errs=[[],[]];conds=[];valid=True
        for k,(i,j,p,q,sets) in pairs.items():
            xi,yi=np.vsplit(J,3)[i],np.vsplit(J,3)[j]
            f=p.T@xi;g=q.T@yi
            c=max(np.linalg.cond(f),np.linalg.cond(g));conds.append(c)
            if c>1.e6:
                valid=False
                break
            forward=g@np.linalg.inv(f)
            reverse=f@np.linalg.inv(g)
            for part,(x,y) in enumerate(sets):
                e1=(x@forward.T-y)
                e2=(y@reverse.T-x)
                rm=np.sqrt((np.mean(e1**2)+np.mean(e2**2))/2)
                errs[part].append(rm)
            cross.append([name,k,*forward.ravel(),*reverse.ravel(),errs[0][-1],errs[1][-1],c])
            if k=='SP':
                a,b=xi[0],yi[0]
                channels.append([name,*a,*b,*f.ravel(),*g.ravel()])
        if valid:
            r=[np.sqrt(np.mean(np.square(z))) for z in errs]
            res.append([*desc,*r,*errs[0],*errs[1],max(conds)])
    if not res:raise ValueError("Projected responses singular")
    res.sort(key=lambda row:row[4])
    write(out/'ranking.csv','case t dn q train test tr_SP tr_SD tr_PD te_SP te_SD te_PD max_cond',res)
    write(out/'link_matrices.csv','case pair f11 f12 f21 f22 r11 r12 r21 r22 train test cond',cross)
    write(out/'ideal_identity.csv','pair data11 data12 data21 data22 test_identity_RMS',learn)
    write(out/'projections.csv','case S_first_h S_first_d P_first_h P_first_d U1h U1d U2h U2d V1h V1d V2h V2d',channels)
    print('CCA transfer, first training candidate',res[0][:6])
    if demo:
        # Reveal synthetic truth only after the ranking is complete.
        lat={(r['wafer'],r['field']):[float(r[t]) for t in ['dh_nm','dd_nm','dpr_nm']] for r in load(src/'latent.csv')}
        actual=te.center(np.array([lat[k] for k in te.ids]))
        r=[]
        for k,(i,j,p,q,sets) in pairs.items():
            s,t=sets[1]
            r.extend([[k,n+1,*row] for n,row in enumerate(corrs((s+t)/2,actual))])
        write(out/'reveal.csv','pair canonical_pair corr_h corr_d corr_p',r)
        bench=[x for x in res if x[1] in (0.,0.10) and x[2]==0 and x[3] in (0.,.064)]
        for x in bench:print(x[0],np.round(x[4:6],5))
        # Conditional on a forward model, two synchronized Mark sensors.
        diag=[]
        for var in ('h','d'):
            des=next(z for z in channels if z[0]=='t+10_n+0_q064')
            sel=0 if var=='h' else 1
            diag.append([var,*[des[i+sel]/2 for i in (1,3,5,7,9,11)]])
        write(out/'simulated_slopes.csv','parameter dlogS2_nm dlogP2_nm dU1_nm dU2_nm dV1_nm dV2_nm',diag)
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]) if len(sys.argv)>3 else None)
