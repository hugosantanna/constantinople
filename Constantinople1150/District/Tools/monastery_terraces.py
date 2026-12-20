"""Two garden levels over the Mangana substructures, First Hill only.

The wall heights come from the game's sloping coast. The entrance, stairs,
garden walks and the articulation of the exposed masonry are reconstructions.
"""
from math import ceil

from monastery_site import at, pair, frame, finish, UPPER, TERRACE, point
from monastery_craft import STONE, WALL, BRICK, PAVING, solid, stairs, arch_bay

# Preserve a real head opening over each stair. Walk geometry below these
# openings is built by monastery_vaults, independently of the skin of the hill.
SERVICE = (-77.85, 7.3, -60., 10.7)
PASSAGE = (-17.8, 21.4, -14.2, 42.5)
LAWN = (-90.,-25.,-50.,14.)
GATE = (-34.,58.)
GATE_WIDTH = 6.2


def straight(p,q,x0,y0,x1,y1,z=0.,surface=PAVING):
    """A thin walking slab. The interior of the hill must stay hollow."""
    args=((x0+x1)*.5,(y0+y1)*.5,z,x1-x0,y1-y0)
    p.slab(surface,args[0],args[1],z-.018,*args[3:],.31,c=.94)
    q.slab('Collision',*args,.33)


def opened(p,q,outer,hole,z,surface):
    x0,y0,x1,y1=outer
    u,v,a,b=hole
    assert x0<u<a<x1 and y0<v<b<y1
    for rect in ((x0,y0,x1,v),(x0,b,x1,y1),(x0,v,u,b),(a,v,x1,b)):
        straight(p,q,*rect,z,surface)


def buttress():
    """Restrain the visible height with a deep two-stage relieving arcade."""
    p=frame('RetainingBay')
    p.box(WALL,0,.012,-14.4,1.192,.95,12.09,.036,c=.78)
    p.box('TideRubble',0,.25,-14.38,1.533,1.2,6.824,.05,c=.79)
    p.box('TideLimestone',0,.213,-7.57,1.662,1.349,.251,.04,c=.86)
    p.box(BRICK,0,.022,-2.34,1.01,.81,2.01,.03,c=.84)
    p.box(STONE,0,.154,-3.65,1.447,.961,.213,.035,c=.76)
    p.box(BRICK,0,.17,-3.44,1.28,.85,.327,.026,c=.73)
    p.box(STONE,0,.27,-3.19,1.36,.92,.167,.025,c=.78)
    p.arch(BRICK,3.,.05,-3.32,2.406,.73,.404,n=24,rise=1.891)
    p.arch(WALL,3.,.111,-3.32,2.24,.173,.153,n=24,rise=1.734)
    p.voussoirs(BRICK,3.,.415,-3.32,2.402,.172,.32,n=19,accent='TideLimestone',
                every=5,c=.81,rise=1.894,gap=.013)
    p.arch(STONE,3.,.12,-3.32,2.826,.68,.089,c=.81,rise=2.31)
    # Rain spouts and narrow boarded lights high up in the blank relieving arch.
    p.box('TideLimestone',0,.346,-.726,.462,1.016,.269,.039,c=.78)
    p.box('Dark',0,.856,-.68,.219,.028,.165,c=.35)
    for x in (2.52,3.48):
        p.box('TideOldBrick',x,.055,-5.915,.846,.09,1.928,c=.69)
        p.arch(BRICK,x,.092,-4.02,.272,.326,.163,c=.71,n=12)
        p.box('Dark',x,.132,-5.799,.543,.04,1.792,c=.34)
        p.slab('TideLimestone',x,.14,-5.751,.919,.427,.165,.02,c=.72)
        for j in (-1,0,1):
            p.rod('Iron',(x+.175*j,.173,-5.805),(x+.175*j,.173,-3.983),.022,n=5)
        p.box('Iron',x,.175,-4.887,.606,.077,.078)
    p.mesh.save(False)


def edge(p,q,x,y,yaw,z,n,slots,rail=True):
    """Start at the outside waterline. Local +Y is the exposed side."""
    g=p.sub(x,y,z,yaw)
    b=q.sub(x,y,z,yaw)
    length=6.*n
    # Keep the top just under the stone deck. The coping overlaps the deck seam.
    solid(g,b,WALL,length/2,-.42,-16.7,length,.836,16.39,c=.817)
    g.box('TideRubble',length/2,-.401,-16.69,length,.855,7.76,c=.78)
    for off,h,mat in ((.578,.188,STONE),(.361,.141,BRICK),(.235,.256,'TideLimestone')):
        g.slab(mat,length/2,-.197,-off,length,.982,h,.019,c=.82)
    for i in range(n):
        if i in slots:
            at(g,'FH_GeorgeRetainingBay',6.*i,.008)
            b.box('Collision',6.*i,.101,-14.41,1.213,.813,13.94)
            b.box('Collision',6.*i,.357,-14.41,1.553,1.019,7.1)
    if rail:
        low_wall(g,b,0,length,-.31)


def low_wall(g,b,left,right,y,z=0.,h=.91):
    length=right-left
    x=(left+right)*.5
    solid(g,b,WALL,x,y,z-.29,length,.53,h+.21,c=.87)
    g.slab(STONE,x,y,z+h,length+.05,.63,.134,.018,c=.926)
    g.box(BRICK,x,y,z+h-.235,length,.551,.106,c=.81)
    for i in range(ceil(length/5.7)+1):
        pos=left+(length-.59)*i/ceil(length/5.7)+.295
        g.box(WALL,pos,y,z-.009,.633,.62,h+.14,.013)
        g.slab(STONE,pos,y,z+h+.215,.737,.731,.129,.027,c=.94)


def service_rail(p,q,area,z,turn=False):
    """A stone curb and handrail on all sides except the stair mouth."""
    u,v,a,b=area
    for y in (v-.124,b+.124):
        solid(p,q,'TideLimestone',(u+a)/2,y,z-.09,a-u,.234,.386,.016)
        q.box('Collision',(u+a)/2,y,z,a-u,.21,.97)
        for j in range(13):
            x=u+.076+(a-u-.152)*j/12.
            p.box('Iron',x,y,z+.295,.054,.055,.653,.006)
            p.round('Bronze',x,y,z+.9,.061,n=8)
        for h in (.46,.832,.984):
            p.rod('Bronze',(u,y,z+h),(a,y,z+h),.041 if h>.9 else .017,n=8)
            if h>.9:p.rod('Iron',(u,y,z+h-.07),(a,y,z+h-.07),.023,n=6)
    g=p.sub(a+.14 if turn else u-.14,0.,z,90)
    c=q.sub(a+.14 if turn else u-.14,0.,z,90)
    low_wall(g,c,v-.246,b+.246,0.,h=.985)


def build():
    x0,y0,x1,y1=TERRACE
    p,q=pair('Plateaux')
    opened(p,q,LAWN,SERVICE,UPPER,'WardManganaPaving')
    straight(p,q,-50.,y0,x1,14.)
    opened(p,q,(x0,14.,x1,y1),PASSAGE,0.,'WardManganaPaving')
    # This wall descends behind the springing of the vaults, wholly buried.
    solid(p,q,WALL,-50.355,-5.5,-12.76,.71,39.,UPPER+12.46)
    solid(p,q,WALL,-70.,13.655,-12.76,40.,.69,UPPER+12.46)
    solid(p,q,WALL,-68.,-24.57,-14.8,44.,.84,14.54+UPPER)
    # Two ascents to the higher park. Reserve the centre for the fountain axis.
    stairs(p.sub(-44.4,0,0,90),q.sub(-44.4,0,0,90),4.28,UPPER,5.6,14)
    stairs(p.sub(-75.,19.6,0,180),q.sub(-75.,19.6,0,180),3.87,UPPER,5.6,14)
    service_rail(p,q,SERVICE,UPPER)
    # Short blind niches, a water course and paired engaged piers, inspired by
    # the west-of-atrium remains. Their reconstruction is deliberately separate
    # from the outline of the reservoir below the park.
    for g,t,runs in ((p.sub(-50,0,0,-90),q.sub(-50,0,0,-90),[(-14,-2.36),(2.36,25)]),
                     (p.sub(-70,14),q.sub(-70,14),[(-20,-7.05),(-2.94,19.98)])):
        for l,r in runs:
            low_wall(g,t,l,r,-.307,UPPER,.77)
            n=round((r-l)/3.2)
            for i in range(n):
                u=l+(r-l)*(i+.5)/n
                g.arch(BRICK,u,.03,1.081,.754,.346,.171,c=.885,rise=.55)
                for j in (-1,1):
                    g.box(BRICK,u+j*.838,.03,.01,.179,.346,1.077,.011)
                    g.slab(STONE,u+j*.838,.03,1.089,.256,.446,.086,.009)
                    g.box(WALL,u+j*1.12,.022,.01,.143,.258,1.974)
                g.slab('TideLimestone',u,.008,2.04,(r-l)/n,.512,.144,.017,c=.86)
    finish(p,q)
    buttress()
    p,q=pair('ButtressedWalls')
    # Stagger the exposed faces to cover the exact outline of the hillside cut.
    edge(p,q,22.,-25.,180.,0.,12,range(12))
    edge(p,q,22.,58.,-90.,0.,14,range(14))
    edge(p,q,-90.,58.,0.,0.,19,range(3,19),False)
    low_wall(p,q,-90.,GATE[0]-GATE_WIDTH*.5,57.657)
    low_wall(p,q,GATE[0]+GATE_WIDTH*.5,22.,57.657)
    solid(p,q,WALL,-89.563,-5.5,-14.7,.86,39.2,16.61)
    solid(p,q,WALL,-89.56,36.,-14.7,.86,44.,14.44)
    low_wall(p,q,-90.,-50.,-24.665,UPPER)
    low_wall(p.sub(-89.68,0,0,90),q.sub(-89.68,0,0,90),-25.,14.,0.,UPPER,1.22)
    low_wall(p.sub(-89.68,0,0,90),q.sub(-89.68,0,0,90),14.,58.,0.,0.,1.04)
    # The terrace drops are open to the sky above the parapets.
    finish(p,q)
    return dict(highStair=point(-50.,0.,UPPER),southGate=point(*GATE),
                upperCut=SERVICE,lowerCut=PASSAGE)
