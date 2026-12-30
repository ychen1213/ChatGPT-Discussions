"""Extra proportional-k surfaces and mirror-image validation. See direct.py."""
from direct import rawdir,run,baseK,design

def points():
    for h in (-6,-4,-2,0,2,4,6):
        for a in [-8,8]: yield 'wide','s',h,a,.10
    for tag,kind,h,a,t in design():
        if tag=='two':yield 'konly','s',h,a,t

def groups():
    p=list(points())
    for i in range(0,len(p),4):
        jobs=[]
        for tag,kind,h,a,t in p[i:i+4]:
            name='%s_%s_%+.1f_%+.1f'%(tag,kind,h,a)
            tilt=[t,t,-.35*t,-t]
            dk=[u+(k+u)*a/100 for k,u in zip(baseK,tilt)]
            for sw in (False,True): jobs.append((name+('_Y' if sw else ''),dict(dk=dk,h=h,d=0,switch=sw)))
        for m in 'SPD':yield (m,28,6,jobs)
if __name__=='__main__':run(list(groups()),rawdir/'extension.csv',5)
