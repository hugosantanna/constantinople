"""Reserved areas, placed civic platforms and flat paths in district metres.

The source of a column's floor is its saved upward flag faces. The new
paving ends on the actual old outline, even for the off-axis Taurus base.
No collision, navigation, Atlas reservations or NPCs are produced here.
"""
from contextlib import contextmanager
from math import atan2, degrees, hypot

import numpy as np
import shapely as sp

from district_land import dry, ground_z
from joins import posed, raw_bytes, record
from landmark_sites import reservations, site
from mason import Frame
from stonework import Piece, chunks, earcut, mesh_records, rot, stop


def rounded(values):
    return [round(float(q),5) for q in values]


def polygon(f, shape):
    return [rounded(f.pt(x,y,0)[:2]) for x,y in list(shape.exterior.coords)[:-1]]


def flat_face(p, finish, shape, z=0., c=.86):
    """Emit the top only. Holes, including rotated marker pedestals, stay empty."""
    if shape.area < 1.e-7:
        return
    if shape.geom_type!='Polygon':
        for part in shape.geoms:
            flat_face(p,finish,part,z,c)
        return
    loops = [np.array(r.coords)[:-1] for r in [shape.exterior,*shape.interiors]]
    xy = np.concatenate(loops)
    ends = np.cumsum([len(r) for r in loops],dtype='u4')
    for tri in earcut.triangulate_float64(xy,ends).reshape(-1,3):
        p.face(finish,[(x,y,z) for x,y in xy[tri]],c,normal=(0,0,1))


def flag_level(model):
    row, = [r for r in chunks if r[0]==model]
    verts,faces = record(raw_bytes(model))
    index = mesh_records[model]['materials'].index('PaleFlags')
    xyz = posed(row,verts['pos'])[faces[faces[:,3]==index,:3]]
    top = np.cross(xyz[:,2]-xyz[:,0],xyz[:,1]-xyz[:,0])[:,2]>.01
    z = xyz[top,0,2].min()
    surface = xyz[top & (abs(xyz[:,0,2]-z)<.0001)]
    return float(z),surface[:,:,:2].reshape(-1,2)


class Square:
    def __init__(self,key,yaw,old=None):
        self.key = key
        self.code = 'SquareStudy_'+key.title()
        self.old = 'Landmark_'+old if old else None
        x,y = site(key)['centre']
        if old:
            z,xy = flag_level(self.old)
            self.marker = sp.convex_hull(sp.multipoints(np.array(
                rot(xy[:,0]-x,xy[:,1]-y,-yaw)).T))
        else:
            z = float(ground_z(x,y))+.16
            self.marker = sp.Polygon()
        self.frame = Frame(None,*rounded((x,y,z)),yaw)
        self.area = sp.Polygon(site(key)['polygon'])
        route = {'regia','mese','golden-branch'}
        self.route = sp.union_all([sp.Polygon(s['polygon']) for s in reservations() if s['id'] in route])
        allowed = route | {key}
        if key=='theodosius':
            allowed.add('theodosius-column')
        self.others = [(s['id'],sp.Polygon(s['polygon'])) for s in reservations()
                       if s['id'] not in allowed and self.area.intersects(sp.Polygon(s['polygon']))]
        self.bed = Frame(Piece(self.code+'Bed',df=False))
        self.stone = Frame(Piece(self.code+'Stone',df=False))
        self.trade = Frame(Piece(self.code+'Trade',df=False))
        self.ground = sp.Polygon()
        self.items,self.loops,self.views = [],[],[]
        self.info = dict(id=key,centre=rounded(self.frame.pt(0,0,0)),yaw=yaw,marker=self.old,
                         meshes=[],reserve=polygon(Frame(None),self.area),platform=[],obstacles=[],
                         courses=[],stalls=[],edges=[])

    def level(self,shape):
        if not shape.is_valid:
            raise ValueError('Invalid plan '+self.key)
        self.ground = shape
        self.info['platform'] = [polygon(self.frame,shape),
            *[polygon(self.frame,sp.Polygon(loop)) for loop in shape.interiors]]
        self.floor_area = sp.Polygon(self.info['platform'][0],self.info['platform'][1:])
        if not self.area.contains(self.floor_area):
            raise ValueError('Flag field beyond reserve '+self.key)
        # Paths must be supported throughout. Also catch a stream crossing
        # even when the polygon's extreme corners are on dry land.
        x0,y0,x1,y1 = self.floor_area.bounds
        x,y = np.mgrid[x0:x1:.5,y0:y1:.5]
        mask = sp.contains_xy(self.floor_area,x,y)
        x,y = x[mask],y[mask]
        z = ground_z(x,y)-self.frame.z
        if not dry(x,y).all() or z.max()>-.022 or z.min()<-.95:
            raise ValueError(f'{self.key} ground {z.min()} to {z.max()}')
        self.info['terrainBelow'] = rounded((-z.max(),-z.min()))

    @contextmanager
    def group(self,p,label):
        """Record the convex footprint of the actual new fitting vertices."""
        i = len(p.mesh.P)
        yield
        points = np.asarray(p.mesh.P[i:])
        plan = sp.convex_hull(sp.multipoints(points[:,:2]))
        world = sp.Polygon(polygon(self.frame,plan))
        if not self.area.contains(world) or world.intersects(self.route):
            raise ValueError(f'{self.key} {label} encroaches on reserve or processional lane')
        if not self.ground.contains(plan):
            raise ValueError(f'{self.key} {label} off platform')
        if self.key=='theodosius' and world.intersects(sp.Polygon(site('theodosius-column')['polygon'])):
            raise ValueError('Occupied the Taurus column precinct')
        for previous,other in self.items:
            if plan.intersection(other).area>.002:
                raise ValueError(f'{self.key} {label} overlaps {previous}')
        self.items.append((label,plan))
        self.info['obstacles'].append(dict(id=label,polygon=polygon(self.frame,plan),
                                          top=round(float(points[:,2].max()+self.frame.z),5)))

    def course(self,name,points,width=2.,z=0.):
        line = sp.LinearRing(points)
        strip = line.buffer(width*.5+.12)
        if not line.is_simple or not self.ground.contains(strip):
            raise ValueError(f'Unsupported course {self.key}/{name}')
        self.loops.append((name,strip))
        self.info['courses'].append(dict(id=self.key+'-'+name,loop=True,width=width,
             points=[rounded(self.frame.pt(x,y,z)) for x,y in points]))

    def stall(self,name,p):
        self.info['stalls'].append(dict(id=self.key+'-'+name,
            at=rounded(self.frame.pt(*p.pt(0,2.34,0))),yaw=round((self.frame.a+p.a-90)%360,4)))

    def edge(self,name,p,x0,x1,y,z,depth):
        self.info['edges'].append(dict(id=self.key+'-'+name,depth=depth,
            points=[rounded(self.frame.pt(*p.pt(x,y,z))) for x in (x0,x1)]))

    def view(self,name,eye,focus,lens=74.):
        x,y,z = self.frame.pt(*eye)
        dx,dy,dz = np.array(self.frame.pt(*focus))-[x,y,z]
        self.views.append(stop(name,x,y,z-1.699,degrees(atan2(dz,hypot(dx,dy))),
                               degrees(atan2(dy,dx)),1.9,True)+[lens])

    def save(self):
        """The whole OBB must be inside its reservation to keep adjacent lots stable."""
        for name,strip in self.loops:
            for label,obstacle in self.items:
                if strip.intersects(obstacle):
                    raise ValueError(f'{self.key} {name} obstructed by {label}')
        for stall in self.info['stalls']:
            disc = sp.Point(stall['at'][:2]).buffer(.53)
            if not self.floor_area.contains(disc) or any(
                    sp.Polygon(item['polygon']).intersects(disc) for item in self.info['obstacles']):
                raise ValueError('Blocked counter '+stall['id'])
            x,y = stall['at'][:2]
            local = sp.Point(rot(x-self.frame.x,y-self.frame.y,-self.frame.a))
            if any(local.distance(strip)<.53 for _,strip in self.loops):
                raise ValueError('Counter on crowd course '+stall['id'])
        for p,limit in [(self.bed,0.),(self.stone,0.),(self.trade,560.)]:
            xy = np.asarray(p.mesh.P)[:,:2]
            plan = sp.convex_hull(sp.multipoints(xy))
            extent = sp.Polygon(polygon(self.frame,plan))
            for protected,area in self.others:
                if extent.intersects(area):
                    raise ValueError(f'{p.mesh.name} encroaches on {protected}')
            name = p.mesh.save(True,self.frame.pt(0,0,0),self.frame.a,limit=limit)
            (x0,y0,_),(x1,y1,_) = mesh_records[name]['bbox']
            if not self.area.contains(sp.Polygon(polygon(self.frame,sp.box(x0,y0,x1,y1)))):
                raise ValueError('Actor OBB would affect the housing plan '+name)
            self.info['meshes'].append(name)
        return self.info
