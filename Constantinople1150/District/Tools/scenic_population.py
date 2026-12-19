"""Bake the scenic street and market population, independent of gameplay visits.

A pedestrian owns a fixed costume, cadence and place in a circuit. People on
the same circuit travel at the same speed so dispersed small groups never
rear-end one another. The editor serialises the result into the level.
"""
from collections import Counter
from dataclasses import dataclass
import json
from math import hypot
from random import Random
import struct

import numpy as np
import shapely as shp

import district_land as land
import scenic_lykos as lykos
from stonework import DATA, OUT, digest, emit, seedfor, writebytes

TOKEN = 115091
SQUARES = ('constantine', 'theodosius', 'bous', 'arcadius')
CLOTHES = ('Spinner', 'Baker', 'Potter', 'Pilgrim', 'Spice', 'Seller', 'Widow',
           'Clerk', 'Ceramist', 'Tavern', 'Courier', 'Reader', 'Cloth', 'Gardener',
           'Guest', 'Cook')
FOOT = -.004                 # streetscape.Streets.pathway
GRAVEL = .027                # quarters_roads.mesh
CLEAR = .404                 # centre to road edge, before any lot setback
FILE = 'Scenic.regiapath'


@dataclass
class Route:
    name: str
    points: np.ndarray       # metres, no duplicate closing point
    speed: float             # m/s, zero for a stall
    spacing: float           # nominal distance between people along the circuit
    square: int = 0
    section: int = -1
    yaw: float = 0.
    role: int = 0


def grade(axis, radius):
    """Break before excessively steep banks or exposed steps, keep both ends."""
    xy = shp.get_coordinates(shp.segmentize(axis, .78))
    along = np.gradient(xy, axis=0)
    cross = along[:, ::-1]*[-1., 1.]
    cross *= radius/np.maximum(np.linalg.norm(cross, axis=1, keepdims=True), 1.e-6)
    x,y = np.stack((xy-cross, xy, xy+cross), axis=1).transpose(2, 0, 1)
    z = land.ground_z(x,y)
    run = np.linalg.norm(np.diff(xy, axis=0), axis=1)
    steep = np.abs(np.diff(z, axis=0)).max(axis=1) > .218*run
    blocked = (np.ptp(z,axis=1)>.36*radius) | (z.min(axis=1)<land.SEA+2.)
    blocked |= np.r_[steep,False] | np.r_[False,steep]
    if not blocked.any():
        yield axis
        return
    cut = shp.union_all(shp.buffer(shp.points(xy[blocked]),radius+1.,quad_segs=4))
    for part in shp.get_parts(axis.difference(cut)):
        if part.geom_type == 'LineString' and part.length >= 9.:
            yield part


def ground_loop(line):
    """Sample the rendered triangular terrain under both travelling directions.

    Compress only the height profile. Always retain every plan vertex and the
    turn arcs, so reducing bytes cannot cut through a corner or across a lot.
    """
    xy = shp.get_coordinates(shp.segmentize(line, .35))
    x,y = xy.T
    z = land.ground_z(x,y)+GRAVEL+FOOT
    return compress(line,xy,z)


def compress(line,xy,z):
    """Preserve plan bends and z breaks, dropping redundant intermediate points."""
    d = np.r_[0., np.cumsum(np.linalg.norm(np.diff(xy,axis=0), axis=1))]
    pts = shp.get_coordinates(line)
    knots = np.r_[0.,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    profile = shp.LineString(np.column_stack((d,z))).simplify(.004, preserve_topology=False)
    keep = np.unique(np.searchsorted(d,np.r_[knots,shp.get_coordinates(profile)[:,0]]-1.e-6))
    # Offsets at a shallow elbow can differ by less than a millimetre.
    keep = keep[:-1][np.diff(d[keep])>.015]
    xyz = np.column_stack((xy,z))[keep]
    gap = np.roll(xyz,-1,axis=0)-xyz
    if len(xyz)<5 or (np.abs(gap[:,2])>.244*np.linalg.norm(gap[:,:2],axis=1)).any():
        return None
    return xyz


def streets(survey,layout=None):
    assert survey['metres']=='church' and not survey['collision']
    for section,r in enumerate(survey['streets']):
        if r['category'] not in (1,2):
            continue
        polygon = shp.Polygon(r['footprint'][0],r['footprint'][1:])
        room = polygon
        steps = [shp.Polygon(q) for work in r.get('stone',[]) for q in work['treads']]
        if steps:
            room = room.difference(shp.union_all(steps).buffer(.24))
        for pts in r['paths']:
            key = 'street/%d/%.2f/%.2f' % (r['street'], *pts[0])
            rng = Random(seedfor(key))
            wide = r['category']==1
            radius = min(r['width']*.245,rng.uniform(.68,.91) if wide else rng.uniform(.51,.65))
            # The surveyed footprint is already clear of active architecture,
            # reserved sites, all plots, other road surfaces and furniture.
            axis = shp.LineString(pts).intersection(room.buffer(-radius-CLEAR-.014))
            if axis.is_empty:
                continue
            portions = layout.cut(axis,radius) if layout else ((p,0) for p in shp.get_parts(axis))
            for part,role in portions:
                if part.geom_type!='LineString' or part.length<9.:
                    continue
                for path in grade(part,radius):
                    shape = path.buffer(radius,quad_segs=6)
                    if shape.geom_type!='Polygon' or shape.interiors:
                        continue
                    loop = shape.exterior
                    if not room.contains(loop.buffer(CLEAR,quad_segs=4)):
                        continue
                    xyz = ground_loop(loop)
                    if xyz is None:
                        continue
                    x,y = path.interpolate(.5,normalized=True).coords[0]
                    name = key+'/%.2f/%.2f' % (x,y)
                    busy = hypot(x+175.,y-14.)<490.
                    # Distance here is along the loop, with both sides of
                    # a street contributing walkers to the same frontage.
                    spacing = (16. if wide else 20.) if busy else (24. if wide else 29.)
                    speed = rng.uniform(.94,1.38) if wide else rng.uniform(.86,1.27)
                    if role==lykos.OUTBREAK:
                        speed = rng.uniform(.51,.74)
                        spacing = 14.
                    yield Route(name,xyz,speed,spacing*rng.uniform(.78,1.24),section=section,role=role)


def market_courses(data):
    """Use only bands certified by the forum author and marked customer spots."""
    assert data['frame']=='church' and data['units']=='m' and not data['collision']
    assert sorted(s['id'] for s in data['squares'])==sorted(SQUARES)
    for square in data['squares']:
        number = 1+SQUARES.index(square['id'])
        for course in square['courses']:
            pts = np.asarray(course['points'])
            assert course['loop'] and np.ptp(pts[:,2])<.001
            ring = shp.Polygon(pts[:,:2])
            assert ring.is_valid and course['width']>=2.
            band = ring.exterior.buffer(course['width']*.5)
            radius = min(.695,course['width']*.242)
            for side in (-1,1):
                name = course['id']+('/out' if side==1 else '/in')
                path = ring.buffer(radius*side,quad_segs=6).exterior
                xy = shp.get_coordinates(path)[:-1][::side]
                # Ease sharp turns in the portico. Keep the entire footprint
                # in the verified corridor, including the outside shoulder.
                prior = np.roll(xy,1,axis=0)-xy
                after = np.roll(xy,-1,axis=0)-xy
                def unit(v):
                    return v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1.e-5)
                for reach in (.78,.43,.22,0.):
                    if reach:
                        turn = np.minimum(reach,.31*np.minimum(np.linalg.norm(prior,axis=1),
                                                              np.linalg.norm(after,axis=1)))[:,None]
                        bend = np.stack([xy+turn*((1.-u)**2*unit(prior)+u*u*unit(after))
                                         for u in (0.,.25,.5,.75,1.)],axis=1)
                        trace = shp.LinearRing(bend.reshape(-1,2)).simplify(.005,preserve_topology=False)
                    else:
                        trace = path
                    if band.contains(trace.buffer(.376,quad_segs=6)):
                        break
                else:
                    raise ValueError('Market course outside verified width '+name)
                coords = shp.get_coordinates(trace)[:-1]
                if shp.is_ccw(trace)!=(side>0):
                    coords = coords[::-1]
                xyz = np.column_stack((coords,np.full(len(coords),pts[0,2]+FOOT)))
                rng = Random(seedfor(name))
                yield Route(name,xyz,rng.uniform(.87,1.28),rng.uniform(14.,19.),number)
        for stall in square['stalls']:
            xyz = np.asarray([stall['at']])+[0.,0.,FOOT]
            yield Route(stall['id'],xyz,0.,0.,number,yaw=stall['yaw'])


def pack(routes,models,dead=()):
    """A compact editor stream. Centimetres, little endian, centimetres/sec."""
    payload = bytearray(struct.pack('<ii',lykos.TOKEN if dead else TOKEN,len(routes)))
    if dead:
        extent = max(float(np.linalg.norm(r.points[:,:2]-lykos.SOURCE,axis=1).max())
                     for r in routes if r.role==lykos.OUTBREAK)
        payload += struct.pack('<3f',*(100.*v for v in (*lykos.SOURCE,extent+1.)))
    stats = Counter()
    manifest = []
    for route in routes:
        rng = Random(seedfor('visitors/'+route.name))
        xyz = route.points
        length = float(shp.LinearRing(xyz).length) if route.speed else 0.
        count = max(1,round(length/route.spacing)) if route.speed else 1
        night = round(count*rng.uniform(.15,.31)) if count>1 else int(route.speed and rng.random()<.22)
        if route.speed and route.square:
            night = max(1,night)
        if route.role==lykos.HOME:
            night = 0
        if route.role==lykos.OUTBREAK:
            night = count
        evening = set(rng.sample(range(count),night))
        # Mix irregular gaps with occasional companions, without overtaking.
        gaps = np.array([rng.uniform(.59,1.47) for _ in range(count)])
        for j in range(1,count,3):
            if rng.random()<.58:
                gaps[j] = .145
        gaps *= length/gaps.sum()
        if count>1 and gaps.min()<1.53:
            gaps = 1.53+(length-1.53*count)*gaps/length
        offsets = np.r_[0.,np.cumsum(gaps[:-1])]+rng.uniform(0.,length)
        payload += struct.pack('<3i2f',len(xyz),count,route.square,100.*route.speed,route.yaw)
        payload += (xyz*100.).astype('<f4').tobytes()
        clothes = []
        for j in range(count):
            if not clothes:
                clothes = list(dead if route.role==lykos.OUTBREAK else models)
                rng.shuffle(clothes)
            flags = route.role | int(j in evening) | (2 if not route.speed and rng.random()<.71 else 0)
            phase = float(offsets[j]%length)/length if length else 0.
            payload += struct.pack('<2i3f',clothes.pop(),flags,phase,rng.random(),rng.uniform(.961,1.048))
        manifest.append(dict(id=route.name,section=route.section,forum=route.square,
                             count=count,night=night,metres=round(length,3),points=len(xyz)))
        if route.role:
            manifest[-1]['role'] = route.role
        day = 0 if route.role==lykos.OUTBREAK else count
        stats.update(routes=1,people=day,night=night,points=len(xyz),
                     moving=day if route.speed else 0,forum=count if route.square else 0)
        if dead:
            stats.update(identities=count,lykosHomes=count if route.role==lykos.HOME else 0,
                         lykosDead=count if route.role==lykos.OUTBREAK else 0)
    stats['bytes'] = len(payload)
    if dead and (not stats['lykosHomes'] or not stats['lykosDead']):
        raise ValueError('Lykos requires both day arrivals and after-dark routes')
    return bytes(payload),dict(stats=dict(stats),routes=manifest)


def build(cast,meshes):
    """Run after regular residents, after the quarter and optional square bakes."""
    people = [r['key'] for r in cast['people']]
    models = [people.index(k) for k in CLOTHES]
    sources = {}
    def load(name):
        raw = (OUT/name).read_bytes()
        sources[name] = digest(raw)
        return json.loads(raw)
    if 'QuarterLanes' not in meshes:
        raise ValueError('Scenic streets require the corresponding QuarterLanes geometry')
    survey = load('Quarters.json')
    dead = [people.index(k) for k in lykos.DEAD if k in people]
    if dead and len(dead)!=len(lykos.DEAD):
        raise ValueError('Incomplete Lykos night roster')
    from stonework import chunks
    layout = lykos.Layout(survey,chunks,meshes) if dead else None
    routes = list(streets(survey,layout))
    if layout:
        routes.extend(layout.homes(routes))
        lykos.inspection_route()
    # A quarters-only bake must never reuse an old forum survey on empty land.
    if any(k.startswith('SquareStudy_') for k in meshes):
        squares = load('ForumSquares.json')
        for square in squares['squares']:
            if set(square['meshes'])-set(meshes):
                raise ValueError('Missing meshes for '+square['id'])
        routes.extend(market_courses(squares))
    data,report = pack(routes,models,dead)
    stamp = digest(data)
    report.update(inputs=sources,sha256=stamp)
    writebytes(DATA/FILE,data)
    emit(OUT/'ScenicPopulation.json',report)
    print('Scenic residents',report['stats'],flush=True)
    return dict(file=FILE,sha256=stamp,count=report['stats']['people'],night=report['stats']['night'])
