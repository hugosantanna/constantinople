"""Check and stage the five Galata source exports, outside Unreal.

An export is never written back to its source. A bundle names the exact
reviewed masters. The only outputs are in Checks/GalataWalk. No editor,
release or campaign data is modified. Units are metres throughout.
"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import re
import struct
import sys
from collections import Counter

import numpy as np

from galata_walk import ENTRY, ROAD, sha, write

PARTS = {
    'F': 'FigGrove/model/v2',
    'W': 'Woodland/Review/model/v1',
    'P': 'Harbour/Review/model/v2',
    'S': 'Prospect/model/v2',
    'R': 'Rise/model/v2',
}
VERTEX = np.dtype([('pos', '<3f'), ('normal', '<3f'), ('uv', '<2f'),
                   ('detail', '<2f'), ('rgba', '4u1')])
TEX = ('colorMap', 'normalMap', 'armMap')
SITE = ROAD.parents[1]
STAMP = 'galata-1'


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def rows(path):
    with path.open(newline='', encoding='utf-8-sig') as src:
        return list(csv.DictReader(src))


def require(test, message):
    if not test:
        raise ValueError(message)


def signature(metadata, data):
    fields = {k: v for k, v in metadata.items() if k != 'hash'}
    s = hashlib.sha256(json.dumps(fields, sort_keys=True).encode())
    s.update(data)
    return s.hexdigest()


def unpack(path, meta):
    data = path.read_bytes()
    require(meta['hash'] == signature(meta, data), 'Mesh hash mismatch ' + path.name)
    magic, nv, nf, nm = struct.unpack_from('<4i', data)
    require(magic == 115023 and nf == meta['triangles'] and nm == len(meta['materials'])
            and min(nv, nf, nm) > 0 and len(data) == 16 + nv * VERTEX.itemsize + nf * 16,
            'Bad mesh header ' + path.name)
    vs = np.frombuffer(data, VERTEX, nv, 16)
    fs = np.frombuffer(data, '<i4', 4 * nf, 16 + nv * VERTEX.itemsize).reshape(-1, 4)
    require(fs.min() >= 0 and fs[:, :3].max() < nv and fs[:, 3].max() < nm,
            'Invalid face reference ' + path.name)
    return vs, fs


def inspect(path, meta):
    v, f = unpack(path, meta)
    for k in ('pos', 'normal', 'uv', 'detail'):
        require(np.isfinite(v[k]).all(), f'{path.stem} nonfinite {k}')
    p, n = v['pos'], v['normal']
    require(np.allclose(np.array([p.min(0), p.max(0)]), meta['bbox'], atol=.002, rtol=0),
            'Bounds mismatch ' + path.name)
    length = np.einsum('ij,ij->i', n, n)
    require(np.all((length > .97) & (length < 1.03)), 'Invalid unit normals ' + path.name)
    flipped = small = 0
    for i in range(0, len(f), 80000):
        a, b, c = f[i:i + 80000, :3].T
        cross = np.cross(p[b] - p[a], p[c] - p[a])
        product = np.einsum('ij,ij->i', cross, n[a] + n[b] + n[c])
        flipped += int((product > 1e-8).sum())
        small += int((np.einsum('ij,ij->i', cross, cross) <= 1e-16).sum())
    require(flipped <= max(2, len(f) * .01), f'{path.stem}: {flipped}/{len(f)} inverted')
    require(not small, f'{path.stem}: {small} collapsed faces')
    return flipped


def check_part(atelier, key, expected=None):
    from PIL import Image
    model = atelier / PARTS[key]
    path = model / 'runtime'
    document = path / 'Scene/world.json'
    world = read(document)
    masters = list(model.glob('*.blend'))
    require(len(masters) == 1 and sha(masters[0]) == world['master'],
            'The export is not tied to the current master: ' + key)
    if expected is not None:
        require(world['master'] == expected, 'The master changed since approval: ' + key)
    prefix = 'GT_' + key + '_'
    names = set()

    def unique(name):
        require(re.fullmatch(prefix + r'[A-Za-z0-9_]{1,100}', name)
                and name.lower() not in names, 'Conflicting asset ' + name)
        names.add(name.lower())

    textures = {}
    for name, m in world['materials'].items():
        unique(name)
        require(len(m['color']) == 3 and len(m['metres']) == 2 and min(m['metres']) > 0
                and np.isfinite([*m['color'], *m['metres'], m['rough'], m['metal']]).all(),
                'Invalid pigment ' + name)
        for field in TEX:
            if not m.get(field):
                continue
            texture = m[field]
            if texture not in textures:
                unique(texture)
                filename = path / 'Textures' / (texture + '.png')
                with Image.open(filename) as im:
                    require(im.format == 'PNG' and max(im.size) <= 8192, 'Bad map ' + texture)
                    if field == 'colorMap' and m.get('cutout'):
                        require('A' in im.getbands(), 'No mask ' + texture)
                    im.verify()
                textures[texture] = dict(sha256=sha(filename), kind=field)
            require(textures[texture]['kind'] == field, 'Mixed map modes ' + texture)
    # Materials and geometry have different content folders. A ground tile
    # can legitimately share its stem with the pigment used only on it.
    names.clear()
    triangles = inversions = placed = 0
    for name, m in world['meshes'].items():
        unique(name)
        for field in ('nanite', 'collision', 'proxy', 'cast', 'df'):
            require(type(m[field]) is bool, 'Missing switch ' + name + '/' + field)
        require(not m['proxy'] or (m['collision'] and not m['cast'] and not m['nanite']),
                'Invalid hidden collider ' + name)
        require(all(s in world['materials'] for s in m['materials']), 'Missing surface ' + name)
        inversions += inspect(path / 'Scene' / (name + '.regia'), m)
        triangles += m['triangles']
    used = set()
    for row in world['actors']:
        name = row[0]
        require(len(row) == 11 and np.isfinite(row[1:9]).all() and min(row[5:8]) > 0
                and row[8] >= 0 and row[9] is True and row[10] in ('', 'Wick', 'HouseGlow', 'DoorWick')
                and name in world['meshes'], 'Invalid instance ' + str(row))
        used.add(name)
        if not world['meshes'][name]['proxy']:
            placed += world['meshes'][name]['triangles']
    require(used and used == set(world['meshes']), 'Unplaced assets in ' + key)
    proof = dict(master=world['master'], document=sha(document), images=textures, meshes=len(used),
                 triangles=triangles, placed=placed, actors=len(world['actors']), inverted=inversions)
    print(key, {k: v for k, v in proof.items() if k not in ('images', 'document', 'master')},
          len(textures), 'textures', flush=True)
    return world, proof


def positions(points, row):
    _, x, y, z, deg, sx, sy, sz = row[:8]
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    matrix = [[sx*c, sx*s, 0.], [-sy*s, sy*c, 0.], [0., 0., sz]]
    return points @ np.asarray(matrix) + (x, y, z)


def bank_coords(xyz):
    from galata_site import BANK, FORT, SEA
    x, y, z = np.asarray(xyz, dtype=float).T
    c, s = math.cos(math.radians(BANK)), math.sin(math.radians(BANK))
    return np.c_[(x-FORT[0])*c + (y-FORT[1])*s,
                 (y-FORT[1])*c - (x-FORT[0])*s, z-SEA]


def shore(x):
    # Same over-water split used for the prospect proof. Do not drop a
    # repeated tree mesh on both banks just because one actor is replaced.
    return np.interp(x, [-4918,-4300,-3000,-2400,-1900,-1206,-1000,-700,-560,-200,634],
                     [-1330,-1330,-1180,-930,-800,-760,-820,-1000,-1120,-1330,-1330])


def clearances(studies):
    from galata_site import bank
    reserve = {}
    shrubs = []
    for r in rows(studies / 'Harbour/SceneryActions.csv'):
        name = r['input_component_or_csv_row']
        if name.startswith('PortPreserve.csv:'):
            x, y = float(r['quay_X']), float(r['quay_Y'])
            a = math.radians(28)
            u = -72 + math.cos(a)*x - math.sin(a)*y
            v = -42 + math.sin(a)*x + math.cos(a)*y
            shrubs.append((name.split(' / ')[1], *bank(u, v, 0)[:2]))
        else:
            group, index = name.rsplit('_', 1)
            reserve.setdefault(group, set()).add(int(index))
    for r in rows(studies / 'Woodland/Protection.csv'):
        if r['action'] == 'move from reserve':
            shrubs.append((r['type'], *bank(float(r['u']), float(r['v']), 0)[:2]))
    return reserve, shrubs


def retained_faces(name, vertices, faces, studies, exclude):
    """Repeat the component numbering in Site/survey.py. Check the height
    and position of each component before applying the approved omissions."""
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import connected_components
    p = bank_coords(vertices['pos'])
    unique, inv = np.unique(np.round(p, 4), axis=0, return_inverse=True)
    ids = inv.ravel()[faces[:, :3]]
    src = ids.ravel()
    end = ids[:, [1, 2, 0]].ravel()
    graph = csr_matrix((np.ones(len(src)), (src, end)), shape=(len(unique), len(unique)))
    _, group = connected_components(graph, directed=False)
    lookup = {int(it['id'].rsplit('_', 1)[1]): it
              for it in read(studies / 'Harbour/evidence' / (name + '.json'))}
    for index in sorted(exclude):
        a = unique[group == index]
        b = np.asarray(lookup[index]['uv'])
        require(len(a) and np.allclose(a[:, :2].min(0), b.min(0), atol=.002)
                and np.allclose(a[:, :2].max(0), b.max(0), atol=.002)
                and np.allclose([a[:, 2].min(), a[:, 2].max()], lookup[index]['z'], atol=.002),
                f'Recheck changed bank component {name} {index}')
    return ~np.isin(group[ids[:, 0]], list(exclude))


def store_mesh(path, template, v, f, solid=True):
    require(len(f) > 0, 'Empty region ' + path.name)
    used, inv = np.unique(f[:, :3].ravel(), return_inverse=True)
    verts = np.ascontiguousarray(v[used])
    faces = f.copy()
    faces[:, :3] = inv.reshape(-1, 3)
    meta = dict(template, triangles=len(faces), collision=solid, nanite=False,
                bbox=[verts['pos'].min(0).tolist(), verts['pos'].max(0).tolist()])
    content = (struct.pack('<4i', 115023, len(verts), len(faces), len(meta['materials']))
               + verts.tobytes() + faces.tobytes())
    meta['hash'] = signature(meta, content)
    if not path.exists() or path.stat().st_size != len(content) or path.read_bytes() != content:
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_bytes(content)
    return meta


def north_bank(scene, studies):
    reserve, shrubs = clearances(studies)
    omit = set()
    bushes = {i: r for i, r in enumerate(scene['actors']) if r[0].startswith('SykaiBush')}
    for key, x, y in shrubs:
        match = [i for i, r in bushes.items() if r[0] == key and math.hypot(r[1]-x, r[2]-y) < .02]
        require(len(match) == 1, f'Recheck planting conflict {key} at {x:.2f},{y:.2f}')
        omit.add(match[0])
    # The old distant-bank plants have individual scale factors up to 4.
    # Their origins can sit outside the plotted reserve while their crowns
    # completely fill the visitor's camera. Test the actual bounds along
    # all four walks, including the two bends at the farm.
    from scipy.spatial import cKDTree
    from galata_route import route
    _, _, trail, _ = route(studies)
    line = cKDTree(trail[:, :2])
    for i, row in bushes.items():
        box = np.asarray(scene['meshes'][row[0]]['bbox'])[:, :2]
        span = np.max(abs(box), axis=0) * np.abs(row[5:7])
        radius = np.linalg.norm(span)
        if line.query(row[1:3])[0] < radius + 2.1:
            omit.add(i)
    keep = {'GalataTower', 'Kentenarion', 'Lateen', 'GoldenHorn', 'Propontis', 'SouthSea',
            'Sykai', 'Slopes', 'Peninsula', 'Landmark_Sphendone', 'Landmark_Hippodrome',
            'Landmark_Spina', 'Landmark_Sergios', 'Landmark_Marcian', 'Landmark_Arcadius'}
    visible = []
    for i, row in enumerate(scene['actors']):
        k, x, y = row[:3]
        if i in omit:
            continue
        if k in keep or k.startswith(('Sykai', 'Kastellion')):
            visible.append(row)
        elif k.startswith(('DistantTree', 'Prospect')) and y < shore(x):
            visible.append(row)
    names = Counter(a[0] for a in visible)
    require(names['Kentenarion'] == 1 and names['KastellionPair'] and names['Sykai'] == 1,
            'Missing shore or chain')
    scene['actors'] = visible
    # Props and lamps have locations in the detailed city. The scenic
    # opposite bank supplies its own light groups and roofs.
    scene.pop('wares', None)
    scene['lights'] = [l for l in scene['lights'] if l[1] < shore(l[0])]
    print('Bank', len(visible), 'retained instances,', len(omit), 'shrubs clear of new work')
    return reserve


def physical_surface(name, meta):
    if name.startswith('GT_W_Ground_'):
        return 'wood'
    if name.startswith('GT_W_GroundWalk_'):
        return 'wood_floor'
    if name == 'GT_P_Ground_Bank':
        return 'landing'
    if name.startswith(('GT_F_Ground_', 'GT_F_Terrain')):
        return 'villa'
    if name.startswith('GT_R_Ground_'):
        return 'verge'
    return None


def joint_grid(v, f, studies):
    """Subdivide the substrate at the two ends of the hill path only.
    Linear interpolation preserves heights and UVs of the old triangles.
    This prevents a deep cut on the waterfront from pulling the approach
    down several metres away on the same large original triangle.
    """
    from galata_site import bank
    knots = read(studies / 'Woodland/Spec.json')['straight']
    landing = rows(studies / 'Harbour/PackSetout.csv')[0]
    sites = np.array([bank(u, w, 0.)[:2] for u, w in knots +
                      [[float(landing['bank_u_m']), float(landing['bank_v_m'])]]])
    centres = v['pos'][f[:, :3], :2].mean(1)
    selected = np.zeros(len(f), dtype=bool)
    for xy in sites:
        selected |= np.linalg.norm(centres - xy, axis=1) < 13.
    original, pieces = f[~selected], f[selected]
    pools = [v]
    cursor = len(v)
    dots = v[pieces[:, :3]]
    slots = pieces[:, 3]
    for _ in range(3):
        middle = np.empty_like(dots)
        for field in VERTEX.names:
            vals = dots[field].astype('f')
            lerp = .5 * (vals + np.roll(vals, -1, axis=1))
            if field == 'normal':
                lerp /= np.maximum(1e-6, np.linalg.norm(lerp, axis=2, keepdims=True))
            middle[field] = lerp
        a, b, c = [dots[:, n] for n in range(3)]
        d, e, g = [middle[:, n] for n in range(3)]
        dots = np.concatenate([np.column_stack(abc) for abc in
                               ((a,d,g), (d,b,e), (g,e,c), (d,e,g))])
        slots = np.tile(slots, 4)
    pools.append(dots.ravel())
    indices = np.arange(cursor, cursor + dots.size, dtype='<i4').reshape(-1, 3)
    return np.concatenate(pools), np.vstack((original, np.column_stack((indices, slots))))


def bedrock(v, f, parts, folders):
    """Seat the imported ground by lowering only the covered substrate.

    Never discard whole triangles at a planting boundary. Keep a continuous
    backing surface and a separate continuous collision floor. Project the
    exported pieces back onto the triangles of the coarse original bank,
    applying the same clearance to all copies of a shared vertex.
    """
    from sight import rtcore_scene, TriangleMesh
    base = v['pos']
    scene = rtcore_scene.EmbreeScene()
    ground = TriangleMesh(scene, base.copy(), f[:, :3].copy())
    drops = {}
    offshore = {}
    for key, part in parts.items():
        for row in part['actors']:
            name = row[0]
            meta = part['meshes'][name]
            kind = physical_surface(name, meta)
            if not kind:
                continue
            verts, faces = unpack(folders[key] / 'Scene' / (name + '.regia'), meta)
            pts = positions(verts['pos'], row).astype('f')
            tri = pts[faces[:, :3]]
            normal = np.cross(tri[:, 2] - tri[:, 0], tri[:, 1] - tri[:, 0])
            top = normal[:, 2] > .6 * np.linalg.norm(normal, axis=1)
            require(top.any(), 'Missing upper surface ' + name)
            samples = np.concatenate((pts[np.unique(faces[top, :3])], tri[top].mean(1)))
            start = samples.copy()
            start[:, 2] = 120.
            directions = np.zeros_like(start)
            directions[:, 2] = -1.
            hit = scene.run(start, directions, output=True)
            on_bank = hit['geomID'] >= 0
            if not on_bank.all():
                # Underwater fringes of the quay extend beyond the old bank.
                z = samples[~on_bank, 2]
                require(kind == 'landing' and z.max() < -34.2,
                        f'Unregistered land {name}: {len(z)} at up to {z.max()}')
                offshore[name] = len(z)
            diff = 120. - hit['tfar'][on_bank] - samples[on_bank, 2]
            gap = .025 if kind in ('wood_floor', 'landing') else .015
            values = drops.setdefault(kind, np.zeros(len(f), 'f'))
            np.maximum.at(values, hit['primID'][on_bank], diff + gap)
    del ground
    used, inverse = np.unique(base[:, :2], axis=0, return_inverse=True)
    inverse = inverse.ravel()
    index = inverse[f[:, :3]]
    report = {'beyond_original_seabed': offshore}
    for kind, depth in drops.items():
        report[kind] = dict(affected=int((depth > 0).sum()), max_m=round(float(depth.max()), 4),
                            over_step=int((depth > .35).sum()))
    print('Terrain contact', report, flush=True)

    def sunk(roles):
        depths = [d for k, d in drops.items() if k in roles]
        lowered = np.zeros(len(used), 'f')
        if depths:
            depth = np.maximum.reduce(depths)
            np.maximum.at(lowered, index, depth[:, None])
        result = v.copy()
        result['pos'][:, 2] -= lowered[inverse]
        return result

    return sunk({'wood', 'landing', 'villa', 'verge'}), sunk({'wood_floor', 'landing', 'villa'}), report


def attach_bank(root, stage, scene, studies, parts, folders, sources):
    reserve = north_bank(scene, studies)
    base = root / 'Art/Scene'
    assets = scene['meshes']
    change = {}
    for name in ['Sykai', 'Slopes', 'Peninsula', *sorted(reserve)]:
        v, f = unpack(base / (name + '.regia'), assets[name])
        if name == 'Sykai':
            v, f = joint_grid(v, f, studies)
        x, y, _ = v['pos'].T
        if name == 'Sykai':
            keep = (y < shore(x))[f[:, :3]].all(1)
            bare, floor, report = bedrock(v, f, parts, folders)
            alias = 'GT_Base_Walk'
            path = stage / (alias + '.regia')
            meta = store_mesh(path, assets[name], floor, f[keep])
            meta.update(proxy=True, cast=False, df=False)
            meta['hash'] = signature(meta, path.read_bytes())
            assets[alias] = meta
            sources[alias] = path
            scene['actors'].append([alias, 0., 0., 0., 0., 1., 1., 1., 0., True, ''])
            v = bare
        elif name == 'Slopes':
            keep = ((y < shore(x)) | (x > 560.) | (y > 1570.))[f[:, :3]].all(1)
        elif name == 'Peninsula':
            keep = (y > 1570.)[f[:, :3]].all(1)
        else:
            keep = retained_faces(name, v, f, studies, reserve[name])
        alias = 'GT_Base_' + name
        path = stage / (alias + '.regia')
        assets[alias] = store_mesh(path, assets[name], v, f[keep], name in reserve)
        sources[alias] = path
        change[name] = alias
    for row in scene['actors']:
        row[0] = change.get(row[0], row[0])
    return report


def accepted(atelier, key):
    """Read only the current art record. Its private text stays local."""
    model = atelier / PARTS[key]
    state = read(model.parents[1] / 'review.json')
    current = [state['entries'][i] for i in state['active']]
    last, = [row for row in current if row.get('stage') == 'model']
    require(last.get('stage') == 'model' and last.get('decided') and last.get('decision'),
            'Missing model decision for ' + key)
    master, = [e for e in last['sources'] if e['path'].lower().endswith('.blend')]
    require((model.parents[1] / master['path']).resolve() == next(model.glob('*.blend')).resolve(),
            'Decision references another file for ' + key)
    for view in last['views']:
        require(sha(model.parents[1] / view['path']) == view['sha256'],
                'Review evidence changed for ' + key)
    return master['sha256']


def published_masters(root):
    """The checkout owns the approvals. A scratch export cannot approve itself."""
    record = read(root / SITE / 'Atelier/Approved.json')
    masters = record.get('masters')
    require(record.get('format') == 'galata-masters-1' and isinstance(masters, dict)
            and set(masters) == set(PARTS)
            and all(isinstance(digest, str) and re.fullmatch('[0-9a-f]{64}', digest)
                    for digest in masters.values()) and len(set(masters.values())) == len(PARTS),
            'Expected five distinct published Galata master hashes')
    for key, folder in PARTS.items():
        files = list((root / SITE / 'Atelier' / folder).glob('*.blend'))
        require(len(files) == 1 and sha(files[0]) == masters[key],
                'Published master changed or missing: ' + key)
    return masters


def assemble(root, atelier, published=False, check_ground=False):
    """Resolve all five approvals before emitting a usable package."""
    from galata_walk import walking_proxies
    from surface_policy import check_architecture
    documents = published_masters(root) if published else {k: accepted(atelier, k) for k in PARTS}
    scene = read(root / 'Art/Scene/world.json')
    stage = root / ENTRY.parent
    entry = read(root / ENTRY)
    require(sha(root / 'Art/Scene/world.json') == entry['base'] and
            sha(root / ROAD) == entry['road'], 'Outdated Galata survey')
    parts, proof, sources, folders, textures = {}, {}, {}, {}, {}
    for key, master in documents.items():
        part, record = check_part(atelier, key, master)
        folder = atelier / PARTS[key] / 'runtime'
        parts[key], proof[key], folders[key] = part, record, folder
        for n in part['meshes']:
            require(n not in scene['meshes'] and n not in sources, 'Mesh collision ' + n)
            sources[n] = folder / 'Scene' / (n + '.regia')
        for n in record['images']:
            require(n not in textures, 'Texture collision ' + n)
            textures[n] = folder / 'Textures' / (n + '.png')
    floor_report = attach_bank(root, stage / 'Scene', scene, root / SITE, parts, folders, sources)
    for k, part in parts.items():
        scene['meshes'].update(part['meshes'])
        scene['materials'].update(part['materials'])
        scene['actors'].extend(part['actors'])
    sources.update(walking_proxies(scene, root / 'Art/Scene'))
    from galata_context import apply
    if check_ground:
        from copy import deepcopy
        from galata_context_check import check as compare_ground
        original = deepcopy(dict(actors=scene['actors'], meshes=scene['meshes']))
        initial = dict(sources)
    context = apply(root, stage / 'Scene', scene, sources, root / SITE)
    if check_ground:
        compare_ground(root, stage / 'Ground', original, initial, scene, dict(sources))
    scene.update(start=entry['start'], aim=entry['aim'])
    used = {a[0] for a in scene['actors']}
    if scene.get('watch'):
        used.add('PineBrand')
    scene['meshes'] = {k: scene['meshes'][k] for k in sorted(used)}
    surface_names = {m for mesh in scene['meshes'].values() for m in mesh['materials']}
    for resident in scene.get('people', []):
        surface_names.update(resident['materials'])
    from galata_ride import install as saddle
    surface_names.update(saddle(root, stage / 'Scene', scene))
    scene['materials'] = {k: scene['materials'][k] for k in sorted(surface_names)}
    check_architecture(scene['meshes'], scene['materials'])
    require(set(sources) <= used, 'A placed mesh disappeared')
    require({'GT_S_TieEast', 'GT_S_TieWest', 'GT_Base_Walk', 'Kentenarion',
             'GT_S_Mark03_HagiaSophia', 'KastellionPair', 'GT_P_Ground_Bank', 'GT_Blend_Walk_Verge'} <= used,
            'Incomplete Galata scenery')
    write(stage / 'Scene/world.json', scene)
    bundle = dict(format=STAMP, entry=sha(root / ENTRY), masters=documents, survey=floor_report, context=context,
                  scene=sha(stage / 'Scene/world.json'), parts=proof,
                  assets={n: {'path': str(p.resolve()), 'sha256': sha(p)} for n, p in sources.items()},
                  textures={n: {'path': str(p.resolve()), 'sha256': sha(p)} for n, p in textures.items()})
    write(stage / 'Bundle.json', bundle)
    print('Complete Galata development overlay:', len(used), 'meshes,', len(scene['actors']), 'actors,',
          len(scene['materials']), 'surfaces')


def main():
    import os
    os.environ['REGIA_FIRST_HILL'] = '0'
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('atelier', type=Path)
    p.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    p.add_argument('--check', nargs='+', choices=list(PARTS))
    p.add_argument('--check-ground', action='store_true',
                   help='Compare walking height, lane coverage and planting against the original export.')
    p.add_argument('--published', action='store_true',
                   help='Use the five approved Blender hashes in the game checkout.')
    args = p.parse_args()
    sys.path.insert(0, str(args.root / 'Tools'))
    if args.check:
        masters = published_masters(args.root) if args.published else {}
        for key in args.check:
            check_part(args.atelier, key, masters.get(key))
    else:
        from galata_walk import prepare
        prepare(args.root)
        assemble(args.root, args.atelier, args.published, args.check_ground)


if __name__ == '__main__':
    main()
