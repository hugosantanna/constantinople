"""Spatial partition and doorway walks for the Lykos gameplay district.

The ward is derived from quarters_plan.zone in the church frame. The
source exclusion covers the entire separate playable compound and apron.
"""
from math import atan2, degrees, hypot
from random import Random

import numpy as np
import shapely as shp
from shapely.affinity import rotate

import district_land as land
import landmark_sites as sites
from stonework import seedfor

SOURCE = (-4379.,776.)
COMPOUND = (-4446.,669.,-4312.,836.)
DEAD = ('GraveWalker','VaultWarden','TombBearer','AshShroud')
HOME = 4
OUTBREAK = 8
TOKEN = 115092


def territory():
    """Match the street partition, including the Upper Lykos western reach."""
    geo = sites.geography()
    city = rotate(geo.city,-33.5,origin=(0.,0.))
    avenues = shp.MultiLineString([[sites.local(*p) for p in line] for _,line in geo.main_routes])
    horn = shp.LineString([sites.local(*p) for p in geo.horn])
    bounds = shp.union_all([shp.box(-3480.,-3800.,-1080.,240.),
                            shp.box(-3480.,240.,-1430.,2440.),
                            shp.box(-2750.,2440.,-1430.,5050.),
                            shp.box(-4918.,594.,-3480.,1210.)])
    return bounds.intersection(city).difference(avenues.buffer(153.)).difference(horn.buffer(315.))


def reservations():
    return shp.union_all([shp.box(*COMPOUND),*[shp.Polygon(r['polygon']) for r in sites.reservations()]])


def leaf_hulls(lots,angle):
    """Project each board, strap and knob about its actual outboard hinge.

    valley_banks.frontage places both leaves 77 mm beyond the front plane.
    The day and night populations avoid both terminal poses. No one roams
    here during the intervening closing swing.
    """
    houses = [r for r in lots if r['levels'] and r['zone']=='Lykos']
    if not houses:
        return []
    sx,sy = np.asarray([r['pose'][4:6] for r in houses]).T
    centre = np.asarray([r['door'][:2] for r in houses])
    normal = np.asarray([r['facing'] for r in houses])-centre
    normal /= np.linalg.norm(normal,axis=1,keepdims=True)
    across = normal[:,::-1]*[1.,-1.]
    half = np.asarray([(.61,.855,.515,.72)[r['seed']%4] for r in houses])*sx
    c,s = np.cos(np.radians(angle)),np.sin(np.radians(angle))
    hulls = []
    for sign in (1.,-1.):
        corners = []
        for x0,x1,y0,y1 in ((.001,.983,-.026,.026),(.0,.74,.0235,.0505),(.8505,.9235,.0165,.0775)):
            for u,v in ((x0,y0),(x0,y1),(x1,y1),(x1,y0)):
                x = sign*(u*half*c-v*sy*s-half)
                y = .077+u*half*s+v*sy*c
                corners.append(centre+across*x[:,None]+normal*y[:,None])
        hulls.append(shp.convex_hull(shp.multipoints(np.stack(corners,axis=1))))
    return np.concatenate(hulls)


def inspection_route():
    """Paired fixed aerial and low road views at both ends of the district."""
    from stonework import inspection,stop
    sites = [
        ('Approach',-4248.,739.,22.,-21.,137.,74.),
        ('UpperLane',-4138.8046,826.3903,2.40,-2.,-74.625,76.),
        ('Valley',-3274.,863.,20.,-14.,-35.,75.),
        ('WestRoad',-3164.0461,813.6347,4.60,-4.,146.328,76.),
        ('Courts',-1880.,396.,35.,-28.,-103.,79.),
        ('NorthRoad',-2030.0056,345.8795,2.40,-2.,-78.18,76.),
        ('EastLane',-1466.6363,120.8483,2.40,-2.,-117.363,76.),
        ('LowerSlope',-2260.,2181.,52.,-26.,-77.,82.)]
    views = []
    for night in (False,True):
        for name,x,y,rise,pitch,yaw,lens in sites:
            z = round(float(land.ground_z(x,y))+rise-1.699,5)
            views.append(stop(name+('Night' if night else 'Day'),x,y,z,pitch,yaw,1.65,True,night)+[lens])
    inspection('LykosStreets',views)
    return views


class Layout:
    def __init__(self,survey,actors,meshes):
        self.ward = territory()
        self.excluded = reservations()
        self.allowed = self.ward.difference(self.excluded.buffer(.44))
        self.source = shp.box(*COMPOUND)
        shp.prepare(self.allowed)
        shp.prepare(self.ward)
        self.lots = survey['lots']
        self.gravel = np.array([shp.Polygon(s['footprint'][0],s['footprint'][1:])
                                for s in survey['streets']])
        self.roads = shp.STRtree(self.gravel)
        self.paths = shp.STRtree([shp.LineString(p) for r in survey['streets'] for p in r['paths']])
        # QuarterHill houses have only a shallow inset exterior door panel.
        # A centre can reach its own front threshold but must stay outside.
        blockers = [shp.Polygon(r.get('footprint',r['envelope'])) for r in self.lots]
        for pose in (0.,158.):
            blockers.extend(leaf_hulls(self.lots,pose))
        blockers.extend(shp.Polygon(r['envelope']) for r in survey.get('furnishings',[]))
        blockers.extend(shp.Polygon(t).buffer(.24) for r in survey['streets']
                        for step in r.get('stone',[]) for t in step['treads'])
        if actors:
            from quarters_plan import placed_bounds
            extra = [a for a in actors if not a[0].startswith(('Quarter','YardSet','SquareStudy_','ValleyDoor','LykosHouseBody','LykosRelief'))]
            _,hulls = placed_bounds(extra,meshes)
            if len(hulls):
                b = shp.bounds(hulls)
                local = np.max(b[:,2:]-b[:,:2],axis=1)<260.
                blockers.extend(hulls[local & shp.intersects(self.ward,hulls)])
        self.obstacles = shp.STRtree(blockers)

    def cut(self,axis,radius):
        """Return intact unaffected routes. Split a shared street at each border."""
        margin = radius+.47
        if not self.ward.dwithin(axis,margin):
            yield from ((p,0) for p in shp.get_parts(axis))
            return
        zone = self.ward.intersection(shp.box(*axis.bounds).buffer(margin+2.))
        parts = axis.difference(zone.buffer(margin)).difference(self.source.buffer(margin))
        yield from ((p,0) for p in shp.get_parts(parts))
        inside = self.allowed.intersection(shp.box(*axis.bounds).buffer(margin+2.))
        for path in shp.get_parts(axis.intersection(inside.buffer(-margin))):
            yield path,OUTBREAK

    def choices(self,house,rng):
        """Prefer the local gravel lane, with a return in front of the house."""
        door = np.asarray(house['door'][:2])
        outward = np.asarray(house['facing'])-door
        outward /= np.linalg.norm(outward)
        side = outward[::-1]*[-1.,1.]
        first = door+outward*1.16
        sign = rng.choice((-1.,1.))
        here = shp.Point(door)
        neighbour = self.paths.geometries[self.paths.nearest(here)]
        target = np.array(neighbour.interpolate(neighbour.project(here)).coords[0])
        dist = np.linalg.norm(target-door)
        if 3.6<dist<11.8 and (target-door)@outward>.88*dist:
            station = neighbour.project(here)
            direction = np.asarray(neighbour.interpolate(station+1.).coords[0])-np.asarray(
                neighbour.interpolate(max(0.,station-1.)).coords[0])
            direction /= max(.0001,np.linalg.norm(direction))
            stop = target-outward*1.18
            for way in (sign,-sign):
                yield [first,stop,stop+direction*way*rng.uniform(5.5,10.4)]
        v = rng.uniform(3.3,6.5)
        for way in (sign,-sign):
            corner = door+outward*v
            yield [first,corner,corner+outward*rng.uniform(-.74,1.4)+side*way*rng.uniform(5.6,10.8)]
        yield [first,door+outward*rng.uniform(5.7,9.2)]

    def elevation(self,loop,door):
        from scenic_population import FOOT, GRAVEL, compress
        xy = shp.get_coordinates(shp.segmentize(loop,.34))
        z = land.ground_z(*xy.T)
        if z.min()<land.SEA+2.2:
            return None
        near = self.roads.query(loop,predicate='dwithin',distance=.31)
        if len(near):
            paving = shp.union_all(self.gravel[near])
            gap = shp.distance(shp.points(xy),paving.boundary)
            signed = np.where(shp.contains_xy(paving,*xy.T),gap,-gap)
            z += GRAVEL*np.clip(.5+signed/.45,0.,1.)
        run = np.linalg.norm(np.diff(xy,axis=0),axis=1)
        if run.min()<.01 or (abs(np.diff(z))>.22*run).any():
            return None
        points = compress(loop,xy,z+FOOT)
        if points is None:
            return None
        return np.roll(points,-np.argmin(np.linalg.norm(points[:,:2]-door,axis=1)),axis=0)

    def homes(self,routes):
        """One short measured front walk for each selected, accessible house."""
        from scenic_population import Route
        roads = shp.STRtree([shp.LinearRing(r.points) for r in routes if r.role==OUTBREAK])
        # Keep the search local. A loop can touch a neighbouring block, so
        # use each traversed grid cell rather than the lot's centre cell.
        cells = {}
        def cells_of(loop):
            x0,y0,x1,y1 = loop.bounds
            return [(i,j) for i in range(int((x0-1.)//24),int((x1+1.)//24)+1)
                          for j in range(int((y0-1.)//24),int((y1+1.)//24)+1)]
        for h in self.lots:
            if not h['levels'] or h['zone']!='Lykos':
                continue
            door = np.asarray(h['door'][:2])
            if not self.allowed.contains(shp.Point(door)):
                continue
            key = 'lykos/%d/%d' % (h['block'],h['seed'])
            rng = Random(seedfor(key))
            for axis in self.choices(h,rng):
                lane = shp.LineString(axis).buffer(.54,quad_segs=5)
                if lane.geom_type!='Polygon' or lane.interiors:
                    continue
                loop = lane.exterior
                if not self.allowed.contains(lane.buffer(.436,quad_segs=3)):
                    continue
                if self.obstacles.query(loop,predicate='dwithin',distance=.439).size:
                    continue
                occupied = cells_of(loop)
                if any(loop.dwithin(other,.87) for cell in occupied for other in cells.get(cell,())):
                    continue
                points = self.elevation(loop,door)
                if points is None:
                    continue
                if loop.length>49. or hypot(*(points[0,:2]-door))>.68:
                    continue
                for cell in occupied:
                    cells.setdefault(cell,[]).append(loop)
                angle = degrees(atan2(*(door-points[0,:2])[::-1]))
                # Each day course closes in front of one actual surveyed
                # threshold. The last approach ends there at dusk.
                yield Route(key,points,rng.uniform(1.,1.32),100.,yaw=angle,role=HOME)
                # A night roaming course may reuse an empty frontage, but
                # never share space with the longer through-road patrols.
                near_source = hypot(*(door-SOURCE))<300.
                if (near_source or rng.random()<.66) and not roads.query(
                        loop,predicate='dwithin',distance=.91).size:
                    yield Route(key+'/night',points[::-1],rng.uniform(.48,.71),100.,role=OUTBREAK)
                break
