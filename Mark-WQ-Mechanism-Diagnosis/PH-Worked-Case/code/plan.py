"""Specifications for deterministic RCWA trials. Values are teaching assumptions in nm."""
def slope(t):return [t,t,-.35*t,-t]
def directions(step=2):
    for key in ('h','d','p'):
        for s in [-1,1]:
            yield (key+('m' if s<0 else 'p'),{key:s*step})
def pair(tag,kw):
    return [(tag,kw),(tag+'_Y',dict(kw,switch=True))]
def select(phase):
    gs=list(directions())
    if phase=='screen':
        # Full sweep, nominal illumination. 20x4 centres are in pilot.csv.
        others=[('dnm',dict(dn=-.12)),('dnp',dict(dn=.12)),('dkm',dict(dk=-.12)),('dkp',dict(dk=.12)),('prnm',dict(pn=-.05)),('prnp',dict(pn=.05))]
        tilts=[('tiltM',dict(dk=slope(-.10))),('tiltP',dict(dk=slope(.10)))]
        for todo in (gs,others,tilts):
            for m in 'SPD':yield (m,20,4,todo)
    if phase=='fine':
        for todo in (pair('base',{}),pair('tiltP',dict(dk=slope(.10))),pair('tiltM',dict(dk=slope(-.10)))):
            for m in 'SPD': yield (m,28,6,todo)
        for V in (gs[0:2],gs[2:]):
            for m in 'SPD':yield (m,28,6,[x for key,kw in V for x in pair(key,kw)])
        for m in 'SPD':yield (m,28,6,[('dkm',dict(dk=-.12)),('dkp',dict(dk=.12)),('dnm',dict(dn=-.12)),('dnp',dict(dn=.12)),('prnm',dict(pn=-.05)),('prnp',dict(pn=.05))])
    if phase=='gen':
        from hidden import truth
        for todo in truth():
            for m in 'SPD':yield (m,28,6,todo)
    if phase=='check':
        for m in 'SPD':yield (m,32,7,pair('base',{}))
    if phase=='extra':
        for m in 'SPD':yield (m,28,6,[x for k,v in list(directions()) for x in pair('sl_'+k,dict(v,dk=slope(.1)))])
    if phase=='anchor':
        for m in 'SPD':yield (m,28,6,[x for t,a in [('ref',0.),('tilt',.1),('opposite',-.1)] for x in pair('a_'+t,dict(dk=slope(a),d=15))])
    if phase=='audit':
        for tag,a in [('tiltP',.1),('tiltM',-.1)]:
            for m in 'SPD': yield (m,32,7,pair(tag,dict(dk=slope(a))))
        for m in 'SPD':yield (m,32,7,[x for t,a in [('ref',0.),('tilt',.1),('opposite',-.1)] for x in pair('a_'+t,dict(dk=slope(a),d=15))])
    if phase=='height':
        for v in [-6,-4,4,6]:
            for m in 'SPD':yield (m,28,6,[('h%+d'%v,dict(h=v))])
    if phase=='angle':
        for a in [89.,88.]:
            for m in 'SPD':yield (m,28,6,[('wall%d'%a,dict(angle=a))])
