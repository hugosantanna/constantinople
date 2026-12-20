"""Plan exterior lots from the metric city study, in the church frame.

Re-run only the study's route and block partition. The aerial viewer, baked
fabric, resident lists and browser meshes do not enter the Unreal scene.
"""
from dataclasses import dataclass
from importlib.util import module_from_spec, spec_from_file_location
from math import atan2, cos, degrees, hypot, radians, sin
from pathlib import Path
from random import Random
import sys

import numpy as np
import shapely as shp
from shapely.affinity import rotate
from shapely.geometry import LineString, Polygon, box
from shapely.strtree import STRtree

import district_land as land
import landmark_sites as sites
from galata_sight import foreground
from stonework import rot, seedfor


def streets():
    """Get an independent seed-1150 partition, even on repeated builds."""
    folder = Path(__file__).resolve().parents[2]/'City'/'Source'
    spec = spec_from_file_location('_street_study', folder/'districts.py')
    source = module_from_spec(spec)
    before = sys.path.copy()
    try:
        sys.path.insert(0, str(folder))
        spec.loader.exec_module(source)
    finally:
        sys.path[:] = before
    source.quarter()
    return source


# A stage extension behind the arcade bends beyond the walk in roadworks.py.
# The curtain and old scenic groups share one ShoreStructures mesh whose
# rectangular bounds span a large open hillside. Keep those masks separate.
STREET_END = Polygon([(-233, 104), (-291, 115), (-357, 142), (-426, 195),
                      (-401, 283), (-210, 182), (-199, 164)])
OLD_SHORE = LineString([(433,-365), (439,-324), (446,-289), (501,-140),
                        (509,-68), (478,46), (419,289), (381,473)]).buffer(11.)
LEGACY = (
    STREET_END, OLD_SHORE,
    box(96, -265, 483, 278),        # the first slope and civic silhouettes
    box(-181, -69, -114, 87),       # WesternSteps returns
    box(-151, -111, 96, 69),        # courts and the original northern roofs
    box(18, -292, 111, -62),        # upper road, gardens, cistern and lodging
    box(78, -130, 105, 131),        # terrace lookout and orchards
    box(-145, 117, 26, 191),        # silks and the service side of Zeuxippos
    box(-247, 82, -152, 175),       # older shop courts
)
GROUND = frozenset(('BaseGround', 'GoldenHorn', 'Sykai', 'Propontis', 'SouthSea',
                    'Peninsula', 'Slopes', 'ShoreStructures', 'StreetEnd'))


def protected():
    from grove_site import reservation
    return shp.union_all([Polygon(r['polygon']) for r in sites.reservations()]+
                         [*LEGACY,reservation()])


def placed_bounds(actors, meshes):
    """True oriented bounds of actors, regardless of the authored pivot."""
    selected = [r for r in actors if r[0] not in GROUND]
    if not selected:
        return [], []
    transforms = np.asarray([r[1:8] for r in selected])
    xy = transforms[:, :2]
    dims = np.asarray([meshes[r[0]]['bbox'] for r in selected])[:, :, :2]
    extent = dims*transforms[:, None, 4:6]
    x = extent[:, [0, 1, 1, 0], 0]
    y = extent[:, [0, 0, 1, 1], 1]
    angle = np.radians(transforms[:, 3:4])
    c, s = np.cos(angle), np.sin(angle)
    corners = np.stack((x*c-y*s, x*s+y*c), axis=-1)+xy[:, None, :]
    # Very thin elements such as a standing sign still deserve clearance.
    return [r[0] for r in selected], shp.convex_hull(shp.multipoints(corners))


def existing(actors, meshes, area):
    names, shapes = placed_bounds(actors, meshes)
    # Surface overlays for an entire river, wall, road or aqueduct can
    # enclose neighbourhoods in their AABB. Their protected polygons carry
    # the useful extents. Keep small architectural outliers individually.
    if not names:
        return []
    bounds = shp.bounds(shapes)
    local = np.max(bounds[:, 2:]-bounds[:, :2], axis=1) < 260.
    shp.prepare(area)
    return shapes[local & ~shp.contains(area, shapes)]


def zone(x, y, near_avenue, horn):
    if x > -118 and y < -611:
        return 'Acropolis'
    if x > 110:
        return 'Mangana' if y < 0 else 'East gardens'
    if x < -3700 and y < -395:
        return 'Blachernae'
    if horn < 315:
        return 'Golden Horn'
    if near_avenue < 153:
        return 'Mese'
    if x > -1080 and y < 240:
        return 'First hill'
    if x > -1430 and y >= 240:
        return 'Marmara'
    if x < -2750 and y > 2440:
        return 'Stoudios'
    if x < -3480:
        return 'Western gardens'
    return 'Lykos'


@dataclass
class Lot:
    block: int
    zone: str
    seed: int
    x: float
    y: float
    yaw: float
    width: float
    depth: float
    levels: int               # 0 denotes a planted court
    near: bool
    z: float = 0.

    def corners(self):
        # 9 x 7 m body in a 10.5 x 8.8 m oriented envelope. The clearance
        # includes projecting roofs, blinds, gallery rails and the door step.
        hw = self.width*.5
        hd = self.depth*.5
        a = radians(self.yaw)
        c, s = cos(a), sin(a)
        return [(self.x+u*c-v*s, self.y+u*s+v*c)
                for u, v in ((-hw,-hd), (hw,-hd), (hw,hd), (-hw,hd))]

    def door(self, at=3.5):
        a = radians(self.yaw)
        k = self.seed%8
        u = DOORS[k]*self.width/10.5
        v = at*self.depth/8.8
        return [self.x+u*cos(a)-v*sin(a), self.y+u*sin(a)+v*cos(a)]


DOORS = (-2.31, .0, 2.02, -1.83, .0, 2.22, -2.14, .0)


def propose(source):
    """Draw irregular frontages along genuine block edges, then back courts."""
    blocks, candidates, gardens = [], [], []
    for index, (block, density) in enumerate(source.blocks):
        p = rotate(block, -33.5, origin=(0., 0.))
        blocks.append(p)
        if p.area < 96.:
            continue
        centre = p.representative_point()
        x, y = centre.coords[0]
        axis = block.representative_point()
        district = zone(x, y, source.avenue.distance(axis), source.hornline.distance(axis))
        rng = Random(seedfor('court/%d/%d' % (round(x*100), round(y*100))))
        distance = hypot(x+88., y-64.)
        close = distance < 910.
        # Lay several houses along a chosen side. Let the other sides of a
        # rural or institutional block thin into gardens instead of isolated
        # houses at a constant spacing across the entire peninsula.
        build = close or rng.random() < .23+.82*density
        # Thin the ridge around the institutions on the first hill. Large
        # compounds, green courts and roof gaps matter in the port view.
        if district == 'Acropolis':
            build = build and rng.random()<.53
        ring = p.simplify(.44).exterior
        sides = list(zip(ring.coords, list(ring.coords)[1:]))
        sides.sort(key=lambda q: -hypot(q[1][0]-q[0][0], q[1][1]-q[0][1]))
        for i, ((u,v),(r,t)) in enumerate(sides if build else []):
            length = hypot(r-u, t-v)
            if length < 8.6:
                break
            if i and rng.random() > (.92 if close else .35+.45*density):
                continue
            angle = atan2(t-v, r-u)
            c, s = cos(angle), sin(angle)
            orientation = 1 if ring.is_ccw else -1
            yaw = degrees(angle) + (180. if orientation > 0 else 0.)
            step = rng.uniform(.12, 1.63)
            while length-step >= 8.43:
                w = min(length-step, rng.uniform(8.54, 13.76))
                d = rng.uniform(7.32, 10.29)
                setback = rng.uniform(.37, 1.69) if close or density > .61 else rng.uniform(1.25, 5.14)
                along = step+w*.5
                offset = (setback+d*.5)*orientation
                a = u+c*along-s*offset
                b = v+s*along+c*offset
                n = rng.choice((1,2,2,2,3,3) if density > .69 else (1,1,2,2,3)
                               if density > .40 else (1,1,1,2))
                if district in ('East gardens', 'Mangana', 'Acropolis'):
                    n = min(n, 2)
                detail = (-515 < a < 395 and -393 < b < 556) or (
                    96 < a < 390 and -489 < b < -276)
                candidates.append(Lot(index, district, rng.getrandbits(32), a, b,
                                      yaw+rng.uniform(-2.3, 2.3), w, d, n, detail))
                step += w+rng.uniform(.12, 1.14 if close else 2.56)
        if p.area < 165.:
            continue
        # Reserve a pocket garden in the centre. Some unbuilt parcels carry
        # several fruit trees along the long boundary or a small orchard.
        if rng.random() < (.92 if close else .72):
            (a,b),(u,v) = sides[0]
            yaw = degrees(atan2(v-b, u-a))
            for i in range(1 if build else 3):
                dx, dy = rot((0.,-11.6,11.6)[i], rng.uniform(-1.,1.), yaw)
                gardens.append(Lot(index, district, rng.getrandbits(32), x+dx, y+dy, yaw,
                                   rng.uniform(7.8,11.1), rng.uniform(6.9,9.1), 0, close))
    return np.asarray(blocks, dtype=object), candidates+gardens


def unique(shapes):
    """Prefer the first valid frontage. Courtyard candidates come last."""
    a, b = STRtree(shapes).query(shapes, predicate='dwithin', distance=.14)
    neighbors = [[] for _ in shapes]
    for i, j in zip(a, b):
        if i < j:
            neighbors[i].append(j)
    keep = np.ones(len(shapes), bool)
    for i, near in enumerate(neighbors):
        if keep[i] and near:
            keep[near] = False
    return keep


def fit(candidates, blocks, avoid):
    """Fit eaves and porch to the lot, then sample the rendered triangulation."""
    corners = np.asarray([q.corners() for q in candidates])
    polygons = shp.polygons(corners)
    shp.prepare(blocks)
    ids = np.array([q.block for q in candidates])
    inside = shp.contains(blocks[ids], polygons)
    free = inside.copy()
    free[avoid.query(polygons, predicate='dwithin', distance=.91)[0]] = False
    ix = np.flatnonzero(free)
    p = corners[ix]
    middle = (p+np.roll(p,-1,axis=1))*.5
    doors = np.asarray([candidates[j].door() for j in ix])
    samples = np.concatenate((p,middle,p.mean(axis=1,keepdims=True),doors[:,None,:]), axis=1)
    x,y = samples.transpose(2,0,1)
    z = land.ground_z(x,y)
    dry = land.dry(x,y,2.).all(axis=1)
    # Door at local +Y. Keep it close to grade even on a falling site. A
    # deep stone foot takes the change in level on the other three sides.
    door = z[:,9]
    detail = np.array([candidates[j].near for j in ix])
    garden = np.array([not candidates[j].levels for j in ix])
    limit = np.where(garden, .97, np.where(detail, 1.68, 2.15))
    gentle = (np.ptp(z, axis=1)<limit) & ((z.max(axis=1)-door)<1.13)
    valid = np.flatnonzero(dry & gentle)
    select = valid[unique(polygons[ix[valid]])]
    result = []
    for j in select:
        lot = candidates[ix[j]]
        lot.z = float(door[j]+.026 if lot.levels else z[j,8]-.117)
        result.append(lot)
    report = dict(candidates=len(candidates), inside=int(inside.sum()),
                  vacant=len(ix), dry=int(dry.sum()), graded=len(valid), retained=len(result))
    return result, report


def plan(actors=(), meshes=None, *, with_blocks=False):
    source = streets()
    reserved = protected()
    outliers = existing(actors, meshes, reserved)
    barriers = [reserved, *outliers]
    # Keep the preview from the lower road without moving either anchor.
    # A skyline limit belongs to houses and trees, never to paving.
    skyline = foreground(sites.local)
    blocks, candidates = propose(source)
    lots, stats = fit(candidates, blocks, STRtree([*barriers, skyline]))
    stats.update(blocks=len(blocks), sourceRoads=len(source.street_pois),
                 reservations=len(sites.reservations()), outliers=len(outliers))
    data = lots, stats, source.street_pois, barriers
    return (*data,blocks) if with_blocks else data
