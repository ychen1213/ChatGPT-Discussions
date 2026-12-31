"""Special control: move just Trial100/PR while keeping both exterior interfaces fixed.
Override RCWA input vector slices ONLY. Do not use the flat job preview to view this control.
Usage: python replay_upper.py S 20 4 5
"""
from run import *
def relief(t,step):
    # Below cap/PR: use the actual highest Si/oxide in-plane pattern from the example.
    i=len(t['column_materials'])-4
    assert list(t['materials'])==['Air','Si','SiO2','Trial100','PR'] and t['z_edges_nm'][-2]==110
    if step==0:return t,0.0
    start,end=t['slice_offsets'][i:i+2]
    assert list(t['column_materials'][i])==[1,2]
    ar=t['edges_uv_nm']
    ea,eb,ec=t['edge_offsets'][start:end+1]
    frac=np.linalg.det(ar[ea:eb]).sum()/2/np.linalg.det(t['lattice_vectors_nm'])
    assert 0<frac<1 and abs(np.linalg.det(ar[ea:ec]).sum()/2/np.linalg.det(t['lattice_vectors_nm'])-1)<1e-6
    hh=step*(1-frac);ll=-step*frac
    assert abs(frac*hh+(1-frac)*ll)<1e-10
    z=t['z_edges_nm'];t=t.copy();t['z_edges_nm']=np.r_[z[:-2],110+min(hh,ll),110+max(hh,ll),z[-1]]
    sequence=list(range(len(z)-2))+[i,len(z)-2]
    geos=[];off=[0];soff=[0];labels=[]
    for ii,old in enumerate(sequence):
        a,b=t['slice_offsets'][old:old+2]
        for j in range(a,b):
            s,e=t['edge_offsets'][j:j+2];geos.append(ar[s:e]);off.append(off[-1]+e-s)
        soff.append(soff[-1]+b-a)
        labels.append(([3,4] if step>0 else [4,3]) if ii==len(sequence)-2 else t['column_materials'][old])
    t.update(edges_uv_nm=np.vstack(geos),column_materials=np.array(labels,dtype='int32'),edge_offsets=np.array(off),slice_offsets=np.array(soff))
    return t,frac

if __name__=='__main__':
    mark=sys.argv[1]
    M,N=map(int,sys.argv[2:4])
    step=float(sys.argv[4])
    p=ROOT/'upper_check'/f'{mark}_{M}_{N}_{step:g}'
    base,_=load(mark)
    base.export(p,lean=True,z_mode='fast',representation='vector',last=850,swap=False)
    with np.load(p/'rcwa-vector.npz')as src:original=dict(src)
    updated,frac=relief(original,step)
    np.savez_compressed(p/'rcwa-vector.npz',**updated)
    ans=calculate(p,M,N,basis='rectangle',window='rect',factorization='normal',normal_step_nm=2.,cache=ModeCache(max_mb=700,workers=1))
    with (ROOT/'inputs/interface.csv').open(encoding='utf-8-sig')as inp:
        expected=[float(r['modified_WQ_pct']) for r in csv.DictReader(inp) if r['mark']==mark and
                  int(r['M'])==M and int(r['N'])==N and float(r['step_Si_minus_fill_nm'])==step]
    vals=[r['WQ']*100 for r in ans]
    if expected:np.testing.assert_allclose(vals,expected,rtol=1.e-6,atol=1.e-9)
    print(mark,M,N,step,vals,'archive matched' if expected else 'unarchived')
