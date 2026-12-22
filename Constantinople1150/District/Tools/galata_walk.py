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
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, record):
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(json.dumps(record, allow_nan=False, indent=1) + '\n', encoding='utf8')


def overlay(world, root):
    """Add private collision without changing the shared scenery packages."""
    entry = json.loads((root / ENTRY).read_text(encoding='utf8'))
    src = root / 'Art/Scene'
    if entry['base'] != sha(src / 'world.json') or entry['road'] != sha(root / ROAD):
        raise ValueError('Galata road or base scene changed. Survey again.')
    world['start'] = entry['start']
    world['aim'] = entry['aim']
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
            version = hashlib.sha256(('walk1/' + base['hash']).encode()).hexdigest()
            world['meshes'][alias] = dict(base, nanite=False, collision=True,
                                          proxy=True, cast=False, df=False, hash=version)
            sources[alias] = src / (name + '.regia')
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
    sources = overlay(scene, root)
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
