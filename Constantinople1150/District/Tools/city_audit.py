"""Read-only cross-checks for the district. See Docs/CityAudit.md.

The audit deliberately imports none of the placement, terrain, landmark,
mapping, character or route generators. Its inputs are the exported records
and binary geometry. No Unreal, graphics driver or network is needed.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import struct
import sys

import numpy as np
from pyproj import Geod
import shapely as geo


# Independent review controls from the project's CC0 geographic snapshot.
# Pin centres are map hints. Distances are planning choices (D), not surveys.
# The first ten were missing or incomplete in the original 87 protections.
# The ID of a protecting zone can change when several pins share a complex.
WATCH = {
    'Q8082507':   ('Şeyh Süleyman', 20),
    'Q608787':    ('Krisei', 34),
    'Q246275':    ('Vefa Kilise', 25),
    'Q116142628': ('Zeyrek cistern', 37),
    'Q1572506':   ('Hırâmî', 17),
    'Q514563':    ('Sancaktar', 18),
    'Q135429361': ('Gülhane ruins', 25),
    'Q3407358':   ('Hodegon proposal', 35),
    'Q135429377': ('Mangana east', 35),
    'Q135430023': ('Mangana cistern', 35),
    'Q12506':     ('Hagia Sophia', 42),
    'Q736676':    ('Hagia Eirene', 30),
    'Q197094':    ('Pantokrator', 38),
    'Q586568':    ('Holy Apostles', 50),
    'Q1144576':   ('Sergios and Bakchos', 22),
    'Q1551419':   ('Stoudios', 24),
    'Q849489':    ('Chora', 20),
    'Q2424612':   ('Lips', 18),
    'Q3320332':   ('St George at Mangana', 30),
    'Q475338':    ('Great Palace', 20),
    'Q216511':    ('Basilica cistern', 35),
    'Q763854':    ('Theodosian obelisk', 22),
    'Q588892':    ('Serpent column', 18),
    'Q742474':    ('Masonry obelisk', 22),
    'Q139437125': ('Sphendone', 12),
    'Q952924':    ('Valens', 14),
    'Q592270':    ('Golden Gate', 30),
    'Q1247287':   ('Constantine', 40),
    'Q285236':    ('Marcian', 18),
    'Q91274':     ('Later Galata Tower', 15),
    'Q12885210':  ('Yeraltı / Kastellion', 22),
}
# Also guard broad precincts and transport corridors without point anchors.
REQUIRED = set("""sophia eirene chalke senate augustaion imperial-court palace
    hippodrome regia mese golden-branch northwest-branch land-wall blachernae-wall
    horn-wall marmara-wall chain kastellion galata-tower mangana-gate sea-road
    golden-gate valens george zeuxippos milion basilica philoxenos pantokrator
    blachernae boukoleon aetius aspar mocius eleutherios julian prosphorion
    neorion""".split())
GEOD = Geod(ellps='WGS84')


def require(test, message):
    if not np.all(test):
        raise ValueError(message)


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def local(lon, lat):
    """Obtain radius and true azimuth directly, independent of the map CRS code."""
    azimuth, _, distance = GEOD.inv(28.98, 41.008333, lon, lat)
    a = math.radians(azimuth - 123.5)
    return geo.Point(distance * math.cos(a), distance * math.sin(a))


def controls(source):
    positions = defaultdict(set)
    for item in read(source)['results']['bindings']:
        key = item['item']['value'].rsplit('/', 1)[-1]
        coord = item['coord']['value']
        if not coord.startswith('Point(') or not coord.endswith(')'):
            continue
        positions[key].add(tuple(map(float, coord[6:-1].split())))
    # Do not silently accept a changed gazetteer with ambiguous control points.
    for key in WATCH:
        require(len(positions[key]) == 1, f'{key} absent or ambiguous in gazetteer')
    return {k: local(*next(iter(pts))) for k, pts in positions.items() if len(pts) == 1}


class Audit:
    def __init__(self, mode):
        self.data = dict(mode=mode, failures=[], warnings=[], observations=[], inputs={})

    def check(self, ok, message):
        if not np.all(ok):
            self.data['failures'].append(message)

    def note(self, message):
        self.data['observations'].append(message)

    def warn(self, message):
        self.data['warnings'].append(message)

    def load(self, path):
        blob = path.read_bytes()
        self.data['inputs'][path.name] = sha256(blob).hexdigest()
        return json.loads(blob.decode('utf-8-sig'))


class Scene:
    def __init__(self, root, manifest):
        self.folder = root / 'District/Art/Scene'
        self.prototypes = None
        self.world = manifest
        self.mismatches = set()
        self.actors = defaultdict(list)
        for actor in manifest['actors']:
            self.actors[actor[0]].append(actor)

    def single(self, name):
        require(len(self.actors[name]) == 1, f'Expected exactly one placement of {name}')
        return self.actors[name][0]

    def mesh(self, name, scenic=False):
        """Read the serialized game vertices, including join edits, in metres."""
        info = self.world['meshes'][name]
        if scenic:
            require(not info['collision'] and not info['proxy'], f'{name} has collision')
        path = self.folder / (name + '.regia')
        if self.prototypes is not None and not path.exists():
            path = self.prototypes / path.name
        data = path.read_bytes()
        version, nv, nf, nm = struct.unpack_from('<4i', data)
        require(version == 115023 and min(nv, nf, nm) > 0 and
                len(data) == 16 + nv * 44 + nf * 16 and
                nf == info['triangles'] and nm == len(info['materials']), f'{name} binary layout')
        metadata = {k: v for k, v in info.items() if k != 'hash'}
        stamp = sha256(json.dumps(metadata, sort_keys=True).encode())
        stamp.update(data)
        if stamp.hexdigest() != info['hash']:
            self.mismatches.add(name)
        vertices = np.ndarray((nv, 3), dtype='<f4', buffer=data, offset=16, strides=(44, 4))
        faces = np.frombuffer(data, offset=16 + 44 * nv, dtype='<i4').reshape(nf, 4)
        require(np.isfinite(vertices).all() and faces.min() >= 0 and
                faces[:, :3].max() < nv and faces[:, 3].max() < nm, f'{name} vertices or indices')
        return vertices, faces

    def verify(self, audit):
        if self.mismatches:
            names = ', '.join(sorted(self.mismatches))
            audit.check(False, f'{len(self.mismatches)} mesh hashes disagree with manifest. {names}')

    def placed(self, name, scenic=False):
        v, f = self.mesh(name, scenic)
        return transform(v, self.single(name)), f


def transform(vertices, actor):
    x, y, z, yaw, sx, sy, sz = actor[1:8]
    a = math.radians(yaw)
    c, s = math.cos(a), math.sin(a)
    u, v, w = (vertices * [sx, sy, sz]).T
    return np.column_stack((x + u*c - v*s, y + v*c + u*s, z + w))


def registry(audit, records, pins):
    zones = {r['id']: geo.Polygon(r['polygon']) for r in records}
    require(len(zones) == len(records), 'Duplicate reserve ID')
    missing = REQUIRED - zones.keys()
    audit.check(not missing, f'Missing strategic reserves {sorted(missing)}')
    for row in records:
        name = row['id']
        zone = zones[name]
        require(zone.is_valid and zone.area > 0 and zone.covers(geo.Point(row['centre'])),
                f'Invalid geometry or misplaced centre for {name}')
        audit.check(row['grade'] in tuple('ABCDE') and all(row[k] for k in ('source', 'period', 'support')),
                    f'{name} lacks location evidence')
        if row['meshes']:
            audit.check(row['model_grade'] in tuple('ABCDE') and row['representation'].startswith('scenic'),
                        f'{name} lacks a separate model grade or scenic label')
        for key in row['source'].split():
            if key.startswith('Q') and key[1:].isdigit():
                audit.check(key in pins and zone.covers(pins[key]), f'{name} misses cited pin {key}')
    audit.check(any(r['id'] == 'galata-tower' and r['status'] == 'comparison'
                    and '14th' in r['period'] for r in records), 'Later Galata Tower lacks its date warning')
    audit.note(f'{len(zones)} reserves. All distances below are game metres.')
    return zones


def pin_clearance(audit, pins, zones, lots, streets, faces, gradients):
    """Check independent discs even if someone deletes or shrinks a reserve."""
    union = geo.union_all(list(zones.values()))
    lot_tree = geo.STRtree(lots)
    road_tree = geo.STRtree(streets)
    surface = geo.STRtree(faces)
    rows = {}
    for key, (label, radius) in WATCH.items():
        p = pins[key]
        lot_id = lot_tree.nearest(p)
        lot_gap = p.distance(lots[lot_id])
        road_gap = min(p.distance(streets[road_tree.nearest(p)]), p.distance(faces[surface.nearest(p)]))
        protected = union.covers(p) and p.distance(union.boundary) >= radius
        nearby = surface.query(p, predicate='dwithin', distance=70.)
        values = gradients[nearby]
        steepest = round(float(np.nanmax(values)) * 100., 2) if np.isfinite(values).any() else None
        rows[key] = dict(label=label, xy=[round(p.x, 2), round(p.y, 2)], radius=radius,
                         protected=bool(protected), lot=round(lot_gap, 3), road=round(road_gap, 3),
                         peak_road_gradient_pct_70m=steepest)
        audit.check(protected and min(lot_gap, road_gap) > radius,
                    f'{key} {label} ({p.x:.1f},{p.y:.1f}) needs {radius} m. '
                    f'Protected={protected}, nearest lot {lot_gap:.2f}, road {road_gap:.2f}.')
    audit.data['pins'] = rows
    audit.note(f'{len(rows)} independently projected control points, including ten additional sites.')


def housing(audit, scene, lots, envelopes):
    """Enclose every oriented prototype and trim in its declared lot.

    This tests the binary mesh bounds, deliberately ignoring exported bboxes.
    A contained rectangle also bounds every projected face of the model.
    """
    poses = {tuple(q['pose']): i for i, q in enumerate(lots)}
    require(len(poses) == len(lots), 'Duplicate lot poses')
    models, trim = Counter(), Counter()
    heights, pans = [], Counter()
    for name, actors in scene.actors.items():
        if not name.startswith('Quarter') or name in ('QuarterLanes', 'QuarterSteps'):
            continue
        vertices, faces = scene.mesh(name, scenic=True)
        actual = vertices[np.unique(faces[:, :3])]
        lo, hi = actual.min(0), actual.max(0)
        xy = np.array([[lo[0], lo[1]], [hi[0], lo[1]], [hi[0], hi[1]], [lo[0], hi[1]]])
        keys = [tuple(a[1:8]) for a in actors]
        require(all(key in poses for key in keys), f'{name} placement absent from survey')
        ids = [poses[key] for key in keys]
        x, y, z, angle, sx, sy, sz = np.array(keys).T[:, :, None]
        c, s = np.cos(np.radians(angle)), np.sin(np.radians(angle))
        u, v = sx * xy[:, 0], sy * xy[:, 1]
        bounds = geo.polygons(np.stack((x + c*u - s*v, y + s*u + c*v), axis=-1))
        audit.check(geo.covers(envelopes[ids], bounds), f'{name} extends outside a lot')
        if name.startswith('QuarterJoinery'):
            trim.update(keys)
            continue
        base = name.split('_Join')[0]
        models.update((base, key) for key in keys)
        if not base.startswith(('QuarterHome', 'QuarterHill')):
            continue
        materials = scene.world['meshes'][name]['materials']
        used = {materials[m] for m in np.unique(faces[:, 3])}
        for i, h in zip(ids, (sz * hi[2]).ravel()):
            q = lots[i]
            require(set(q['finishes']) <= used, f'{base} declares an unused wall or roof surface')
            pans[q['finishes'][2]] += 1
            # A crest cap and ridge beams may project above the recorded tile line.
            ridge = max(p[2] for p in q['ridge']) - q['pose'][2]
            require(-.001 <= h-ridge <= .35 and 3. < h < 13., f'{base} height vs ridge or range')
            heights.append(h)
    audit.check(models == Counter((q['model'], tuple(q['pose'])) for q in lots), 'Actor/survey mismatch')
    audit.check(trim == Counter(tuple(q['pose']) for q in lots if q['model'].startswith('QuarterHome')),
                'Missing or extra joinery')
    require(bool(heights), 'No houses measured')
    audit.data['roof_material_counts'] = dict(pans)
    audit.note(f'{len(heights):,} houses, {len(lots)-len(heights):,} planted lots. '
               f'Top above pivot {min(heights):.2f}–{max(heights):.2f} m. '
               f'{len(pans)} roof materials. Lit colour untested.')


def road_heights(xy, tree, triangles):
    """Vertical ray against the gravel, including the edge under an overlay."""
    sample, face = tree.query(geo.points(xy), predicate='intersects')
    a, b, c = triangles[face].transpose(1, 0, 2)
    x, y = (xy[sample] - a[:, :2]).T
    bx, by, bz = (b-a).T
    cx, cy, cz = (c-a).T
    z = a[:, 2] + (bz*(x*cy-y*cx) + cz*(bx*y-by*x)) / (bx*cy-cx*by)
    heights = np.full(len(xy), -np.inf)
    np.maximum.at(heights, sample, z)
    require(np.isfinite(heights), 'Door apron or stone end misses the actual road')
    return heights


def approaches(audit, scene, survey, lanes, faces, triangles, reserved, plots):
    tree = geo.STRtree(faces)
    rows = [lot for lot in survey['lots'] if 'access' in lot]
    audit.check(len(rows) == survey['stats'].get('entries', 0), 'Incorrect direct link count')
    if rows:
        doors = np.array([lot['door'] for lot in rows])
        links = np.array([lot['access']['path'] for lot in rows])
        audit.check(np.linalg.norm(links[:, 0] - doors[:, :2], axis=1) < .001, 'Path starts off threshold')
        # Probe just inside the flared wear. The very end of the road may
        # be on a tessellation seam after float conversion.
        apron = .99*links[:, 1] + .01*links[:, 2]
        delta = road_heights(apron, tree, triangles) - doors[:, 2]
        road_heights(links[:, 2], tree, triangles)
        audit.note(f'{len(rows)} door aprons. Largest absolute difference from door datum '
                   f'{np.max(abs(delta))*1000.:.0f} mm.')
        if np.max(abs(delta)) > .20:
            audit.warn('Door apron differs from door datum by over 200 mm.')
    runs = [run for street in survey['streets'] for run in street.get('stone', [])]
    require(bool(runs) == ('QuarterSteps' in scene.actors), 'Stone surface and schedule disagree')
    if not runs:
        return
    v, f = scene.placed('QuarterSteps', scenic=True)
    projected = geo.convex_hull(geo.multipoints(v[f[:, :3], :2]))
    audit.check(not reserved.query(projected, predicate='intersects').size, 'Stonework in reserve')
    audit.check(not plots.query(projected, predicate='intersects').size, 'Stonework enters lot')
    mats = scene.world['meshes']['QuarterSteps']['materials']
    top = np.isin(f[:, 3], [i for i, m in enumerate(mats) if m in ('Steps', 'Flags')])
    panels = np.concatenate([run['treads'] for run in runs])
    shapes = geo.polygons(panels[:, :, :2])
    # Count real top triangles at each panel and compare occupied area.
    # A survey with four corner points but a missing half must not pass.
    tile = projected[top]
    centres = geo.centroid(tile)
    i, j = geo.STRtree(shapes).query(centres, predicate='within')
    require(len(np.unique(i)) == len(tile) == len(i), 'Unrecorded stone or duplicate panel')
    corners = v[f[top, :3]][i]
    distances = np.linalg.norm(panels[j][:, None] - corners[:, :, None], axis=-1)
    audit.check(distances.min(axis=2) < .001, 'Stone position or height disagrees with survey')
    occupied = np.bincount(j, weights=geo.area(tile)[i], minlength=len(panels))
    audit.check(np.abs(occupied-geo.area(shapes)) < .002, 'Missing or excess stone surface')
    idx = geo.STRtree(lanes).query(centres, predicate='within')[0]
    audit.check(len(np.unique(idx)) == len(tile), 'Stone surface outside road')
    # Sample the centre at each end, where a short internal riser can
    # still leave a much taller step to the unmodified road.
    ends = np.array([[run['treads'][0][:2], run['treads'][-1][2:]] for run in runs])
    ends = ends.mean(axis=2).reshape(-1, 3)
    difference = ends[:, 2] - road_heights(ends[:, :2], tree, triangles)
    largest = np.argmax(np.abs(difference))
    audit.note(f'{len(panels)} stone panels on {len(runs)} steep sections. '
               f'Largest end difference from gravel {difference[largest]*1000.:+.0f} mm.')
    if np.any(abs(difference) > .22):
        x, y = ends[largest, :2]
        audit.warn(f'{sum(abs(difference) > .22)} stone ends exceed 220 mm at centre. '
                   f'Inspect approach near ({x:.1f},{y:.1f}) before allowing pedestrians.')


def quarters(audit, scene, survey, zones, pins):
    lots, streets = survey['lots'], survey['streets']
    require(lots and streets and survey['metres'] == 'church' and not survey['collision'],
            'Empty quarter survey, wrong units or collision')
    envelopes = geo.polygons([q['envelope'] for q in lots])
    lanes = np.asarray([geo.Polygon(r['footprint'][0], r['footprint'][1:]) for r in streets])
    require(geo.is_valid(envelopes).all() and geo.is_valid(lanes).all(), 'Invalid lot or lane')
    housing(audit, scene, lots, envelopes)
    v, f = scene.placed('QuarterLanes', scenic=True)
    triangles = v[f[:, :3]]
    normals = np.cross(triangles[:, 2] - triangles[:, 0], triangles[:, 1] - triangles[:, 0])
    require(normals[:, 2] > 0., 'Upside-down or degenerate lane triangle')
    areas = normals[:, 2] * .5
    slopes = np.linalg.norm(normals[:, :2], axis=1) / normals[:, 2]
    faces = geo.polygons(triangles[:, :, :2])
    reserved = geo.STRtree(list(zones.values()))
    for label, shapes in [('lots', envelopes), ('street outlines', lanes), ('street triangles', faces)]:
        ids = reserved.query(shapes, predicate='intersects')[1]
        names = sorted({list(zones)[i] for i in ids})
        audit.check(len(ids) == 0, f'{label} intrude on reserves {names}')
    tree = geo.STRtree(envelopes)
    a, b = tree.query(envelopes, predicate='intersects')
    audit.check(a == b, 'Overlapping lots')
    audit.check(not tree.query(faces, predicate='intersects').size, 'Baked streets enter lots')
    audit.check(not tree.query(lanes, predicate='intersects').size, 'Planned streets enter lots')
    approaches(audit, scene, survey, lanes, faces, triangles, reserved, tree)
    # Do not accept equal total area if a road moved to a different block.
    centres = triangles.mean(axis=1)
    hit = geo.STRtree(lanes).query(geo.points(centres[:, :2]), predicate='dwithin', distance=.001)
    audit.check(len(np.unique(hit[0])) == len(centres), 'Street triangle outside surveyed roads')
    audit.check(len(np.unique(hit[1])) == len(lanes), 'Street section missing from baked mesh')
    audit.check(abs(areas.sum()-geo.area(lanes).sum()) < areas.sum()*.00001, 'Road surface area mismatch')
    # Hairline slivers from millimetric clipping magnify tiny float errors.
    # Keep them in area and overlap checks, omit from peak grade readouts.
    measurable = areas >= .01
    require(np.any(measurable), 'No road face as large as 0.01 square metres')
    j = np.argmax(np.where(measurable, slopes, -1.))
    audit.note(f'{len(lanes)} scenic street sections, {len(faces):,} faces. '
               f'{areas[slopes>.30].sum():,.1f} of {areas.sum():,.1f} m² over 30% plane gradient. '
               f'Peak on faces ≥0.01 m² {100*slopes[j]:.1f}% at ({centres[j,0]:.1f},{centres[j,1]:.1f}).')
    pin_clearance(audit, pins, zones, envelopes, lanes, faces, np.where(measurable, slopes, np.nan))
    return centres, envelopes


def inherited(audit, scene, zones):
    """Distinguish the earlier parcels from the newly generated quarters."""
    roofs = [geo.Polygon(p['roof']) for p in scene.world['parcels']]
    for name, actors in scene.actors.items():
        if not re.match(r'Prospect\d|House_\d+_Body', name):
            continue
        v, f = scene.mesh(name)
        v = v[np.unique(f[:, :3])]
        for actor in actors:
            roofs.append(geo.convex_hull(geo.multipoints(transform(v, actor)[:, :2])))
    tree = geo.STRtree(roofs)
    focus = ('sophia', 'eirene', 'palace', 'hippodrome', 'basilica', 'sampson', 'george',
             'magnaura', 'mangana-palace')
    entries = {key: len(tree.query(zones[key], predicate='intersects')) for key in focus}
    audit.data['earlier_footprints_touching_planning_zones'] = entries
    audit.note(f'{len(roofs):,} earlier parcel roofs and shell hulls checked separately. '
               'Older footprints can overlap broad planning zones or subsurface sites.')
    return tree


def landmarks(audit, scene, records, zones, earlier=None):
    owners = {mesh: r['id'] for r in records for mesh in r['meshes']}
    built = {k for k in scene.actors if k.startswith('Landmark_')}
    require(bool(owners) and built == owners.keys(), f'Landmark mesh list mismatch {built ^ owners.keys()}')
    for name, key in owners.items():
        v, f = scene.placed(name, scenic=True)
        zone = zones[key].buffer(.002)
        # Check edges as well as points at concave boundaries. Some projected
        # triangles are vertical and collapse to line segments in plan.
        geo.prepare(zone)
        shapes = geo.convex_hull(geo.multipoints(v[f[:, :3], :2]))
        audit.check(geo.covers(zone, shapes), f'{name} leaves reserve {key}')
        if earlier is not None and earlier.query(shapes, predicate='intersects').size:
            audit.warn(f'{name} projects onto an earlier parcel roof or shell hull. Inspect in 3D.')
    audit.note(f'{len(owners)} landmark meshes in {len(set(owners.values()))} studies. '
               'No walk, collision or historical certification inferred.')


def run(args, audit):
    root = args.root
    if not args.core_only:
        quarter_root, landmark_root = args.trial or (root, root)
        pins = controls(landmark_root / 'City/Research/sites-wikidata.json')
        records = audit.load(landmark_root / 'District/Checks/LandmarkRegister.json')
        zones = registry(audit, records, pins)
        if args.quarter_trial:
            stage, prototypes = args.quarter_trial
            qs = Scene(root, audit.load(stage / 'QuarterStage.json'))
            qs.folder, qs.prototypes = stage, prototypes
            quarters(audit, qs, audit.load(stage / 'Quarters.json'), zones, pins)
            qs.verify(audit)
            audit.note('Quarter study only. Skipped combined meshes, terrain, residents and routes.')
            return
        survey = audit.load(quarter_root / 'District/Checks/Quarters.json')
        if args.trial:
            qs = Scene(quarter_root, audit.load(quarter_root / 'District/Checks/QuarterStage.json'))
            ls = Scene(landmark_root, audit.load(landmark_root / 'District/Checks/LandmarkMeshes.json'))
            quarters(audit, qs, survey, zones, pins)
            landmarks(audit, ls, records, zones)
            qs.verify(audit)
            ls.verify(audit)
            audit.note('Separate trials only. Terrain contacts, residents and route samples skipped.')
            return

    from city_audit_scene import check_core, check_relief
    scene = Scene(root, audit.load(root / 'District/Art/Scene/world.json'))
    check_core(audit, scene, root)
    if not args.core_only:
        centres, envelopes = quarters(audit, scene, survey, zones, pins)
        landmarks(audit, scene, records, zones, inherited(audit, scene, zones))
        check_relief(audit, scene, survey, centres, envelopes, pins)
    scene.verify(audit)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[2],
                     help='Constantinople1150 directory of a finished bake')
    group = cli.add_mutually_exclusive_group()
    group.add_argument('--trial', nargs=2, type=Path, metavar=('QUARTERS_ROOT', 'LANDMARKS_ROOT'),
                       help='Separate Constantinople1150 roots for isolated studies')
    group.add_argument('--quarter-trial', nargs=2, type=Path, metavar=('STAGE', 'PROTOTYPES'),
                       help='Check a detached quarter study against the register at --root')
    group.add_argument('--core-only', action='store_true', help='Old district before the city stages')
    cli.add_argument('--json', action='store_true', help='Print full diagnostics as JSON')
    args = cli.parse_args()
    mode = ('quarter trial' if args.quarter_trial else 'separate trials' if args.trial
            else 'core only' if args.core_only else 'combined district')
    audit = Audit(mode)
    try:
        run(args, audit)
    except (OSError, ValueError, IndexError, KeyError, TypeError, struct.error) as exc:
        audit.check(False, f'Audit incomplete. {type(exc).__name__} {exc}')
    failed = audit.data['failures']
    audit.data['status'] = 'failed' if failed else 'review' if audit.data['warnings'] else 'checked'
    if args.json:
        print(json.dumps(audit.data, ensure_ascii=False, indent=2, allow_nan=False))
    else:
        print(f'City audit · {mode} · {audit.data["status"]}')
        for message in audit.data['observations']:
            print(message)
        for message in audit.data['warnings']:
            print('REVIEW', message)
        for message in failed:
            print('FAIL', message)
        print('Static checks only. Gameplay, rendered appearance and source interpretation need review.')
    return int(bool(failed))


if __name__ == '__main__':
    sys.exit(main())
