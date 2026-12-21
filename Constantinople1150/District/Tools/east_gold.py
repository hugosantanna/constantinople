"""Chrysotriklinos, Tripeton, Pharos and their two garden terraces.

Entry point for the First Hill campaign. Register the shared palace and
Marmara surfaces upstream. Coordinates, paths and cameras are in world
metres. Historical scope and interpretation in Docs/EastGold.md.
"""
import stonework as sw
from east_gold_hall import build_hall, EAST, PIN as HALL
from east_gold_chapel import build_chapel, PIN as PHAROS
from east_gold_gardens import build_gardens, UP, MID, LOW, SOUTH

GATES=((8.,525.,UP),(8.,603.,SOUTH),(90.,525.,LOW),(90.,603.,LOW),(119.,571.,LOW))


def location(pin,x,y,z=0.,yaw=EAST):
    u,v=sw.rot(x,y,yaw)
    return (round(pin[0]+u,4),round(pin[1]+v,4),round(pin[2]+z,4))


def hall(x,y,z=0.):
    return location(HALL,x,y,z)


def chapel(x,y,z=0.):
    return location(PHAROS,x,y,z)


def bay(index,depth,t=0.,z=0.):
    return location(HALL,t,depth,z,EAST-90+45*index)


CLOCK=bay(4,18.772,4.29)
THRONE=bay(0,14.55)
BASINS=((44.97,558.779,MID),(73.391,554.876,LOW),(98.218,588.09,LOW),
        location(PHAROS,-16.379,-2.86))


def stair(y):
    return ((37.,y,UP),(43.,y,MID),(47.,y,MID),(53.,y,LOW))


# A connected graph with two alternative links across the garden levels.
# NPC ground routes can use subsets, including the level cloister stretches.
WALKS={
    'public':(GATES[0],(8.,528.449,UP),bay(7,24.518),bay(7,20.47),
              bay(7,14.19),bay(7,8.),HALL),
    'west':(GATES[1],(8.,594.,SOUTH),(8.,582.,UP),(8.,578.47,UP),
            (-3.14,578.47,UP),bay(4,26.63),bay(4,22.),bay(4,17.),bay(4,10.),HALL),
    'steward':(bay(4,26.63),(-18.19,567.734,UP),(-18.196,550.043,UP),
               bay(5,24.17),bay(5,15.74),bay(5,9.12),HALL),
    'terrace':(HALL,bay(0,8.,-1.29),bay(0,11.717,-2.365),
               bay(0,17.728,-2.414),bay(0,20.367,-2.427),
               (31.722,543.,UP),*stair(543.),(60.,543.,LOW)),
    'parallel':((8.,578.47,UP),(32.55,578.31,UP),*stair(578.),(60.,578.,LOW)),
    'pharos':((60.,543.,LOW),(60.,578.,LOW),(66.83,586.338,LOW),
              chapel(-23.62,0.),chapel(-16.627,0.),chapel(-10.1,0.),
              chapel(-6.83,0.),chapel(-3.163,0.),PHAROS,chapel(2.328,0.)),
    'northern':((60.,543.,LOW),(90.,543.,LOW),GATES[2]),
    'eastern':((90.,543.,LOW),(108.,543.,LOW),(108.,571.,LOW),GATES[4]),
    'southern':(GATES[1],(8.,598.512,SOUTH),(47.,598.512,SOUTH),
                (50.,598.512,LOW),(66.83,598.512,LOW),(90.,598.512,LOW),GATES[3]),
    'peribolos':((66.83,586.338,LOW),(66.83,598.512,LOW),(90.,598.512,LOW),
                 (108.,598.512,LOW),(108.,571.,LOW)),
    'clock':(bay(4,22.),bay(4,20.733,2.526),bay(4,20.424,4.152)),
    'northwalk':((-18.196,550.043,UP),(-18.266,529.216,UP),(8.,528.449,UP)),
}

# These are placement suggestions for the campaign's existing population
# system. The geometry module does not create duplicate or unbound people.
RESIDENTS={
    'keeper':(bay(5,13.717,1.835),bay(5,15.272,.91),bay(5,19.174,.39)),
    'steward':(bay(6,12.179,1.806),bay(6,13.457,.65),bay(6,15.214,-.79)),
    'usher':(bay(4,20.506,-3.333),bay(4,21.591,-1.049),bay(4,17.47,-1.261)),
    'clockAttendant':(bay(4,20.176,4.47),bay(4,21.458,3.24),bay(4,21.361,.098)),
    'guard':(bay(7,23.504,-1.863),bay(7,24.236,-.982),bay(7,24.343,1.576)),
    'gardeners':((60.471,551.241,LOW),(64.182,550.856,LOW),(71.328,550.454,LOW)),
    'sacristan':(chapel(-4.273,4.344),chapel(-4.297,1.917),chapel(-3.532,.326)),
    'attendant':(chapel(-16.536,1.498),chapel(-14.263,.386),chapel(-11.801,-1.218)),
}

# Eye, aim, horizontal field of view. Every eye is over walkable ground.
CAMERAS={
    'ThroneHall':(hall(-10.636,.34,1.69),hall(7.,0,3.312),85),
    'Crown':(hall(-5.34,-.72,1.66),hall(1.,.36,11.672),98),
    'Throne':(hall(7.805,1.089,1.75),hall(14.686,0,3.25),77),
    'Tripeton':(hall(-26.,-.467,1.7),hall(-19.,0,2.54),78),
    'Timekeeper':(bay(4,22.878,3.904,1.705),bay(4,18.702,4.289,1.901),81),
    'Roses':(bay(6,13.198,-1.539,1.744),bay(6,13.428,3.431,2.381),64),
    'Terrace':((36.357,543.212,UP+1.664),bay(0,16.381,1.142,4.684),75),
    'Reservoir':((60.412,553.671,LOW+1.66),(72.126,555.844,LOW+1.66),73),
    'Atrium':(chapel(-25.27,.385,1.694),chapel(-7.641,.268,3.377),75),
    'Chapel':(chapel(-5.876,-.576,1.704),chapel(5.,0,2.538),85),
    'Shrine':(chapel(-2.3,.394,1.701),chapel(7.86,0,2.575),63),
    'Pharos':(chapel(-4.952,4.77,1.69),chapel(2.83,-1.42,2.578),86),
    'Apse':((108.337,561.942,LOW+1.662),chapel(1.181,0,4.96),79),
}


def build(world):
    before=set(sw.mesh_records)
    start,lighting=len(sw.chunks),len(sw.lights)
    build_gardens()
    build_hall()
    build_chapel()
    models=[v for k,v in sw.mesh_records.items() if k not in before]
    used={k for m in models for k in m['materials']}
    unknown=used-set(world['materials'])
    if unknown:raise ValueError('Missing First Hill surfaces '+str(sorted(unknown)))
    return dict(centres=[HALL,PHAROS],yaw=EAST,clock=CLOCK,throne=THRONE,
                basins=BASINS,gates=GATES,width=6.,walks=WALKS,
                residents=RESIDENTS,cameras=CAMERAS,
                placements=len(sw.chunks)-start,lights=len(sw.lights)-lighting,
                triangles=sum(m['triangles'] for m in models))
