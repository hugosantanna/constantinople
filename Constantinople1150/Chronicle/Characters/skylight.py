"""Measure local sky access in a skinned GLB before animation.

Trace a short cosine-weighted hemisphere against the actual clustered
meshes. A four-byte attribute carries a bent normal and its visibility.
The command line can stage a trial from a previous, unbaked cast.
"""
from pathlib import Path
import argparse
import json
import time

from kit import OUTPUT, digest, export_bytes, export_json
import numpy as np
from sight import rtcore_scene, TriangleMesh


def directions(rays):
    # A fixed sequence makes identical points along a UV split agree.
    i = np.arange(rays, dtype='f') + .5
    azimuth = i * np.float32(np.pi * (3. - np.sqrt(5.)))
    radius = np.sqrt(i / rays)
    return np.stack([radius*np.cos(azimuth), radius*np.sin(azimuth),
                     np.sqrt(1. - radius**2)], -1).astype('f')


def frame(n):
    """Continuous orthonormal tangent frame except for the back pole."""
    x, y, z = n.T
    pole = z < -.99995
    a = 1. / np.maximum(1. + z, 1.e-6)
    u = np.stack([1.-x*x*a, -x*y*a, -x], -1)
    u[pole] = [0., -1., 0.]
    u -= n * np.sum(n * u, axis=1, keepdims=True)
    u /= np.maximum(np.linalg.norm(u, axis=1, keepdims=True), 1.e-7)
    return np.stack([u, np.cross(n, u), n], axis=1)


def sample(scene, positions, normals, rays, *, radius, bias):
    local = directions(rays)
    result = np.empty((len(positions), 4), dtype='f')
    for i in range(0, len(positions), 2048):
        part = slice(i, i + 2048)
        n = normals[part]
        vectors = local @ frame(n)
        start = positions[part] + bias * n
        starts = np.ascontiguousarray(np.broadcast_to(start[:, None], vectors.shape), dtype='f')
        distances = scene.run(starts.reshape(-1, 3), np.ascontiguousarray(vectors.reshape(-1, 3)),
                              output=True)['tfar'].reshape(len(n), -1)
        # Weight the nearest folds most strongly. The other arm in a rest
        # pose must not bake a broad shadow across the trunk.
        free = np.clip(distances / radius, 0., 1.)
        free = free * (2. - free)
        access = free.mean(axis=1)
        # The unblocked sample set should produce the original normal.
        blocked = np.einsum('ij,ijk->ik', 1. - free, vectors) / rays
        bent = n * (.666667 + .11 * (1. - access[:, None])) - blocked
        bent /= np.maximum(np.linalg.norm(bent, axis=1, keepdims=True), 1.e-7)
        result[part, :3] = bent
        result[part, 3] = access
    return result


def read(model, index):
    record = model.doc['accessors'][index]
    view = model.doc['bufferViews'][record['bufferView']]
    dtype = {5126: '<f4', 5125: '<u4', 5123: '<u2'}[record['componentType']]
    start = view.get('byteOffset', 0) + record.get('byteOffset', 0)
    data = np.frombuffer(model.bin, offset=start, dtype=dtype, count=record['count'] *
                         {'SCALAR': 1, 'VEC3': 3}[record['type']])
    # No references to the resizable binary buffer may escape.
    return data.reshape(-1, 3).copy()


def bake(model, rays=64):
    primitives = [p for mesh in model.doc['meshes'] for p in mesh['primitives']]
    if not primitives or any('_SKY' in p['attributes'] for p in primitives):
        raise ValueError('Expected an unbaked actor')
    scene = rtcore_scene.EmbreeScene()
    surfaces = []
    for p in primitives:
        attributes = p['attributes']
        pos = read(model, attributes['POSITION'])
        normal = read(model, attributes['NORMAL'])
        indices = read(model, p['indices']).astype('i')
        caster = TriangleMesh(scene, pos, indices)
        surfaces.append((pos, normal, indices, caster))
    result = {}
    for p, (pos, normal, indices, _) in zip(primitives, surfaces):
        name = model.doc['materials'][p['material']]['name']
        face = name.startswith('Portrait') or name == 'Iris'
        light = sample(scene, pos, normal, rays, radius=.042 if face else .072,
                       bias=.00047 if face else .00065)
        if not np.all(np.isfinite(light)):
            raise ValueError('Invalid bent normal for ' + name)
        # Keep hard edges. Average only adjacent, similarly oriented samples.
        a, b, c = indices.T
        u, v = np.concatenate((a, b, c)), np.concatenate((b, c, a))
        similarity = np.clip(np.sum(normal[u]*normal[v], axis=1), 0., 1.) ** 4
        weight = np.bincount(u, weights=similarity, minlength=len(pos))
        access = light[:, 3]
        total = np.bincount(u, weights=similarity*access[v], minlength=len(pos))
        access[:] = (access * 8. + total) / (8. + weight)
        light[:, :3] = light[:, :3] * .5 + .5
        packed = np.rint(np.clip(light, 0., 1.) * 255).astype('u1')
        p['attributes']['_SKY'] = model.accessor(packed, 'u1', target=34962, normalized=True)
        result[name] = np.percentile(access, [5, 50, 95]).round(3).tolist()
    return result


def trial(source, folder):
    from check import File
    from gltf import Model, pack
    source, folder = source.resolve(), folder.resolve()
    root = OUTPUT.resolve()
    if not source.is_relative_to(root) or not folder.is_relative_to(root) or folder in (root, source):
        raise ValueError('Choose an independent output below Work/Characters')
    if folder.exists() and any(folder.iterdir()):
        raise ValueError('Choose an empty folder for the trial')
    folder.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((source / 'manifest.json').read_text('utf8'))
    for key, item in manifest['assets'].items():
        if item['file'] != key + '.glb' or Path(key).name != key:
            raise ValueError('Invalid cast file')
        path = folder / item['file']
        if item['kind'] not in ('actor', 'view', 'fitting'):
            data = (source / item['file']).read_bytes()
            if digest(data) != item['sha256']:
                raise ValueError('Mismatched ' + key)
            export_bytes(path, data)
            continue
        begin = time.perf_counter()
        old = File(source, key, item)
        model = Model(key, folder)
        model.doc = old.doc
        model.bin = bytearray(old.binary)
        measures = bake(model)
        data = pack(model.doc, model.bin)
        item.update(sha256=digest(data), bytes=len(data))
        export_bytes(path, data)
        File(folder, key, item)
        print(key, next((value for name,value in measures.items() if name.startswith('Portrait')), '-'),
              round(time.perf_counter() - begin, 2), flush=True)
    export_json(folder / 'manifest.json', manifest)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source', type=Path, default=OUTPUT)
    p.add_argument('--trial', type=Path, required=True)
    args = p.parse_args()
    trial(args.source, args.trial)
