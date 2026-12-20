"""Wine house on the lower terrace. The collection bed and screw are in
monastery_press. Place processing steps, stored vessels and the walk together.
"""
from math import tau,cos,sin
from random import Random

from house import hipped_roof
from monastery_vine import SKIN,MUST,cluster,leaf
from monastery_craft import (BRICK,WALL,TIMBER,STONE,solid,pendant,arch_bay,
                              column,tube,stairs,hoop,star)
from monastery_site import pair,frame,at,finish,lamp,point,PRESS
import monastery_press as press

CELLAR=((0.,-4.16),(0.,-2.18),(-3.68,-1.13),(-6.07,-1.13),
        (-8.51,-1.13),(-8.51,1.087))
WORK=((0.,-3.),(5.57,-3.),(5.47,-.32),(3.34,.1),(1.28,-1.94),
      (-1.,-1.94),(-3.68,-1.13))
PICK_UP=tuple((PRESS[0]+x,PRESS[1]+y,0.) for x,y in CELLAR)
PROCESS=tuple((PRESS[0]+x,PRESS[1]+y,0.) for x,y in WORK)


def stock():
    # Earthen pithoi on reed pads. Some are lidded, some sealed with linen.
    for k in range(3):
        g=frame('CellarJar'+str(k))
        g.drum('Ware_Wicker',0,0,-.015,.319,.078,32,b=.011)
        for r in (.273,.307):
            g.ring('Rope',0,0,.068,r,.009,n=29)
        g.lathe('Earthenware' if k<2 else 'Amphora',0,0,.049,[(0.,.205),(.08,.258),
                 (.142,.268),(.448,.391),(.72,.446),(.908,.419),(1.07,.347),
                 (1.19,.228),(1.211,.222),(1.263,.229),(1.267,.271),(1.326,.267),
                 (1.343,.222),(1.30,.188),(1.096,.182)],36,c=.97 if k else .817)
        for z,r in ((.14,.251),(.613,.415),(.639,.421),(.753,.444),(1.08,.364),
                    (1.149,.322),(1.219,.256),(1.352,.265)):
            g.ring('Ware_ClayPale' if k==2 else 'Amphora',0,0,z,r,.0097,n=36,sides=5)
        for s in (-1.,1.):
            tube(g,'Earthenware',[(s*u,0.,z)for u,z in ((.24,1.277),(.385,1.258),
                  (.433,1.202),(.46,1.126),(.408,1.016))],.034,9)
        g.drum('Cedar',0,0,1.361,.282,.04,26,b=.005,c=.715)
        if k:
            # A tied top with a scalloped hem, rolled cord and seal.
            for j in range(32):
                def pos(i,bottom):
                    t=tau*i/32.
                    r=(.294+.025*sin(7*t)) if bottom else .274
                    return r*cos(t),r*sin(t),1.174+.052*cos(5*t) if bottom else 1.425
                g.face('GroveLinenLight',[pos(j,1),pos(j+1,1),pos(j+1,0),pos(j,0)],.93)
            g.drum('GroveLinenLight',0,0,1.418,.276,.013,n=32)
            for i in (0,1):
                g.ring('Rope',0.,0.,1.303+.027*i,.302,.015,n=28)
            g.rod('RedCord',(0,.304,1.319),(.069,.388,1.04),.009,n=7)
            g.round('OakRed',.069,.388,.988,.054,n=11)
            star(g,.069,.44,1.043,.041,'Bronze',6)
        else:
            g.box(TIMBER,0,0,1.388,.281,.074,.074,.007)
        g.mesh.save(False)


def cover(a,b):
    # The press faces the vines. No step between the main aisle and the floor.
    a.slab('PaleFlags',0.,0.,.007,22.69,8.93,.111,c=.917)
    for x in (-11.13,11.13):
        solid(a,b,WALL,x,0.,-.217,.49,8.99,4.873,.015,c=.88)
    solid(a,b,BRICK,0.,4.247,-.23,22.31,.522,4.878,c=.78)
    for x in (-10.51,-6.03,-1.775,2.515,6.845,10.97):
        a.box(WALL,x,3.91,0.,.37,.283,4.6,.011,c=.889)
        a.slab(STONE,x,3.864,.34,.493,.382,.391,.012)
    # Daylight enters from the north. Stout timbers carry the common roof.
    for i in range(4):
        x=-6.07+4.3*i
        if i:
            column(a,b,x,-4.23,0.,2.865,.265,STONE,'Impost',.868)
        arch_bay(a.sub(x+2.15,-4.23),b.sub(x+2.15,-4.23),4.3,.483,2.865,4.651,1.376,
                 m=BRICK,trim='TideLimestone',rim=.175)
    for x in (-10.39,-7.76,-5.19,-2.6,.02,2.64,5.26,7.88,10.51):
        a.box(TIMBER,x,0.,4.279,.196,9.19,.291,.012,c=.83,grain=2)
        for s in (-1,1):
            a.beam(TIMBER,(x,3.914*s,3.93),(x,3.14*s,4.377),.123,.152,c=.85)
    for s in (-1,1):
        a.box(TIMBER,0.,s*2.356,4.121,22.516,.159,.244,.022,c=.94,grain=1)
    hipped_roof(a,22.763,9.01,4.652,.398,.376,tiles='UmberPans',detail=2)
    b.slab('Collision',0.,0.,4.807,23.501,9.755,.227)
    for x,y in ((-9.,-1.7),(-4.05,-2.356),(1.48,-2.356),(7.49,-2.356)):
        pendant(a,x,y,2.777,4.641,1.142,209,529)
        lamp(a,x,y+.28,3.178,'ShopDay',82,578,5110)
    # Partition off a shaded jar room behind a brick arch.
    for y,d in ((-3.403,2.167),(2.2,4.4)):
        solid(a,b,WALL,-6.07,y,0.,.522,d,4.652)
    arch_bay(a.sub(-6.07,-1.16,0,90.),b.sub(-6.07,-1.16,0,90.),
             2.325,.525,2.182,4.65,1.131,BRICK)
    # High cross-shaped breathing holes, with a real open shaft through each.
    wall=a.sub(-8.62,-4.233)
    body=b.sub(-8.62,-4.233)
    for z,h in ((0.,2.22),(3.648,1.012)):
        solid(wall,body,WALL,0.,0.,z,5.087,.49,h)
    for j in range(9):
        x=(j-4)*.565
        for k in range(5):
            if (j+k)%2==0:
                solid(wall,body,BRICK,x,0.,2.219+k*.286,.569,.49,.29,.005)
    wall.slab(STONE,0,0,2.24,5.138,.623,.134,.014)


def cellar(a,b):
    r=Random(1814)
    for j in range(8):
        for i in range(3):
            if j in (2,3) and i>0 or i==1 and j<=5 or i==2 and j<4:continue
            x=-10.331+1.549*i
            y=-3.416+.966*j
            k=r.randint(0,2)
            size=r.uniform(.84,1.046)
            at(a,'FH_GeorgeCellarJar'+str(k),x,y,.014,r.uniform(0.,360.),size)
            b.drum('Collision',x,y,0.,.437*size,1.42*size,14)
    for s in (-1.,1.):
        f=a.sub(-8.565,2.85,0.,0. if s==1 else 180.)
        for x in (-.79,.79):
            f.box(TIMBER,x,.285,.007,.087,.11,1.777,.005,c=.85,grain=3)
        for j in range(2):
            f.slab('Cedar',0,.268,.402+j*.99,1.766,.591,.087,.003,c=.777,grain=1)
            # Two racks with individual table amphorae.
            for i in range(3):
                at(f,'StowedJar'+str((i+j)%3),-.53+i*.53,.27,.408+j*.99,24.*i,.858)
    b.box('Collision',-8.565,2.85,0.,1.771,1.147,1.979)


def sorting(a,b):
    f=a.sub(8.637,-1.973)
    b.box('Collision',8.637,-1.973,0.,2.946,1.432,.912)
    for x in (-1.246,1.246):
        for y in (-.529,.529):
            f.box(TIMBER,x,y,0.,.14,.135,.825,.009,c=.87,grain=3)
        f.box(TIMBER,x,0,.354,.137,1.29,.118,.008)
        f.box(TIMBER,x,0,.717,.194,1.424,.124,.008)
    for j in range(6):
        f.slab('Cedar',0,(j-2.5)*.232,.91,2.927,.229,.089,.007,c=.831+j*.021,grain=1)
    for x,y,angle in ((-.864,-.14,11.),(.949,.239,-17.),(.488,-.381,71.)):
        at(f,'FH_GeorgePicking',x,y,.918,angle)
    for i in range(7):
        g=f.sub(f.rng.uniform(-.363,.239),f.rng.uniform(-.41,.269),.913,
                f.rng.uniform(-180,180))
        g.rod('Stem',(0.,-.016,.039),(.035,.146,.021),.004,n=5)
        for ii in range(29):
            t=ii*2.4
            g.round(SKIN,.026+.039*cos(t),.094+.081*sin(t),.009+.013*(ii%3),.012,n=6)
        if i%3==0:
            leaf(g,(0,.026,.072),43.,.184,-.22,.63)
    for j in range(8):
        x=7.619+.341*j
        a.rod('Rope',(x,3.588,4.357),(x,3.588,2.95+.17*sin(j)),.007,n=6)
        cluster(a,(x,3.588,2.974+.17*sin(j)),1.43)


def treading(a,b):
    # The surface falls to an open chute. Stairs at the dry end give the
    # player a physical way up, with the receiving trough on the left.
    x,y=8.654,2.033
    f=a.sub(x,y)
    q=b.sub(x,y)
    solid(f,q,'TideRubble',0.,0.,.012,3.703,3.203,.7,.027,c=.826)
    f.slab(STONE,0.,0.,.829,3.769,3.272,.158,.016,c=.787)
    q.slab('Collision',0.,0.,.866,3.748,3.246,.266)
    for s in (-1,1):
        solid(f,q,'TideLimestone',0,s*1.544,.76,3.764,.211,.39,.024,c=.832)
    solid(f,q,STONE,1.752,0,.789,.263,3.047,.374,.013)
    solid(f,q,STONE,-1.749,-.281,.79,.224,1.417,.367,.016)
    f.slab(MUST,.0,0,.839,3.446,2.924,.024,c=.594)
    for i in range(79):
        m,n=f.rng.uniform(-1.337,1.301),f.rng.uniform(-1.29,1.345)
        for j in range(12):
            t=j*2.39996
            f.round(SKIN,m+.081*cos(t),n+.065*sin(t),.832+f.rng.random()*.019,.017,n=5,
                    c=f.rng.uniform(.54,.91))
    stairs(f.sub(-3.664,.917,0.,-90),q.sub(-3.664,.917,0.,-90),1.058,.866,1.814,6,'TideSteps')
    f.drum('Dark',-1.791,-1.236,.825,.119,.025,n=16)
    a.lathe('Earthenware',5.481,.802,0.,[(0,.281),(.107,.444),(.501,.508),(.554,.556),
            (.617,.506),(.58,.416),(.22,.386)],36)
    a.drum(MUST,5.481,.802,.304,.407,.072,n=34)
    b.drum('Collision',5.481,.802,0.,.543,.628,n=16)
    for s in (-1,1):
        a.beam('Wood',(6.957,.8+s*.105,.918),(5.495,.8+s*.105,.674),.069,.139,c=.73)
    a.beam('Cedar',(6.943,.8,.844),(5.496,.8,.619),.282,.052)
    a.beam(MUST,(6.943,.8,.873),(5.496,.8,.648),.141,.011)
    b.box('Collision',6.062,.8,.514,1.39,.249,.31)


def build():
    stock()
    a,b=pair('PressRoom')
    f,q=a.sub(*PRESS),b.sub(*PRESS)
    cover(f,q)
    cellar(f,q)
    sorting(f,q)
    treading(f,q)
    data=press.build(f,q)
    finish(a,b)
    return data
