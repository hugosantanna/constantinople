"""Refit the skyline study around new lanes, with doors at actual grade.

All plots are fictional. Keep the registered landmark plots, the orchard,
the cemetery walls and existing quay homes free of new buildings.
"""
from collections import Counter
from dataclasses import dataclass
from itertools import pairwise
from math import atan2, degrees
from random import Random
import json

import numpy as np
import shapely as shp
from shapely.geometry import Polygon, Point, LineString, box

import stonework as sw
from campaign_area import REGION
from campaign_lanes import PORT,DYES,CLOSE,WASH,paths,COURTS,GARDEN,WALK
from campaign_mesh import EAST_EXIT
from district_land import ground_z, SEA
from grove_site import reservation
from mason import Frame
from quarters_plan import DOORS
import quarters_models as qm


@dataclass
class Home:
    ward: str
    x: float
    y: float
    z: float
    angle: float
    w: float
    d: float
    levels: int
    kind: int
    envelope: Polygon
    front: bool

    def frame(self,mesh=None):
        return Frame(mesh,self.x,self.y,self.z,self.angle)

    def plan(self):
        f=self.frame()
        return [f.pt(u*self.w,v*self.d,0.)[:2]
                for u,v in ((-4.5,-3.5),(4.5,-3.5),(4.5,3.5),(-4.5,3.5))]

    def record(self):
        return dict(ward=self.ward,plan=self.plan(),angle=self.angle,levels=self.levels,
                    kind=self.kind,street=self.front,
                    door=self.frame().pt(self.w*DOORS[self.kind],self.d*3.52,.04))


def clearances(world):
    from campaign import footprint
    # Two original groups of terrace buildings are baked into ShoreStructures.
    occupied=[reservation(),box(92.,-120.,138.,102.),box(141.,-68.,166.,-38.),
              box(333.,10.,375.,44.),box(314.,96.,358.,132.),box(169.,67.,213.,101.),
              box(282.,EAST_EXIT-3.,315.,EAST_EXIT+3.)]
    occupied.extend(Polygon(v['polygon']).buffer(.5)
                    for v in json.loads((sw.OUT/'LandmarkRegister.json').read_text('utf8'))
                    if Polygon(v['polygon']).intersects(REGION))
    for row in world['actors']:
        if row[0].startswith(('QuarterHome','QuarterHill','QuarterCourt','QuarterGrove',
                              'YardSet','Ambience')) and row[1]>106.:
            occupied.append(footprint(row,world['meshes'][row[0]]).buffer(.64))
    return shp.union_all(occupied)


def plan(world,areas,old):
    occupied=clearances(world)
    streets=shp.union_all([*areas.values(),LineString(WALK).buffer(2.),
                           LineString(GARDEN).buffer(1.7)])
    restricted=shp.union_all([streets.buffer(.42),occupied])
    shp.prepare(restricted)
    lots=[]
    rng=Random(11500723)
    # A conservative envelope includes every projecting joinery piece.
    def try_plot(key,x,y,yaw,street=True):
        if not (139.<x<463. and -333.<y<279.):
            return False
        w,d=rng.uniform(.875,1.129),rng.uniform(.91,1.16)
        a=yaw+rng.uniform(-3.1,3.1)
        f=Frame(None,x,y,0.,a)
        hull=Polygon([f.pt(u*w,v*d,0.)[:2] for u,v in
                      ((-5.32,-4.14),(5.32,-4.14),(5.32,4.51),(-5.32,4.51))])
        if restricted.intersects(hull) or not REGION.contains(hull):
            return False
        if any(abs(x-l.x)<19 and abs(y-l.y)<19 and hull.intersects(l.envelope) for l in lots):
            return False
        if not street and hull.distance(streets)<2.76:
            return False
        kind=rng.randrange(8)
        pts=np.asarray([*hull.exterior.coords,*[f.pt((DOORS[kind]+u)*w,3.95*d,0.)[:2]
                         for u in (-.8,.8,0.)]])
        heights=ground_z(*pts.T)
        z=float(heights[-1])+.009
        if min(heights)<max(SEA+1.51,z-2.26) or max(heights)>z+1.51 or np.ptp(heights[-3:])>.28:
            return False
        if key==PORT:
            levels=rng.choice((1,2,2,2,3))
        elif key==DYES:
            levels=rng.choice((1,1,2,2,3))
        else:
            levels=rng.choice((1,1,1,2,2))
        lots.append(Home(key,x,y,z,a,w,d,levels,kind,hull,street))
        return True

    # First build the courts as places, then the frontages between them.
    for key,courts in COURTS.items():
        for x,y,w,d in courts:
            for side in (-1,1):
                for u in (-5.91,5.91):
                    try_plot(key,x+u,y+side*(d/2+5.81),180. if side==1 else 0.)
                    try_plot(key,x+side*(w/2+5.93),y+u,side*90.)
    for key,streets0 in paths().items():
        for width,line in streets0:
            for p,q in pairwise(line):
                vec=np.subtract(q,p)
                run=np.linalg.norm(vec)
                unit=vec/run
                face=degrees(atan2(unit[1],unit[0]))
                for sign in (-1.,1.):
                    normal=np.array((-unit[1],unit[0]))*sign
                    pos=rng.uniform(4.41,9.51)
                    while pos<run-1.62:
                        centre=p+pos*unit+normal*(width*.5+rng.uniform(5.81,6.98))
                        ok=try_plot(key,*centre,face+(180. if sign>0 else 0.))
                        pos+=rng.uniform(11.33,14.52) if ok else 3.81
    # Retain viable original cadastral centres farther down the slope.
    for _,x,y,z,a,*_ in old:
        key=PORT if x>381 else DYES if x>297 else CLOSE
        try_plot(key,x,y,a,False)
    for home in lots:
        assert not occupied.intersects(home.envelope)
    return lots


def prototypes(lots):
    """Use the common roof and frame library, with local finishes and scales."""
    types={}
    for home in lots:
        ward,levels,k=home.ward,home.levels,home.kind
        # Share some of the washes across districts, especially inland.
        family=WASH[ward] if k in (0,3,5,7) else ''
        key=(levels,k,family)
        if key in types:
            continue
        name='FH_House'+family+str(levels)+str(k)
        b=Frame(sw.Piece(name,df=False))
        qm.house(b,levels,k,True)
        if family:
            paint=qm.style(levels,k)[1 if levels>1 else 0]
            # A dedicated wash on the domestic walls, never on the lower
            # rubble courses, roof tiles, lintels or the surrounding shrines.
            b.mesh.surfaces={('Ward'+family+'Plaster' if m==paint else m):ix
                             for m,ix in b.mesh.surfaces.items()}
            qm.woodwork(b.mesh,family.lower())
        b.mesh.save(False)
        detail='FH_Joinery'+family+str(min(2,levels))+str(k)
        if detail not in sw.mesh_records:
            f=Frame(sw.Piece(detail,df=False))
            qm.closework(f,min(2,levels),k)
            qm.woodwork(f.mesh,family.lower())
            f.mesh.save(False)
        types[key]=(name,detail)
    return types


def construct(lots):
    types=prototypes(lots)
    body=Frame(sw.Piece('FH_WardHouses','Proxy'))
    for home in lots:
        family=WASH[home.ward] if home.kind in (0,3,5,7) else ''
        names=types[home.levels,home.kind,family]
        for name,limit in zip(names,(0.,95.)):
            sw.place(name,(home.x,home.y,home.z),home.angle,(home.w,home.d,1.),limit)
        f=home.frame(body.mesh)
        k=home.kind
        height=qm.style(home.levels,k)[4][0][2]
        f.box('Collision',0,0,-2.46,9.*home.w,7.*home.d,height+2.46)
        f.box('Collision',DOORS[k]*home.w,3.912*home.d,-1.17,
              ((1.22,1.71,1.03,1.44)[k%4]+.55)*home.w,.916*home.d,1.227)
        # The planter or shop counter next to the door has its own support.
        side=1 if DOORS[k]<0 else -1
        f.box('Collision',side*2.624*home.w,3.882*home.d,-1.19,2.77*home.w,
              .77*home.d,1.85 if k%2==0 else 2.291)
    body.mesh.save()


def build(world,areas):
    old=[a for a in world['actors'] if a[0].startswith('Prospect')]
    lots=plan(world,areas,old)
    used=shp.STRtree([*areas.values(),*[h.envelope for h in lots]])
    garden=shp.union_all([LineString(GARDEN).buffer(1.14),LineString(WALK).buffer(1.43)])
    def keep(row):
        k,x,y=row[:3]
        if k.startswith('Prospect'):
            return False
        if k.startswith('DistantTree'):
            return not len(used.query(Point(x,y),predicate='dwithin',distance=2.25))
        if k in ('GroveGrass','GroveFern','GroveRush','GroveBramble'):
            return not garden.contains(Point(x,y))
        return True
    world['actors']=[row for row in world['actors'] if keep(row)]
    for name in {a[0] for a in old}:
        del world['meshes'][name]
    construct(lots)
    return lots,dict(scenic=len(old),homes=len(lots),street=sum(h.front for h in lots),
                     local=dict(Counter(h.ward for h in lots)))
