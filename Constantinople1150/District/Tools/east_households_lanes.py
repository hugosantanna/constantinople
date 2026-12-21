"""Walk from a surveyed street to a threshold without cutting across houses."""
from dataclasses import replace
from math import dist

import mapbox_earcut as earcut
import numpy as np
import shapely as sh
from shapely.geometry import Point, Polygon, LineString

from district_land import eastern_grid, ground_z
from east_households_plan import LINKS, SITES, address, datum, parcel
from mason import Frame
from quarters_roads import halves
import stonework as sw


def near(a, b):
    return b.interpolate(b.project(a))


def xy(p):
    return p.x,p.y


def approach(a, ways, plots):
    """Choose a visible leg from the door before turning towards a lane."""
    choices = []
    for turn in ((0,180,90,-90) if a.opening == 'court' else (0,)):
        face = replace(a, yaw=a.yaw+turn)
        size = dict(court=3.45, room=2.39, counter=1.67).get(a.opening,1.27)
        # The threshold of a private lot can lie off the centre of its front.
        origin = Point(*face.at()[:2])
        apron = Point(*face.at(y=size)[:2])
        for way in ways:
            end = near(apron, way)
            if end.distance(apron) > 10.:
                continue
            walk = LineString((origin,apron,end))
            if walk.distance(plots) < .68:
                continue
            if a.opening != 'court' and end.distance(origin) < size-.21:
                continue
            # Avoid doubling back into the garden or cutting through a side.
            if end.distance(origin) < size+.1:
                continue
            choices.append((walk.length+.37*walk.hausdorff_distance(origin),face,walk))
    if not choices:
        raise ValueError(f'Review access to East gardens household {a.u}')
    _,face,walk = min(choices,key=lambda item:item[0])
    return face,walk


def patch(f, width, depth):
    return Polygon([f.pt(x*width*.5,y*depth*.5,0.)[:2] for x,y in
                    ((-1,-1),(1,-1),(1,1),(-1,1))]).buffer(.191,quad_segs=3)


def wear(coords):
    """Slight lateral wear on the earth margins. Shared corners still meet."""
    x,y=coords.T
    return coords+np.column_stack((.085*np.sin(y*1.36+x*.66)+.042*np.sin(3.4*x),
                                  .081*np.cos(x*1.57-y*.37)+.045*np.cos(3.16*y)))


def forecourts(homes):
    out = []
    for a in homes[96:]:
        out.append(patch(a.frame(),3.967,4.918))
    for k,(w,d) in {'studio':(6.312,4.667),'portico':(10.27,4.88),
                    'nursery':(7.467,4.437),'water':(4.71,5.611),
                    'drying':(6.312,5.791)}.items():
        x,y,ang = SITES[k]
        out.append(patch(Frame(None,x,y,0.,ang),w,d))
    return sh.union_all(out)


class Lanes:
    def __init__(self, lots, roads):
        self.plots = [parcel(v) for v in lots]
        self.homes = [address(i,v) for i,v in enumerate(lots)]
        self.old = sh.union_all([Polygon(*r['footprint']) for r in roads.values()])
        old = [LineString(path) for r in roads.values() for path in r['paths']]
        new = [LineString(pts) for _,pts in LINKS]
        self.length = sum(line.length for line in new)
        ways = old + new
        self.spine = sh.union_all(ways)
        branches = []
        self.entries = {}
        for i,home in enumerate(self.homes):
            # Preserve both west-facing private doors at the shared border.
            # The landing behind them meets the palace walk, not a paved spur
            # through somebody else's wall.
            if i in (77,78):
                continue
            others = sh.GeometryCollection(self.plots[:i]+self.plots[i+1:])
            a,path = approach(home, ways, others)
            self.homes[i] = a
            self.entries[i] = path
            half = dict(room=1.09,counter=1.27,court=1.025).get(a.opening,.58+.042*(i%4))
            branches.append(path.buffer(half,quad_segs=3,cap_style='flat'))
        # Keep an unbroken walk, with an occasional wider pocket for a
        # conversation. No collision boxes across the joins of the lanes.
        existing = [p.buffer(rec['width']*.5,quad_segs=3) for p,rec in zip(old,roads.values(),strict=True)]
        through = [line.buffer(w*.5,quad_segs=4) for (w,_),line in zip(LINKS,new,strict=True)]
        apron = sh.union_all(branches)
        self.roads = sh.union_all(through)
        self.walk = sh.union_all([*existing,*through,apron])
        if self.walk.geom_type != 'Polygon':
            raise ValueError('Disconnected East gardens lane')
        keep = sh.union_all([self.old,*self.plots[:96]])
        self.yards = forecourts(self.homes)
        outline = sh.union_all((self.roads,apron,self.yards))
        outline = sh.transform(sh.segmentize(outline,.514),wear)
        self.added = sh.set_precision(sh.make_valid(outline).difference(keep),.003)
        self.walkable = self.old.union(self.added)
        sh.prepare(self.added)
        sh.prepare(self.old)

    def height(self, x, y):
        return datum(x,y) + (.042 if sh.contains_xy(self.added,x,y)
                             else .027 if sh.contains_xy(self.old,x,y) else 0.)

    def station(self, x, y):
        return x,y,self.height(x,y)

    def remove_clutter(self, world):
        """Retire only isolated set dressing displaced by a new passage.

        Leave the old hedges and trees that still fit. An actor at the world
        origin can cover the whole peninsula and is never a candidate.
        """
        kept,retired = [],[]
        # Keep all three flower carts and their wreaths. Slide the four
        # conflicting stops onto nearby clear landings with the same yaw.
        self.moved = []
        shifts = {(365,389):(-1.,2.5),(352,459):(3.5,.5),
                  (352,462):(3.,.5),(279,461):(-.5,0.)}
        mask = self.added.buffer(.31)
        work = sh.union_all([self.plots[a.u].buffer(.17)
                             for a in self.homes if a.opening != 'private'])
        for row in world['actors']:
            key,x,y,z,ang,w,d,*_ = row
            if key.startswith(('YardSet','AmbienceEast')) and 149. < x < 391. and 270. < y < 659.:
                g = Frame(None,x,y,z,ang)
                (x0,y0,_),(x1,y1,_) = world['meshes'][key]['bbox']
                if key in ('YardSetCypress','YardSetFig'):
                    x0,y0,x1,y1 = -.54,-.49,.54,.49
                bounds = Polygon([g.pt(u*w,v*d,0.)[:2] for u,v in
                                  ((x0,y0),(x1,y0),(x1,y1),(x0,y1))])
                if mask.intersects(bounds) or work.intersects(bounds):
                    if key.startswith('AmbienceEast'):
                        dx,dy = shifts[int(x),int(y)]
                        move = [key,x+dx,y+dy,round(datum(x+dx,y+dy)-.008,5)]
                        self.moved.append((row[:4],move))
                        kept.append([*move,*row[4:]])
                    else:
                        retired.append(row[:4])
                    continue
            kept.append(row)
        world['actors'] = kept
        return retired


def drape(mesh, surface, area, tone):
    """Use the land mesh's exact diagonals. Keep courtyard holes intact."""
    pieces = sh.get_parts(area)
    pieces = pieces[sh.area(pieces) > .001]
    patches = np.concatenate(list(halves(*eastern_grid(),pieces)))
    rings,owner = sh.get_rings(patches,return_index=True)
    count = sh.get_num_coordinates(rings)
    coords = sh.get_coordinates(rings)
    xy = np.delete(coords, np.cumsum(count)-1, axis=0)
    ends = np.cumsum(count-1,dtype='u4')
    first = np.flatnonzero(np.r_[True,owner[:-1]!=owner[1:],True])
    triangles = []
    start = 0
    for i,j in zip(first,first[1:]):
        stop = int(ends[j-1])
        indices = earcut.triangulate_float64(xy[start:stop],ends[i:j]-start)
        triangles.append(start+indices)
        start = stop
    tris = np.concatenate(triangles).reshape(-1,3)
    points = np.column_stack((xy,ground_z(*xy.T)+.042))
    a,b,c = points[tris].transpose(1,0,2)
    cross = np.cross(b-a,c-a)
    good = cross[:,2] > .000004
    tris = tris[good]
    n = np.zeros_like(points)
    for t in tris.T:
        np.add.at(n,t,cross[good])
    n /= np.maximum(np.linalg.norm(n,axis=1)[:,None],1.e-12)
    ids,ix = np.unique(tris.ravel(),return_inverse=True)
    x,y = xy[ids].T
    wear = tone+.039*np.sin(.32*x-.69*y)+.016*np.cos(1.84*x+.7*y)
    color = np.column_stack((wear*.975,wear,wear*.939,np.ones(len(x))))*255.
    mesh.raw(surface,points[ids],n[ids],xy[ids]/sw.matfactors(surface),
             ix.reshape(-1,3),color,detail=xy[ids])


def paving(lanes):
    """Dry, pale paving with rubbed edges and a dark earth shoulder."""
    edge = lanes.added.intersection(lanes.roads.boundary.buffer(.073,quad_segs=2))
    apron = lanes.added.intersection(lanes.yards)
    edge = edge.difference(apron)
    field = lanes.added.difference(edge.union(apron))
    floor = sw.Piece('FH_EastWalks','Solid',cast=False,df=False)
    drape(floor,'WardEastPaving',field,.854)
    drape(floor,'Dust',edge,.492)
    drape(floor,'Flags',apron,.798)
    floor.save()
