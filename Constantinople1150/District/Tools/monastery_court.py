"""The court between the gate, the west stair and the doors of St George.

A late description records an eight-columned canopy. The open galleries,
screen pattern, roof curvature, water vessels and planting are conjectural.
"""
from math import cos, sin, pi, tau

from house import hipped_roof
from monastery_site import pair, finish, point
from monastery_craft import (BRICK, WALL, STONE, TIMBER, column, arch_bay,
                              hoop, tube, star, pendant, solid)
from monastery_church_stone import WINE, CELADON, STRATA
from monastery_church_vaults import cap, GOLD

FONT=(-31.92,0.)
COURT_WALK=((-34.,17.4,0.),(-34.,12.,0.),(-34.,8.,0.),(-36.97,5.2,0.),
            (-36.97,0.,0.),*((FONT[0]+2.14*cos(pi*i/8.),2.14*sin(pi*i/8.),0.)
                               for i in range(8,17)),(-27.,0.,0.),(-21.,0.,0.))


def guard(g,b,w):
    # Thin open tracery between a marble sill and cap. No stencil cards.
    for z in (.184,.941):
        g.box(STONE,0,0,z,w,.213,.124,.013,c=.89)
    b.box('Collision',0,0,.04,w,.197,1.02)
    for j in (-1,0,1):
        h=g.sub(j*.536,0,.627)
        for s in (-1,1):
            h.beam(STRATA,(s*.266,0.,-.337),(0,0,0),.096,.103,c=.96)
            h.beam(STRATA,(s*.266,0.,.337),(0,0,0),.096,.103,c=.96)
        hoop(h,STONE,0,0,0,.202,.042,n=19)
        for s in (-1,1):
            g.sub(j*.536,s*.069,.627,90-90*s).drum('Bronze',0,0,-.037,.051,.072,n=10)


def floor_roundel(p):
    p.drum('FG_Sectile',0,0,-.044,4.163,.068,64)
    for k in range(32):
        a,b=tau*k/32.,tau*(k+1)/32.
        for lo,hi,m in ((1.413,1.538,WINE),(1.55,1.806,STONE),(2.376,2.477,STRATA),
                        (3.53,3.671,CELADON),(3.686,3.787,WINE),(3.8,4.17,STONE)):
            p.face(m,[(lo*cos(a),lo*sin(a),.029),(hi*cos(a),hi*sin(a),.029),
                      (hi*cos(b),hi*sin(b),.029),(lo*cos(b),lo*sin(b),.029)],.94)
        f=p.sub(a=360*(k+.5)/32.)
        f.face(CELADON if k%2 else WINE,[(3.814,0,.032),(3.985,-.331,.032),
                                       (4.14,0,.032),(3.985,.331,.032)])
    # Paired curves of green and red stone turn around the font.
    for k in range(16):
        f=p.sub(a=k*22.5)
        for s,m in ((1,CELADON),(-1,WINE)):
            arc=[(1.675+.075*s*cos(j*pi/12),.335*j/12,.033) for j in range(-12,13)]
            tube(f,m,arc,.017,6,guide=(0,0,1))
    p.ring('Bronze',0,0,.023,4.148,.014,n=64)


def vessel(p,q):
    g=p.sub(z=.02)
    # Deep return on the inside lip and a recessed shallow pool.
    g.lathe(STRATA,0,0,0,[(.0,1.338),(.118,1.337),(.164,1.24),(.173,1.121),
                           (.25,1.11),(.27,.866),(.465,.675)],48)
    g.lathe(STONE,0,0,0,[(.415,.74),(.448,.867),(.546,1.093),(.779,1.303),
                         (.848,1.333),(.873,1.397),(.971,1.406),(.99,1.341),
                         (.966,1.211),(.834,1.19),(.65,.976),(.619,.31),(.612,.001)],56)
    g.drum('Water',0,0,.779,1.183,.054,56,c=.73)
    q.drum('Collision',0,0,0.,1.394,1.015,32)
    for z,r,t in ((.177,1.133,.031),(.435,.842,.018),(.859,1.333,.022),(.973,1.376,.018)):
        g.ring('Bronze',0,0,z,r,t,n=52)
    for j in range(24):
        a=g.sub(a=j*15.)
        a.rod(WINE,(-.162,1.383,.924),(.162,1.383,.924),.021,n=8)
        a.rod(STONE,(0,1.066,.527),(0,1.332,.84),.043,n=9)
        a.round('Gilt',0,1.412,.904,.026,n=8)
    g.lathe(STONE,0,0,.617,[(0,.241),(.263,.276),(.329,.183),(.611,.138),
                              (.671,.176),(.738,.153),(.769,.347),(.849,.344),(.862,.084)],32)
    g.lathe('Bronze',0,0,1.468,[(0,.101),(.084,.097),(.145,.035)],22)
    for j in range(4):
        f=g.sub(a=90.*j)
        tube(f,'Water',[(.051+.684*t,.0,1.593+.297*t-1.064*t*t) for t in
                        (i/16 for i in range(17))],.012,7,guide=(0,1,0))
        for radius in (.062,.146,.238):
            f.ring('Water',.73,0,.833,radius,.004,n=22,c=.99)
    q.drum('Collision',0,0,.934,.29,.65)


def canopy(a,b):
    p=a.sub(*FONT)
    q=b.sub(*FONT)
    floor_roundel(p)
    vessel(p,q)
    r=3.181
    d=r*cos(pi/8.)
    width=2*r*sin(pi/8.)
    for k in range(8):
        angle=45.*k
        x,y=r*cos((k+.5)*pi/4),r*sin((k+.5)*pi/4)
        column(p,q,x,y,.026,3.369,.225,STONE,'Figured')
        g=p.sub(a=angle)
        t=q.sub(a=angle)
        if k%2:
            guard(g.sub(y=d),t.sub(y=d),width-.414)
        arch_bay(g.sub(y=d),t.sub(y=d),width,.423,3.395,4.847,1.01,
                 m=STONE,rim=.137,trim=CELADON)
        for j,m in enumerate((STONE,WINE,STONE)):
            g.box(m,0,d,4.785+.086*j,width+.043,.492+.037*j,.094,.007)
        for j in (-1,1):
            star(g,j*.901,d+.227,4.553,.109)
    # Close the annulus over the transitions. Its hole follows the soffit.
    p.lathe(STONE,0,0,4.927,[(0,2.482),(.043,2.432),(.177,2.461),(.184,3.436),
                          (.132,3.44),(.028,3.351),(.0,2.482)],48,caps=False)
    p.lathe('Lead',0,0,5.07,[(0.,3.512),(.057,3.537),(.12,3.28),(.16,2.736)],64,caps=False)
    cap(p,2.45,5.041,1.576,GOLD,inward=True)
    cap(p,2.836,5.179,1.725,'Lead')
    cap(q,2.827,5.163,1.732,'Collision')
    # The outer ribs follow the lead sheets to a bronze boss.
    for i in range(16):
        g=p.sub(a=22.5*i)
        tube(g,'Lead',[(2.842*cos(j*pi/32),0,5.179+1.73*sin(j*pi/32))
                        for j in range(17)],.025,6)
    p.lathe('Bronze',0,0,6.877,[(0,.252),(.096,.221),(.146,.093),(.313,.046)],22)
    p.round('Gilt',0,0,7.123,.086,n=16)
    p.ring('Bronze',0,0,5.005,2.425,.047,48)
    for j in range(4):
        g=p.sub(a=j*90.+45.)
        pendant(g,1.728,0.,2.529,6.244,.83,82 if j in (0,2) else 0.,435)


def gallery(a,b,side):
    # Free-standing colonnade. The middle passage is always open towards
    # the tall alignment of cypresses and the south gate.
    p=a.sub(-31.95,side*11.31)
    q=b.sub(-31.95,side*11.31)
    for band in (-1,1):
        g=p.sub(y=band*1.822)
        t=q.sub(y=band*1.822)
        for j in range(7):
            x=-12.3+j*4.1
            column(g,t,x,0.,0.,2.963,.264,STRATA if j%3 else CELADON,'Impost')
            if j!=6:
                arch_bay(g.sub(x+2.05),t.sub(x+2.05),4.1,.548,2.963,4.876,1.457,
                         m=WALL,trim=BRICK,rim=.193)
                for jx in range(5):
                    g.box(STONE,x+.412+.82*jx,0,4.825,.808,.649,.179,.01)
                if band==side and j in (0,4):
                    solid(g,t,BRICK,x+2.05,0,-.01,3.384,.34,.46)
                    g.slab(STONE,x+2.05,0,.52,3.504,.49,.143,.021)
        g.box(BRICK,0.,0,4.71,24.998,.576,.091)
    for i in range(-12,13):
        p.box(TIMBER,i,0.,4.788,.164,4.58,.267,.014,c=.794,grain=2)
    for x in (-8.,0.,8.):
        pendant(p,x,0,2.76,4.881,1.06,156,532)
    q.slab('Collision',0.,0.,5.22,25.76,4.94,.302)
    hipped_roof(p,24.99,4.21,5.046,.498,.408,tiles='WeatheredPans',detail=2)


def build():
    p,q=pair('Font')
    canopy(p,q)
    finish(p,q)
    a,b=pair('Porticoes')
    for side in (-1,1):
        gallery(a,b,side)
    finish(a,b)
    return dict(font=point(*FONT),colonnade=point(-34.,11.31))
