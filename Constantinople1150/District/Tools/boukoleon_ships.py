"""A small court packet, a pilot, net boat and coastwise Mediterranean traffic.

Reuse the district's buildable hull sections, rope work and costume materials.
The handling, sail cuts, colour, cargoes and the size of the fleet are choices
for the c.1150 walk. No claim of a particular ship or berth surviving here.
"""
from math import cos, sin, pi, tau
from itertools import pairwise

import stonework as sw
import ships
import shore_fishing_gear as fishing
from mason import Frame, blend, plus
from marmara_site import ANGLE, world
from tidewear import Exposed
from wharf import cord, coil
from boukoleon_ships_routes import VESSELS, position
from boukoleon_ships_crew import BANK, DECK, OVERHANG, SETBACK, STATIONS, THOLE
from squarefolk import DECK as SEAT


def strake(f, station, width, level, mat, size):
    for side in (-1.,1.):
        pts=[station(t,side,level,width) for t in ships.STATIONS]
        for a,b in pairwise(pts):
            f.beam(mat,a,b,size,size*.81,c=.86,uvseed=17)


def floor_sections(v,station):
    """Intersect the deck with each mould. Raise the ends with the sheer."""
    for t in ships.STATIONS:
        keel=station(t,1.,0.)[2]
        rail=station(t,1.,1.)[2]
        s=max(0.,(abs(t)-.61)/.39)
        z=v.deck+s*s*(3.-2.*s)*(rail-.175-v.deck)
        yield station(t,1.,(z-keel)/(rail-keel),-.031)


def planks(f,v,station):
    # Narrow the timber and the caulking towards the posts. A flat slab
    # at either end would cut right through the raked bow or stern.
    sections=list(floor_sections(v,station))
    count=round(v.beam/.201)
    for i in range(count):
        lo=2.*i/count-1.
        hi=2.*(i+1)/count-1.
        edge=hi-.033*(hi-lo)
        timber='TideCedar' if i%4 else 'Cedar'
        shade=f.rng.uniform(.637,.844)
        for (x,w,z),(xx,ww,zz) in pairwise(sections):
            for a,b,mat,tone in ((lo,edge,timber,shade),(edge,hi,'OakTar',.437)):
                pts=[(x,a*w,z),(xx,a*ww,zz),(xx,b*ww,zz),(x,b*w,z)]
                f.face(mat,pts,tone,[(i*.335+y*.518,u*.632) for u,y,_ in pts])
        for x,w,z in sections[9:-8:4]:
            f.drum('Iron',x,(lo+edge)*.5*w,z-.008,.013,.012,n=6,c=.662)


def jar(f,scale=.84,c=.85):
    p=f.sub(k=scale)
    p.lathe('Earthenware',0,0,0,[(0,.095),(.055,.126),(.34,.197),(.51,.188),(.579,.145),
                              (.642,.085),(.708,.073),(.729,.087),(.748,.085)],14,c=c)
    p.drum('Wood',0,0,.736,.067,.04,n=10,c=.67)
    for s in (-1.,1.):
        pts=[(s*x,0.,z) for x,z in ((.164,.495),(.215,.538),(.197,.642),(.082,.687))]
        for a,b in pairwise(pts):
            p.rod('Earthenware',a,b,.022,n=7,c=c*.85)
    for h,r in ((.12,.145),(.19,.167),(.263,.185)):
        p.ring('Hawser01',0,0,h,r,.014,n=14,sides=5,c=.8)


def crates(f,x,y,z,w,d,h,mat='TideCedar'):
    a=f.sub(x,y,z)
    a.box('OakTar',0,0,0,w-.052,d-.052,h-.025,c=.67)
    for s in (-1.,1.):
        for j in range(3):
            a.box(mat,0,s*(d*.5-.022),h*j/3.,w-.023,.04,h/3.-.011,.004,
                  c=f.rng.uniform(.59,.86),grain=1,offset=True)
            a.box(mat,s*(w*.5-.022),0,h*j/3.,.041,d,h/3.-.011,.004,
                  c=f.rng.uniform(.56,.81),grain=2,offset=True)
        for t in (-1.,1.):
            a.box('TideOldDoor',s*(w*.5-.034),t*d*.5,0,.064,.055,h,.004,c=.8,grain=3)
    for j in range(4):
        a.slab(mat,0,d*((j+.5)/4.-.5),h,w,d/4.-.008,.046,.004,
               c=f.rng.uniform(.68,.88),grain=1,offset=True)
    for x0 in (-w*.25,w*.25):
        a.rod('Rope',(x0,-d*.52,h+.011),(x0,d*.52,h+.011),.019,n=6)
        for s in (-1.,1.):
            a.rod('Rope',(x0,s*d*.52,0.),(x0,s*d*.52,h+.011),.019,n=6)


def lantern(f,v):
    x,y,z=v.lamp
    a=f.sub(x,y,z)
    s=1. if y<0. else -1.
    a.rod('OldDoor',(0,.17*s,v.deck-z-.028),(0,.17*s,.376),.041,n=8,c=.73)
    a.beam('Bronze',(0,.18*s,.342),(0,-.093*s,.342),.038,.041)
    a.rod('Bronze',(0,0,.16),(0,0,.342),.015,n=6,c=.78)
    a.drum('Bronze',0,0,-.188,.119,.067,n=8,top=.16,b=.009)
    a.drum('Bronze',0,0,.111,.173,.112,n=8,top=.052,b=.012)
    a.drum('GroveOilGlass',0,0,-.127,.131,.242,n=8,c=.92)
    for j in range(8):
        t=j*tau/8
        a.drum('Bronze',.132*cos(t),.132*sin(t),-.139,.011,.266,n=6,c=.84)


def docked(f,v):
    deck=v.deck
    station=ships.hull(f,v.length,v.beam,deck,trim='OakBlue')
    planks(f,v,station)
    strake(f,station,.008,.902,'OakGold',.051)
    # A single spar with its canvas gathered up at the gaskets.
    mast,low,high=ships.spar(f,.494,deck,v.beam,.695)
    cord(f,mast,station(.881,1.,1.),.027,.09)
    cord(f,low,station(.864,-1.,1.),.024,.071)
    cord(f,high,station(-.78,1.,1.),.021,.073)
    ships.pennant(f,mast)
    for side in (-1.,1.):
        # The two pins correspond to the quay's actual mooring bollards.
        foot=station(.683*side,-1.,.98)
        x,y,z=foot
        f.drum('TideCedar',x,y,z-.241,.089,.433,n=10,b=.013)
        grip=x,y,z+.116
        f.ring('Hawser01',x,y,grip[2],.095,.021,n=12,sides=6)
        cord(f,grip,(6.*side,8.58-11.25,1.8),.032,.134,n=16)
        # Coiled fenders protect the hull against the marble coping.
        x=side*2.09
        y=-1.426
        for k in range(8):
            f.ring('Hawser01',x,y,.36+k*.055,.105+.064*sin(pi*k/7.),.036,13,6,c=.72)
        cord(f,(x,y,.765),(x,-1.211,1.18),.019,.036,n=6)
    crates(f,-2.6,-.34,deck,1.04,.66,.589)
    crates(f,-1.52,.599,deck,.92,.58,.449)
    crates(f,-1.51,.603,deck+.45,.68,.52,.338,'Wood')
    for i in range(3):
        for j in range(2):
            jar(f.sub(1.84+i*.446,-.41+j*.463,deck,a=i*14+j*74),.91+.037*j,.74+.071*i)
    coil(f,.19,.69,deck+.014,.209,4,176)
    coil(f,1.23,-.697,deck+.018,.18,4,7)
    ships.oar(f,(-1.06,1.21,1.17),(-4.68,.27,1.62),.83)


def hauling(f,v):
    deck=v.deck
    station=ships.hull(f,v.length,v.beam,deck,True)
    strake(f,station,.007,.835,'OakBlue',.073)
    # An uninterrupted sole for the net crew. Seats move to the ends.
    planks(f,v,station)
    for x in (-1.91,1.93):
        f.slab('OldDoor',x,0,deck+.301,.279,1.57,.069,.01,c=.69,grain=2)
        for y in (-.56,.56):
            f.box('Cedar',x,y,deck-.012,.079,.091,.278,c=.71,grain=3)
    for x in (-1.093,1.182):
        f.drum('Cedar',x,1.038,deck-.013,.048,.999,n=8)
        for j in range(4):
            f.ring('Rope',x,1.038,deck+.853+.023*j,.056,.014,12,5)
    # Both animated hand nets end at y=.719, z=.949 relative to the boots.
    edge=deck+.949
    f.rod('TideCedar',(-1.209,1.074,edge),(1.284,1.074,edge),.038,n=9)
    for x in (-.57,.66):
        def hanging(u,t):
            belly=sin(pi*t)
            return (x+(.72+.314*t)*(u-.5),1.074+1.32*t+.236*belly+.049*sin(7*u)*belly,
                    edge-(edge+.252)*t-.106*sin(pi*u)*belly)
        fishing.net(f,hanging,14,17,r=.0048,rope=.012)
        for u in (.01,.288,.566,.91):
            fishing.cork(f,hanging(u,.726))
        # Small fish are caught against the twine above the water.
        for j,(u,t) in enumerate(((.34,.401),(.676,.656))):
            a,b,c=hanging(u,t)
            fishing.fish(f.sub(a,b+.009,c,a=9.+12.*j),.272+.032*j,18.,detail=False)
        cord(f,(x,1.074,edge),hanging(.02,1.),.009,.033)
    fishing.basket(f.sub(-.32,-.505,deck,a=32.,k=1.12),loaded='fish',light=True)
    fishing.basket(f.sub(.347,-.56,deck,a=-23.),loaded='fish',light=True)
    for i in range(3):
        fishing.fish(f.sub(-.91+i*.183,-.428,deck+.048,a=69.+i*19),.311+i*.023,89.,detail=False)
    ships.oar(f,(-1.868,-.75,.603),(2.297,-.621,.694),.57)
    coil(f,1.24,-.269,deck+.011,.212,5)
    for s in (-1.,1.):
        cord(f,station(.78*s,1.,1.),(s*2.88,1.397,-.629),.019,.21)


def shelter(f,deck):
    # Dyed curtains gathered under a ridged, alternating linen awning.
    a=f.sub(-2.51,0.,deck)
    for x in (-.868,.868):
        for y in (-.813,.813):
            a.rod('Cedar',(x,y,-.056),(x,y,2.27),.038,n=9,c=.72)
            for j in range(3):
                a.drum('Bronze',x,y,2.15+.051*j,.055,.039,n=9)
        a.rod('Cedar',(x,-.9,2.187),(x,.9,2.187),.042,n=9,c=.72)
    def top(t,u):
        return (1.972*(t-.5),u*.943,2.303+.288*(1.-u*u)-.115*sin(pi*t)**2+.017*cos(12.*pi*t))
    for j in range(12):
        t0,t1=j/12.,(j+1)/12.
        for i in range(10):
            a0,a1=i/5.-1.,(i+1)/5.-1.
            points=[top(t0,a0),top(t1,a0),top(t1,a1),top(t0,a1)]
            a.face('ReefBand' if j in (0,1,5,6,10,11) else 'OiledCloth',points,.854)
        for y in (-1.,1.):
            p0,p1=top(t0,y),top(t1,y)
            a.face('PalaceCarmine',[p0,p1,plus(p1,(0.,0.,-.089)),
                   plus(blend(p0,p1,.5),(0.,0.,-.17)),plus(p0,(0.,0.,-.089))],.924)
            a.rod('OakGold',p0,p1,.015,n=6)
    for side in (-1.,1.):
        t=a.sub(-.862,.814*side)
        def silk(u,v):
            width=.091+.384*(v-.612)**2*5.
            return width*u,.068*sin(u*12.)+.063*v,2.22-1.63*v-.03*sin(8*u)
        for i in range(8):
            for j in range(8):
                t.face('PalaceCarmine',[silk(q/8.,s/8.) for q,s in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))],.83)
        t.ring('GoldBand',.057,0.,1.194,.149,.016,11,5)


def rowing(f,v):
    # Both packets share the measured bow section at their thwarts.
    # Each oar is a bone of the person, so only the thole pin lives here.
    assert v.deck==DECK
    royal=v.key=='Packet'
    colour='OakRed' if royal else 'OakBlue'
    station=ships.hull(f,v.length,v.beam,DECK,True)
    planks(f,v,station)
    strake(f,station,.012,.808,colour,.124)
    strake(f,station,.011,.638,'OakGold',.042)
    for x in (STATIONS if royal else (0.,)):
        f.slab('OldDoor',x+.033,0,DECK+SEAT,.312,1.932,.079,.013,c=.77,grain=2)
        for side in (-1,1):
            f.box('Cedar',x,side*.842,DECK-.017,.117,.124,SEAT-.05,c=.74,grain=3)
            pin,y,z=x-SETBACK,side*(BANK+OVERHANG),DECK+THOLE
            f.box('TideCedar',pin,y,DECK+.091,.275,.164,THOLE-.147,c=.79,grain=3)
            f.box('Bronze',pin,y,z-.115,.278,.17,.061,.008,c=.84)
            for j in (-1,1):
                f.drum('TideCedar',pin+j*.082,y,z-.123,.027,.235,n=9,b=.006)
            f.rod('Hawser01',(pin-.078,y,z+.075),(pin+.078,y,z+.075),.014,n=7)
    if royal:
        shelter(f,DECK)
    else:
        crates(f,1.546,0.,DECK,.608,.839,.361)
        coil(f,.973,-.384,DECK+.008,.186,4,23.)
    # Paired quarter steering sweeps sit clear of the propelling blades.
    ships.rudders(f,v.length,v.beam,DECK)
    fore,_,foot=station(.882,1.,.775)
    f.rod('Cedar',(fore,0.,foot),(fore,0.,2.86 if royal else 2.37),.038,n=10)
    ships.pennant(f.sub(fore,0.,2.62 if royal else 2.118,k=.604),(0.,0.,0.))
    if royal:
        for side in (-1,1):
            for t in (.493,.565,.637,.709):
                x,y,z=station(t,side,.871)
                f.rod('Bronze',(x,y,z),(x,y+side*.043,z),.097,n=12,c=.85)
                f.rod('OakGold',(x,y+side*.034,z),(x,y+side*.069,z),.066,n=10,c=.87)
        coil(f,2.59,.36,DECK+.009,.163,4,17.)
        f.slab('TideCedar',3.14,0,DECK+.294,.303,1.213,.069,.012,c=.84,grain=2)



def canvas(f,low,high,clew,colour,fullness):
    """Belly the panels between a shallowly bowed foot, the yard and leech."""
    def cloth(u,v):
        top=blend(low,high,v)
        hem=blend(clew,high,v)
        x,y,z=blend(top,hem,u)
        edge=sin(pi*u)*(1.-v)
        pressure=sin(pi*u)**.74*sin(pi*v)**.86*(1.-v)**.54
        ripple=.05*cos(48.*u-2.6*v)+.032*sin(35.*u+17.*v)
        return (x+.42*pressure,
                y+fullness*pressure+.48*edge+ripple*sin(v*pi),
                z-.192*edge+.093*sin(pi*v)*u+.023*sin(18.*pi*u)*(1.-v))
    cols,rows=24,18
    for i in range(cols):
        u,w=i/cols,(i+1)/cols
        shade=f.rng.uniform(.829,.988)
        for j in range(rows):
            t,v=j/rows,(j+1)/rows
            front=[(u,t),(w,t),(w,v)]
            if j!=rows-1:
                front.append((u,v))
            mesh=[cloth(a,b) for a,b in front]
            uv=[(a*(1.-b)*14.,b*16.) for a,b in front]
            material=colour if j==1 or i in (1,22) else 'OiledCloth'
            if j==0:
                material='Flax'
            f.face(material,mesh,shade*(.81 if i in (0,cols-1) else 1.),uv)
    for i in range(0,cols+1,2):
        u=i/cols
        for j in range(rows):
            f.rod('Rope',cloth(u,j/rows),cloth(u,(j+1)/rows),
                  .016 if i in (0,cols) else .008,n=5,c=.79)
    for i in range(cols):
        f.rod('Hawser01',cloth(i/cols,0.),cloth((i+1)/cols,0.),.024,n=6,c=.92)


def lateen(f,v,x,low,high,clew,colour,fullness):
    # A raked mast supports the suspended yard at the crossing. Vary
    # the trim of fore and after sails rather than mirroring the cloth.
    z=v.deck
    middle=blend(low,high,(low[0]-x-.348)/(low[0]-high[0]))
    top=x+.35,0.,middle[2]+.79
    f.rod('TideCedar',(x,0.,z-.132),top,.154,n=14,c=.86,end=.571)
    f.drum('OldDoor',x,0.,z-.02,.27,.33,n=11,c=.69,b=.023)
    for k in range(5):
        f.ring('Hawser01',x+.021,0.,z+.36+.046*k,.16,.026,n=15,sides=5)
    f.rod('OldDoor',blend(low,high,-.031),blend(low,high,1.042),.101,n=14,c=.83,end=.74)
    f.drum('Bronze',*top,.111,.094,n=12,b=.018)
    canvas(f,low,high,clew,colour,fullness)
    for side in (-1,1):
        point=plus(top,(side*.093,-.016,-.162))
        cord(f,point,plus(middle,(side*.14,0.,0.)),.037,.014,n=6)
        for i in range(2):
            x0=x+(.742 if i else -.592)
            y0=v.beam*.337*side
            pin=x0,y0,z+.372
            f.drum('TideCedar',x0,y0,z-.07,.07,.58,n=10,b=.018)
            f.ring('Rope',x0,y0,pin[2],.084,.018,n=10,sides=6)
            cord(f,point,pin,.024,.071,n=18)
    cord(f,clew,(clew[0]+.6,-.18,z+.68),.038,.051)
    return top


def coastal(f,v):
    big=v.key=='Merchant'
    z=v.deck
    station=ships.hull(f,v.length,v.beam,z,trim='OakBlue' if big else 'OakRed')
    planks(f,v,station)
    ships.rudders(f,v.length,v.beam,z)
    strake(f,station,.034,.928,'OakGold',.11)
    if big:
        top=lateen(f,v,2.41,(7.12,.25,3.62),(-1.42,.18,12.74),(-.971,.69,2.47),'Indigo',2.14)
        peak=lateen(f,v,-3.42,(-.66,-.21,2.41),(-6.72,-.316,9.737),(-6.45,.824,3.48),'Indigo',1.69)
        cord(f,peak,top,.047,.236,n=21)
        for x in (-1.61,-.13,1.29):
            crates(f,x,.18,z,1.368,2.73,.66)
            crates(f,x,-.276,z+.657,1.22,1.132,.64)
            crates(f,x,.881,z+.66,1.29,.962,.602)
        for x in (3.51,4.163):
            for y in (-.62,0.,.636):
                jar(f.sub(x,y,z),1.31,.86)
    else:
        top=lateen(f,v,.436,(5.01,.27,2.48),(-3.917,.16,10.973),(-4.07,.813,2.21),'ReefBand',2.04)
        for y in (-.683,.683):
            crates(f,-.552,y,z,1.26,.966,.501,'Wood')
        for x in (1.41,1.97,2.53):
            for y in (-.364,.31):
                jar(f.sub(x,y,z),1.087,.78)
    ships.pennant(f,top)
    cord(f,top,station(.891,1.,1.),.031,.096,n=21)
    coil(f,.18,-v.beam*.36,z+.01,.302,4,61)


def ripple(f,v):
    """Separated transparent foam. The hull pitches, the wake stays level."""
    for side in (-1.,1.):
        for j in range(5):
            phase=f.rng.uniform(0.,tau)
            # Continuous curved bow wave, broken into finer arcs aft.
            start=f.rng.uniform(0.,.037)
            while start<.985:
                stop=min(1.,start+f.rng.uniform(.061,.224)*(1.67-start))
                n=max(6,round(126*(stop-start)))
                tone=f.rng.uniform(.532,.79)
                def mark(u,k):
                    t=start+u*(stop-start)
                    front=min(1.,t*2.7)
                    breadth=.139+.298*front*(2.-front)
                    width=(.096-.012*j)*(.73+.26*sin(79.*t+phase))
                    fletch=(.021+sin(pi*u)**.77)*(1.-.612*t)
                    x=(.388-1.157*t)*v.length
                    y=v.beam*breadth+(.153+j*.101)*t+.026*j
                    y+=.032*sin(32.*t+phase)+.014*sin(91.*t+j)
                    return x,(y+k*width*fletch)*side,.024+.005*j+.004*sin(24.*t)
                for i in range(n):
                    a,b=i/n,(i+1)/n
                    pts=[mark(a,0.),mark(a,1.),mark(b,1.),mark(b,0.)]
                    f.face('Spindrift',pts[::int(side)],tone)
                start=stop+f.rng.uniform(.004,.118)*stop


def solid_launch(v):
    q=Frame(sw.Piece('FH_BoukoleonLaunchBody','Proxy'))
    station=ships.pattern(v.length,v.beam,v.deck,False)
    for side in (-1,1):
        for a,b in pairwise(ships.STATIONS):
            for u,w in pairwise((0.,.45,.76,1.)):
                q.face('Collision',[station(t,side,h) for t,h in
                                     ((a,u),(b,u),(b,w),(a,w))][::-side])
    for (x,w,z),(xx,ww,zz) in pairwise(floor_sections(v,station)):
        q.face('Collision',[(x,-w,z),(xx,-ww,zz),(xx,ww,zz),(x,w,z)])
    q.drum('Collision',.494,0.,v.deck-.028,.218,3.286,10)
    for x,y,w,d,h in ((-2.6,-.34,1.04,.66,.589),(-1.52,.599,.92,.58,.78),
                      (2.28,-.17,1.28,.899,.76),(-.78,-.46,.48,.61,1.59)):
        q.box('Collision',x,y,v.deck-.041,w,d,h+.04)
    x,y,_a,_speed=position(v,0.)
    q.mesh.save(at=world(x,y),yaw=ANGLE)


def build(city):
    """Generate vessels only for the First Hill overlay. No new player controls."""
    if 'FH_Twine' not in sw.surfaces:
        fishing.materials()
    result=[]
    for v in VESSELS:
        style='Boukoleon'+v.key
        name='FH_'+style
        p=Frame(Exposed(name,df=False))
        draw={'Launch':docked,'Net':hauling,'Packet':rowing,'Pilot':rowing,
              'Merchant':coastal,'Coaster':coastal}[v.key]
        draw(p,v)
        lantern(p,v)
        p.mesh.save(False)
        x,y,a,speed=position(v,0.)
        moving=v.course!='Fixed'
        sw.place(name,world(x,y),ANGLE+a,limit=783.,static=not moving,style=style)
        if not moving:
            solid_launch(v)
        if speed:
            wake=name+'Foam'
            body=Frame(sw.Piece(wake,df=False,cast=False,nanite=False))
            ripple(body,v)
            body.mesh.save(False)
            sw.place(wake,world(x,y),ANGLE+a,limit=371.,static=False,style=style+'Foam')
        result.append(dict(key=v.key,crew=len(v.crew),hull=[v.length,v.beam],track=v.course))
    for k in ('FH_Twine','FH_Gill','FH_Brine'):
        if k not in city['materials']:
            city['materials'][k]=sw.surfaces[k]
    return dict(boats=result,crew=sum(len(v.crew) for v in VESSELS))
