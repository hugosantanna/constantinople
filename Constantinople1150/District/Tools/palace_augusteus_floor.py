"""Marble carpet and abandoned dais of the upper palace audience hall.

Local origin is the centre of the Augusteus. Every joint and inlay in the
carpet shares the walking plane. The darker western square is reserved for
the moving plate installed by the Daphne gallery.
"""
from math import cos, sin, tau


def _panel(p, stone, x0, y0, x1, y1, tint=1., uv=None):
    p.face(stone, [(x0,y0,0.),(x1,y0,0.),(x1,y1,0.),(x0,y1,0.)], tint, uv)


def _frame(p, stone, x, y, r, width, tint=1.):
    """Mitred square edging around an opus sectile panel."""
    f=p.sub(x,y)
    t=r-width
    for a in (0,90,180,270):
        f.sub(a=a).face(stone,[(-r,-r,0),(r,-r,0),(t,-t,0),(-t,-t,0)],tint)
    return t


def _disc(p, x, y, r, aisle=False):
    """Porphyry rondel and four pale spandrels surrounding a green diamond."""
    f=p.sub(x,y)
    r=_frame(f,'Giallo',0,0,r,.055,.84)
    r=_frame(f,'Pavonazzetto',0,0,r,.093,.96)
    # Radius of the inscribed circle is r/sqrt(2). A lozenge in a square
    # is particularly forgiving at the joints where four colours meet.
    n=32
    for k in range(n):
        a,b=tau*k/n,tau*(k+1)/n
        u,v=cos(a),sin(a)
        s,t=cos(b),sin(b)
        outer0=r/(abs(u)+abs(v))
        outer1=r/(abs(s)+abs(t))
        # Match every edge of the lozenge exactly, even after export in
        # world float coordinates near Y341. No long edge across T-joints.
        cx,cy=((r,r),(-r,r),(-r,-r),(r,-r))[k//8]
        f.face('Verde',[(outer0*u,outer0*v,0),(cx,cy,0),(outer1*s,outer1*t,0)],.92)
        tone=.89+.07*cos(1.57*(k//8))
        for m,lo,hi0,hi1 in [('Chalk',.66*r,outer0,outer1),
                             ('Black',.623*r,.66*r,.66*r),
                             ('Giallo',.571*r,.623*r,.623*r)]:
            f.face(m,[(lo*u,lo*v,0),(hi0*u,hi0*v,0),(hi1*s,hi1*t,0),(lo*s,lo*t,0)],tone)
        f.face('RedMarble' if aisle else 'Porphyry',
               [(0,0,0),(.571*r*u,.571*r*v,0),(.571*r*s,.571*r*t,0)],.97)


def _fragments(p,x0,y0,x1,y1,phase=0.):
    """Pair 2 m lozenges in the worn panels. Keep the original aspect."""
    u,v=(x1-x0)/4.,(y1-y0)/4.
    _panel(p,'DaphnePaving',x0,y0,x1,y1,.91,
           [(phase,0.),(phase+u,0.),(phase+u,v),(phase,v)])


def _carpet(p):
    # Enter from +X. The central image is a single full plate from the
    # original 2048 px artwork. Its top edge points to the raised west end.
    r=3.41
    for m,d in [('Porphyry',.091),('Chalk',.055),('Verde',.119),('Giallo',.045)]:
        r=_frame(p,m,0,0,r,d,.95)
    _panel(p,'DaphneRosette',-r,-r,r,r,.975,[(1,0),(1,1),(0,1),(0,0)])
    for sign in (-1,1):
        x=4.45*sign
        for y in (-2.08,0.,2.08):
            if sign<0 and y==0.:
                # A completely planar, unbroken ground beneath the treadle.
                _panel(p,'Verde',x-1.04,-1.04,x+1.04,1.04,.91)
            else:
                _disc(p,x,y,1.04)
        for m,a,b in [('Giallo',3.12,3.17),('Pavonazzetto',3.17,3.41)]:
            for y in (-b,a):
                _panel(p,m,x-1.04,y,x+1.04,y+b-a,.91)
    for x0,x1 in ((-9.,-5.49),(5.49,8.95)):
        _fragments(p,x0,-3.41,x1,3.41,.035)
    for side in (-1,1):
        angle=0 if side>0 else 180
        f=p.sub(a=angle)
        left,right=(-9.,8.95) if side>0 else (-8.95,9.)
        # Transverse bands change into larger square settings beneath each
        # marble shaft. The paired aisles provide unimpeded ways out.
        for m,a,b in [('Porphyry',3.41,3.53),('Chalk',3.53,3.61),('Verde',3.61,3.795),
                      ('Giallo',3.795,3.83),('Pavonazzetto',3.83,3.90)]:
            _panel(f,m,left,a,right,b,.93)
        _panel(f,'Porphyry',left,3.90,-8.75,6.10)
        _panel(f,'Porphyry',8.75,3.90,right,6.10)
        for n in range(-3,4):
            x=n*2.5
            _panel(f,'Chalk',x-1.25,3.9,x-1.10,6.10,.89)
            _panel(f,'Chalk',x+1.10,3.9,x+1.25,6.10,.89)
            if n%2:
                _disc(f,x,5.,1.10,True)
            else:
                radius=_frame(f,'Porphyry',x,5.,1.10,.084)
                radius=_frame(f,'Verde',x,5.,radius,.148)
                _panel(f,'Proconnesian',x-radius,5-radius,x+radius,5+radius,.92)
        _panel(f,'Verde',left,6.10,right,6.18,.91)
        _fragments(f,left,6.18,right,8.,.51 if side>0 else .02)


def _dais(p,q):
    # The steps descend toward the east. Collision treads share the
    # finished heights and have generous, chamfered visual edges.
    rear=-8.68
    for i in range(3):
        front=-6.25-.378*i
        span=front-rear
        width=6.-i*.582
        h=.149*(i+1)
        x=(front+rear)*.5
        q.slab('Collision',x,0,h,span,width,.16)
        p.slab('Limestone',x,0,h-.012,span-.02,width-.014,.165,.009,c=.78)
        for j in range(6):
            y=((j+.5)/6.-.5)*width
            depth=.445 if i<2 else span
            p.slab('Pavonazzetto',front-depth*.5,y,h,depth,width/6.-.003,.112,
                   .012,c=p.rng.uniform(.82,.96),offset=True,chip=1.15)
            p.box('Verde',front-.017,y,h-.144,.034,width/6.-.004,.037,.004,c=.91)
        if i<2:
            for sign in (-1,1):
                p.slab('Pavonazzetto',x-.2225,sign*(width*.5-.157),h,span-.445,.314,.112,
                       .009,c=.95,offset=True,chip=.47)

    # The seat has gone. Its foundation retains four empty bronze sockets
    # around the outline of a paler, sheltered patch of stone.
    x=-7.813
    q.box('Collision',x,0,.442,1.154,2.18,.248)
    p.box('Giallo',x,0,.447,1.154,2.18,.071,.017,c=.84,chip=.48)
    p.box('Porphyry',x,0,.518,1.043,2.075,.11,.013,c=.86,offset=True)
    p.box('Bronze',x,0,.604,1.071,2.114,.021,.005,c=.9)
    p.box('RedMarble',x,0,.625,1.11,2.144,.065,.014,c=.92,offset=True)
    p.slab('Pavonazzetto',x,0,.694,.874,1.761,.029,.003,c=.806)
    for i in (-1,1):
        for j in (-1,1):
            f=p.sub(x+i*.348,j*.766,.694,a=9*i+j*4)
            f.drum('Black',0,0,0,.067,.006,12)
            f.lathe('UmberBronze',0,0,0,[(0,.102),(.018,.096),(.026,.073),
                    (.021,.058),(.004,.059)],16,c=.83,caps=False)
            if i==j:
                f.box('GreenCopper',0,.082,.021,.039,.016,.025,.004,c=.62)
    # Sparse chips at the joint, outside the charge lane.
    for side in (-1,1):
        for _ in range(16):
            f=p.sub(-8.28+p.rng.random()*.87,side*p.rng.uniform(1.37,2.18),.447,
                    p.rng.uniform(-87.,87.))
            d=p.rng.uniform(.024,.097)
            f.floorpoly(p.rng.choice(('Chalk','RedMarble','ArchBrick','Giallo')),
                        [(-.47*d,-.23*d),(.65*d,-.22*d),(.3*d,.39*d),(-.38*d,.18*d)],
                        min(.028,d*.3),.04,p.rng.uniform(.57,.86))


def floor(p,q):
    p.slab('Rubble',-.025,0,-.008,17.95,16.,1.882,c=.72)
    q.slab('Collision',-.025,0,0,17.95,16.,1.89)
    _carpet(p)
    _dais(p,q)
