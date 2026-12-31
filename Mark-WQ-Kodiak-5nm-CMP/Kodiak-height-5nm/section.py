from run import *
# Exact height queries in U–Z at S = 0. A masked two-level control is synthetic.
x=np.linspace(-1131.369,1131.369,2401)
v=np.zeros_like(x)
out=[x,v]; keys=['U_nm','S_nm']
for c in ('both5_PR0','both5_PR5','CMP_dual','CMP_coarse','lower10_upper5'):
 p=Project.open(ROOT/'jobs/S'/(c+'.json'))
 r=p.build()
 H=[np.asarray(s.height_at(x,v)) for s in r.states[12:15]]
 if c=='both5_PR0':
    out.extend([np.full_like(x,10.),H[1],np.full_like(x,180.)])
    keys+=['control_'+a for a in ('ox','k','pr')]
 out.extend(H)
 keys.extend(c+'_'+a for a in ('ox','k','pr'))
 print(c,[(round(z.min(),5),round(z.max(),5))for z in H],flush=True)
np.savetxt(ROOT/'S_sections.csv',np.array(out).T,fmt='%.7f',delimiter=',',header=','.join(keys),comments='')
