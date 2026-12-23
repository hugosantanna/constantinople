"""The chamber's stone and woodwork. The inlay is cut into individual shapes.

A red lozenge, a pale almond and paired seed pearls recur at very different
scales in the pavement, revetment, coffer borders and hanging lamp.
"""
from math import cos,sin,pi,tau
from palace_mason import pair,lantern
from east_porphyra_fabric import (
    I,UP,CORNICE,SIDES,ROSE,WHITE,CLOUD,GREEN,GOLD,BRONZE,
    BRASS,OAK,ENTRY,HIT,origin)

INK='Black'
UMBER='Cedar'
GREY='Cipollino'
GILT='CarvedGold'
CENTRE=(.201,1.315)


def radial(f,m,a,b,r,t,z,v=.924):
    def at(k,h):return (h*cos(k),h*sin(k),z)
    f.face(m,[at(a,r),at(a,t),at(b,t),at(b,r)],v)


def stone_disc(f,m,r,z,n=28):
    f.drum(m,0,0,.006,r,z-.006,n,c=.951)


def border(f,x,y,w,d,z,steps):
    """Close-set oblique marble teeth between a pair of string courses."""
    p=f.sub(x,y,z)
    p.slab(GREEN,0,0,0,w,d,.026,c=.873)
    for s in SIDES:
        p.slab(WHITE,0,(d*.5+.023)*s,.002,w,.044,.034,c=.965)
        p.slab(GOLD,0,(d*.5+.06)*s,.003,w,.023,.025,c=.929)
    a=w/steps
    for i in range(steps):
        t=p.sub((i+.5)*a-w/2)
        t.face(WHITE if i%2 else CLOUD,[(0,-d*.46,.005),(a*.496,0,.005),
               (0,d*.46,.005),(-a*.496,0,.005)],.931)
        t.face(ROSE if i%2 else GOLD,[(0,-d*.301,.008),(a*.287,0,.008),
               (0,d*.301,.008),(-a*.287,0,.008)],.944)


def knop(a,k=1.):
    f=a.sub(k=k)
    for j,(m,r) in enumerate(((CLOUD,.337),(GREEN,.304),(GOLD,.265),(ROSE,.247))):
        stone_disc(f,m,r,.025+j*.003)
    for j in range(6):
        t=f.sub(a=j*60)
        t.face(WHITE,[(.037,0,.038),(.153,-.053,.038),(.218,0,.038),(.153,.053,.038)],.956)
    stone_disc(f,GOLD,.063,.041,12)


def pavement(p):
    # Keep the purple ground over the whole room, even under the furniture.
    # Slight differences in value distinguish large squared stones.
    width=2*I/8
    depth=(I+2.107)/6
    for i in range(8):
        for j in range(6):
            f=p.sub((i-3.5)*width,-2.107+(j+.5)*depth)
            f.slab(ROSE,0,0,.011,width-.006,depth-.007,.053,.004,
                   c=f.rng.uniform(.773,.987),offset=True)
    for s in SIDES:
        t=p.sub(*CENTRE,a=90*(s+1))
        border(t,.0,2.351,4.991,.173,.017,25)
        border(t.sub(a=90),.0,2.351,4.489,.167,.017,23)
        for k in SIDES:knop(t.sub(k*1.834,1.838))
    a=p.sub(*CENTRE)
    for i in range(4):
        t=a.sub(a=i*90)
        # Spandrels between the square frame and the central roundel.
        x,y=2.187,1.362
        t.face(GREY,[(x,y,.018),(x,x,.018),(y,x,.018)],.882)
        t.face(ROSE,[(x-.086,y+.167,.023),(x-.086,x-.086,.023),
                     (y+.167,x-.086,.023)],.991)
        for j in range(9):
            ang=pi/4+(j-4)*.0791
            xx=2.136*cos(ang)
            yy=2.136*sin(ang)
            f=t.sub(xx,yy,a=ang*180/pi)
            f.face(CLOUD if j%2 else GOLD,[(-.071,0,.019),(0,-.077,.019),
                   (.077,0,.019),(0,.077,.019)],.899)
    for j,(m,r) in enumerate(((WHITE,2.024),(INK,1.954),(GOLD,1.914),
                              (GREEN,1.853),(WHITE,1.601),(ROSE,1.533))):
        stone_disc(a,m,r,.014+j*.0021,72)
    for j in range(72):
        h=tau/72
        # A rope of individual alternating slabs, each bearing one coloured tip.
        radial(a,WHITE if j%2 else GOLD,h*(j+.031),h*(j+.968),
               1.641,1.812,.0252,.94)
        f=a.sub(a=j*5+2.5)
        f.face(ROSE if j%2 else GREEN,[(1.546,-.05,.028),(1.781,-.061,.028),
               (1.835,0.,.028),(1.721,.047,.028)],.935)
    for j in range(12):
        f=a.sub(a=30*j)
        # Paired, differently cut petals enclose a strip of the original slab.
        for s in SIDES:
            v=[(1.116,.217*s,.029),(.838,.198*s,.029),(.296,.017*s,.029),
               (.751,.058*s,.029),(1.149,.087*s,.029),(1.443,.0,.029)]
            for k in range(1,len(v)-1):
                # The outer shoulder sees all edges of this concave cut.
                f.face((CLOUD if s==1 else GOLD) if j%2 else (WHITE if s==1 else GREY),
                       [v[0],v[k],v[k+1]][::s],.956)
        t=f.sub(a=15)
        t.face(GREEN,[(.404,0,.031),(1.229,-.166,.031),(1.493,0,.031),
                       (1.229,.166,.031)],.968)
        t.face(WHITE,[(.701,0,.035),(1.22,-.083,.035),(1.396,0,.035),
                       (1.22,.083,.035)],.921)
        t.drum(ROSE,1.211,0,.011,.053,.027,12,c=.968)
    for j,(m,r) in enumerate(((WHITE,.461),(INK,.412),(GOLD,.393),(ROSE,.357))):
        stone_disc(a,m,r,.035+j*.0025)
    for j in range(12):
        f=a.sub(a=30*j)
        f.face(GOLD,[(.1,.0,.045),(.224,-.036,.045),(.319,0,.045),
                   (.224,.036,.045)],.98)
    stone_disc(a,CLOUD,.119,.047,18)
    stone_disc(a,GREEN,.067,.049,16)
    for s in SIDES:
        x=3.627*s
        p.slab(CLOUD,x,.736,.018,.043,5.438,.032,c=.831)
        p.slab(GOLD,x+.073*s,.736,.017,.026,5.438,.024,c=.943)
    border(p,ENTRY,-2.229,2.049,.136,.019,11)


def tablet(p,x,z,w,h):
    """An inset stone panel, facing the room along local +Y."""
    f=p.sub(x,0.,z)
    for s in SIDES:
        for m,off,d in ((CLOUD,0.,.052),(GREEN,.077,.073),(GOLD,.136,.024)):
            f.box(m,(w*.5-off)*s,.008,off,d,.063,h-2*off,.007,c=.944)
            f.box(m,.0,.007,h*.5+s*(h*.5-off)-d*.5,w-2*off,.067,d,.005,c=.926)
    t=f.sub(z=h*.473)
    r=min(.391,w*.216)
    for j,(m,k) in enumerate(((WHITE,1.),(GREEN,.907),(GOLD,.849),(ROSE,.747))):
        t.rod(m,(0,0,0),(0,.049+j*.01,0),r*k,c=.952,n=24)
    for i in range(8):
        a=i*pi/4
        for s in SIDES:
            def pt(u,v):
                return (r*(cos(a)*u-sin(a)*v),.084,r*(sin(a)*u+cos(a)*v))
            t.face(CLOUD if s==1 else GOLD,[pt(.117,.0),pt(.417,s*.158),
                   pt(.697,0)][::s],.972)
    t.rod(WHITE,(0,.079,0),(0,.089,0),.052,c=.942,n=12)
    for s in SIDES:
        zz=h*.476+s*(r+.125)
        f.face(GOLD,[(-.067,.048,zz),(0,.048,zz+.101),(.067,.048,zz),
                     (0,.048,zz-.101)],.948)


def crown(f,width):
    """A coloured breast course, a run of pearls and a shaded cornice."""
    w=width
    for m,z,t,h in ((CLOUD,3.931,.093,.117),(GREEN,4.046,.124,.229),
                    (GOLD,4.269,.153,.061),(WHITE,4.322,.184,.093),
                    (OAK,4.411,.213,.119)):
        f.box(m,0,t*.5-.014,z,w,t,h,.008,c=.854)
    n=round(w/.313)
    for j in range(n):
        a=f.sub(w*((j+.5)/n-.5),.127,4.16)
        a.face(CLOUD,[(-.152,0,0),(0,0,.094),(.152,0,0),(0,0,-.094)],.962)
        a.face(ROSE,[(-.108,.006,0),(0,.006,.071),(.108,.006,0),(0,.006,-.071)],.971)
        a.rod(GOLD,(0,.007,0),(0,.026,0),.039,.931,n=9)


def lining(t):
    for angle in (0.,90.,180.,270.):
        a=t.sub(a=angle)
        crown(a.sub(y=-I+.047),2*I-.131)
    # A plaque above the low chest and a pair behind the bedding. Leave the
    # great centre of each slab visible, without imaginary figures or writing.
    back=t.sub(y=-2.054)
    for x in (-3.68,-1.492,.851):tablet(back,x,1.073,1.869,2.202)
    side=t.sub(x=-I+.052,a=-90)
    for x in (-1.228,.864):tablet(side,x,1.077,1.648,2.194)
    side=t.sub(x=I-.052,a=90)
    tablet(side,-.687,1.067,1.648,2.211)
    for s in SIDES:
        t.box(CLOUD,s*4.676,4.674,.014,.22,.226,3.927,.016,c=.954)
        t.box(GREEN,s*4.551,4.674,.041,.057,.228,3.809,.009,c=.83)
        t.box(ROSE,s*4.642,4.542,.039,.236,.072,3.817,.011,c=.966)


def overhead(t,q):
    # Four sloping facets below the folded lead shell. The upper stair is
    # separated by a timber grille above its solid privacy partition.
    r=4.802
    def level(y):return 6.831-abs(y)*.492
    for j in range(4):
        f=t.sub(a=j*90)
        b=q.sub(a=j*90)
        xyz=[(-r,r,level(r)),(r,r,level(r)),(0,0,level(0))]
        f.face(UMBER,xyz,.794,[(0.,0.),(4.19,0.),(2.095,2.071)])
        b.face(HIT,xyz)
        f.beam(OAK,(r,r,level(r)),(0,0,level(0)),.189,.207,c=.929)
        for y in (1.278,2.096,3.316,4.511):
            f.beam(OAK,(-y,y,level(y)),(y,y,level(y)),.16,.158,c=.876)
            f.beam(BRASS,(-y,y,level(y)-.079),(y,y,level(y)-.079),.022,.031,c=.89)
        for k in range(-4,5):
            a=k/5.
            v=1.32
            f.beam(OAK,(a*r,r,level(r)),(a*v,v,level(v)),.094,.124,c=.867)
        for k in range(10):
            x0=k*.2-1.
            x1=x0+.2
            for low,high in ((1.344,2.025),(2.19,3.23),(3.411,4.431)):
                pts=[(x0*low+.046,low,level(low)-.019),
                     (x0*high+.046,high,level(high)-.019),
                     (x1*high-.046,high,level(high)-.019),
                     (x1*low-.046,low,level(low)-.019)]
                f.face(OAK,pts,f.rng.uniform(.734,1.052))
                u=(x0+x1)*.5
                y=(low+high)*.5
                chord=.12*y
                v=(high-low)*.317
                f.face(GOLD,[(u*y-chord*.5,y,level(y)-.037),
                    (u*(y+v),y+v,level(y+v)-.037),
                    (u*y+chord*.5,y,level(y)-.037),
                    (u*(y-v),y-v,level(y-v)-.037)],.89)
    p=t.sub(y=-2.229)
    for s in SIDES:
        p.box(OAK,.0,.156*s,4.238,I*2,.111,.266,.018,c=.854)
        p.box(BRASS,.0,.172*s,4.317,I*2,.128,.043,c=.929)
    for i in range(39):
        x=(i-19)*.23
        height=level(max(2.229,abs(x)))-CORNICE
        if height<.05:continue
        p.box(OAK,x,0,CORNICE-.121,.078,.124,height+.122,c=.812)
        if i%2 and height>.625:
            p.box(GOLD,x,0,CORNICE+.271,.085,.136,.051,c=.881)
    t.drum(OAK,0,0,6.174,1.243,.133,12,c=.874)
    t.drum(GILT,0,0,6.119,1.166,.081,12,c=.92)
    t.drum(GREEN,0,0,6.096,1.048,.067,12,c=.853)
    for j in range(12):
        f=t.sub(a=j*30)
        f.rod(BRASS,(.227,0,6.098),(.96,0,6.098),.023,n=6)
        f.round('Pearl',.821,0,6.028,.056,.097,n=7)


def polycandelon(p):
    """A little pierced metal disk hangs on three stays over the inlaid floor."""
    f=p.sub(z=3.281)
    f.ring('PalaceSilver',0,0,.0,.793,.033,32,6)
    f.ring(BRASS,0,0,.0,.617,.022,32,5)
    f.ring(BRONZE,0,0,.0,.236,.031,24,6)
    f.drum(BRASS,0,0,-.059,.134,.127,n=12)
    for j in range(12):
        a=f.sub(a=j*30)
        a.rod(BRONZE,(.136,0,.0),(.769,0.,.0),.017,n=7)
        a.rod(BRASS,(.418,0,.0),(.691,.176,.0),.016,n=6)
        a.rod(BRASS,(.418,0,.0),(.691,-.176,.0),.016,n=6)
        a.ring(BRASS,.692,0,.012,.078,.009,n=10,sides=4)
        if not j%4:
            for i in range(3):
                a.rod(BRONZE,(.738-.221*i,.0,.03+.504*i),
                     (.517-.221*i,.0,.534+.504*i),.013,n=6)
            a.round('Pearl',.519,0,.503,.036,.071,7)
        else:
            a.lathe('GroveOilGlass',.694,0,-.193,
                    [(0,.023),(.075,.054),(.217,.071),(.268,.103),(.278,.097),
                     (.227,.057),(.037,.024)],10,c=.869)
    f.drum(BRONZE,0.,0.,1.501,.112,.181,n=10)
    f.rod(BRONZE,(0,0,1.666),(0,0,2.842),.022,n=7)
    lantern(f,0,0,.001,.139,.696,'Hood',469,953)


def decorate():
    with pair('PurpleInlay') as (p,q):
        a=origin(p).sub(z=UP)
        b=origin(q).sub(z=UP)
        pavement(a)
        lining(a)
        overhead(a,b)
        polycandelon(a)
