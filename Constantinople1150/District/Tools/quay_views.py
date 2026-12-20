"""Repeatable street-height comparisons for the Mangana ascent."""
import stonework as sw
from quay_plan import HIGH, LOW, LOTS, STAIR, PORTAL, REAR, COURT, MARKET, HALL
from quay_life import stairs_out

# World coordinates in metres. Keep the seaward sightline and all thresholds.
OUTLOOK=(
    ('FromTheGate',419.88,-397.77,-30.98,2.,163.,83.),
    ('FirstCorner',405.05,-393.21,-30.98,5.,147.,78.),
    ('LowerClimb',396.13,-388.82,-30.98,9.,142.,83.),
    ('OnTheSlope',384.44,-380.52,-29.42,8.,142.,87.),
    ('DownToSea',372.02,-371.42,-27.38,-6.,-35.,81.),
    ('Crossing',367.07,-370.11,-27.23,5.,173.,83.),
    ('UpperClimb',358.17,-369.94,-27.23,10.,164.,81.),
    ('BetweenDoors',340.21,-365.22,-24.95,8.,165.,85.),
    ('ToThePier',325.06,-360.83,-22.77,-6.,-16.8,79.))


def walks():
    """Continuous traversals, including both branches into the cloth yard."""
    def route(street,rows):
        return [(tag,*street.pt(*point)) for tag,*point in rows]
    down=stairs_out()
    return {
        'YardWalk':route(HIGH,[
            ('Pots',8.8,-1.67),('Door',PORTAL+.451,-3.68),
            ('Arch',PORTAL+.246,-4.97,LOTS['Arch'].z-.031),('Pass',PORTAL+.451,-REAR,COURT),
            ('Basket',12.49,-13.31,COURT),('Blue',16.12,-13.51,COURT),
            ('Dye',19.08,-13.86,COURT),('Jars',STAIR,-13.66,COURT),
            ('Foot',*down[3]),('Ledge',*down[2]),('Steps',*down[1]),
            ('Sill',*down[0]),('Drain',STAIR,-4.71),('Alley',STAIR,-2.177),('Spices',26.472,-2.39)]),
        'LoftWalk':route(HIGH,[
            ('Cross',STAIR,1.61),('Step',STAIR,-4.401),
            ('Base',*down[0]),('Riser',*down[1]),('Upper',*down[2]),
            ('Landing',24.401,-12.69,COURT),('Turn',24.704,-16.032,COURT),
            ('Lower',23.564,-16.032,COURT+.075),('Floor',17.384,-16.032,COURT+2.754),
            ('Gallery',15.317,-16.075,COURT+2.754)]),
        'MarketWalk':route(LOW,[
            ('Cord',19.01,1.977),('Street',11.345,2.413),
            ('Lip',11.345,4.43),('Origin',11.345,4.575,LOW.top(11.345,4.55)+.103),
            ('Landing',11.345,5.235,LOW.top(11.345,4.55)+.103),
            ('Short',11.345,7.91,MARKET),('Alley',11.345,10.24,MARKET),
            ('Court',11.371,12.612,MARKET),('Salt',7.914,13.319,MARKET),
            ('House',2.642,14.22,MARKET),('Freight',.594,13.315,MARKET)]),
        'WinderWalk':route(HIGH,[
            ('Post',27.22,2.897),('Trough',24.653,6.77),
            ('Bottom',24.653,9.412,HIGH.top(24.653,9.413)+.082),
            ('Above',24.653,12.949,HALL),('Patrol',24.575,13.936,HALL),
            ('Opening',22.884,13.56,HALL),('Shelf',21.778,11.841,HALL),
            ('Shutters',17.817,11.935,HALL),('Hanks',15.681,12.147,HALL)])}


def views():
    for label,road,u,v,z,pitch,yaw,fov in (
            ('TheCooper',LOW,17.142,-1.482,None,1.,-66.,72.),
            ('Rope',LOW,21.17,.185,None,7.,83.,78.),
            ('SaltStair',LOW,10.417,-.46,None,6.,82.,82.),
            ('Ledger',LOW,6.36,12.342,MARKET,5.,25.,80.),
            ('Market',LOW,17.347,13.761,MARKET,5.,173.,83.),
            ('TheCatch',LOW,3.01,.148,None,3.,107.,76.),
            ('SpiceShop',HIGH,28.885,.122,None,3.,-106.,72.),
            ('CrossingWater',HIGH,25.69,6.214,None,3.,173.,86.),
            ('Lintel',HIGH,10.384,2.774,None,7.,-69.,78.),
            ('Gateway',HIGH,PORTAL,-6.438,LOTS['Arch'].z+.089,3.,-68.,78.),
            ('DyeYard',HIGH,12.568,-12.606,COURT,7.,-10.,84.),
            ('Above',HIGH,15.54,-16.138,COURT+2.754,-31.,41.,81.),
            ('Wools',HIGH,21.843,11.273,HALL,5.,155.,78.),
            ('Loom',HIGH,18.089,-6.178,LOTS['Loom'].z,0.,-91.,83.)):
        yield (label,*road.pt(u,v,z),pitch,road.yaw+yaw,fov)


def review():
    from campaign_walk import walk
    for name,points in walks().items():
        walk(name,points,night=(name=='WinderWalk'))
    shops=list(views())
    # Fixed 30 Hz takes for the offscreen camera, with the live crowd and
    # the engine's local stereo mix. Keep the original quay film separate.
    tape={row[0]:row[1:] for row in (*OUTLOOK,*shops)}
    *shop,lens=tape['SpiceShop']
    sw.inspection('ShoreHours',[sw.stop(key,*shop,6.1,True,night)+[lens]
                  for key,night in [('Open',False),('Closed',True),('Reopened',False)]])
    takes=[]
    for key,duration,evening in (
            ('LowerClimb',3.9,False),('TheCooper',4.8,False),
            ('Ledger',4.1,False),('BetweenDoors',4.7,False),
            ('DyeYard',4.7,False),('Wools',3.6,False),('Lintel',4.1,True)):
        *camera,lens=tape[key]
        takes.append(sw.stop(key,*camera,duration,True,evening)+[lens])
    sw.inspection('StreetFilm',takes)
    for name,rows,night in [('ShoreStreet',OUTLOOK,False),('ShoreDusk',OUTLOOK[1::2],True),
                            ('ShopViews',shops,False),('ShopDusk',shops[1::2],True)]:
        sw.inspection(name,[sw.stop(label,x,y,z,pitch,yaw,2.8,True,night)+[fov]
                            for label,x,y,z,pitch,yaw,fov in rows])
