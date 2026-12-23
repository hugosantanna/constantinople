"""Isolated walking level for the Galata hill and waterfront.

Generate a floor survey with the project interpreter. Unreal's embedded
interpreter needs only the standard library to consume the verified site.
No mutation of the city bake, campaign, checkpoints or shipping defaults.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

LEVEL = '/Game/OldCity/GalataWalk'
ROAD = Path('Art/Original/Studies/Galata/Woodland/RidgeRoad.csv')
ENTRY = Path('Checks/GalataWalk/Entry.json')
START = 176
TURN = 442


def sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as source:
        for block in iter(lambda: source.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def write(path, record):
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(json.dumps(record, allow_nan=False, indent=1) + '\n', encoding='utf8')


def overlay(world, root):
    """Refuse to open a partially built or stale art set in the editor."""
    stage = root / ENTRY.parent
    entry = json.loads((root / ENTRY).read_text(encoding='utf8'))
    if entry['base'] != sha(root / 'Art/Scene/world.json') or entry['road'] != sha(root / ROAD):
        raise ValueError('Galata road or base scene changed. Survey again.')
    bundle = json.loads((stage / 'Bundle.json').read_text(encoding='utf8'))
    if (bundle['format'] != 'galata-1' or set(bundle['masters']) != set('FWPSR')
            or bundle['entry'] != sha(root / ENTRY)
            or bundle['scene'] != sha(stage / 'Scene/world.json')):
        raise ValueError('Stale or incomplete Galata bundle. Stage the five sources together.')
    site = json.loads((stage / 'Scene/world.json').read_text(encoding='utf8'))

    def collect(group, extension):
        result = {}
        for name, note in bundle[group].items():
            source = Path(note['path'])
            if source.suffix != extension or sha(source) != note['sha256']:
                raise ValueError('Rebuild changed source ' + name)
            result[name] = source
        return result

    meshes = collect('assets', '.regia')
    textures = collect('textures', '.png')
    for k in bundle['masters']:
        if not any(a[0].startswith(f'GT_{k}_') for a in site['actors']):
            raise ValueError('Unplaced Galata source ' + k)
    riding = site.get('riding', {})
    if (riding.get('horse', {}).get('key') != 'GT_RidingHorse'
            or sha(stage / 'Scene/GT_RidingHorse.person') != riding.get('model_sha256')
            or sha(stage / 'Scene/GT_Riding.regia') != riding.get('sha256')):
        raise ValueError('Stage the reviewed horse and route with the Galata scene')
    world.clear()
    world.update(site)
    return meshes, textures


def walking_proxies(world, src):
    """Add private collision without changing shared scenery packages."""
    sources = {}
    proxies = []
    banks = {'Sykai', 'SykaiPlots', 'SykaiStages', 'SykaiStones', 'SykaiGardens',
             'Kastellion', 'KastellionFoot'}
    roofs = {'Prospect' + str(i) for i in range(12)}
    for row in world['actors']:
        name, x, y = row[:3]
        if name not in banks and not (name in roofs and x < -730 and y < -950):
            continue
        base = world['meshes'][name]
        if base['collision']:
            continue
        alias = 'GT_Path_' + name
        if alias not in sources:
            if alias in world['meshes']:
                raise ValueError('Duplicate walking proxy ' + alias)
            meta = dict(base, nanite=False, collision=True, proxy=True, cast=False, df=False)
            meta.pop('hash')
            sources[alias] = src / (name + '.regia')
            signature = hashlib.sha256(json.dumps(meta, sort_keys=True).encode())
            signature.update(sources[alias].read_bytes())
            meta['hash'] = signature.hexdigest()
            world['meshes'][alias] = meta
        proxies.append([alias, *row[1:8], 0., True, ''])
    world['actors'].extend(proxies)
    return sources


def prepare(root):
    """Check the centre, both sides of a capsule and both outer tracks."""
    import numpy as np
    sys.path.insert(0, str(root / 'Tools'))
    sys.path.insert(0, str((root / ROAD).parents[1] / 'Site'))
    from rider import route, EYE
    from sight import read_mesh, rtcore_scene, TriangleMesh

    src = root / 'Art/Scene'
    scene = json.loads((src / 'world.json').read_text(encoding='utf8'))
    terrain = [row[1:8] for row in scene['actors'] if row[0] == 'Sykai']
    if terrain != [[0, 0, 0, 0, 1, 1, 1]]:
        raise ValueError('Expected one Sykai terrain at the world origin')
    stations, eye, hd = route(root / ROAD)
    if len(stations) <= TURN or stations[START] != START or stations[TURN] != TURN:
        raise ValueError('Approach does not cover the expected stations')
    vertices, faces = read_mesh('Sykai', src)
    engine = rtcore_scene.EmbreeScene()
    terrain_mesh = TriangleMesh(engine, vertices['pos'].copy(), faces[:, :3].copy())
    directions = np.tile(np.array([0., 0., -1.], 'f'), (len(eye), 1))
    radians = np.radians(hd)
    side = np.c_[-np.sin(radians), np.cos(radians), np.zeros(len(hd))]
    clearance = {}
    for offset in (0., -.44, .44, -1.6, 1.6):
        rays = (eye + side * offset).astype('f')
        hit = engine.run(rays, directions, output=True)
        error = abs(hit['tfar'] - EYE)
        good = (hit['geomID'] >= 0) & (error < .035 + .16 * abs(offset))
        if not good.all():
            raise ValueError(f'Road mismatch at {np.nonzero(~good)[0][:10]} offset {offset}')
        clearance[str(offset)] = round(float(error.max()), 5)
        if offset == 0:
            foot = eye + directions * hit['tfar'].astype(float)[:, None]
    del terrain_mesh
    record = dict(base=sha(src / 'world.json'), road=sha(root / ROAD),
                  start=foot[START].tolist(), aim=[-4., float(hd[START])],
                  samples=len(eye) * len(clearance), deviations=clearance)
    write(root / ENTRY, record)
    sources = walking_proxies(scene, src)
    if not scene['meshes']['Sykai']['collision'] and 'GT_Path_Sykai' not in sources:
        raise ValueError('Missing walking surface')
    for path in sources.values():
        if not path.is_file():
            raise FileNotFoundError(path)
    review = root / 'Saved/DistrictReview'

    def step(n, prefix, jump=False, back=False):
        yaw = (float(hd[n]) + 360.) % 360. - 180. if back else float(hd[n])
        return [prefix + str(n), *foot[n].tolist(), -4., yaw,
                3.2 if jump else .12, jump, False, 72., False]

    outward = list(range(START, TURN, 6)) + [TURN]
    stops = [step(n, 'Out') for n in outward]
    stops.extend(step(n, 'Back', back=True) for n in reversed(outward))
    write(review / 'GalataFoot.json', dict(stops=stops))
    photos = [step(n, 'Ground', True) for n in (START, 192, 346, 386, 389, 405, 430)]
    write(review / 'GalataGround.json', dict(stops=photos))
    print('Galata approach:', record, 'proxy sources:', len(sources))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    prepare(parser.parse_args().root.resolve())
