"""Contact under small stationary goods in Chronicle.

One short-range visibility map per shape, shared across placements. Accept a
placement only when a real surface supports its foot. The browser uses the
triangles of whichever receiver detail level is actually visible.
"""
from __future__ import annotations

from collections import defaultdict
import hashlib
import json
from pathlib import Path
import sys

import cv2
import numpy as np


SIZE = 96
SAMPLES = 112
SHAPES = ('Goblet0', 'Goblet1', 'Goblet2', 'Goblet3', 'RoundLoaf',
          'BreadBatch0', 'BreadBatch1', 'BreadBatch2', 'BreadBatch3',
          'DishCat', 'DishBird', 'DishWhorl', 'CensingDish', 'Bowl', 'SilverDish',
          'Pitcher', 'Jug', 'Flask', 'Hydria', 'Jar', 'Unguent0', 'Unguent1', 'Unguent2')
TABLES = ('Weather_Trades', 'Weather_BakeryTables',
          'OilTable', 'HouseLowerRoom', 'CraftRoom', 'WeavingLodging')


def occlusion(vertices, faces):
    """Cosine-weighted hemisphere measured on the plane of the foot."""
    from embreex import rtcore_scene
    from embreex.mesh_construction import TriangleMesh
    scene = rtcore_scene.EmbreeScene()
    mesh = TriangleMesh(scene, vertices, faces)
    radius = .087 + 1.37 * float(np.abs(vertices[:, :2]).max())
    reach = np.clip(radius * 1.35, .21, .41)
    y, x = np.mgrid[:SIZE, :SIZE]
    xy = (np.stack([x, y], 2) + .5 - SIZE / 2) * (2 * radius / SIZE)
    origin = np.empty((SIZE, SIZE, 3), 'f')
    origin[:, :, :2] = xy
    origin[:, :, 2] = vertices[:, 2].min() - .0012
    n = np.arange(SAMPLES, dtype='f')
    distance = np.sqrt((n + .5) / SAMPLES)
    phase = n * np.float32(np.pi * (3 - np.sqrt(5)))
    directions = np.c_[np.cos(phase)*distance, np.sin(phase)*distance,
                       np.sqrt(1 - distance**2)]
    shade = np.zeros((SIZE, SIZE), 'f')
    for first in range(0, SAMPLES, 16):
        a, b = np.broadcast_arrays(origin[:, :, None], directions[None, None, first:first+16])
        hit = scene.run(np.ascontiguousarray(a.reshape(-1, 3), 'f'),
                        np.ascontiguousarray(b.reshape(-1, 3), 'f'), output=True)
        t = hit['tfar'].reshape(SIZE, SIZE, -1)
        shade += ((1 - np.clip(t / reach, 0, 1)**2)**1.45).sum(axis=2) / SAMPLES
    del mesh
    fade = np.clip((.98 - np.max(np.abs(xy), axis=2) / radius) * 5, 0, 1)
    shade = cv2.GaussianBlur(shade, (5, 5), .64) * fade
    return round(2 * radius, 6), np.rint(255 * shade).astype('u1')


def supports(probe, feet):
    """Validate the actual footprint within 13 mm of a horizontal surface.

    Table planks have wide bevels. A central ray can land in the gap even
    when the full outer ring of a goblet stands securely on both boards.
    Accept only a matching receiver under at least a third of the ring.
    """
    origins = np.asarray(feet, 'f').copy()
    origins[:, :, 2] += .018
    drop, ids, normals = probe.cast(origins, [0, 0, -1], normal=True)
    flat = np.abs(normals[:, :, 2]) > .9 * np.linalg.norm(normals, axis=2)
    valid = (ids >= 0) & (np.abs(.018 - drop) <= .013) & flat
    for i in np.where(valid.sum(axis=1) >= 12)[0]:
        hits = valid[i]
        owner = np.bincount(ids[i, hits]).argmax()
        same = hits & (ids[i] == owner)
        if same.sum() < 12:
            continue
        yield i, owner, round(float(np.median(origins[i, same, 2] - drop[i, same])), 5)


def footprint(vertices):
    # These are round objects with the origin under their foot. Use the
    # near-base profile so the jug handle never defines the support radius.
    h = vertices[:, 2].min()
    rim = vertices[vertices[:, 2] <= h + .003, :2]
    radius = np.quantile(np.linalg.norm(rim, axis=1), .9)
    theta = np.arange(36) * (2 * np.pi / 36)
    return radius * np.c_[np.cos(theta), np.sin(theta)], float(h)


def bake_contacts(world, models, district, output, source, publish, force=False):
    signature = hashlib.sha256(Path(__file__).read_bytes())
    signature.update((district / 'Tools' / 'sight.py').read_bytes())
    signature.update(source.encode())
    key = 'counter-' + signature.hexdigest()[:24]
    path = key + '.bin'
    cache = output / (key + '.json')
    if not force and cache.is_file() and (output / (path + '.gz')).is_file():
        return json.loads(cache.read_bytes())

    actors, owners = [], []
    counts = defaultdict(int)
    for actor in world['actors']:
        name = actor[0]
        if name not in models or not name.startswith(TABLES) or world['meshes'][name]['proxy']:
            continue
        slot = counts[name]
        counts[name] += 1
        if actor[-1] != 'Interpretation':
            owners.append((name, slot))
            actors.append(actor)
    if not actors:
        return None
    sys.path.insert(0, str(district / 'Tools'))
    from sight import Probe, read_mesh
    goods, feet, meshes = [], [], {}
    for name in SHAPES:
        if name not in models:
            continue
        model = models[name]
        vertices, faces = read_mesh(name)
        meshes[name] = vertices['pos'].copy(), faces[:, :3].copy()
        base, h = footprint(vertices['pos'])
        for i, (x, y, z, deg, sx, sy, sz, _, kind) in enumerate(model['instances']):
            if kind or min(sx, sy, sz) <= 0:
                continue
            a = np.deg2rad(deg)
            u, v = base[:, 0]*sx, base[:, 1]*sy
            feet.append(np.c_[x + u*np.cos(a) - v*np.sin(a), y + u*np.sin(a) + v*np.cos(a),
                              np.full(len(base), z + h*sz)])
            goods.append((name, i))
    if not goods:
        return None

    probe = Probe(manifest={**world, 'actors': actors})
    shapes, layers, tiles = [], {}, []
    tables = defaultdict(list)
    print('Measuring contact under stationary goods', flush=True)
    for i, owner, height in supports(probe, feet):
        name, slot = goods[i]
        table, instance = owners[owner]
        if name not in layers:
            span, tile = occlusion(*meshes[name])
            layers[name] = len(tiles)
            tiles.append(tile)
            shapes.append([name, span])
        tables[table].append([instance, layers[name], slot, height])
    if not tiles:
        return None
    result = dict(version=1, path=path, size=SIZE, shapes=shapes, tables=tables)
    publish(path + '.gz', np.stack(tiles).tobytes())
    publish(key + '.json', json.dumps(result, separators=(',', ':')).encode())
    return result
