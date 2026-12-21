"""Named First Hill foot inspections. All waypoints are in world metres.

Only the initial point of a walk may place the player. Camera plates are
made separately. The long routes use the same links as short seam tests.
"""
from math import hypot, atan2, degrees, dist

from east_fabric import travel
from palace_routes import DESCENT, expand
import marmara_site as sea
import stonework as sw


def stairs(a,b):
    return travel(None,None,a,b)


def meet(*paths):
    out=[]
    for path in paths:
        if not path:continue
        part=expand(path)
        if out:
            assert dist(out[-1],part[0])<.061,(out[-1],part[0])
            part=part[1:]
        out.extend(part)
    return out


def reverse(stops):
    return list(reversed(expand(stops)))


def main_links():
    """Connections across the survey grids and between independently built lots."""
    from east_orchards import HIGH,Z
    from east_sigma import Z as sigma
    from east_peristyle import Z as old
    from east_loggia import END,LAND,HIGH as west,LOW as east
    u,v,_=sea.world(0.,-52.)
    y=v-(u-8.)*sea.C/(-sea.S)
    return dict(
        ChalkeToCourt=[(43.521,64.091,-.355),(43.167,75.412,-.343),(39.961,79.309),
            (32.125,79.561),(29.221,90.133),(30.362,109.473,-.34),(33.183,111.617),
            (47.866,119.784,-.343),(47.813,127.848,-.271),(47.799,138.162,-.283),
            (47.811,145.723,-.295),(47.805,150.162,-.258),(47.833,157.622,-.343),
            (47.813,168.051),(47.793,174.179),(47.812,184.217),(47.814,189.422),
            (47.8,194.551),(33.087,194.611),(27.974,194.548),(27.763,203.191),
            (27.848,216.649),(27.882,228.771),(27.76,233.84)],
        KitchenLink=[(8.5,318.81,.20),(11.,316.91),(14.,316.91),(14.,311.52,.176),
                     (14.,287.),(14.,274.9),(16.,274.9)],
        DaphneToGrove=[(10.42,342.,-.76),(10.44,349.918),(10.44,368.29),
                       (-12.5,368.29),(-12.5,372.)],
        DaphneGate=[(10.42,342.,-.76),(10.44,349.918),(10.44,360.4),
                    *stairs((16.,360.4,-.76),(25.,360.4,old)),(37.,360.4),
                    (42.,364.273),(62.,364.273),(65.,360.4)],
        GardenTop=[(65.,355.5,old),(65.,360.4),(65.,375.75),(65.,390.463),(65.,395.)],
        WestMosaic=[(25.,410.,old),(33.601,410.),(34.6,400.),(41.934,400.),(41.934,393.516),
                    (41.934,390.378)],
        MosaicPool=[(41.934,390.378,old),(41.934,400.),(48.,400.),(51.392,396.353),
                    (58.548,395.),(65.,395.)],
        BrokenCourt=[(65.,395.,old),(72.816,395.),(73.894,406.),(72.6,411.893),
                     (69.44,414.283),(69.44,422.231),(77.79,422.931),(77.761,429.209),
                     (75.91,433.419),(76.,446.),*stairs((76.,446.,old),(76.,457.5,sigma))[1:]],
        ToSpouts=[(76.,457.5,sigma),(76.,459.513),(67.717,459.513),
                  (67.007,465.65),(66.966,474.687),(65.,477.691)],
        ThreeConches=[(65.,477.691,sigma),(56.43,477.691),(53.986,480.53),
                      (53.986,484.),(45.926,484.),(37.,484.)],
        FromSpouts=[(65.,477.691,sigma),(60.01,478.962),(58.311,484.),
                    (61.88,490.658),(66.277,491.206),(66.934,503.647),
                    (62.01,504.),(42.17,504.),(22.,504.)],
        SigmaToGold=[(22.,504.,sigma),(24.722,504.),(24.722,517.),(22.,517.),
                     (17.5,517.,-9.4),(8.,517.),(8.,525.)],
        GoldBack=[(0.,511.5,-9.4),(0.,517.),(8.,517.),(8.,525.)],
        LowerLink=[(22.,504.,sigma),(47.,504.),(58.487,504.),(58.487,512.994),
                   (80.,512.994),(80.,506.973),
                   (90.,506.973),(90.,511.5),*stairs((90.,511.5,sigma),(90.,525.,-13.5))[1:]],
        FountainWay=[(106.,468.,sigma),(92.,468.),(92.,487.),(92.,506.206),
                     (99.657,509.784),(99.657,514.),(106.,514.),
                     *stairs((106.,514.,sigma),(127.,514.,-15.))[1:]],
        StairToFruit=[(65.,395.,old),(72.816,395.),(73.9,405.),(83.75,405.),
                      (95.617,405.),*stairs((107.,405.,old),(132.,405.,Z))],
        MiddleGarden=[(132.,405.,Z),(148.,405.),(166.,405.),(166.,424.737),(166.,437.),
                      (166.,463.99),(166.,468.),(166.,473.,-15.)],
        FruitWalk=[(148.,405.,Z),(148.,422.),(148.,438.),(148.,449.),(148.,463.72),
                   (155.,464.),(132.,464.),*stairs((132.,464.,Z),(106.,468.,sigma))[1:]],
        GardenChannel=[(170.,349.,Z),(170.,364.),(168.593,374.579),(170.,376.9),(170.,386.1),
                       (174.61,386.1),(170.,386.1),(170.,392.921),(170.,398.13),
                       (166.,398.13),(166.,405.)],
        WaterGarden=[(170.,364.,Z),(185.343,364.),(196.,364.),(211.,364.),(216.,364.)],
        PrivateCanopy=[(170.,364.,Z),*stairs((155.,364.,Z),(141.,364.,HIGH)),
                       (125.775,364.),(125.775,369.38),(123.3,372.79)],
        EastPergola=[(166.,437.,Z),(189.2,437.),(208.683,437.),(216.,437.)],
        FruitPool=[(166.,437.,Z),(188.29,437.),(188.29,445.991),(188.29,437.),
                   (197.,437.),(197.,419.)],
        SilksToSea=[(8.,603.,west),(8.,615.58),(8.,625.687),
                    *stairs((8.,629.,west),(8.,646.,LAND)),(8.,662.),(8.,y),sea.world(0.,-52.,16.)],
        SilkMarket=[(8.,615.58,west),(34.,615.58),(47.,615.58),(50.,615.58,east),
                    (65.,615.58),(90.,615.58),(119.,615.58)],
        PharosToSea=[(90.,603.,east),(90.,615.58),(90.,625.319),
                     *stairs((90.,629.,east),(90.,646.,LAND)),(90.,652.53),
                     sea.world(81.233,-51.5,16.),sea.world(81.233,-42.,16.),sea.world(38.,-42.,16.),
                     sea.world(0.,-46.,16.),sea.world(0.,-52.,16.)],
        ReturnToLane=[(8.,y,LAND),(4.24,690.),(1.728,695.187),(-2.,698.19),(0.,708.27),
                      *stairs((-12.,708.27,LAND),(-38.,708.27,-22.546)),END],
        ReadingRoom=[(8.,y,LAND),(27.,y),(42.42,y),(58.44,674.382),(58.44,662.),(56.,662.)],
        MarbleStair=[sea.world(0.,v,h) for v,h in
                     ((-52.,16.),(-42.,16.),(-37.,13.5),(-35.,13.5),(-30.,11.),(-27.,11.),
                      (-25.2,11.),(-18.,7.8),(-16.2,7.8),(-9.,4.6),(-7.2,4.6),
                      (0.,1.4),(7.,1.4),(11.,1.4))],
        PalaceQuay=[sea.world(x,y,sea.QUAY) for x,y in
                    ((-96.,5.1),(-76.,5.1),(-55.,5.1),(-32.,5.1),(-11.7,5.1),
                     (-8.,7.),(0.,7.),(9.,7.),(13.101,5.1),(39.,5.1),(61.,5.1),(96.,5.1))],
        BoukoleonWest=[sea.world(x,y,sea.QUAY) for x,y in
                       ((-66.,5.1),(-66.,0.),(-66.,-8.),(-66.,-18.),(-66.,-24.81))],
    )


def wings():
    chart={}
    for name,i in (('West',-1.),('East',1.)):
        chart['Sea'+name]=[sea.world(i*x,y,h) for x,y,h in (
            (0.,-27.,11.),(13.,-27.,11.),(31.,-27.,11.),(54.,-27.,11.),(74.,-27.,11.),
            (95.,-27.,11.),(97.,-16.,11.),(102.,-16.,11.),(102.,-19.,11.),(102.,-30.,16.),
            (102.,-42.77,16.),(75.,-42.77,16.),(53.,-42.77,16.),(24.,-42.77,16.),
            (8.,-42.77,16.),(0.,-45.67,16.))]
    return chart



def southern_links():
    import east_watch as w
    chart=w.walks()
    for key in ('GardenWatch','ChurchStair','ShieldStair','SeaWatch'):
        pts=chart[key]
        path=[pts[0]]
        for a,b in zip(pts,pts[1:]):
            if abs(a[2]-b[2])>1.75:
                path.extend(stairs(a,b)[1:])
            else:path.append(b)
        chart[key]=path
    return chart


def joined(paths):
    """The game walk starts beside Hagia Sophia and ends on the landing."""
    from palace_routes import COURT
    a=paths
    court=expand(COURT)
    entry=meet(a['ChalkeToCourt'],court)
    garden=meet(a['DaphneToGrove'],a['GroveDaphnePeristyle'],a['WestMosaic'],a['MosaicPool'],
                a['BrokenCourt'],a['ToSpouts'],a['FromSpouts'],a['SigmaToGold'])
    descent=meet(a['GoldPublic'],reverse(a['GoldWest']),a['SilksToSea'],a['MarbleStair'])
    route=meet(entry,garden,descent)
    western=meet(reverse(a['MarbleStair']),reverse(a['PharosToSea']),reverse(a['GoldSouthern']),
                 a['GoldWest'],reverse(a['GoldPublic']),reverse(a['SigmaToGold']),
                 reverse(a['FromSpouts']),reverse(a['ToSpouts']),reverse(a['BrokenCourt']),
                 reverse(a['GardenTop'][1:]),reverse(a['DaphneGate']),reverse(entry))
    staff=meet(entry[:-4],a['KitchenLink'],a['KitchenStreet'],a['GardenTop'],a['StairToFruit'],
               a['MiddleGarden'],a['NeaNorth'][:2])
    reception=meet(a['MagnauraHall'],a['MagnauraStreets'],a['GardenChannel'],
                   a['MiddleGarden'][2:],a['NeaNorth'][:2],
                   [(166.,476.55,-15.),(195.79,476.55),(195.79,542.5),(157.,542.5)],
                   reverse(a['NeaSouth']),reverse(a['Shields']))
    home=meet(a['GoldEastern'],a['Shields'][:3],[(140.,571.,-15.),(136.,571.)],
              a['GardenWatch'][:-2],a['SeaWatch'],a['EastGardenWell'])
    return dict(FirstHillToSea=route,FromBoukoleon=western,KitchenDescent=staff,
                EasternProcession=reception,ToGardenWell=home)


def walks():
    import east_magnaura, east_kitchens, east_nea, east_households, east_grove, east_gold, east_slopes
    import east_enclosure, east_porphyra, east_seawall, east_ropeyard, east_hawsers, east_westhill
    import east_banquet
    paths={}
    for group,prefix in ((main_links(),''),(wings(),''),(southern_links(),''),
            (east_magnaura.walks(),''),(east_kitchens.walks(),''),(east_nea.walks(),''),
            (east_households.walks(),''),(east_slopes.walks(),''),
            (east_grove.walks(),'Grove'),(east_gold.WALKS,'Gold'),(east_enclosure.walks(),''),
            (east_porphyra.walks(),''),(east_seawall.walks(),''),(east_ropeyard.walks(),''),
            (east_hawsers.walks(),''),(east_westhill.walks(),''),(east_banquet.walks(),'')):
        for name,points in group.items():
            label=prefix+name[0].upper()+name[1:]
            assert label not in paths,label
            paths[label]=expand(points)
    paths['DaphneThreshold']=expand(DESCENT)
    links=joined(paths)
    assert not paths.keys() & links.keys()
    paths.update(links)
    return paths


def write():
    report={}
    for name,points in walks().items():
        report[name]=dict(count=len(points),metres=round(sum(dist(a,b) for a,b in zip(points,points[1:])),2))
        stops=[]
        for j,(x,y,z) in enumerate(points):
            tx,ty,_=points[j+1] if j+1<len(points) else points[j-1]
            yaw=degrees(atan2(ty-y,tx-x))
            # Keep the evidence folder lean. Stops prefixed with '_' still
            # test movement and camera settling, without emitting an image.
            capture=j in (0,len(points)-1) or j%23==0
            label=('View' if capture else '_Step')+('%03d'%j)
            pause=.721 if capture else .183
            # This is also the initial photograph of the city approach, with
            # both the dome and the Chalke entering the first streaming view.
            if name=='FirstHillToSea' and not j:
                pause=3.24
            stops.append(sw.stop(label,x,y,z,3.,yaw,pause,j==0,
                                 name in ('FromBoukoleon','GardenWatch','LampsLane')))
        sw.inspection(name,stops)
    # Each first point must be reached by the normal named game entry.
    # Keep it independent from the placing controls used in the long walks.
    for entry,point,pitch,yaw,walk in (
        ('Gardens',(148.,405.,-13.6),3.,78.,(148.,411.)),
        ('Tribunal',(-46.,231.3,-.343),4.,90.,(-46.,241.50)),
        ('Boukoleon',sea.world(0.,11.,sea.QUAY),9.,-122.5,sea.world(0.,7.)[:2]),
        ('Daphne',(9.76,342.,-.76),4.,180.,(-2.,342.))
    ):
        sw.inspection(entry+'Entry',[sw.stop('Arrival',*point,pitch,yaw,1.48),
                                     sw.stop('OnFoot',*walk,point[2],pitch,yaw,1.17,False)])
    return report
