"""Cut stone panels and repairs. The floral inlay is an original design."""
from math import cos, sin, tau

from palace_banquet import BAYS, STONE, TRIM


def _square(p, material, left, right, lo, hi, level, tint=1.):
    p.face(material, [(left,lo,level),(right,lo,level),
                      (right,hi,level),(left,hi,level)],c=tint)


def _petals(f, phase):
    # Carefully re-laid inner ring inside the older octagonal cuts.
    for i in range(16):
        t = i*tau/16
        d = tau/32
        f.face('Verde' if i%2 else 'RedMarble',
               [(r*cos(a),r*sin(a),.018) for r,a in (
                   (.838,t),(1.051,t-.154),(1.189,t),(1.051,t+.154))])
        if i%2:
            continue
        t += d*phase
        f.face('RedMarble' if phase else 'Verde',
               [(r*cos(a),r*sin(a),.022) for r,a in (
                   (.123,t),(.45,t-.232),(.704,t),(.45,t+.232))])
        f.face(STONE,[(r*cos(a),r*sin(a),.024) for r,a in (
                   (.236,t),(.444,t-.089),(.577,t),(.444,t+.089))])


def _repair(p):
    # An unpolished small-unit patch just outside the unlaid west couch.
    # The two jagged edges follow the joints of two missing slabs.
    t = p.sub(-5.42,42.)
    for j,n in enumerate((4,5,7,7,6,4)):
        for k in range(n):
            x = (k-3.)*.369+.083*(j%2)
            y = (j-2.5)*.294
            t.box('PaleBrick' if j==2 and k<3 else 'MarbleCut',x,y,-.02,
                  .355,.285,.032,.007,c=t.rng.uniform(.6,.938),chip=.8,offset=True)
    for u,v,a in ((.85,.668,39.),(.17,.818,22.),(-.85,-.678,61.)):
        m = t.sub(u,v,a=a)
        m.face('Mortar', [(-.256,-.009,.014),(.126,-.028,.014),(.318,.067,.014),
                (.126,-.007,.014)],c=.521)


def lay(p):
    # Keep a few millimetres of the substrate visible in the bed joints.
    # Opposite halves of each cut follow the same vein in mirror image.
    cuts = [[(p.rng.random(),p.rng.random()) for k in range(7)] for j in range(36)]
    for sign in (-1,1):
        for j in range(36):
            y0 = 1.495+j*2.25
            for k,(x0,x1) in enumerate(((0.,1.419),(1.419,2.983),(2.983,5.198),
                                          (5.198,7.298),(7.298,9.498),
                                          (9.498,11.68),(11.68,14.037))):
                a,b = sorted((x0*sign,x1*sign))
                u,v = cuts[j][k]
                pts = [(a+.009,y0+.008),(b-.009,y0+.008),
                       (b-.009,y0+2.24),(a+.009,y0+2.24)]
                m = ('PalatineVein' if k<2 else 'Pavonazzetto' if k<4 else 'MarbleCut')
                c = .797+.126*p.rng.random() if k<4 else .887+.093*p.rng.random()
                p.face(m,[(x,y,.004) for x,y in pts],c=c,
                    uv=[(u+(x*sign-x0)*(-1 if k%2 else 1)/2.73,v+(y-y0)/2.73)
                        for x,y in pts])
        for side in (-1,1):
            x=(5.212+1.62*side)*sign
            _square(p, 'Verde', x-.035, x+.035, 1.564, 76.497, .008)
        # Cut the long ochre strips at the room's nine-metre rhythm.
        for i,y in enumerate(BAYS):
            if y>76.:
                continue
            u = 3.391*sign
            p.face('PalatineVine',[(u-.172,y-4.5,.008),(u+.172,y-4.5,.008),
                    (u+.172,y+4.5,.008),(u-.172,y+4.5,.008)],
                    uv=[(0.,1.),(0.,0.),(6.,0.),(6.,1.)])
            if i==4 and sign==-1:
                continue
            f=p.sub(5.212*sign,y)
            for radius,material,z in ((1.487,TRIM,.008),(1.379,'Giallo',.011),
                                      (1.308,'Cipollino',.014)):
                f.face(material,[(-radius,0.,z),(0.,-radius,z),
                                 (radius,0.,z),(0.,radius,z)],c=.886)
            for s in (-1,1):
                _square(f,'Verde',-1.626,1.626,2.18*s-.043,2.18*s+.043,.009)
    for j,y in enumerate(BAYS[:-1]):
        _petals(p.sub(y=y),j%2)
    _repair(p)
