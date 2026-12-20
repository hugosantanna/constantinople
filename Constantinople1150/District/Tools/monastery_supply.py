"""Supply skiff moored on the inner face of the southern jetty.

The service, cargo, exact route and work days are inventions for First Hill.
Keep the survey and the original arrival vessels unchanged in the full city.
"""
from math import dist
from itertools import pairwise

from mason import Frame
from shore_plan import YAW, WHARF,SEA,shore,GATE
from ships import hull,planking,oar
from wharf import cord,coil
import stonework as sw

BERTH=(-16.95,37.18)
LAND=((-21.29,39.31),(-21.29,33.63),(-21.29,30.),(-21.15,27.88),
      (-16.5,26.89),(-13.44,26.08),(-12.46,23.32))


def launch():
    f=Frame(sw.Piece('FH_AbbeySkiff'),*shore(*BERTH),SEA,YAW+90.)
    b=Frame(sw.Piece('FH_AbbeySkiffBody','Proxy'),*shore(*BERTH),SEA,YAW+90.)
    hull(f,6.743,2.046,.239,True,trim='OakRed')
    planking(f,6.743,2.046,.239,True,oars=False)
    for s in (-1,1):
        oar(f,(2.17,s*.679,.724),(-1.854,s*.727,.598),.53)
        # Tie each quarter through a belaying pin to the actual rail.
        x=s*1.964
        f.drum('Cedar',x,.555,.194,.049,.653,n=11)
        for j in range(4):
            f.ring('Rope',x,.555,.708+j*.028,.052,.013,n=11,sides=6)
        cord(f,(x,.555,.768),(x+.27*s,1.548,WHARF-SEA+.968),.023,.183)
        for j in range(4):
            f.sub(x+.27*s+.035*j,1.548,WHARF-SEA+.979,90.).rod('Rope',
                        (-.097,0.,.039),(.098,0.,.039),.02,n=7)
    for x in (-.84,.84):
        for y in (-.271,.271):
            f.instance('FH_GeorgeCellarJar1',x,y,.246,x*21.+y*71.,.539,115.)
            b.drum('Collision',x,y,.234,.236,.776,n=8)
            f.ring('Rope',x,y,.327,.218,.022,n=20)
        f.slab('Wood',x,0.,.268,.574,1.152,.051,.012,c=.667)
        for j in (-1,1):
            f.box('Cedar',x+j*.273,0.,.231,.049,1.192,.163,.007)
    coil(f,-2.112,-.027,.266,.253,4,24.)
    b.box('Collision',0.,0.,-.254,5.315,1.57,.493)
    for side in (-1,1):
        b.box('Collision',0.,side*.904,-.138,4.303,.144,.755)
    f.mesh.save()
    b.mesh.save()
    # A narrow rack behind the two working lanes. The main landing and
    # the two existing hand lines at the fishing boat remain accessible.
    p=Frame(sw.Piece('FH_CellarStock'),*GATE,WHARF,YAW)
    q=Frame(sw.Piece('FH_CellarStockBody','Proxy'),*GATE,WHARF,YAW)
    for i,(u,v,count) in enumerate(((-19.114,39.86,3),(-11.98,26.116,3))):
        for k in range(count):
            y=v+.784*k
            p.slab('Wood',u,y,.071,.756,.758,.132,.011,c=.763)
            p.instance('FH_GeorgeCellarJar1',u,y,.083,121.*k+31*i,.729,91.)
            q.drum('Collision',u,y,-.011,.339,1.133,n=10)
    p.mesh.save()
    q.mesh.save()


def route():
    from monastery_site import point
    from monastery_lane import sections,LANE
    from shore_plan import ROAD, HIGH,WHARF,APRON,TOE,shore
    # Gate to bakery, gradient from terrace 7 to the market landing.
    path=[point(x,y)for x,y in ((-45.91,46.62),(-43.01,46.97),(-42.011,49.32),(-38.69,48.056),(-34.,48.068),(-34.,55.4))]
    path.extend(point(x,y)for _,x,y in reversed(LANE))
    path.extend(point(x,112.12)for x in (-102.,-113.125))
    path.extend(point(*(sum(v)*.5 for v in zip(a,b))) for a,b in reversed(sections()))
    a,b=ROAD[7:9]
    u=295.6
    path.append((u,a[1]+(u-a[0])*(b[1]-a[1])/(b[0]-a[0]),a[2]+(u-a[0])*(b[2]-a[2])/(b[0]-a[0])-.012))
    path.extend((x,y,z-.012) for x,y,z in ROAD[8:])
    path.extend((*shore(u,v),z-.012) for u,v,z in (
        (0.,-11.9,HIGH),(0.,0.,HIGH),(-1.73,4.19,HIGH),(-5.,APRON,HIGH),
        (-5.,TOE,WHARF),(-7.,23.,WHARF),(-13.31,24.75,WHARF),(-18.99,26.1,WHARF),
        (-19.67,29.74,WHARF),(-19.67,33.11,WHARF),(-19.67,37.18,WHARF)))
    return path


def courier(street,model,task,points,delay):
    from city_cast import role, WINE
    import struct
    path=[(*p,delay if j==0 else 12. if j==len(points)-1 else 0.) for j,p in enumerate(points)]
    street.add('Mangana',task,model,path+path[-2::-1],sun=True,clearance=.304)
    role(street.visits,WINE)
    struct.pack_into('<ff',street.visits.visits[-1],32,1.,0.)


def build(street):
    launch()
    road=route()
    courier(street,'FH_WineCarrier','cellar',road,10.)
    courier(street,'FH_StoreCarrier','landing',[(*shore(*p),WHARF-.012) for p in LAND],4.6)
    return dict(boat=(*shore(*BERTH),SEA),press=road[0],handover=road[-1],
                metres=round(sum(dist(a,b)for a,b in pairwise(road)),3))
