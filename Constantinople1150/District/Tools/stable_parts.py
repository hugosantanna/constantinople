"""The three architectural masters. Keep door movement separate from the shell."""
from dataclasses import dataclass
import numpy as np

import stonework as sw
from atelier_mesh import Finish, Master
from stable_sites import PALACE, PLOTS

ARCHIVE=sw.SHARED/'Stables'
PIN=(15.317,.425,0.)
LATCH='TackLatch'


@dataclass(frozen=True)
class Patina:
    map: str
    metres: tuple
    pigment: tuple
    rough: float
    metal: float = 0.
    cross: bool = False
    exposed: bool = False


# Albedo already carries the painter's palette. Compensate for each tile's
# linear diffuse level to preserve variation across ashlar, tiles and clothes.
# Grain in both architecture masters runs along U. The cut timber maps run
# along V, so turn their UVs. These are local materials, never global edits.
TREATMENTS={
    'Lime':Patina('Limestone',(1.47,1.47),(1.63,1.86,2.44),1.13,exposed=True),
    'Paver':Patina('SaltGrey',(1.41,1.41),(2.62,2.84,3.21),1.16,exposed=True),
    'Fired':Patina('SaltGrey',(.69,.69),(2.77,3.03,3.55),1.17,exposed=True),
    'Cover':Patina('Pottery',(.84,.84),(2.,7.08,16.2),1.11,exposed=True),
    'Beam':Patina('FH_Cypress',(.83,2.76),(9.3,11.37,15.64),1.03,cross=True),
    'Rail':Patina('FH_WaterOak',(.64,2.42),(5.06,8.71,17.09),.97,cross=True),
    'Hemp':Patina('Hawser01',(.317,.317),(2.69,4.26,8.48),1.01),
    'Brass':Patina('Bronze',(.44,.44),(3.72,7.24,18.07),.86,1.),
    'Iron':Patina('Iron',(.42,.42),(11.84,14.89,20.26),1.,1.),
    'Wool':Patina('FG_Serge',(.718,.718),(1.61,2.01,3.19),.94),
    'Canvas':Patina('Linen',(.452,.452),(1.21,1.21,1.21),1.21),
    'Hide':Patina('Chalk',(.184,.184),(1.27,1.31,1.42),1.55),
    'Straw':Patina('FH_StallStraw',(2.32,2.32),(3.15,5.24,14.7),1.1),
    'Clay':Patina('Pottery',(.66,.66),(2.03,7.65,17.2),.86),
    'Glaze':Patina('Pottery',(.66,.66),(2.09,7.82,18.7),.42),
    'Whiting':Patina('Chalk',(.51,.51),(1.39,1.41,1.53),1.9),
    'Water':Patina('',(1.,1.),(1.03,1.21,1.33),.137,.18),
}
SLOTS={
    'Lime':('Stone_Limestone_Dressed','Stone_Cream_Ashlar','Limestone'),
    'Paver':('Stone_Paver_Stall','Stone_Paver_Tack'),
    'Fired':('Red brick','Brick_Rose'),
    'Cover':('Terracotta_Cover_Tile','Terracotta_Pan_Tile','Terracotta tile'),
    'Beam':('Wood_Chestnut_Structural','Wood_Chestnut_Carved','Wood_Rafter','Wood_Roof_Boards','Chestnut wood'),
    'Rail':('Wood_Door_Plank','Wood_Furniture_Walnut','Wood_Furniture_Pale','Peeled pole wood','Wood_Stall_Rail'),
    'Hemp':('Rope_Hemp','Wicker_Willow','Flax cord','Willow','Horsehair_Bristle'),
    'Brass':('Bronze','Bronze_Fittings','Brass_Gilded'),
    'Iron':('Iron','Iron_Wrought'),
    'Wool':('Indigo wool','Cream wool','Cloth_Teal_Wool','Cloth_Madder_Red','Cloth_Ochre_Trim'),
    'Canvas':('Flax cloth','Madder flax','Thread_Linen'),
    'Hide':('Saddle leather','Leather_Russet','Leather_Dark'),
    'Straw':('Straw','Straw_Bedding','Hay_Feed','Grain_Barley'),
    'Clay':('Raw earthenware','Ceramic_Buff'),
    'Glaze':('Glazed earthenware',),
    'Whiting':('Paint_Teal','Paint_Ochre','Mortar_Lime_Pale','Lime mortar'),
    'Water':('Water','Water_Trough'),
}


def finishes(world):
    out={}
    for key,inputs in SLOTS.items():
        t=TREATMENTS[key]
        name='FH_Tack'+key
        maps={}
        if t.map:
            maps=dict(colorMap=t.map+'_C',normalMap=t.map+'_N',armMap=t.map+'_M')
        if t.exposed:
            maps['weathered']=True
        if name in world['materials']:
            raise ValueError('Duplicate tack material '+name)
        sw.finish(name,t.pigment,rough=t.rough,metal=t.metal,repeat=t.metres,**maps)
        world['materials'][name]=sw.surfaces[name]
        for slot in inputs:
            if slot in out:
                raise ValueError('Repeated source material '+slot)
            out[slot]=Finish(name,t.metres,t.cross)
    return out


def source(site):
    folder='Imperial' if site==PALACE else 'Civilian'
    return Master(ARCHIVE/folder/(site.name+'.npz'))


def tack_door(master,bindings):
    # The door test wants a single actor. Read the authored proxy to check
    # the native swept box, which covers the projecting handle as well.
    leaf,hull=([r for r in master.parts if collection in r['collections']]
               for collection in ('Door','Collision_Door'))
    part,=leaf
    guard,=hull
    if (not guard['proxy'] or
        not np.allclose([part['pivot'],guard['pivot']],PIN,atol=.0001)):
        raise ValueError('Tack room hinge and collision diverged')
    box=master.p[guard['v0']:guard['v0']+guard['nv']]-PIN
    if (not np.allclose(box.min(0),(.003,-.138,.012),atol=.0001) or
        not np.allclose(box.max(0),(1.363,-.059,2.58),atol=.0001)):
        raise ValueError('Recheck the native guard against the new shape')
    master.used.add(guard['name'])
    p=sw.Piece('FH_PalaceTackDoor',df=False,nanite=False)
    master.add(p,lambda r:r is part,bindings,origin=PIN)
    p.save(auto=False)
    sw.place(p.name,PALACE.at(*PIN),PALACE.yaw,static=False,style=LATCH)


def build(world):
    bindings=finishes(world)
    report={}
    for site in PLOTS:
        master=source(site)
        if site==PALACE:
            tack_door(master,bindings)
        root='FH_Stable'+site.name
        for proxy in (False,True):
            name=root+('Body' if proxy else '')
            piece=sw.Piece(name,'Proxy' if proxy else 'Art',df=False)
            def selected(r):
                return r['proxy']==proxy and r['name'] not in master.used
            master.add(piece,selected,bindings,origin=site.base)
            piece.save(at=site.centre,yaw=site.yaw)
        report[site.name]=dict(at=site.centre,yaw=site.yaw,
                               hash=master.meta['masterSha256'],transfer=master.complete())
    return report
