"""A high walk over the delivery road to the Magnaura reception approach.

The existing audience-hall retaining wall has its outermost buttress at
x=100.349. We leave it in place and run the stair along its outside face.
The view to the reception portico opens across the low final landing.
"""
from east_kitchens_levels import HIGH, plate, stair, slope
from east_kitchens_craft import arcade
from first_hill_garden import overgrown
from palace_mason import pair, rail, lantern

WEST=100.472
EAST=107.56
MID=(WEST+EAST)*.5
AXIS=202.8
TURN=250.041
STREET=73.722
BASE=-7.042
DOOR=(106.,AXIS,-7.47)
STOPS=((238.94,HIGH),(232.342,-2.223),(229.821,-2.223),
       (222.651,-4.623),(219.581,-4.623),(211.54,BASE))


def landing(x,y):
    """Height of the two triangles in the approach to the audience lane."""
    near=min(1.,(x-WEST)/(106.-WEST))
    south=max(0.,(y-205.9)/(211.54-205.9))
    if x<=106.:
        return BASE+(DOOR[2]-BASE)*max(0.,near-south)
    return BASE+(DOOR[2]-BASE)*max(0.,1.-south)-.75/21.*max(.0,x-106.-south*(EAST-106.))


def walk():
    y=205.9+(STOPS[-1][0]-205.9)*(MID-WEST)/(106.-WEST)
    return [(STREET,260.2,HIGH),(STREET,TURN,HIGH),(94.87,TURN,HIGH),
            (MID,TURN,HIGH),(MID,244.149,HIGH),*((MID,v,z) for v,z in STOPS),
            (MID,y,BASE),(MID,205.9,landing(MID,205.9)),(MID,AXIS,landing(MID,AXIS)),DOOR]


def span(p,q):
    # One raised deck crosses two ground-level walks. Both lower portals
    # have stone arches and permit a loaded handcart to turn below the deck.
    plate(p,q,WEST,EAST,238.94,242.231,HIGH,-10.02,'RegiaPaving')
    plate(p,q,WEST,EAST,242.231,246.,HIGH,-.553,'RegiaPaving')
    plate(p,q,94.87,EAST,246.,254.013,HIGH,-.553,'RegiaPaving')
    rail(p,q,94.643,246.274,100.708,246.274,HIGH,1.162)
    rail(p,q,94.638,253.771,107.289,253.771,HIGH)
    rail(p,q,107.302,238.995,107.302,253.826,HIGH)
    rail(p,q,100.712,238.977,100.712,246.265,HIGH)
    # Keep the old retaining wall solid beneath its raised enclosure.
    q.box('Collision',100.401,222.234,-8.799,.09,46.188,8.132)
    for loc,w in [((107.269,246.066,-8.849,-90.),8.372),
                  ((98.52,253.584,-8.164,.0),7.694)]:
        a,b=p.sub(*loc),q.sub(*loc)
        h=-.553-loc[2]
        arcade(a,b,w,1,h,4.609,2.472,'PalatineBond','PaleBrick',True)
        lantern(a,.0,-1.086,h-.062,2.264,1.097,'Flask',223,652)
    # A turned spur carries the southeast corner between the two arch rings.
    p.box('PalatineBond',107.244,251.891,-9.64,.617,3.824,9.097,.032,c=.803)
    q.box('Collision',107.244,251.891,-9.64,.623,3.826,9.103)
    p.box('PalatineBond',104.647,253.61,-9.64,4.611,.792,9.099,.023,c=.808)
    q.box('Collision',104.647,253.61,-9.64,4.594,.791,9.111)
    for z in (-6.613,-4.031,-1.391):
        p.box('PaleBrick',104.833,253.891,z,5.034,.384,.242,.014,c=.802)
        p.box('PaleBrick',107.389,251.749,z,.492,3.971,.242,.013,c=.78)
    overgrown(p,99.127,254.039,HIGH+1.08,.0,.733,2)
    overgrown(p,107.529,246.712,HIGH+1.073,-90.,.579,1)


def passage(p,q):
    # Landings aligned with the architectural rhythm of the older foundation.
    for i,((y,z),(v,r)) in enumerate(zip(STOPS,STOPS[1:])):
        if i%2==0:
            stair(p,q,(MID,y,z),(MID,v,r),EAST-WEST,14,-9.877)
        else:
            plate(p,q,WEST,EAST,v,y,z,-9.877,'RegiaPaving')
            for x in (WEST+.219,EAST-.219):
                rail(p,q,x,v,x,y,z)
            f=p.sub(EAST-.246,(y+v)*.5,z)
            f.box('PalatineBlock',.0,.0,.667,.472,.486,2.126,.027,c=.78)
            f.slab('PalatineVein',.0,.0,2.877,.514,.56,.172,.016,c=.877)
            f.beam('Bronze',(.0,.0,2.869),(-.928,.0,2.922),.077,.069)
            f.beam('Bronze',(.0,.0,2.552),(-.611,.0,2.919),.038,.042)
            lantern(f,-.823,.0,2.92,.163,.728,'Flask',122,407)
    # The natural hill is higher against the old wall. Carry the east-west
    # slope exactly to the Magnaura crossing and fade it out on the turn.
    slope(p,q,WEST,106.,199.089,205.9,BASE,DOOR[2],BASE,DOOR[2])
    slope(p,q,WEST,106.,205.9,211.54,BASE,DOOR[2],BASE,BASE)
    fall=DOOR[2]-.75*(EAST-106.)/21.
    slope(p,q,106.,EAST,205.9,211.54,DOOR[2],fall,BASE,BASE)
    # Shallow overlap of the bearing edge. The neighbouring deck begins at
    # x106 and drops 0.75 m over 21 m, barely 1.5 mm over this sill.
    p.slab('PalatineVein',106.,AXIS,-7.473,.082,6.2,.14)
    q.slab('Collision',106.,AXIS,-7.473,.082,6.2,.14)
    p.beam('PalatineBlock',(WEST,199.345,BASE+.633),(105.973,199.345,-6.837),
           .392,1.471,c=.799)
    q.beam('Collision',(WEST+.074,199.345,BASE+.605),(105.934,199.345,-6.865),
           .449,1.372)
    p.beam('PalatineVein',(WEST,199.345,BASE+1.413),(106.,199.345,-6.057),
           .48,.125,c=.871)
    rail(p,q,WEST+.223,199.284,WEST+.223,211.537,BASE)
    # Face the east outside of the stair at the level of an onlooker below.
    for z,y0 in ((-7.69,208.936),(-6.141,214.931),(-4.433,224.169),(-2.144,234.11)):
        p.box('PaleBrick',EAST,(y0+242.205)*.5,z,.171,242.205-y0,.217,.012,c=.771)
    for y,z in ((219.967,-4.64),(230.612,-2.35),(240.355,.125)):
        p.box('PalatineBond',EAST,y,-8.971,.422,.914,z+8.895,.017,c=.825)
        p.slab('PalatineBlock',EAST,y,z-.06,.469,1.072,.172,.019,c=.818)


def build():
    with pair('KitchenReceptionStair') as (p,q):
        span(p,q)
        passage(p,q)
        fountain(p,q)
        underfoot(p)


def fountain(p,q):
    """A public spout sits in the blind angle below the service bridge."""
    from math import cos, pi, sin
    from palatine_dress import dress, frieze

    # Tie the older wall at y244.52 to the underside of the new walk. The
    # setback is 1.48 m deep and would otherwise leave an open slot.
    plate(p,q,94.87,100.61,245.114,246.,-7.81,-9.612,'RegiaPaving')
    plate(p,q,94.87,WEST,245.108,246.,HIGH,-.553,'RegiaPaving')
    p.box('PalatineBond',97.736,245.198,-8.019,5.711,.177,7.471,.022,c=.796)
    q.box('Collision',97.736,245.198,-8.021,5.72,.187,7.466)
    p.box('PalatineBond',94.934,245.661,-8.019,.126,.841,7.491,c=.796)
    q.box('Collision',94.934,245.661,-8.021,.126,.841,7.466)
    p.box('PalatineBond',100.476,243.667,-8.641,.252,2.991,8.098,.014,c=.812)
    q.box('Collision',100.486,243.667,-8.643,.227,2.862,8.101)
    p.box('OldBrick',103.759,242.447,-9.603,6.818,.442,9.056,.013,c=.741)
    q.box('Collision',103.759,242.447,-9.605,6.818,.443,9.056)
    t=p.sub(97.721,245.298,-7.81)
    b=q.sub(97.721,245.298,-7.81)
    dress(t,.0,-.014,.01,5.349,.821,2,.683,.088,'spout')
    frieze(t,.0,.031,5.812,5.569,.452,.823)
    t.box('PalatineVein',.0,.0,5.659,5.671,.34,.153,.016,c=.711)
    t.box('PalatineBlock',.0,.0,6.277,5.604,.237,.201,.019,c=.834)
    # A shallow lunette set in green stone carries three brass water pipes.
    t.box('Verde',.0,.063,.309,3.111,.094,2.806,.009,c=.569)
    for j in range(24):
        theta=j*pi/24
        v=theta+pi/24.
        t.face('Verde',[(.0,.112,3.102),(1.556*cos(v),.112,3.102+1.461*sin(v)),
                        (1.556*cos(theta),.112,3.102+1.461*sin(theta))],.651)
    t.voussoirs('PalatineVein',.0,.114,3.102,1.549,.256,.282,23,
                 'PalatineBlock',4,c=.795,rise=1.451)
    t.arch('Giallo',.0,.171,3.111,1.438,.126,.087,c=.756,n=24,rise=1.342)
    for s in (-1,1):
        t.box('PalatineVein',s*1.718,.118,.0,.36,.237,3.121,.011,c=.718)
        t.box('PalatineBlock',s*1.718,.163,2.881,.538,.358,.234,.018,c=.75)
        t.box('Giallo',s*1.476,.182,.08,.061,.133,3.039,.011,c=.78)
    t.box('PalatineBlock',.0,.393,-.038,3.991,.772,.706,.052,c=.786)
    t.slab('Water',.0,.451,.679,3.816,.495,.038,c=.612)
    t.box('PalatineVein',.0,.753,.117,4.094,.151,.673,.025,c=.791)
    for s in (-1,1):
        t.box('PalatineVein',s*1.922,.389,.126,.173,.767,.667,.023,c=.793)
    b.box('Collision',.0,.389,-.038,4.118,.868,.847)
    for j in (-1,0,1):
        x=j*.974
        top=2.243-.342*abs(j)
        t.rod('Bronze',(x,.05,top),(x,.192,top),.218,n=13)
        t.rod('Giallo',(x,.157,top),(x,.207,top),.154,n=11)
        t.rod('Bronze',(x,.192,top),(x,.541,top),.078,n=9)
        t.rod('Bronze',(x,.475,top+.041),(x,.509,top-.106),.081,n=9)
        t.rod('Water',(x,.506,top-.059),(x,.519,.66),.019,n=6)
        for k in (0,1):
            t.ring('Water',x,.516,.677,.072+.063*k,.009,n=14)
    for x in (-2.453,2.453):
        t.beam('Bronze',(x,.067,4.076),(x,.817,4.128),.069,.079)
        lantern(t,x,.741,4.127,.479,.891,'Flask',131,394)
    t=p.sub(94.865,249.601,-7.81,-90.)
    dress(t,.0,.0,-.073,7.068,.927,3,.821,.072,'bridge')
    frieze(t,.0,.0,5.811,7.081,.452,.833)
    # Inlaid strip turns the eye towards the worked lane at the left.
    for i in range(11):
        t.slab('PalatineBlock',-.658-i*.386,1.392,.004,.37,.131,.048,c=.666)


def underfoot(p):
    """An inlaid turn is visible from the delivery road through the arch."""
    from math import cos, pi, sin
    from east_kitchens_levels import GALLERY

    t=p.sub(100.61,249.136,GALLERY)
    r=2.32
    for s in (-1,1):
        radius=r+s*.581
        for j in range(12):
            def point(i,w):
                theta=.5*pi*(j+i)/12
                return (-(radius+w)*sin(theta),-(radius+w)*cos(theta),.008)
            t.face('Verde',[point(.011,.077),point(.011,-.077),
                            point(.989,-.077),point(.989,.077)],.681)
        for i in range(9):
            t.slab('Verde',-radius,.575+i*1.143,.008,.15,1.129,.038,c=.714)
