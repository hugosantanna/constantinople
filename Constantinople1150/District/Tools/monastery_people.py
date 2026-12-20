"""Daily work and the optional supernatural night walk at St George."""
import struct

from city_cast import role,VIGIL
from monastery_site import point
from monastery_wing import GHOST
from monastery_lane import LANE

# The closed wing and the part of the rim where the lane leaves the
# occupied houses. Neither the church nor the bakery is on these routes.
VIGILS=(
    ('GraveWalker',[(x,y,0.)for _,x,y in LANE[3:6]],.57,.34),
    ('VaultWarden',[(-87.63,59.76,0.),(-65.,59.76,0.),(-51.35,59.76,0.)],1.42,.48),
    ('GraveWalker',[(-35.6,59.76,0.),(-43.,59.76,0.),(-49.2,59.76,0.)],2.26,.39),
    ('TombBearer',GHOST,1.13,.38))
MORNING=(
    ('Reader',((-41.36,-11.33,5.4),(-35.18,-11.33,3.1),(-27.51,-11.33,4.1),(-22.69,-11.33,7.2))),
    ('Attendant',((-41.11,11.58,4.1),(-33.17,11.58,0.),(-26.,11.58,6.2))),
    ('GardenGuard',((-35.11,55.28,5.7),(-35.11,44.23,1.4),(-35.11,34.25,0.),(-35.11,20.14,4.9))),
    ('Steward',((-63.35,46.72,3.8),(-61.22,46.72,2.2),(-57.86,46.72,6.1))))


def build(street):
    for model,pts in MORNING:
        path=[(*point(x,y),wait) for x,y,wait in pts]
        street.add('Mangana','court',model,path+path[-2:0:-1],sun=True,clearance=.35)
    for model,path,wait,pace in VIGILS:
        street.add('Mangana','vigil',model,[point(*p) for p in path],sun=False,clearance=.32)
        role(street.visits,VIGIL)
        row=street.visits.visits[-1]
        struct.pack_into('<f',row,20,pace)
        struct.pack_into('<f',row,36,wait)
    return dict(morning=len(MORNING),afterCurfew=len(VIGILS))
