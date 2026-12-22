"""Refit the skyline study around new lanes, with doors at actual grade.

All plots are fictional. Keep the registered landmark plots, the orchard,
the crypt structures and existing quay homes free of new buildings.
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


def clearances(world,garden=False):
    from campaign import footprint
    # Two original groups of terrace buildings are baked into ShoreStructures.
    from grove_site import BOUNDS,UPPER,LEFT,FRONT
    grove=reservation() if not garden else shp.union_all([
        box(*BOUNDS).buffer(1.83),box(99.,UPPER-10.,LEFT,UPPER+10.),
        box(213.,-307.,240.,FRONT)])
    occupied=[grove,box(92.,-120.,138.,102.),box(141.,-68.,166.,-38.),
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


def envelope(f,w,d):
    """Conservative plot including the roof, steps and projecting joinery."""
    return Polygon([f.pt(u*w,v*d,0.)[:2] for u,v in
                    ((-5.32,-4.14),(5.32,-4.14),(5.32,4.51),(-5.32,4.51))])


def follow_lane(lots,restricted):
    """Keep the accepted building types and their neighbours in place.

    Match the two cottages by original frontage rather than by generation
    order. The first makes room at the bend and the next faces downhill.
    The small vertical allowances lift the uphill edges of both stoops.
    """
    shifts={
        # Old centre and kind       yaw       dx    dy   turn    lift
        (260.631,15.628,1):(168.63146,      -.44, .86, -7.5, .090),
        (286.203,10.479,7):(168.55443,       .20,-.55,  8.5, .060),
    }
    for h in lots:
        key=(round(h.x,3),round(h.y,3),h.kind)
        if key not in shifts:
            continue
        bearing,dx,dy,turn,lift=shifts.pop(key)
        assert h.ward==CLOSE and h.front and h.levels==1 and abs(h.angle-bearing)<.001,key
        h.x+=dx
        h.y+=dy
        h.angle+=turn
        f=h.frame()
        h.envelope=envelope(f,h.w,h.d)
        assert REGION.contains(h.envelope) and not restricted.intersects(h.envelope),key
        assert all(g is h or g.envelope.disjoint(h.envelope) for g in lots),key
        foot=f.pt(DOORS[h.kind]*h.w,3.95*h.d,0.)
        h.z=float(ground_z(*foot[:2]))+.009+lift
    assert not shifts,('Recheck the Cypress Close frontage',shifts)


def plan(world,areas,old):
    from campaign_lanes import precincts,garden_lanes
    expanded=areas
    areas=precincts(False)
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
        hull=envelope(f,w,d)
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
    for key,streets0 in paths(False).items():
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
    # Preserve the accepted plots and all their doors. Build smaller groups
    # up to each slope, with winding approaches left between their eaves.
    from grove_trees import TREES
    stands=[Point(x,y).buffer(2.3) for k,x,y,*_ in world['actors']
            if k in (*TREES,'OrchardBark','FigBark','GroveBeacon') and
            103<x<322 and -301<y<-32]
    occupied=clearances(world,garden=True)
    streets=shp.union_all(list(expanded.values()))
    restricted=shp.union_all([streets.buffer(.52),occupied,*stands,
                              Point(201.,-64.).buffer(4.76)])
    shp.prepare(restricted)
    for width,line in garden_lanes():
        for p,q in pairwise(line):
            vec=np.subtract(q,p)
            run=np.linalg.norm(vec)
            direction=vec/run
            face=degrees(atan2(direction[1],direction[0]))
            for sign in (-1.,1.):
                normal=np.array((-direction[1],direction[0]))*sign
                for t in np.arange(2.9,run,3.52):
                    xx,yy=p+t*direction+normal*(width*.5+5.62)
                    try_plot(CLOSE,xx,yy,face+(180. if sign>0 else 0.))
    # Attached workshops on the lower bank, with their gables facing up
    # the hill. Keep gaps for the east stair and the registered hospice.
    for y in (-238.,-226.,-215.,-203.,-191.,-155.,-144.,-132.,-111.,-98.,-86.):
        for x in (308.,315.,321.):
            if try_plot(DYES,x,y+rng.uniform(-1.6,1.6),90.):
                break
    # Preserve the random stream, including lots that failed placement.
    follow_lane(lots,restricted)
    for home in lots:
        assert not occupied.intersects(home.envelope)
        assert not streets.intersects(home.envelope)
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
            return not garden.contains(Point(x,y)) and not len(used.query(Point(x,y),predicate='dwithin',distance=.19))
        return True
    world['actors']=[row for row in world['actors'] if keep(row)]
    for name in {a[0] for a in old}:
        del world['meshes'][name]
    construct(lots)
    return lots,dict(scenic=len(old),homes=len(lots),street=sum(h.front for h in lots),
                     local=dict(Counter(h.ward for h in lots)))
