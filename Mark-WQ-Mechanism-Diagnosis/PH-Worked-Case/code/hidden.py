"""Instructor only. Do not import during scoring."""
from plan import pair,directions,slope
K=.105
P=.064
def truth():
    yield pair('truth',dict(dk=slope(K)))
    for V in [list(directions())[:2],list(directions())[2:]]:
        yield [a for v,w in V for a in pair('tr_'+v,dict(w,dk=slope(K)))]
    yield [a for tag,dh,dd,dp in [('test1',1.2,-1.4,.9),('test2',-.9,1.0,-1.1),('test3',.5,1.3,1.4)] for a in pair(tag,dict(dk=slope(K),h=dh,d=dd,p=dp))]
    yield pair('extraPH',dict(dk=slope(K),d=15))
