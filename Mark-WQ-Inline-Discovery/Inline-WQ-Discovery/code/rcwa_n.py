"""Stress test: independent shift of n at two k spectra, base and geometric derivatives."""
from rcwa_height import run, folder
def settings():
    for z in (0,10):
        t=z/100
        for n in (-8,8):
            for m in 'SPD':
                yield m,28,6,[('t%+d_n%+d_%s'%(z,n,k),dict(dk=[t,t,-.35*t,-t],dn=n/100,h=h,d=d,switch=sw))
                        for k,h,d in [('b',0,0),('hm',-2,0),('hp',2,0),('dm',0,-2),('dp',0,2)]
                        for sw in (False,True)]
if __name__=='__main__':
    run(list(settings()),folder/'data'/'n_grid.csv',3)
