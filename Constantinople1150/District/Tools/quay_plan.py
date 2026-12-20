"""The climb from the Bosporus to the bakehouse, in level metres.

These small plots and trades are design work. No surveyed house or shop
plan survives in the project for this part of the twelfth-century city.
u follows the street downhill, v is perpendicular to it. The old pavement
itself falls with map X, including a slight crossfall on a diagonal bend.
"""
from math import atan2, degrees, hypot
from typing import NamedTuple

import numpy as np
from mason import Frame
from shore_plan import ROAD


GRADES=tuple('SeaGrade%02d'%j for j in (9,11))
COURT=-23.68
PORTAL=12.45
STAIR=23.30
REAR=10.72
YARD_END=17.21
MARKET=-28.12
HALL=-24.16


def street_floor(v,f,name):
    """Keep the actual flags, drains, repairs, pavement collider and skirt.

    The original grade is one batch including its guard walls. Use its
    surveyed plane, rather than an axis-aligned cut through the paving.
    Compact the surviving stream so removed posts cannot extend the bounds.
    """
    a,b=ROAD[int(name[8:10]):][:2]
    x,_,z=v['pos'].astype('d').T
    height=z-a[2]-(x-a[0])*(b[2]-a[2])/(b[0]-a[0])
    hz=height[f[:,:3]]
    deck=(abs(hz+.025)<.025).all(axis=1)
    skirt=hz.min(axis=1)<-6.98
    if name.endswith('Collision'):
        assert deck.sum()==2 and not skirt.any()
        assert np.isclose(hz[deck],-.012,atol=5.e-5).all()
    else:
        assert skirt.sum()==4 and deck.sum()>100
    faces=f[deck|skirt].copy()
    take,ids=np.unique(faces[:,:3],return_inverse=True)
    faces[:,:3]=ids.reshape(-1,3)
    return v[take],faces


def remove_rail_lamps(world):
    # The lamps consist of three independent fittings and two lights on
    # each of the removed railings. The new shops light their own thresholds.
    pins=((339.812,-368.970),(383.163,-383.153))
    def match(x,y):
        return any(hypot(x-a,y-b)<.045 for a,b in pins)
    fittings=('Fit_Lamp_SilverDish','Glazing_Lamp_SilverDish','Fit_Chain_Medium_1m')
    parts=world['actors']
    lights=world['lights']
    def loose(row):
        name,x,y=row[:3]
        if name in fittings:
            return match(x,y)
        # Retire only the small sprigs planted at these former kerbs.
        if not name.startswith('Sorrel'):
            return False
        for road in (HIGH,LOW):
            u,v=road.project(x,y)
            if 0.<u<road.length and 2.13<abs(v)<5.71:
                return True
        return False
    assert sum(a[0] in fittings and match(*a[1:3]) for a in parts)==6
    world['actors']=[a for a in parts if not loose(a)]
    world['lights']=[a for a in lights if a[3] not in ('Oil','Vesper') or not match(*a[:2])]
    assert len(lights)-len(world['lights'])==4


class Street:
    def __init__(self,j):
        self.index=j
        (self.x,self.y,self.z),(x,y,z)=ROAD[j:j+2]
        dx,dy=x-self.x,y-self.y
        self.length=hypot(dx,dy)
        self.yaw=degrees(atan2(dy,dx))
        self.c,self.s=dx/self.length,dy/self.length
        self.grade=(z-self.z)/dx
        self.v=5.*self.c

    def project(self,x,y):
        dx,dy=x-self.x,y-self.y
        return dx*self.c+dy*self.s,dy*self.c-dx*self.s

    def top(self,u,v):
        x=self.x+u*self.c-v*self.s
        return self.z-.012+(x-self.x)*self.grade

    def pt(self,u,v,z=None):
        return (self.x+u*self.c-v*self.s,self.y+u*self.s+v*self.c,
                self.top(u,v) if z is None else z)

    def frame(self,u,v,z=None,flip=False,mesh=None):
        return Frame(mesh,*self.pt(u,v,z),self.yaw+180.*int(flip))


HIGH,LOW=Street(9),Street(11)


class Plot(NamedTuple):
    key: str
    street: Street
    side: int
    start: float
    end: float
    lip: float
    depth: float
    levels: int
    finish: int
    opening: str
    work: str
    shape: str='ridge'
    datum: float=None

    @property
    def width(self):return self.end-self.start

    @property
    def u(self):return .5*(self.start+self.end)

    @property
    def z(self):
        return self.datum if self.datum is not None else self.street.top(self.u,self.lip*self.side)+(
            .081 if self.opening=='passage' else .15)

    def frame(self,mesh=None):
        return self.street.frame(self.u,self.side*self.lip,self.z,self.side==1,mesh)

    def boundary(self):
        f=self.frame()
        return [f.pt(x*self.width,y*self.depth,0.)[:2] for x,y in ((-.5,0.),(.5,0.),(.5,-1.),(-.5,-1.))]

    def at(self,x,y,z=0.):
        return self.frame().pt(x,y,z)


# Each row turns the corners with its own shallow end building. Adjacent
# lots share a party line. The missing bays are the two ways into the court.
PLOTS=(
    Plot('Pottery',HIGH,-1,4.20,10.55,4.36,6.18,2,2,'counter','clay','end'),
    Plot('Arch',HIGH,-1,10.55,14.35,4.97,5.75,2,0,'passage','thread'),
    Plot('Loom',HIGH,-1,14.35,21.83,4.97,5.75,2,4,'room','loom','gallery'),
    Plot('Spices',HIGH,-1,24.77,30.69,4.57,6.15,2,3,'counter','spices','end'),
    Plot('Lantern',HIGH,-1,30.69,35.04,4.97,5.14,3,1,'home','oil','bay'),
    Plot('Hearth',HIGH,1,-.40,6.45,4.41,6.25,1,0,'counter','bread','end'),
    Plot('Fleece',HIGH,1,6.45,13.68,4.97,6.11,2,5,'room','wool','bay'),
    Plot('Water',HIGH,1,13.68,19.22,4.91,4.60,1,1,'house','jars'),
    Plot('Fisher',LOW,1,-1.78,4.79,4.39,6.22,2,1,'counter','net','end'),
    Plot('Canvas',LOW,1,4.79,9.76,4.43,6.06,2,3,'counter','sails','gallery'),
    Plot('Scales',LOW,1,12.93,19.52,4.55,5.64,3,0,'room','scales','bay'),
    Plot('Cord',LOW,1,19.52,25.32,4.35,5.71,1,4,'counter','rope','end'),
    Plot('Pans',LOW,-1,9.36,15.08,4.54,5.83,2,1,'house','copper','end'),
    Plot('Cooper',LOW,-1,15.08,22.07,4.27,6.12,1,2,'counter','cooper'),
    Plot('Lodging',LOW,-1,22.07,28.01,4.55,4.19,2,4,'home','linen','gallery'),
    Plot('Store',LOW,1,-1.13,4.53,16.22,5.35,2,5,'home','freight','end',MARKET),
    Plot('Salt',LOW,1,4.53,10.73,16.22,5.44,2,0,'room','salt','bay',MARKET),
    Plot('Tally',LOW,1,10.73,16.43,16.22,5.24,1,3,'counter','tally','end',MARKET),
    Plot('Baskets',LOW,1,16.43,21.31,16.22,4.96,1,5,'house','reed','ridge',MARKET),
    Plot('Drying',HIGH,1,10.57,16.472,14.38,3.92,2,3,'court','dye','gallery',HALL),
    Plot('Winder',HIGH,1,16.472,22.63,14.38,4.71,2,1,'home','wind','end',HALL),
)
LOTS={p.key:p for p in PLOTS}
