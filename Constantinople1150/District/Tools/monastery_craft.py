"""Architectural details for St George. Local coordinate system in monastery_site."""
from math import sin, cos, pi, tau, hypot
from itertools import pairwise

import stonework as sw
from mason import cross, unit, plus, times, minus, dot, shade
from monastery_site import at, frame, lamp

WALL = 'FG_Cloister'
BRICK = 'FG_Brick'
STONE = 'FG_Marble'
PAVING = 'FG_Paving'
TIMBER = 'WardManganaTimber'


def solid(p,q,m,x,y,z,w,d,h,b=0.,c=.95,**kw):
    p.box(m,x,y,z,w,d,h,b,c,**kw)
    q.box('Collision',x,y,z,w,d,h)


def floor(p,q,m,x,y,z,w,d,h=.28,c=.95):
    p.slab(m,x,y,z,w,d,h,c=c)
    q.slab('Collision',x,y,z,w,d,h)


def tube(f,m,points,r,sides=8,c=.96,loop=False,guide=(0.,1.,0.)):
    """Parallel-transport a section so the light follows a continuous curve.

    Supports closed rings as well as continuous tapered vine shoots. In a
    planar loop the guide should be the normal to the loop's plane.
    """
    n=len(points)
    radii=r if isinstance(r,(tuple,list)) else [r]*n
    u,v=sw.matfactors(m)
    sections=[]
    normals=[]
    for i,p in enumerate(points):
        a=points[i-1] if i or loop else p
        b=points[(i+1)%n] if i<n-1 or loop else p
        t=unit(minus(b,a))
        if abs(dot(guide,t))>.996:
            guide=(1.,0.,0.) if abs(t[0])<.8 else (0.,0.,1.)
        q=unit(cross(t,guide))
        guide=unit(cross(q,t))
        ring=[plus(times(guide,cos(tau*j/sides)),times(q,sin(tau*j/sides))) for j in range(sides)]
        normals.append(ring)
        sections.append([plus(p,times(d,radii[i])) for d in ring])
    length=0.
    for i in range(n-1+int(loop)):
        k=(i+1)%n
        run=hypot(*minus(points[i],points[k]))
        step=tau*.5*(radii[i]+radii[k])/(sides*u)
        for j in range(sides):
            h=(j+1)%sides
            ids=((i,j),(i,h),(k,h),(k,j))
            f.face(m,[sections[a][b] for a,b in ids],c,
                   [(step*b,z/v) for b,z in [(j,length),(j+1,length),(j+1,length+run),(j,length+run)]],
                   [normals[a][b] for a,b in ids])
        length+=run
    if not loop:
        f.face(m,sections[0][::-1],c)
        f.face(m,sections[-1],c)


def hoop(f,m,x,y,z,r,s,colour=.92,n=28,minor=8):
    tube(f,m,[(x+r*cos(i*tau/n),y,z+r*sin(i*tau/n)) for i in range(n)],s,minor,colour,True)


def inlay(f,m,area,z,repeat=2.4,centre=(0.,0.),c=1.):
    f.face(m,[(x,y,z) for x,y in area],c,
           [(.5+(x-centre[0])/repeat,.5+(y-centre[1])/repeat) for x,y in area])


def palm(f,x,y,z,w,h,m=STONE,c=.96):
    """Fluted water leaf, seen from +Y. The tip rolls over the upper lip."""
    a=f.sub(x,y,z)
    rows=[]
    for u,r,t in ((0.,.23,0.),(.25,.63,.21),(.63,1.,.42),(.88,.55,.77),(.95,.27,1.),(.84,.15,1.07)):
        rows.append([(w*r*i/4,w*(.67*t+v*r),h*u) for i,v in
                     [(-2,0.),(-1,.143),(0,.053),(1,.143),(2,0.)]])
    for lower,upper in pairwise(rows):
        for k in range(4):
            a.face(m,[lower[k+1],lower[k],upper[k],upper[k+1]],c)


def star(f,x,y,z,w,m='Gilt',n=8,c=1.):
    # Front faces +Y. Low relief gives the points individual highlights.
    ring=[(x+w*r*cos(i*pi/n),y,z+w*r*sin(i*pi/n)) for i in range(2*n) for r in [1. if not i%2 else .36]]
    for i,v in enumerate(ring):
        f.face(m,[v,ring[i-1],(x,y+.14*w,z)],c if i%2 else shade(c*.79))


def register():
    # Compose capitals once. All variants have the same bearing surface.
    for variant in ('Carved','Impost','Figured'):
        f=frame(variant)
        f.lathe(STONE,0,0,0,[(0,.82),(.12,.92),(.22,.92),(.28,.84),(.49,.96),
                              (1.05,1.21),(1.16,1.31)],24)
        f.ring('Bronze' if variant=='Figured' else STONE,0,0,.251,.903,.046)
        for i in range(4):
            g=f.sub(a=90*i)
            g.profile(STONE,[(-.94,.52),(.94,.52),(1.39,1.27),(-1.39,1.27)],0.,1.84,.93)
            if variant=='Impost':
                for side in (-1,1):
                    hoop(g,STONE,side*.84,.957,.82,.312,.087,n=18)
                    hoop(g,STONE,side*.84,.943,.82,.162,.073,n=14)
                g.box(STONE,0,1.03,.537,.141,.107,.60,.017)
                g.box(STONE,0,1.038,.786,.49,.107,.129,.016)
            else:
                for j in (-1,0,1):
                    palm(g,j*.64,.87 if j else 1.04,.55,.58 if j else .68,.63)
                    if variant=='Figured':
                        star(g,j*.59,1.461,1.38,.109)
        f.box(STONE,0,0,1.22,2.86,2.86,.28,.055)
        f.box(STONE,0,0,1.51,3.,3.,.17,.034)
        f.mesh.save(False)
    f=frame('Suspension',df=False)
    f.lathe('Bronze',0,0,0,[(0,.016),(.04,.039),(.081,.028),(.13,.12),
                               (.165,.152),(.187,.133),(.18,.107),(.139,.065)],24)
    f.ring('Gilt',0,0,.163,.151,.008)
    f.lathe('OilInAmber',0,0,0,[(.141,.057),(.18,.105),(.225,.089),(.253,.094)],22)
    f.ring('Gilt',0,0,.247,.093,.005)
    f.lathe('Flame',0,0,.253,[(0,0),(.023,.021),(.049,.014),(.087,.004),(.098,0)],12)
    for i in range(3):
        g=f.sub(a=i*120)
        g.rod('Bronze',(.148,0,.162),(.018,0,.562),.004,n=6)
        g.round('Gilt',.141,0,.151,.017,n=8)
    hoop(f,'Bronze',0,0,.586,.034,.006,n=14)
    f.mesh.save(False)


def pendant(f,x,y,z,top,k=1.,light=0.,radius=459,kind='Oil'):
    at(f,'FH_GeorgeSuspension',x,y,z,scale=k,limit=66.)
    f.rod('Bronze',(x,y,z+.614*k),(x,y,top),.0057*k)
    if light:
        lamp(f,x,y,z+.39*k,kind,light,radius)


def column(f,q,x,y,z,h,r=.3,shaft=STONE,cap='Carved',colour=.96):
    g=f.sub(x,y,z)
    g.box(STONE,0,0,0,2.65*r,2.65*r,.51*r,.061*r,c=.91)
    g.lathe(STONE,0,0,.50*r,[(a*r,b*r) for a,b in
            [(0,1.32),(.19,1.32),(.25,1.16),(.36,1.07),(.48,1.158),(.62,1.16),(.72,1.)]],24)
    g.drum(shaft,0,0,1.205*r,r,h-2.87*r,28,colour,top=.82*r)
    for level,rad in ((1.25*r,1.01*r),(h-1.77*r,.858*r)):
        g.ring('Bronze' if cap=='Figured' else STONE,0,0,level,rad,.053*r,n=24)
    at(g,'FH_George'+cap,z=h-1.68*r,scale=r)
    if q:
        q.drum('Collision',x,y,z,1.1*r,h,n=12)


def arch_bay(f,q,width,depth,spring,top,rise=None,m=BRICK,rim=.22,sides=(-1,1),trim=STONE):
    """Opening at the local origin. Width is the clear distance between jambs."""
    r=width*.5
    rise=r if rise is None else rise
    f.spandrel(m,0,0,spring,r,depth,top,n=24,rise=rise)
    if q:
        q.spandrel('Collision',0,0,spring,r,depth,top,n=12,rise=rise)
    for i in sides:
        g=f.sub(0,i*depth*.5,0,0 if i>0 else 180)
        g.voussoirs(m,0,.012,spring,r,.105,rim,n=17,accent=trim,every=4,rise=rise,gap=.006)
        g.arch(trim,0,.022,spring,r+rim+.012,.084,.051,n=24,rise=rise+rim+.012)


def stairs(p,q,width,height,run,n,material=STONE):
    """Starts at z=0 at the local origin and rises along +Y."""
    assert height>0 and run>0 and n>0
    for i in range(n):
        z=height*(i+1)/n
        p.slab(material,0,(i+.5)*run/n,z,width,run/n+.012,z+.19,.011,c=p.rng.uniform(.79,.98))
        p.slab(STONE,0,i*run/n-.012,z-.018,width-.035,.049,.044,.006,c=.82)
    k=q.sub(0,0,0,90)
    k.profile('Collision',[(0,-.22),(run,-.22),(run,height),(0,height/(2*n))],0,width)
    for s in (-1,1):
        p.beam(STONE,(s*width*.5,0,.151),(s*width*.5,run,height+.119),.18,.23,c=.8)


def barrel(f,w,d,spring,rise,m=BRICK,thickness=.23,n=24,exterior=None):
    """Vault spans X, runs in Y. Continuous radial shading and arc-length UVs."""
    r=w*.5
    for sign,material,add in ((-1,m,0.),(1,exterior or m,thickness)):
        dx,dz=r+add,rise+add
        u,v=sw.matfactors(material)
        def pos(t,y):
            return dx*cos(t),y,spring+dz*sin(t)
        def normal(t):
            return unit((sign*dz*cos(t),0.,sign*dx*sin(t)))
        s=0.
        for i in range(n):
            a,b=pi*i/n,pi*(i+1)/n
            length=hypot(*minus(pos(a,0.),pos(b,0.)))
            vs=[(a,-d/2,s),(b,-d/2,s+length),(b,d/2,s+length),(a,d/2,s)]
            if sign==1:
                vs.reverse()
            f.face(material,[pos(t,y) for t,y,j in vs],.95,[(y/u,j/v) for t,y,j in vs],
                   [normal(t) for t,y,j in vs])
            s+=length
    for i in (-1,1):
        f.arch(m,0,d*.5*i,spring,r,.018,thickness,n=n,rise=rise)
