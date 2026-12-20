"""A lane beneath the bakery approach, set on the existing city triangles.

House lines, paths, crops and uses are a design for c. 1150. Keep this
pocket outside every reserved site, including the sea-road buffer.
"""
from typing import NamedTuple

from district_land import eastern_grid, interpolate
from mason import Frame
from monastery_site import point


def ground(x,y):
    return float(interpolate(eastern_grid(),x,y))


class House(NamedTuple):
    key: str
    x: float
    y: float
    angle: float
    width: float
    depth: float
    levels: int
    finish: int
    shape: str
    bays: int
    work: str

    def frame(self,mesh=None):
        # Set the lip above the highest corner of the 2.9 m open work bay.
        f=Frame(mesh,self.x,self.y,0.,self.angle)
        z=max(ground(*f.pt(x,y,0.)[:2]) for x in (-self.width*.5,self.width*.5)
              for y in (0.,-2.92))
        return f.sub(z=z+.047)

    def plan(self):
        f=self.frame()
        return [f.pt(s*self.width*.5,y,0.)[:2]
                for s,y in ((-1,0.),(-1,-self.depth),(1,-self.depth),(1,0.))]


HOUSES=(
    House('Vintner',237.53,-397.80,-67.7,7.65,6.58,2,2,'gallery',2,'casks'),
    House('Reeds',232.93,-388.81,-85.,7.14,7.16,2,3,'end',0,'reeds'),
    House('Olives',230.65,-374.44,-92.8,7.95,6.5,3,5,'ridge',2,'oil'),
    House('Linen',232.03,-363.72,-81.25,6.88,7.05,2,1,'gallery',0,'linen'),
    House('Jars',243.52,-367.77,178.,8.4,6.5,2,4,'end',3,'pottery'),
    House('Fruit',245.72,-383.60,-3.,8.76,5.9,2,0,'gallery',3,'figs'),
    House('Wood',216.50,-376.60,-72.,7.5,6.54,2,1,'ridge',0,'logs'),
    House('DryingBarn',213.87,-365.50,-74.,6.37,5.68,1,3,'end',0,'fibre'),
)

# An alley out of the bakery court. Pass the existing door swings and
# descend between the linen house and the cooper to the old hillside.
SIDE=97.85
LAND=-127.4
FOOT=LAND-2.51
BEND=((-102.,100.),(-112.,99.92),(-115.45,99.91),(-116.31,99.62),
      (-117.52,98.41),(-118.2,97.97),(-119.,SIDE),(-126.,SIDE))
STEP=point(FOOT,SIDE)[:2]
DROP=point(FOOT,SIDE)[2]-ground(*STEP)


# Two ways in from existing survey lanes, a walk across the slope and
# shorter spurs to the loggias. The public plots remain permeable.
CROSS=((220.41,-390.61),(219.04,-386.33),(220.68,-382.09),(225.02,-381.22),
       (233.62,-381.14),(236.74,-380.04),(241.88,-379.24),(249.23,-379.53),
       (253.51,-378.46),(257.55,-377.92))
UPHILL=((244.53,-409.76),(242.91,-404.54),(241.07,-399.28),(238.98,-395.23),
        (236.52,-391.72),(235.78,-387.23),(236.74,-380.04),(235.04,-375.13),
        (235.11,-369.76),(237.19,-365.67))
EAST=((259.87,-403.53),(260.48,-399.78),(261.51,-395.09),(261.72,-388.44),
      (261.23,-381.11),(260.74,-378.36),(259.28,-377.88),(257.55,-377.92))
SPURS=(
    ((237.19,-365.67),(237.63,-368.41),(239.58,-369.61),(243.55,-370.16),(244.32,-373.95),
     (246.65,-375.72),(248.73,-375.11),(255.1,-375.09),(257.26,-375.24),(257.55,-377.92)),
    ((220.68,-382.09),(219.31,-377.15),(218.81,-371.71),(216.33,-365.01)),
    ((238.25,-395.23),(243.39,-392.77),(250.68,-391.12),(255.63,-390.56),
     (258.02,-391.67),(261.51,-395.09)),
    ((248.73,-375.11),(249.23,-379.53)),
    ((235.04,-375.13),(240.06,-374.58)),
    ((253.51,-378.46),(252.92,-385.44),(253.32,-390.86)),
    (STEP,(264.73,-391.22),(261.68,-389.65)),
)
WELL=(242.04,-374.38)
VINES=(257.53,-380.87)

# A standing crop, well beyond the active houses and the protected plots.
# Each entry records a trunk position, species and height multiplier.
TREES=(
    (264.35,-395.36,'Fig',.81),(266.81,-389.78,'Orchard',1.14),
    (264.86,-385.24,'Fig',.97),(267.44,-380.53,'Orchard',1.13),
    (271.85,-383.56,'Fig',.89),(263.78,-375.98,'GroveCypressFork',.79),
    (260.26,-372.79,'Fig',1.06),(257.55,-368.92,'Orchard',1.13),
    (252.42,-366.38,'GroveCypressHigh',.86),(252.58,-371.77,'Fig',1.15),
    (257.18,-388.19,'Fig',.93),(258.66,-394.69,'GroveCypressLean',.81),
    (244.02,-396.14,'Orchard',.79),(245.21,-403.38,'GroveCypressFork',.85),
    (235.55,-406.76,'Fig',.85),(227.19,-396.07,'GroveCypressHigh',.81),
    (222.42,-388.52,'Fig',.82),(219.85,-364.02,'Fig',1.09),
    (221.27,-358.46,'GroveCypressFork',.99),(215.9,-357.56,'Orchard',1.2),
    (232.43,-356.39,'GroveCypressLean',.72),(236.6,-359.72,'Orchard',.89),
    (209.28,-357.33,'Fig',1.11),(204.42,-370.31,'Orchard',1.21),
    (205.97,-378.92,'GroveCypressHigh',1.05),(206.96,-385.93,'Fig',1.19),
    (213.21,-388.66,'Orchard',1.07),(216.68,-395.91,'GroveCypressLean',.89),
)
