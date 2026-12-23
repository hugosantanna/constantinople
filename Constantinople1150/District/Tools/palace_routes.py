"""Native walk inspections. Entries are points on the floor, not camera poses.

There is one initial placement per walk and no repositioning in transit.
Every route also works as an input to palace_check's pre-import collision
test. Check the loaded game for crowds, grilles, light and tone feedback.
"""
from math import atan2, degrees
import stonework as sw

COURT=[
    (27.76,233.84,-.343),(27.76,241.54,-.343),(22.29,241.54,-.343),(18.,241.54),
    (8.35,241.54),(8.35,231.30),(-2.51,231.3),(-10.38,231.3),(-30,231.3),
    (-46.,231.3),(-46,249.48),(-46,251.,.20),(-46,256.24),(-31,256.24),
    (-31,270),(-31,286),(-31,300),(-31,309.11),(-31,318.81),(-10.5,318.81),
    (8.5,318.81),(8.5,322.5),(8.5,325.,-.76),(10.42,328.58),(10.42,342.)
]
OFFICES=[
    (-99,222.,-.64),(-95.3,222.,-.64),(-93.389,222.,-.34),(-81.7,222.),
    (-81.7,212.15),(-62.5,212.15),(-42.5,212.15),(-22.5,212.15),
    # Clear the bench ends, then turn squarely between the two outer piers.
    (-17.5,212.15),(-17.5,216.6),(-30.,216.6),(-40.,222.),(-40.,231.31),(-73.,231.31),
    (-73.,249.48),(-73.,251.,.20),(-73.,256.39),(-82.53,256.39),(-91.203,256.39)
]
BANQUET=[
    (-91.185,256.48,.20),(-91.185,269.1),(-91.185,282.3),(-91.185,309.41),(-91.185,329.5),
    (-89.61,329.5),(-91.18,329.5),(-91.18,357),(-74.,357.),(-60.,357.),(-50.,357.),
    (-50.,368.29),(-43.,368.29),(-40.42,368.29,-.76),(-19.382,368.29),
    (10.44,368.29),(10.44,349.918),(10.44,342.)
]
HALL=[
    (10.42,342,-.76),(3,342),(-4,342),(-4,335),(-11,335),(-11,329),
    (-20,329),(-20,332.401),(-22.278,332.401),(-22.278,337),(-25.137,337),
    (-35.5,337.24),(-35.5,341),(-37.45,341),(-33,341),(-30.5,341),
    (-30.5,347.213),(-25.135,347.),(-20,347.),(-25.135,347.),(-20.,347.),
    (-6.51,347.),(-2.007,347.),
    (-2.007,342.),(3.,342.),(10.42,342.)
]
GALLERY=[
    (3.,342.,-.76),(-2.,342.),(-2.,349.91),(-4.,349.91),(-14.8,349.91,4.046),
    (-18.34,349.91),(-18.34,343.94),(-18.62,341.672),(-18.34,343.94),(-14.,343.94),
    (-5.121,343.94),(-18.34,343.94),(-18.34,349.91),(-14.8,349.91),
    (-3.75,349.91,-.76),(-2.,349.91),(-2.,352.9)
]
DESCENT=[
    (9.76,342.,-.76),(-2.,342.),(-2.,352.9),(-3.62,352.9),
    (-4.,352.9,-.76),(-11.53,352.9,-5.08),(-12.87,352.9,-5.08),(-20.4,352.9,-9.4),
    (-21.417,352.9,-9.4),(-24,352.9),(-28.,352.9),(-28.,343.448)
]
VAULTS=DESCENT+[
    (-28,338.08),(-28,332),(-35,332),(-39.70,332),(-39.70,323),(-35,323),
    (-35,318),(-35,314.509),(-35,323),(-46.94,323),(-52,323),(-52,324.77),
    (-52,325.6,-9.4),(-52,333.13,-4.6),(-52,334.47,-4.6),(-52,342,.2),
    (-52,342.56,.20),(-52,345.221),(-50,345.221),(-50,357.)
]
STORES=[
    (-28.,352.9,-9.4),(-28.,346.),(-44.79,346.),(-45.,351.668),(-45.,361.98),
    (-55.58,361.98),(-57.5,362.449),(-57.5,355.319),(-57.5,348.),(-52.5,348.),
    (-57.5,348.),(-60.,346.875),(-65.231,347.),(-75,347.),(-75,338.),(-63.22,338.),
    (-60.,338.),(-60.,332.),(-58.80,331.),(-58.80,324.06),(-58.80,318.),
    (-69.,318.),(-57.,318.),(-55.,315.77),(-52.,318.),(-52.,323.)
]


def sanctuary():
    from palace_depths import DEEP, UPPER, EAST, WEST, FLIGHT, LANDING, RISE

    def rise(start,west):
        x,y,_=start
        result=[(x,y,DEEP)]
        for i in range(3):
            run=(i+1)*FLIGHT+i*LANDING
            z=DEEP+(i+1)*RISE/3
            for d in ([run,run+LANDING] if i<2 else [run]):
                result.append((x-d if west else x,y if west else y+d,z))
        return result

    fracture=[(-28.,332.,UPPER),(-20.003,332.),(-12.12,332.),(-4.,332.),
              (3.21,332.),(10.,331.05),(22.86,331.03),(29.74,332.)]
    lower=[(29.74,308.931),(24.55,308.931),(23.,309.414),
           (21.,309.414),(19.78,311.),(19.78,312.68),(18.553,312.58),
           (18.553,315.33),(19.46,317.),(21.71,317.22),
           (19.47,317.),(14.37,317.),(9.87,317.),(8.54,317.),
           (8.54,314.),(8.54,311.),(5.653,311.),(3.158,311.),(3.158,314.),
           (1.34,314.),(-.834,314.)]
    # Two independent approaches end at the closed grille. ApolloAnswer
    # plays the three bowls in sequence and walks through the opening.
    court=fracture+list(reversed(rise(EAST,False)))+lower
    return_stair=[(-30.96,314.,UPPER),(-27.,314.)]+list(reversed(rise(WEST,True)))+[(-3.67,314.)]
    return court,return_stair


def expand(stations):
    full=[]
    for point in stations:
        if len(point)>2:z=point[2]
        full.append((*point[:2],z))
    return full


REPLIES={
    (23.,309.414):((22.97,309.414),30.6,105.2),
    (19.78,312.68):((19.75,312.68),31.9,7.7),
    (21.71,317.22):((21.68,317.22),44.,-53.2),
}


def charts():
    deep,west=sanctuary()
    # Keep the view on each bowl while striking. Lift the view to its answering
    # flame afterwards, then retrace the open grille before climbing out.
    answer=[]
    for x,y,z in expand(deep):
        answer.append((x,y,z))
        if (x,y) in REPLIES:
            answer.append((*REPLIES[x,y][0],z))
    westward=list(reversed(expand(west)))
    entry=westward[0]
    answer.extend([entry,(-.84,314.,entry[2])])
    answer.extend(westward)
    return dict(TribunalWalk=COURT,TribunalDusk=COURT,TribunalOffices=OFFICES,
                BanquetLane=BANQUET,DaphneCircuit=HALL,DaphneDusk=HALL,
                DaphneGallery=GALLERY,DaphneVaults=VAULTS,DaphneStores=STORES,
                ApolloCourt=deep,ApolloReturn=west,ApolloAnswer=answer)


def write():
    counts={}
    for name,points in charts().items():
        stops=[]
        path=expand(points)
        for j,(x,y,z) in enumerate(path):
            tx,ty,_=path[j+1] if j+1<len(path) else path[j-1]
            yaw=degrees(atan2(ty-y,tx-x))
            label='Step%02d'%j
            pause=.53
            pitch=2.
            if name in ('DaphneCircuit','DaphneDusk') and j==13:
                label='SealRaised'
                yaw,pitch,pause=21.,-6.,2.9
            if name in ('DaphneCircuit','DaphneDusk','ApolloAnswer') and j==0:
                label='GatesClosed'
            if name in ('ApolloCourt','ApolloAnswer'):
                if (x,y)==(10.,331.05):yaw,pitch,pause=-90.,-19.,3.10
                if (x,y)==(22.86,331.03):
                    label='Overlook'
                    yaw,pitch,pause=-97.,-25.,3.32
                if (x,y) in ((23.,309.414),(19.78,312.68),(21.71,317.22)):
                    yaw,pitch,pause=(0. if y>315. else 90.),-21.,2.7
                if (x,y)==(8.54,314.):yaw,pitch,pause=180.,11.,2.8
                if (x,y)==(-.834,314.):yaw,pitch,pause=180.,3.,2.2
                if name=='ApolloAnswer':
                    strike={(23.,309.414):'Low',(19.78,312.68):'Mid',(21.71,317.22):'High'}
                    if (x,y) in strike:label='Strike'+strike[x,y]
                    for view,up,heading in REPLIES.values():
                        if (x,y)==view:pitch,yaw,pause=up,heading,1.7
                    if (x,y)==(-.834,314.):label='GateRaised'
                    if j==len(path)-1:label='WestLanding'
            if name=='ApolloReturn' and j==len(path)-1:yaw,pitch,pause=0.,3.,1.64
            stops.append(sw.stop(label,x,y,z,pitch,yaw,pause,j==0,name.endswith('Dusk')))
        sw.inspection(name,stops)
        counts[name]=len(stops)
    return counts
