"""Western palace grove. Surface work only, in the First Hill overlay.

The existing district relief supplies the western walks and tree roots.
See Docs/EastGrove.md for the historical limits and inspection route.
"""
import stonework as sw
from palace_mason import pair
from east_grove_site import (
    GATES,DAPHNE,ARCADE,BOWER,PERISTYLE,FIG,SHADE,LOWER,SIGMA,POOL,
    ground,foundations,flight_points)
from east_grove_trails import pathways,trail_walks
from east_grove_botany import woodland,roadside
from east_grove_canopy import windbreak
from east_grove_arcade import gallery
from east_grove_spring import build_spring, CENTRE
from east_grove_courts import build_courts

# Suggestions for the population pass. No characters or schedules emitted.
RESIDENTS={
    'vineTender':((-16.238,406.472,BOWER),(-14.32,407.817,BOWER),(-10.87,408.121,BOWER)),
    'mason':((-48.731,415.784,ARCADE),(-47.668,413.191,ARCADE),(-45.778,411.037,ARCADE)),
    'porter':((-64.673,406.931,ARCADE),(-64.103,408.271,ARCADE),(-66.673,409.87,ARCADE)),
    'figPicker':((-59.638,463.871,POOL),(-56.925,464.212,POOL),(-55.615,462.795,POOL)),
    'waterBearer':((-55.131,460.706,POOL),(-57.13,459.977,POOL),(-60.18,459.367,POOL)),
    'gardener':((-18.054,442.411,FIG),(-16.226,441.891,FIG),(-14.921,439.638,FIG)),
    'gateKeeper':((13.281,412.24,PERISTYLE),(15.612,412.41,PERISTYLE),(20.007,410.983,PERISTYLE)),
    'westGuard':((18.389,502.025,SIGMA),(14.356,502.61,SIGMA),(10.226,504.52,SIGMA))
}

CAMERAS={
    'Threshold':((-12.493,373.186,DAPHNE+1.68),(-13.023,398.36,BOWER+.94),73),
    'Vines':((-12.674,395.55,BOWER+1.676),(-12.873,404.752,BOWER+2.032),75),
    'GardenArcade':((-36.281,409.945,-.197),(-59.24,409.07,1.149),73),
    'InShade':((-61.624,410.167,ARCADE+1.682),(-41.561,409.87,.686),76),
    'Sledge':((-51.117,416.074,ARCADE+1.691),(-46.313,417.353,ARCADE+.749),71),
    'FigWalk':((-13.031,437.092,FIG+1.667),(-17.761,443.981,FIG+1.017),76),
    'Underpass':((-6.319,471.039,SHADE+1.681),(12.226,471.462,LOWER+1.371),81),
    'SpringCourt':((-58.658,462.112,POOL+1.65),(-61.377,454.491,POOL+1.979),75),
    'BronzeBird':((-59.435,456.842,POOL+1.684),(-61.566,454.148,POOL+1.773),59),
    'OldSeat':((-53.529,460.59,POOL+1.678),(-62.306,455.781,POOL+2.005),76),
    'Picker':((-57.847,463.839,POOL+1.692),(-57.78,466.237,POOL+.659),54),
    'WoodWalk':((-73.435,436.668,ground(-73.435,436.668)+1.681),
                (-59.722,433.674,-1.832),76),
    'CypressBend':((-82.005,396.422,ground(-82.005,396.422)+1.663),
                   (-85.405,403.163,.221),74),
    'Trough':((19.633,485.49,ground(19.633,485.49)+1.657),
              (20.144,481.61,ground(20.144,481.61)+.619),73),
    'LowerElbow':((8.754,503.238,SIGMA+1.691),(21.243,503.873,SIGMA+1.612),75)
}


def walks():
    """Connected centre lines in district metres, including free return trails."""
    stair=flight_points
    top=(-12.49,377.,DAPHNE)
    bower=(-13.,409.5,BOWER)
    orchard=(-13.,440.,FIG)
    shade=(-13.,470.,SHADE)
    west=(-54.,409.5,ARCADE)
    water=(-52.,462.,POOL)
    low=(9.,495.,SIGMA)
    walks={
        'DaphnePeristyle':(GATES[0],top,*stair('descent'),(-12.718,401.,BOWER),
                            bower,*stair('mosaics'),(10.,410.,PERISTYLE),
                            (17.,410.,PERISTYLE),GATES[1]),
        'DaphneSigma':(bower,*stair('figStair'),orchard,*stair('slope'),shade,
                       *stair('crossing'),(9.,471.,LOWER),*stair('lowerStair'),
                       low,(9.,504.,SIGMA),GATES[2]),
        'south':(low,(0.,495.,SIGMA),*stair('steps'),GATES[3]),
        'arcade':(bower,*reversed(stair('salvage')),west,(-60.,409.5,ARCADE),*stair('verge')),
        'upperWest':(top,*stair('daphneWest')),
        'upperEast':(top,*stair('daphneEast')),
        'northSlope':((17.,410.,PERISTYLE),*stair('northbank')),
        'southSlope':((10.,410.,PERISTYLE),*stair('southbank')),
        'oldWood':(west,*stair('upperwood')),
        'downToWater':((-60.,409.5,ARCADE),*stair('lowerwood')),
        'oldTree':(orchard,*stair('figWest')),
        'eastFall':(orchard,*stair('figEast')),
        'oldSpring':(*reversed(stair('springWest')),water,*stair('springEast')),
        'aroundSpring':(*reversed(stair('springNorth')),water,(-53.,465.,POOL),*stair('springSouth')),
        'waterReturn':(shade,*stair('shadeWest')),
        'lowFall':((9.,471.,LOWER),(13.,471.,LOWER),*stair('lowerReturn')),
        'watering':((13.,471.,LOWER),(13.437,477.507,LOWER),(16.346,477.854,LOWER),
                     *stair('lowPocket')),
        'backUp':((0.,495.,SIGMA),*stair('trough'))
    }
    walks.update(trail_walks())
    return walks


def build(world):
    """The grove consumes shared finishes, without changing the ground mesh."""
    before=set(sw.mesh_records)
    start,lamps=len(sw.chunks),len(sw.lights)
    foundations()
    with pair('WesternSlope') as (p,q):
        pathways(p)
        occupied=woodland(p,q)
        windbreak(p,q,occupied)
        roadside(p)
    with pair('WestGardenArcade') as (p,q):
        gallery(p,q)
    build_spring()
    build_courts()
    models={k:v for k,v in sw.mesh_records.items() if k not in before}
    unknown={m for d in models.values() for m in d['materials']}-set(world['materials'])
    if unknown:raise ValueError('Missing western garden surfaces '+str(sorted(unknown)))
    return dict(gates=GATES,walks=walks(),residents=RESIDENTS,cameras=CAMERAS,
                verge=(-99.,430.,ground(-99.,430.)),spring=CENTRE,
                triangles=sum(m['triangles'] for m in models.values()),
                models=len(models),placements=len(sw.chunks)-start,
                lamps=len(sw.lights)-lamps)
