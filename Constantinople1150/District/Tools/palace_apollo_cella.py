"""Broken chamber masonry, buried returns and scree along the flanks."""
from math import sin, cos, tau, pi
from palace_apollo_order import AZURE, OXIDE, PALE


WALL=-4.963
LEVELS=(-.065,.293,1.242,1.57,2.241,2.893,3.601,4.252,4.949,
        5.626,6.317,7.058,7.67,7.862)
EDGE=(-7.688,-7.702,-7.616,-7.399,-6.737,-5.964,-4.884,
      -3.694,-3.398,-2.93,-2.77,-2.406,-2.278)


def _stones(p,q,a,b,layer,loss=False,stump=False):
    z,z1=LEVELS[layer:layer+2]
    foot=layer in (0,2)
    h=z1-z
    d=.942 if foot else .812
    if layer in (11,12):d=1.003
    seed=p.rng
    n=max(1,round((b-a)/(2.215 if foot else 1.581)))
    joins=[a]+[a+(b-a)*i/n+seed.uniform(-.186,.186) for i in range(1,n)]+[b]
    for i,(u,v) in enumerate(zip(joins,joins[1:])):
        tint=seed.uniform(.724,.951)
        stone='StoaCap' if foot else seed.choice(('Limestone','Limestone','MarbleCut','StoaCap'))
        width=v-u
        depth=d+seed.uniform(-.014,.032)
        if loss and i==0 and layer>1:
            # A snapped bond at the return, with a projecting rough core.
            poly=[(u,z+.006),(v-.009,z+.006),(v-.009,z1-.006),
                  (u+.29*width,z1-.006),(u+.143*width,z+.72*h),
                  (u+.175*width,z+.64*h),(u+.061*width,z+.539*h),
                  (u+.098*width,z+.31*h),(u+.007*width,z+.21*h)]
            p.profile('Battered',poly,.001,depth,c=.959)
            q.profile('Collision',[poly[j] for j in (0,1,2,3,7)],0,depth-.012)
        elif stump and i==n-1:
            poly=[(u+.008,z+.003),(v-.015,z+.003),(v-.084,z+h*.243),
                  (v-.27*width,z+h*.369),(v-.288*width,z+h*.62),
                  (v-.414*width,z+.65*h),(v-.511*width,z+h*.93),
                  (u+.011,z1-.003)]
            p.profile('StoaFoot',poly,-.002,depth,c=.92)
            q.profile('Collision',[poly[j] for j in (0,1,4,6,7)],0,depth-.016)
        else:
            p.box(stone,(u+v)*.5,0,z+.004,width-.013,depth,h-.008,
                  .023 if foot else .017,c=tint,chip=1.524,offset=True)
            q.box('Collision',(u+v)*.5,0,z,width-.003,d,h)
    # Mortar inside the blockwork. The strip is intentionally narrower
    # than the face of the dressed blocks and ends before the torn edges.
    x0=a+(.39*(joins[1]-a) if loss and layer>1 else .093)
    x1=b-(.58*(b-joins[-2]) if stump else .098)
    if x1>x0:
        p.box('StoaBase',(x0+x1)*.5,0,z-.009,x1-x0,d-.105,h+.018,c=.866)


def _anta(p,q,high):
    # The projecting end of the side wall rises to the portico lintel.
    for i in range(10 if high else 5):
        z,t=LEVELS[i:i+2]
        d=1.169 if i in (0,2,9) else 1.054
        c=p.rng.uniform(.814,.955)
        p.box('StoaCap' if i%3==0 else 'MarbleCut',0,0,z+.002,d,d,t-z-.01,
              .029,c=c,chip=1.27,offset=True)
        q.box('Collision',0,0,z,d-.026,d-.026,t-z)
    if high:
        p.box('Lime',0,0,5.923,1.226,1.226,.118,.01,c=OXIDE)
        p.box('StoaCap',0,0,6.026,1.306,1.306,.197,.023,c=.937,chip=1.155)
        q.box('Collision',0,0,5.92,1.261,1.261,.319)
    else:
        p.profile('Battered',[(-.5,2.867),(.496,2.867),(.41,3.094),
                  (.25,3.087),(.016,3.269),(-.204,3.215),(-.38,3.402),(-.512,3.422)],
                  0.,.947,c=.79)
        q.box('Collision',0,0,2.873,.948,.943,.331)


def _pigment(p):
    # An interrupted border in mineral red and blue. The old paint survives
    # especially well below a protected projection on the inner face.
    for x0,x1 in ((-2.247,-.984),(-.905,1.795),(2.074,3.817)):
        w=x1-x0
        p.box('MarbleCut',(x0+x1)*.5,.443,5.716,w,.192,.108,.018,c=.892,chip=.971)
        p.box('Lime',(x0+x1)*.5,.407,5.798,w,.141,.306,.013,c=AZURE)
        p.box('StoaCap',(x0+x1)*.5,.418,6.083,w,.223,.113,.017,c=.957)
        for i in range(int(w/.332)):
            x=x0+.182+i*.332
            p.profile('Lime',[(x-.13,5.93),(x,5.828),(x+.13,5.93),(x,6.055)],
                      .477,.018,c=OXIDE)
            p.profile('StoaCap',[(x-.069,5.93),(x,5.872),(x+.069,5.93),(x,5.991)],
                      .486,.016,c=.907)
    # The lower reds survive in narrow, irregular patches between courses.
    for x0,x1 in ((-5.61,-4.73),(-4.42,-3.115),(-2.735,-.84),(.27,2.29),(2.47,3.44)):
        poly=[(x0,1.308),(x0+.074,1.406),(x0+.044,1.491),(x1,1.491),
              (x1-.061,1.376),(x1-.019,1.299)]
        p.profile('Lime',poly,.457,.068,c=OXIDE)


def _walls(p,q):
    f=p.sub(y=WALL)
    c=q.sub(y=WALL)
    for i,a in enumerate(EDGE):
        _stones(f,c,a,4.183,i,loss=True)
    _pigment(f)
    _anta(f.sub(x=4.045),c.sub(x=4.045),True)
    f=p.sub(y=-WALL,a=180)
    c=q.sub(y=-WALL,a=180)
    # A wide breach faces the upper crossing. Its centre is deliberately
    # unbuilt, down to the paving supplied by the cavern.
    for i,end in enumerate((2.186,2.837,3.412,4.484,6.389)):
        _stones(f,c,end,7.727,i,loss=True)
    for i,end in enumerate((-1.66,-2.408,-3.113,-3.272)):
        _stones(f,c,-4.162,end,i,stump=True)
    _anta(f.sub(x=-4.045),c.sub(x=-4.045),False)
    # Two short, disconnected returns leave the complete west axis open.
    for s,heights in ((-1,(4.541,4.431,4.771,5.195,5.422,5.857,6.843)),
                      (1,(4.403,4.727,5.29,6.463))):
        f=p.sub(x=-7.669,a=90*s)
        c=q.sub(x=-7.669,a=90*s)
        for i,a in enumerate(heights):
            _stones(f,c,a,8.152,i,loss=True,stump=i==len(heights)-1)


def _scree(p,q,x,y,rx,ry,h):
    """A mound tiled into collision and art from the same broken surface."""
    n=16
    centre=(x+rx*.073,y-ry*.086,h)
    def ring(r,z):
        pts=[]
        for i in range(n):
            t=tau*i/n+p.rng.uniform(-.083,.083)
            span=r*p.rng.uniform(.849,1.061)
            pts.append((x+rx*span*cos(t),y+ry*span*sin(t),h*z*p.rng.uniform(.808,1.076)))
        return pts
    steps=[ring(.267,.829),ring(.627,.407),ring(.994,-.087)]
    def facet(poly,c):
        p.face('Battered',poly,c)
        q.face('Collision',poly)
    for i in range(n):
        j=(i+1)%n
        facet([centre,steps[0][i],steps[0][j]],p.rng.uniform(.798,.897))
        for row,nextrow in zip(steps,steps[1:]):
            c=p.rng.uniform(.745,.944)
            facet([row[i],nextrow[i],row[j]],c)
            facet([row[j],nextrow[i],nextrow[j]],c)
    # Individual chips follow the exposed margin rather than floating
    # above the pile or extending into the routes around the instrument.
    for j in range(19):
        t=p.rng.random()*tau
        r=p.rng.uniform(.73,1.)
        f=p.sub(x+rx*r*cos(t),y+ry*r*sin(t),0,p.rng.random()*179.)
        w=p.rng.uniform(.061,.24)
        f.box(p.rng.choice(('Battered','StoaCap','RoofClay','StoaFoot')),
              0.,0.,-.019,w,w*p.rng.uniform(.58,1.113),w*.67,.026,
              c=p.rng.uniform(.639,.88),chip=1.52,offset=True)


def _fall(p,q,x,y,a,width,depth,h):
    """A buried orthostat with its dressed face twisted above the ground."""
    f=p.sub(x,y,0,a)
    c=q.sub(x,y,0,a)
    u=width*.5
    profile=[(-u,-.088),(u,-.088),(u,h*.52),(.883*u,h*.517),
             (.61*u,h*.703),(-.812*u,h),(-u,h*.91)]
    f.profile('StoaCap',profile,0,depth,c=.827)
    c.profile('Collision',[profile[i] for i in (0,1,2,5,6)],0,depth-.01)
    f.beam('Lime',(-.82*u,-depth*.5,h*.748),(.905*u,-depth*.5,h*.426),
           .022,.057,c=OXIDE)


def cella(p,q):
    _walls(p,q)
    for heap in ((-7.165,-6.385,1.501,2.111,1.327),(-3.478,-5.606,2.471,1.321,.882),
                 (-6.11,5.79,2.53,1.69,1.202),(4.381,6.378,2.003,1.826,.562),
                 (7.351,7.206,1.333,1.386,.526),(-.694,-6.167,1.37,.714,.458)):
        _scree(p,q,*heap)
    for block in ((-3.366,5.907,26.,1.672,.704,.782),
                  (-5.47,6.997,-34.,2.248,.827,.911),
                  (3.102,6.58,129.,1.917,.592,.662),
                  (6.646,5.683,26.,1.643,.628,.694),
                  (-3.752,-6.782,-27.,1.449,.691,.702)):
        _fall(p,q,*block)
