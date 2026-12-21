"""The Porphyra, interpreted on the Boukoleon approach terrace.

Pass the green marble wind rose to reach the landward door. All external
coordinates use district metres. See Docs/EastPorphyra.md for attribution.
"""
import stonework as sw
import marmara_site as shore
from east_porphyra_stone import decorate
from east_porphyra_silks import furniture
from east_porphyra_household import household
from east_porphyra_fabric import (X,Y,LAND,UP,STAIR,FOOT,TURN,ENTRY,ANGLE,APEX,place,structure)

BASE=(X,Y,LAND)
FLOOR=place(0.,0.,UP)
DOOR=place(ENTRY,-5.42)
RESIDENTS={
    'threshold':(place(1.133,-6.802),place(-.473,-6.861),place(-2.979,-6.775)),
    'linenKeeper':(place(-2.892,1.427),place(-1.416,1.547),place(.361,1.943))
}


def upper(x,y):
    return place(x,y,UP)


def walks():
    """Join the existing wind rose and both levels of the pavilion."""
    u,v,_=shore.world(0.,-52.)
    rose=(8.,v-(u-8.)*shore.C/(-shore.S),LAND)
    lobby=place(ENTRY,-1.084)
    landing=upper(ENTRY,-STAIR)
    centre=upper(.320,1.413)
    return {
        'PorphyraApproach':(rose,(16.047,677.93,LAND),(20.633,681.509,LAND),
                             (26.952,684.218,LAND),place(ENTRY,-8.857),
                             place(ENTRY,-6.271),DOOR,place(ENTRY,-3.88),lobby),
        'PorphyraStair':(lobby,place(FOOT,-1.084),place(TURN,-1.084,UP*.5),
                         place(-3.791,-1.084,UP*.5),place(-3.791,-STAIR,UP*.5),
                         place(TURN,-STAIR,UP*.5),upper(FOOT,-STAIR),landing),
        'PorphyraRooms':(landing,upper(ENTRY,-2.229),upper(ENTRY,-1.089),
                         upper(2.456,.162),centre,upper(0.,3.202),upper(.036,4.023)),
        'PorphyraBySea':(upper(-2.681,3.179),upper(0.,3.202),upper(2.637,3.219)),
        'PorphyraService':(lobby,place(ENTRY,.039),place(ENTRY,1.194),
                           place(1.226,1.617),place(-.898,1.746),place(-2.444,1.661))
    }


def shot(eye,aim,fov):
    return (place(*eye),place(*aim),fov)


CAMERAS={
    'OuterCourt':shot((-3.937,-17.161,1.688),(-.44,-3.3,6.009),84),
    'Threshold':shot((ENTRY,-8.527,1.679),(ENTRY,-5.174,1.917),81),
    'Landing':shot((-3.792,-3.555,UP*.5+1.663),(1.621,-3.514,UP+.839),75),
    'Door':shot((ENTRY,-3.452,UP+1.681),(2.778,-.327,UP+1.572),79),
    'Bedchamber':shot((3.017,-.992,UP+1.685),(-1.827,1.357,UP+1.773),91),
    'Sea':shot((.106,2.358,UP+1.697),(.287,22.3,UP+.627),73),
    'Horizon':shot((.109,4.093,UP+1.686),(.925,47.,UP-.399),69),
    'Cradle':shot((-.156,.686,UP+1.667),(-2.771,-.562,UP+.941),67),
    'Drapery':shot((.442,3.115,UP+1.675),(-2.845,-.492,UP+1.636),81),
    'Star':shot((1.175,2.946,UP+1.682),(.029,1.231,UP+.019),81),
    'Ceiling':shot((.327,1.512,UP+1.681),(.106,.419,UP+5.423),94),
    'Service':shot((2.061,1.763,1.678),(-2.803,2.751,1.258),88)
}


def build(world):
    old=set(sw.mesh_records)
    start,lamps=len(sw.chunks),len(sw.lights)
    structure()
    decorate()
    furniture()
    household()
    meshes={k:v for k,v in sw.mesh_records.items() if k not in old}
    missing={m for v in meshes.values() for m in v['materials']}-set(world['materials'])
    if missing:raise ValueError('Porphyra is missing '+str(sorted(missing)))
    return dict(base=BASE,floor=FLOOR,door=DOOR,orientation=ANGLE,
                apex=place(0.,0.,APEX),walks=walks(),residents=RESIDENTS,
                cameras=CAMERAS,models=len(meshes),placements=len(sw.chunks)-start,
                triangles=sum(v['triangles'] for v in meshes.values()),
                lamps=len(sw.lights)-lamps)
