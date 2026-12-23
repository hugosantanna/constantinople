"""First Hill, East gardens. Surveyed boundaries and invented work addresses.

Local X runs along a front, +Y points away from it, and zero is its sill.
These are household numbers on one production plan, not historical addresses.
The source survey and the rest of the peninsula stay unchanged.
"""
from dataclasses import dataclass
from math import dist, sin, cos, radians
import json

import numpy as np
from shapely.geometry import Polygon

from district_land import ground_z
from mason import Frame
import stonework as sw


ZONE = 'East gardens'
# Number, craft at the threshold, purpose of the room, roof, painted joinery.
# Each set is a short walk. The direction of the fall on a lot matters more
# than its size here. Avoid a basement cut into the continuous relief.
VISITS = {
    48: ('room', 'jars', 'pruning', 'end', 2),
    36: ('counter', 'spices', 'dry herbs', 'end', 0),
    45: ('room', 'linen', 'canopy cloth', 'bay', 3),
    42: ('counter', 'tally', 'court measures', 'ridge', 5),
    9: ('room', 'oil', 'root cuttings', 'gallery', 4),
    11: ('room', 'wool', 'lamp wicks', 'end', 1),
    20: ('counter', 'clay', 'seed pots', 'bay', 3),
    19: ('room', 'jars', 'slip painting', 'end', 2),
    1: ('room', 'clay', 'tesserae', 'ridge', 5),
    2: ('room', 'scales', 'pigment', 'gallery', 0),
    15: ('counter', 'dye', 'pattern cloth', 'bay', 4),
    16: ('room', 'wind', 'drapes', 'end', 1),
    22: ('room', 'oil', 'lamp filling', 'bay', 5),
    29: ('counter', 'bread', 'garden loaves', 'gallery', 2),
    30: ('room', 'wool', 'basket liners', 'ridge', 4),
    32: ('counter', 'spices', 'kitchen herbs', 'end', 1),
    33: ('room', 'jars', 'dried fruit', 'gallery', 3),
    87: ('room', 'jars', 'fruit sorting', 'bay', 2),
    89: ('counter', 'rope', 'vine ties', 'end', 4),
    82: ('room', 'oil', 'oil jars', 'ridge', 1),
    84: ('counter', 'tally', 'orchard tally', 'gallery', 0),
    72: ('room', 'linen', 'hemp sacks', 'end', 5),
    76: ('room', 'jars', 'seed stock', 'end', 3),
    61: ('room', 'scales', 'fig weights', 'bay', 0),
    64: ('counter', 'bread', 'packed meals', 'ridge', 2),
    56: ('counter', 'clay', 'water jugs', 'end', 1),
    54: ('room', 'oil', 'honey jars', 'gallery', 4),
    52: ('room', 'linen', 'carrying cloth', 'bay', 5),
    66: ('counter', 'rope', 'basket handles', 'ridge', 3),
    70: ('room', 'jars', 'vine nursery', 'end', 2),
}
BEDS = ('matting and thyme', 'potting shed', 'glazing court', 'wash vines',
        'mint well', 'fruit shade', 'fig kitchen', 'nursery well',
        'store orchard', 'pear walk')


def survey():
    data = json.loads((sw.OUT/'Quarters.json').read_bytes())
    lots = [r for r in data['lots'] if r['zone'] == ZONE]
    signature = sw.digest(','.join(str(v['seed']) for v in lots).encode('ascii'))
    if len(lots) != 106 or signature[:14] != '027c736f0296df':
        raise ValueError('Review the East gardens address book against the new survey')
    ways = {k:data['streets'][k] for k in (10, *range(523,541))}
    return lots, ways


def parcel(v):
    return Polygon([p[:2] for p in v.get('footprint', v['envelope'])])


def datum(x, y):
    return float(ground_z(x, y))


@dataclass(frozen=True)
class Address:
    u: int
    key: str
    opening: str
    work: str
    service: str
    shape: str
    finish: int
    width: float
    depth: float
    x: float
    y: float
    z: float
    yaw: float
    levels: int
    side: int = 1

    def frame(self, mesh=None):
        return Frame(mesh, self.x, self.y, self.z, self.yaw)

    def at(self, x=0., y=0., z=0.):
        return self.frame().pt(x, y, z)


def address(i, v):
    x,y,z,yaw,*_ = v['pose']
    fp = v.get('footprint', v['envelope'])
    width,depth = dist(*fp[:2]),dist(*fp[1:3])
    if i in VISITS:
        info = VISITS[i]
        # A centred portal within the existing front wall. Sample the entire
        # slope, not just the door. Keep the out-swing above the high side.
        f = Frame(None, x,y,z,yaw).sub(y=depth/2)
        x,y = f.x,f.y
        u,t = np.meshgrid(np.linspace(-width/2,width/2,17),np.linspace(-depth,0.,19))
        z = float(ground_z(x+u*f.c-t*f.s, y+u*f.s+t*f.c).max())+.052
        if info[0] == 'room':
            lip = max(datum(*f.pt(u,t,0.)[:2]) for u,t in
                      ((-1.19,1.31),(-.62,1.42),(.67,1.19),(.62,.08)))
            z = max(z, lip+.086)
    elif v['levels']:
        x,y,z = v['door']
        info = ('private', '', 'residence', v['roof'], i%6)
    else:
        z = datum(x,y)
        info = ('court', '', BEDS[i-96], '', i%6)
    return Address(i, 'East'+str(i), *info, width,depth, x,y,z,yaw,v['levels'])


# These are the missing court-to-court walks, not a second grid over the
# surveyed streets. Entries on a slope follow the land between its houses.
# Walks touching the palace side stop at existing road heads.
LINKS = (
    (1.72, ((293.421,304.49),(292.6,301.4),(292.4,296.8))),
    (2.36, ((293.421,304.49),(295.6,315.),(297.7,328.),(298.1,341.4),
            (299.2,350.5),(300.934,356.48),(300.5,366.1),(299.5,379.2))),
    (1.88, ((311.6,359.),(312.1,350.),(314.,342.1),(316.7,337.7),
            (321.4,334.),(332.,339.),(335.5,350.2),(348.4,353.4))),
    (2.11, ((330.1,279.3),(337.,278.1),(344.,279.3))),
    (2.37, ((355.4,280.1),(364.2,281.1),(375.6,281.8),(383.1,282.5))),
    (2.19, ((364.2,281.1),(362.8,292.3),(359.8,304.7))),
    (1.67, ((375.6,281.8),(378.6,293.8),(384.2,302.5),(382.6,312.),
            (383.4,322.3),(382.8,338.1))),
    (2.95, ((355.1,328.9),(354.3,334.2))),
    (1.97, ((372.9,335.9),(370.4,346.6),(370.8,361.4),(369.6,370.4),
            (368.3,380.3),(366.6,393.8),(365.3,406.1),(366.8,422.8))),
    (1.94, ((349.2,377.9),(349.2,385.3),(349.4,390.),(354.5,392.2),
            (359.5,393.6),(360.1,405.9),(365.3,406.1))),
    (2.7, ((340.8,375.5),(338.4,376.1))),
    (2.53, ((340.9,365.5),(343.1,365.5))),
    (3.19, ((299.4,401.7),(305.1,403.7))),
    (2.74, ((326.6,409.),(324.6,410.5),(321.8,411.7))),
    (2.28, ((291.062,399.506),(288.5,403.),(282.4,414.5),(276.6,425.),
            (269.8,438.6),(266.6,447.2),(264.641,451.447),(260.5,461.2),
            (254.5,469.),(248.2,482.1),(242.6,489.7),(239.981,499.943))),
    (1.95, ((304.8,424.2),(301.7,428.7),(298.6,439.3),(297.,456.4))),
    (2.07, ((366.8,422.8),(361.7,437.4),(355.,452.1),(352.3,469.2))),
    (1.83, ((361.7,437.4),(350.1,442.9),(338.3,441.6),(331.1,434.9),
            (329.2,421.),(330.7,412.7))),
    (2.11, ((329.6,463.),(324.7,464.2))),
    (2.27, ((260.5,461.2),(263.1,467.3),(270.7,472.5),(277.9,479.6),(292.1,481.),
            (305.9,481.9),(314.9,481.9))),
    (2.05, ((282.1,454.1),(281.,467.6),(277.9,479.6),(284.3,489.),
            (282.3,496.8),(286.2,505.4),(294.3,511.5))),
    (1.8, ((282.3,496.8),(276.,498.),(263.7,493.7),(261.7,486.4),(270.7,472.5))),
    (1.76, ((349.2,468.4),(344.,484.),(335.3,493.7),(332.,506.1),
            (326.6,516.4),(323.4,531.8),(319.5,543.3))),
    (2.14, ((239.981,499.943),(236.1,504.2),(233.4,510.6))),
    (2.12, ((254.2,506.9),(250.6,515.7),(241.3,528.5),(236.3,537.6),
            (233.1,543.3))),
    (2.29, ((287.3,524.3),(289.8,529.8))),
    (1.78, ((270.3,569.3),(269.4,571.5),(265.9,575.7),
            (262.8,581.6),(261.2,588.4),(259.7,600.5))),
    (2.09, ((220.612,538.006),(215.,545.3),(210.1,555.2),
            (204.7,565.7),(203.22,572.207))),
    (2.04, ((203.22,572.207),(202.1,574.59),(198.3,576.14),(193.,585.4),(184.,593.2),
            (179.7,609.2))),
    (1.84, ((214.8,577.3),(212.1,584.8),(208.6,591.7),(211.9,590.9),
            (221.5,593.),(228.4,604.8),(233.5,620.5),(230.3,633.8))),
    (2.38, ((266.,603.2),(255.,616.4),(240.6,629.),(230.3,633.8))),
    (1.82, ((179.7,609.2),(177.5,617.8),(181.5,626.4),(170.4,633.2),
            (158.1,641.2))),
    (1.54, ((181.5,626.4),(188.,630.4),(194.2,632.2),(198.2,632.6),(205.6,636.8),(207.1,638.),
            (220.8,643.),(230.3,633.8))),
    # Through the studio court, fruit shade and garden portico.
    (2.06, ((299.5,379.2),(305.9,375.8),(319.2,376.),(323.,382.),
            (322.,388.5),(327.,390.8),(332.1,391.3))),
    (2.23, ((297.4,506.7),(304.4,510.7),(312.1,512.3),(319.,513.2),
            (325.8,510.),(331.,508.))),
    (2.12, ((248.8,518.1),(249.3,523.6),(247.3,528.2),
            (249.49,530.29),(254.1,534.1),(260.5,539.7),
            (265.4,548.),(259.6,557.2),(255.,559.7))),
    (1.77, ((233.1,543.3),(230.3,552.8),(227.,562.),(218.,567.8),
            (212.,575.9))),
    (1.97, ((239.3,591.2),(237.4,601.),(242.,613.5),(247.6,622.7))),
)

# The first three are working courts, the last two open onto the sea side.
SITES = {
    'studio':(320.5,388.,-72.),
    'portico':(312.1,512.3,7.),
    'nursery':(254.1,534.1,40.),
    'water':(227.,562.,-59.),
    'drying':(242.,613.5,68.),
}
