"""Mangana's closed south wing. Fictional upper works over the southern group.

Keep the public cloister intact. A broken roof admits the sky over the end
bay. The only descent remains the stair beside this disused range.
"""
from math import sin, cos, pi
from random import Random

from monastery_craft import (arch_bay, column, pendant, barrel, hoop, star, tube,
                              solid, STONE, WALL, BRICK, TIMBER)
from monastery_site import at, pair, finish, point
from monastery_vine import leaf
from openings import tile

ASH = 'TideRubble'
BRONZE = 'Bronze'
WALK=((-34.,19.32,0.),(-24.,17.4,0.),(-12.053,17.65,0.),(-11.77,21.98,0.),
      (-7.21,25.43,0.),(-7.21,32.25,0.),(-7.21,38.32,0.),(-4.23,39.26,0.),
      (.075,38.85,0.),(1.77,34.01,0.),(3.19,32.48,0.),(6.62,32.48,0.),
      (6.62,28.63,0.),(13.08,24.68,0.),(17.09,28.72,0.),(17.1,40.97,0.))
ENTRY=((-24.,17.4,0.),(-16.,18.055,0.),(-16.,20.5,0.),(-16.,22.,0.))
GHOST=((11.92,40.185,0.),(8.2,40.185,0.),(4.88,40.1,0.),(.03,38.85,0.),
       (1.77,34.01,0.),(5.98,32.66,0.),(5.98,28.55,0.),(5.98,25.3,0.))
VIEWS=(('Cypresses',-29.42,17.32,0.,30.,1.,78.),
       ('StairArch',-16.,15.47,0.,90.,6.,91.),
       ('Grille',-15.31,25.94,-1.824,139.,46.,79.),
       ('Court',7.09,18.083,0.,115.,6.,85.),
       ('Ribs',-8.,32.21,0.,0.,11.,90.),
       ('Trestles',-8.13,38.337,0.,30.,6.,83.),
       ('Shards',8.47,32.72,0.,72.,-16.,79.),
       ('Roof',17.85,50.34,12.42,-144.,-24.,83.))


def tendril(f,x,y,z,length,seed):
    r=Random(seed)
    pts=[]
    n=max(7,int(length*4.9))
    for j in range(n+1):
        t=j/n
        a=(x+.328*sin(4.67*t)+.075*sin(13.*t),y+.079+.075*cos(7.*t),z-length*t)
        pts.append(a)
        for sign in (-1.,1.):
            b=(a[0]+r.uniform(.04,.14)*sign,a[1]+.058,a[2]-.091)
            f.rod('Stem',a,b,.006,n=5,c=.66)
            leaf(f,b,-sign*r.uniform(22.,82.),r.uniform(.137,.238),r.uniform(-1.14,-.42),r.random())
    tube(f,'Stem',pts,[.029-.021*i/n for i in range(n+1)],6,.82)


def light(p,q,w,d,sill,spring,h):
    """Cut the entire reveal. No backing wall or glass behind these grilles."""
    solid(p,q,ASH,0.,0.,-.026,w,d,sill+.026)
    arch_bay(p,q,w,d,spring,h,w*.45,m=BRICK,rim=.116,trim='TideLimestone')
    p.slab(STONE,0.,0.,sill+.043,w+.22,d+.211,.101,.012,c=.76)
    for i in range(-2,3):
        u=i*.184
        high=spring+w*.45*(1-(u*2)**2)**.5
        p.rod('Iron',(u*w,0.,sill),(u*w,0.,high),.016,n=7,c=.62)
        for z in (sill+.22,spring-.19):
            p.round(BRONZE,u*w,.019,z,.029,n=7,c=.72)
    for z in (sill+.22,spring-.19):
        p.rod('Iron',(-w*.5,0.,z),(w*.5,0.,z),.018,n=8,c=.795)
    q.box('Collision',0.,0.,sill,w,.067,spring-sill+.11)


def vents(p,q,a,b,d,height,xs,w=1.12,sill=1.33,spring=2.301):
    old=a
    for mid in (*xs,b+w*.5):
        end=mid-w*.5
        if end>old:
            solid(p,q,WALL,(end+old)*.5,0.,-.09,end-old,d,height+.09,c=.769)
        if mid<b:
            light(p.sub(mid),q.sub(mid),w,d,sill,spring,height)
        old=mid+w*.5


def descent(f,b):
    # The below-grade side walls return exactly to the cheeks of the vault.
    p,q=f.sub(-16.,31.55),b.sub(-16.,31.55)
    vents(p.sub(-2.112,0.,0.,90.),q.sub(-2.112,0.,0.,90.),-11.55,11.,.624,
          3.098,(-8.6,-4.1,.7,5.94,9.16))
    vents(p.sub(2.111,0.,0.,90.),q.sub(2.111,0.,0.,90.),-11.55,11.,.622,
          3.098,(-8.6,-4.1))
    for s in (-1,1):
        a=p.sub(s*2.112,0.,0.,90.)
        a.box(BRICK,-.274,0.,2.961,22.553,.667,.162,c=.868)
        a.slab('LeadStone',-.274,0.,3.206,22.582,.696,.108,.014)
        for y in (-11.38,-6.345,-1.926,3.09,7.49,10.911):
            if s==1 and y>-2.5:continue
            solid(p,q,ASH,s*2.451,y,-.02,.412,.65,2.947,.022,c=.722)
            p.slab(STONE,s*2.448,y,2.818,.541,.747,.161,.024,c=.833)
    solid(p,q,WALL,0.,11.358,-.09,4.843,.716,3.17)
    for s in (-1,1):
        solid(p,q,ASH,s*1.879,-11.933,-.09,1.092,.766,3.17,.012,c=.863)
        p.box(STONE,s*1.439,-12.349,0.,.272,.208,2.133,.012,c=.678)
        p.slab(STONE,s*1.446,-12.36,2.144,.431,.34,.145,.017)
        p.slab('TideLimestone',s*1.446,-12.36,.413,.443,.37,.445,.021,c=.882)
        p.rod(BRONZE,(s*1.8,-12.36,1.52),(s*1.8,-12.58,1.526),.028,n=7)
        hoop(p,'Iron',s*1.8,-12.58,1.388,.146,.02,n=15)
    arch_bay(p.sub(y=-11.933),q.sub(y=-11.933),2.666,.766,2.144,3.08,
             .909,BRICK,.18,trim='TideLimestone')
    # Close above the shoulders, under a weatherproof lead vault. A smaller
    # moulding on the back face leaves both grilles and the stair free.
    for y,depth in ((-11.933,.766),(11.358,.716)):
        for part,m in ((p,BRICK),(q,'Collision')):
            part.profile(m,[(-1.81,3.08),(1.81,3.08)]+[
                (1.808*cos(pi*i/32),3.089+1.583*sin(pi*i/32)) for i in range(33)],y,depth)
        g=p.sub(0.,y,0.,180 if y<0 else 0.)
        g.arch('LeadStone',0.,depth*.5+.036,3.09,1.812,.203,.262,n=32,rise=1.58)
        g.arch(BRICK,0.,depth*.5+.036,3.09,1.663,.087,.151,n=29,rise=1.437)
        star(g,0.,depth*.5+.038,3.922,.307,STONE,8)
        hoop(g,STONE,0.,depth*.5+.026,3.922,.368,.029,n=26)
    for part,m,ext in ((p,BRICK,'Lead'),(q,'Collision','Collision')):
        barrel(part.sub(y=-.276),3.6,23.974,3.092,1.58,m,.254,32,exterior=ext)
    for i in range(21):
        p.arch('LeadStone',0.,-12.179+1.185*i,3.092,2.051,.042,.028,n=26,rise=1.832)
    for i,y in enumerate((-10.9,-6.336,-1.94,3.103,7.47,10.89)):
        p.voussoirs('TideOldBrick',0.,y,3.091,1.664,.362,.146,n=18,
                    accent=STONE,every=5,rise=1.429,gap=.009)
        if i in (0,2):
            pendant(p,0.,y,2.703 if not i else 1.926,4.53,.917,73 if i else 123,502)
    for i,x in enumerate((-2.014,-1.945,.681,1.672)):
        tendril(p.sub(0,-12.357,0.,180.),x,0.,3.+.64*(1-abs(x)*.45),1.87 if i!=2 else .572,11+i)

def blocked(p,q,x,y):
    """A blocked opening into the former store, with iron splash plates."""
    t=p.sub(x,y,0.,180.)
    u=q.sub(x,y,0.,180.)
    solid(t,u,'Char',0.,-.123,.003,2.13,.104,2.096,c=.53)
    for j in range(12):
        s=1 if j>=6 else -1
        x=(j-5.5)*.1714
        top=2.033+.86*(1-(x/1.046)**2)**.5
        solid(t,u,TIMBER,x,-.011,.047,.167,.131,top-.047,.004,
              c=t.rng.uniform(.516,.742),grain=3)
        for z in (.294,1.684):
            t.round('Iron',x,.095,z,.023,n=8)
        if j in (0,6):
            root=.514*s
            t.box('Iron',root,.064,.063,1.013,.069,.286,.012,c=.686)
            for z in (1.685,2.096):
                t.box('Iron',root,.068,z-.049,1.011,.053,.098,.005)
            t.box('Iron',s*.186,.087,.867,.161,.058,.247,.009)
            hoop(t,'Iron',s*.186,.142,.938,.083,.019,n=14)
            t.rod(BRONZE,(s*.186,.102,1.012),(s*.186,.179,1.012),.018,n=9)
            t.beam(TIMBER,(-1.263,.186,1.121-.488*s),(1.26,.186+.082*s,1.121+.53*s),.091,.164,c=.52)
    for s in (-1,1):
        t.box('Iron',s*1.22,.195,1.02,.143,.273,.394,.017)
    t.box('Wood',0.,.214,1.094,2.68,.141,.194,.009,c=.52,grain=1)


def shutter(p,q):
    # The intact western store and the empty bays open onto the same walk.
    old=-13.58
    for i,x in enumerate((-11.52,-7.21,-2.96,1.77,6.082,10.29)):
        edge=x-1.043
        solid(p,q,WALL,(edge+old)*.5,0.,-.06,edge-old,.659,4.619,c=.745)
        arch_bay(p.sub(x),q.sub(x),2.086,.659,2.07,4.559,.878,BRICK,.131,
                 trim='TideLimestone')
        if i in (0,2,4):blocked(p,q,x,0.)
        for s in (-1,1):
            p.box(ASH,x+1.149*s,0.,.014,.264,.703,2.084,.015,c=.792)
            p.slab(STONE,x+1.149*s,0.,2.109,.351,.841,.134,.014)
        old=x+1.043
    solid(p,q,BRICK,(12.87+old)*.5,0.,-.06,12.87-old,.659,4.619,c=.79)
    for z in (3.404,4.01):
        p.box(BRICK,-.356,0.,z,26.416,.694,.133,c=.891)
    p.slab(STONE,-.352,0.,4.673,26.425,.819,.144,.017,c=.837)
    for i,x in enumerate((-11.57,-9.461,-5.163,2.885,6.626,11.926)):
        tendril(p.sub(x,-.382,0.,180.),0.,0.,4.658,1.32 if i%2 else 2.535,i+3)


def broken_pitch(f,b,x0,x1,front,back,z0,z1,missing):
    # Tiles remain on whole battens at the eave, falling away to the left
    # and right of the same support towards a missing pair of rafters.
    n=max(1,round((x1-x0)/.48))
    step=(x1-x0)/n
    r=Random(int(z0*420))
    for i in range(n):
        l=x0+step*i
        u=x0+step*(i+1)
        keep=1.
        if i>=n-missing:keep=max(.02,min(1.,(n-i)/missing+r.uniform(-.314,.185)))
        y=front+(back-front)*keep
        z=z0+(z1-z0)*keep
        f.beam(TIMBER,(l,front,z0-.118),(l,y,z-.118),.107,.201,c=.56)
        if keep<.112:continue
        # The upward normal follows the winding on both slopes.
        a,bottom=(l,front,z0),(u,front,z0)
        points=[a,bottom,(u,y,z),(l,y,z)]
        if back<front:points.reverse()
        f.face('WeatheredPans',points,.794)
        b.face('Collision',points)
        under=[(x,t,v-.04) for x,t,v in points[::-1]]
        f.face('Wood',under,.59)
        f.beam(TIMBER,(l,y,z-.054),(u,y,z-.054),.085,.113,c=.692)
        f.rod('RoofClay',(l,front,z0),(l,y,z),.044,n=7,c=.72)
        for off in (.081,.245,.397):
            tile(f,(l+off,front,z0),(l+off,front+(back-front)*.039,z0+(z1-z0)*.039),.069,.76)
    f.beam(TIMBER,(x0,front,z0-.111),(x1,front,z0-.111),.164,.179,c=.588)

def fallen(p,q):
    # Two principal rafters are down. Retain space to pass on either side.
    for a,b in [((11.83,38.077,.14),(9.97,35.15,4.63)),
                ((6.849,37.02,.137),(11.88,38.37,.366)),
                ((9.128,36.41,.437),(12.11,37.16,.695)),
                ((-12.67,41.49,.147),(-10.61,42.97,.147))]:
        p.beam(TIMBER,a,b,.229,.253,c=.548)
        q.beam('Collision',a,b,.229,.253)
    r=Random(151)
    for x,y,radius in ((10.11,37.52,1.37),(11.11,38.093,.977),
                       (-10.97,42.27,.841),(9.747,29.52,1.15),(-3.379,35.926,.712)):
        for j in range(46):
            a=r.uniform(0.,2*pi)
            d=r.uniform(.113,1.)**.5
            g=p.sub(x+radius*d*cos(a),y+radius*d*sin(a)*.678,
                    .011+r.uniform(.008,.027),r.uniform(0.,360.))
            if j%3:
                g.box('TideOldBrick' if j%4 else 'TideLimestone',0.,0.,-.064,
                      r.uniform(.132,.358),r.uniform(.078,.186),r.uniform(.064,.161),
                      .014,c=r.uniform(.584,.895))
            else:
                tile(g,(.04,0.,.05),(r.uniform(.167,.393),0.,.083),.078,.677)
        for i in range(4):
            at(p,'GroveFern' if i else 'GroveGrass',x+radius*cos(i*2.),y+radius*.43*sin(i*2.),
               .012,101*i,.67+i*.12,limit=72.)


def shell(f,b):
    p,q=f.sub(y=34.91),b.sub(y=34.91)
    shutter(p,q)
    vents(f.sub(0.,43.705),b.sub(0.,43.705),-13.58,12.87,.656,4.598,
          (-11.52,-7.12,-2.72,1.68,6.08,10.48),1.396,1.498,3.128)
    f.slab(STONE,-.341,43.705,4.723,26.545,.851,.181,.019,c=.785)
    vents(f.sub(13.194,39.46,0.,90.),b.sub(13.194,39.46,0.,90.),-4.89,4.571,.648,
          4.593,(-2.47,1.86),1.587,1.052,3.133)
    f.slab(ASH,13.194,39.35,4.727,.736,9.682,.162,.019,c=.784)
    # Keep masonry under the gable, even above the adjoining stair roof.
    solid(f,b,BRICK,-13.898,43.396,-.09,.626,1.263,3.31,c=.76)
    solid(f,b,WALL,-13.813,39.291,3.102,.453,9.454,1.581,c=.753)
    for part,material in ((f,BRICK),(b,'Collision')):
        part.sub(-13.813,39.303,0.,90.).profile(material,
            [(-4.712,4.649),(4.712,4.649),(0.,6.511)],0.,.453,c=.743)
    for x in (-9.15,-4.75,-.35,4.05,8.45,12.59):
        for y in (35.383,43.215):
            solid(f,b,ASH,x,y,-.05,.48,.418,4.638,.015,c=.68)
            f.slab(STONE,x,y,4.391,.613,.584,.264,.013,c=.694)
        if x<7.:
            f.beam(TIMBER,(x,34.668,4.565),(x,44.02,4.565),.271,.294,c=.688)
            for y in (34.62,43.99):
                f.beam(TIMBER,(x,y,4.548),(x,39.303,6.418),.229,.258,c=.652)
            f.box('Wood',x,39.303,4.55,.221,.23,1.926,c=.639,grain=3)
            for s in (-1,1):
                f.beam(TIMBER,(x,39.303,4.855),(x,39.303+s*2.22,5.425),.184,.162,c=.668)
    for y in (34.431,44.175):
        broken_pitch(f,b,-14.191,7.37,y,39.303,4.883,6.772,9)
    f.rod('RoofClay',(-14.19,39.303,6.783),(3.54,39.303,6.783),.093,n=9,c=.74)
    f.beam(TIMBER,(-14.18,39.303,6.437),(5.942,39.303,6.437),.194,.268,c=.641)
    # Intact end of the open cloister, and a fractured arcade to the east.
    for i in range(7):
        x=-13.38+4.402*i
        if i==5:
            solid(f,b,ASH,x,30.14,-.02,.876,.911,.283,.042,c=.864)
            solid(f,b,BRICK,x,30.14,.251,.699,.707,.539,.027,c=.63)
            f.drum(STONE,x,30.14,.785,.314,.204,23,c=.767)
        elif i==6:
            solid(f,b,BRICK,x,30.14,-.08,.868,.82,3.215,.023,c=.681)
            f.slab(STONE,x,30.14,3.243,1.02,.969,.161,.019,c=.774)
        else:
            column(f,b,x,30.14,0.,2.713,.309,'TideLimestone','Impost',.744)
        if i<4:
            arch_bay(f.sub(x+2.201,30.14),b.sub(x+2.201,30.14),4.402,.604,2.713,
                     4.527,1.423,m=WALL,rim=.189,trim=BRICK)
            f.slab('TideLimestone',x+2.201,30.14,4.56,4.38,.764,.123,.014,c=.785)
            f.box(BRICK,x+2.201,30.14,4.377,4.401,.647,.105,c=.715)
        if i and i<5:
            f.beam(TIMBER,(x,29.71,4.488),(x,34.936,4.488),.189,.177,c=.714)
        if i in (1,4):
            pendant(f,x,32.27,2.639,4.427,.912,89 if i==1 else 0,493)
    # The lean-to meets a raised parapet, with a narrow channel to each side.
    solid(f,b,BRICK,-4.529,34.889,4.652,18.11,.612,1.072,c=.781)
    f.slab(STONE,-4.56,34.889,5.787,18.301,.771,.132,.016,c=.704)
    broken_pitch(f,b,-13.691,4.63,29.535,34.683,4.683,5.598,5)
    for i,x in enumerate((-11.55,-9.12,-5.26,4.039,8.687)):
        tendril(f,x,44.075,4.713,1.927+i*.328,251+i)
    tendril(f.sub(0,29.813,0.,180.),-4.05,0,4.527,2.694,451)
    fallen(f,b)
    # A few course stones split the pavement where water enters the building.
    for i in range(13):
        g=f.sub(-12.02+1.974*i,40.062,0.)
        for j in range(3):
            g.slab('GroveWetFlags',0.,1.798*j-1.712,.009+i*.00031,1.953,1.778,.079,.01,
                   c=g.rng.uniform(.79,.946))


def build():
    p,q=pair('SouthRange')
    descent(p,q)
    shell(p,q)
    finish(p,q)
    return dict(stair=point(-16.,20.5),endBay=point(8.221,40.278))
