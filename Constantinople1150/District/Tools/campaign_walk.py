"""Repeatable ground checks for the independent First Hill level."""
from math import atan2, degrees
import json
from pathlib import Path
import stonework as sw

# The arena runs slightly west of the local Y axis. Stay off the spina,
# make a real curve around its end and pass through the gate on the return.
LAP = [
    ('WestTrack',-209.,242.), ('AtTheStand',-209.,386.), ('LongSide',-210.,515.),
    ('Bend',-211.,622.), ('BendWest',-209.,639.), ('Turning',-202.,648.),
    ('SouthEnd',-190.,654.), ('ReturnTurn',-176.,651.), ('BendEast',-167.,642.),
    ('BackStraight',-162.,624.), ('Spina',-162.,480.), ('Obelisks',-162.,350.),
    ('ShortEnd',-162.,259.), ('NorthTurn',-171.,244.), ('FacingGate',-194.,238.),
    ('GateLane',-213.6,225.), ('ThroughArch',-214.,210.), ('Forecourt',-213.96,203.),
    ('GateView',-214.,195.)]

def walk(name,stops,night=False):
    points=[]
    for j,(label,x,y,z) in enumerate(stops):
        ahead=stops[j+1] if j+1<len(stops) else stops[j-1]
        yaw=degrees(atan2(ahead[2]-y,ahead[1]-x))
        points.append(sw.stop(label,x,y,z,0.,yaw,.42,j==0,night))
    sw.inspection(name,points)

def market_link():
    from lanes import streetFrame
    p=streetFrame(None)
    def lane(name,x,y,floor=-.48):
        return (name,*p.pt(x,y,0.)[:2],floor)
    return [('Exchange',-216.948828,141.882801,-.482),
            lane('Market',-93.,10.,-.50),lane('Cloth',-92.,16.,-.50),
            lane('Turn',-95.,19.,-.50),lane('Yard',-97.,22.,-.50),
            lane('Vats',-100.,22.5),lane('Canopy',-103.55,25.),lane('Bay',-103.39,27.67),
            lane('PastDye',-102.26,29.45),lane('Threshold',-101.44,30.61),lane('InnerGate',-101.16,31.392),
            lane('OuterGate',-100.82,33.95,-.51),lane('Trees',-101.22,37.4,-.51),
            ('Lane',-214.,186.,-.51),('Setts',-214.,195.,-.41),
            ('Doors',-214.,203.,-.33),('Passage',-214.,211.,-.33),
            ('Track',-214.,220.,-.33),('West',-209.,242.,-.33)]

def ward_walk():
    from campaign_lanes import GARDEN,WALK,QUAY,STEPPED,DRYING,LANE
    from campaign_connections import QUAY_EXIT,EAST_EXIT,STAIR,BRIDGE
    from grove_access import journey
    from grove_site import Z
    from grove_paths import branches,street
    from shore_plan import shore,HIGH
    from district_land import ground_z
    route=journey()[:7]
    def terrain(label,points):
        for i,(x,y) in enumerate(points):
            route.append((f'{label}{i}',x,y,float(ground_z(x,y))))
    def grove(label,points):
        route.extend((f'{label}{i}',x,y,Z) for i,(x,y) in enumerate(points))
    court=[(0.,-5.1),(-14.,-5.1),(-22.3,-4.6),(-26.1,-5.2),(-28.2,-7.4)]
    for i,(u,v) in enumerate(court):
        route.append((f'Court{i}',*shore(u,v),HIGH-.012))
    for i,(u,z) in enumerate(BRIDGE):
        route.append((f'Causeway{i}',*shore(u,QUAY_EXIT),z))
    terrain('Porters',QUAY[1:])
    terrain('Dyers',reversed(STEPPED[1:-1]))
    terrain('Yards',DRYING[1:])
    terrain('Close',reversed(LANE[1:-1]))
    grove('Rear',reversed(GARDEN))
    grove('InTrees',[(224.+x,-123.+y) for x,y in reversed(list(branches())[4][:-1])])
    grove('Vault',[(224.,-128.),(224.,-123.76)])
    grove('Row',[(224.+street(i)[0],-123.+i) for i in range(-5,-46,-5)])
    grove('East',WALK[:-1])
    for i,(x,z,_) in enumerate(STAIR):
        route.append((f'Flight{i}',x,EAST_EXIT,z))
    terrain('Crossing',[STEPPED[1]])
    return route


def ward_views():
    from campaign_lanes import QUAY,DRYING
    from district_land import ground_z
    from campaign_mesh import EAST_EXIT, QUAY_EXIT
    from shore_plan import shore,HIGH
    views=[]
    def shot(name,x,y,z,yaw,pitch=0.,night=False):
        views.append(sw.stop(name,x,y,z,pitch,yaw,2.16,True,night)+[76])
    def lane(name,x,y,yaw,pitch=0.,night=False):
        shot(name,x,y,float(ground_z(x,y)),yaw,pitch,night)
    shot('Out',*shore(-27.7,-7.3),HIGH-.012,66.)
    lane('Lane',422.,-309.,114.)
    lane('Port',410.,-274.,96.,3.)
    lane('Loads',401.,-236.5,119.)
    lane('Colour',350.,-170.73,188.,5.)
    lane('Dyers',337.,-167.,-113.,4.)
    lane('Herbs',345.,-113.,116.)
    lane('Close',240.,-21.,188.)
    lane('Lamps',225.,-37.,-91.,4.,True)
    shot('GardenFrame',224.,-60.,-12.48,-90.,1.,True)
    shot('Tombs',224.,-96.,-12.42,-90.,2.,True)
    shot('Stair',284.42,EAST_EXIT,-12.42,0.,-14.)
    lane('Ascent',319.,EAST_EXIT,180.,19.,True)
    sw.inspection('WardViews',views)


def orchard_checks():
    from campaign_lanes import garden_lanes
    from district_land import ground_z
    for night in (False,True):
        stops=[]
        for label,(_,road) in zip(('Hillside','Orchard','LowRoad','Basin','Vines'),garden_lanes(),strict=True):
            lane=list(reversed(road)) if night else road
            for i,(x,y) in enumerate(lane):
                a,b=lane[i+1] if i+1<len(lane) else lane[i-1]
                stops.append(sw.stop(f'{label}{i}',x,y,float(ground_z(x,y)),0.,
                                     degrees(atan2(b-y,a-x)),.47,i==0,night))
        sw.inspection('OrchardDusk' if night else 'OrchardWalk',stops)
    views=[]
    for name,x,y,pitch,yaw,night in (
        ('Climb',148.,-159.,-2.,-59.,False),
        ('Figs',166.,-223.,-2.,-30.,False),
        ('Seats',205.,-58.,-8.,-124.,False),
        ('Vines',256.,-53.,5.,-155.,True),
        ('LowRoad',291.,-133.,7.,-105.,False),
        ('Crypt',224.,-65.,3.,-90.,True)):
        views.append(sw.stop(name,x,y,float(ground_z(x,y)),pitch,yaw,1.92,True,night)+[74])
    sw.inspection('GardenViews',views)


def bookmarks():
    # The south bend was beyond the full walk's original save bounds.
    checks=[]
    for i,point in enumerate([(-190.,654.,-.33,2.,-90.),(-209.,242.,-.33,3.,84.),
                              (224.,-132.27,-12.42,0.,90.),(460.98218,-427.45009,-32.932,-6.,167.2)]):
        for label,where,dark in [('Save',point,i%2==1),('Leave',(-141.62053,128.719545,-.451,0.,10.),i%2==0),
                                 ('Restore',point,i%2==1)]:
            checks.append(sw.stop(label+str(i),*where,1.162,True,dark))
    sw.inspection('HillBookmarks',checks)


def build():
    bookmarks()
    orchard_checks()
    route=ward_walk()
    walk('WardWalk',route)
    walk('WardNight',list(reversed(route)),True)
    ward_views()
    lap=[(label,x,y,-.33 if y>=203 else -.413) for label,x,y in LAP]
    walk('MarketGate',market_link())
    walk('GateMarket',list(reversed(market_link())),True)
    walk('Racecourse',lap)
    walk('RaceDusk',list(reversed(lap)),True)
    # Use the same walking path for the portable smoke test and UI atlas.
    arrival=Path(__file__).with_name('MilionEntry.json')
    sw.inspection('MilionEntry',json.loads(arrival.read_text('utf-8-sig'))['stops'])
    sw.inspection('TrackViews',[
        sw.stop('Approach',-214.,194.,-.42,7.,91.,1.8),
        sw.stop('Entrance',-214.,209.,-.33,0.,88.,1.6),
        sw.stop('West',-209.,242.,-.33,2.,82.,1.6),
        sw.stop('Kathisma',-206.,400.,-.33,9.,-2.,1.6),
        sw.stop('Return',-189.,651.,-.33,4.,-89.,1.6),
        sw.stop('Night',-209.,242.,-.33,1.,82.,1.8,True,True)])

if __name__=='__main__':
    build()
