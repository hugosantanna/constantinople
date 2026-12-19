"""Read District's resident library and bake skinning matrices for the browser.

Use the same 8 contact weights, 4 mesh levels, skeletons and metre scale as
the native walk. Shared poses and measured routes are generated data.
"""
from __future__ import annotations
import io
import math
import struct
import hashlib

import numpy as np
from scipy.spatial.transform import Rotation
from crowd_details import Ambient, complexion, landmarks

# Layout from District/Tools/ensemble.py. The final two attributes sum to 16
# bytes. Normals and vertex tints predate glTF and use linear RGB.
PERSON = np.dtype([('p', '<3f'), ('n', '<3f'), ('uv', '<2f'), ('detail', '<2f'),
                   ('rgba', '4u1'), ('j', '8u1'), ('w', '8u1')])
PACKED = np.dtype([('p', '<3f'), ('uv', '<2e'), ('n', '3i1'), ('surface', 'u1'),
                   ('color', '4u1'), ('j', '8u1'), ('w', '8u1')])
assert PERSON.itemsize == 60 and PACKED.itemsize == 40


def require(valid, message):
    if not valid:
        raise ValueError(message)


def take(stream, layout):
    size = struct.calcsize('<' + layout)
    payload = stream.read(size)
    require(len(payload) == size, 'Truncated resident data')
    return struct.unpack('<' + layout, payload)


def array(stream, dtype, count):
    size = np.dtype(dtype).itemsize * count
    payload = stream.read(size)
    require(len(payload) == size, 'Truncated resident array')
    return np.frombuffer(payload, dtype=dtype, count=count)


def visits(stream, keys):
    header, count = take(stream, '2i')
    require(header in (115074, 115075, 115079, 115080, 115081) and 1 <= count <= 4096, 'Unknown route version')
    routes = []
    for _ in range(count):
        model, action, flags, size, yaw, tempo, rest, gait, scale, wait, radius = take(stream, '4i7f')
        require(0 <= model < len(keys) and 0 < size < 8096 and tempo > 0 and scale > 0, 'Invalid visitor')
        fields = 4 if header == 115074 else 5
        path = array(stream, '<f', fields * size).reshape(size, fields).astype(float)
        if fields == 4:
            path = np.column_stack([path, np.full(size, radius)])
        path[:, [0,1,2,4]] *= .01
        require(np.isfinite(path).all() and np.all(path[:,4] >= 0), 'Invalid visitor path')
        routes.append(dict(name=keys[model], role=action, flags=flags, a=math.radians(yaw), tempo=tempo,
                           rest=rest, gait=gait, scale=scale, wait=wait, radius=.01*radius,
                           stops=np.round(path, 5).tolist()))
    if header in (115079, 115080, 115081):
        people, = take(stream, 'i')
        require(1 <= people <= len(routes), 'Unknown household count')
        for _ in range(people):
            index, seed, duty, tasks, size = take(stream, '5i')
            require(0 <= index < len(routes) and 1 <= size <= 100 and 2 <= tasks <= 120, 'Invalid household')
            title = stream.read(size).decode('utf8')
            plan = {}
            for _ in range(tasks):
                point, task, heading = take(stream, 'iif')
                require(0 <= point < len(routes[index]['stops']) and 1 <= task <= 6 and point not in plan,
                        'Unknown household stop')
                plan[point] = [task, math.radians(heading)]
            routes[index]['home'] = dict(title=title, seed=seed, duty=duty, plan=plan)
    grids = 1 if header == 115080 else 0
    if header == 115081:
        grids, = take(stream, 'i')
        require(1 <= grids <= 64, 'Invalid walking grid count')
    for _ in range(grids):
        if header == 115081:
            datum, = take(stream, 'f')
            require(math.isfinite(datum), 'Invalid street level')
        width, height, x, y, pitch = take(stream, '2i3f')
        require(width > 0 and height > 0 and math.isfinite(x) and math.isfinite(y) and
                4 < pitch < 20 and width * height < 4000000, 'Invalid walking grid')
        # The browser's own floor survey handles clearance. Validate the native
        # grid as well so a partial write can never appear as a valid build.
        require(len(stream.read(width * height)) == width * height, 'Truncated walking grid')
    require(not stream.read(1), 'Unconsumed visit data')
    return routes


def skeleton(stream, rec):
    token, size, surfaces, levels = take(stream, '4i')
    require(token == 115071 and 0 < size <= 255 and size == rec['bones'] and
            surfaces == len(rec['materials']) and levels == len(rec['lods']), 'Resident record changed')
    keys, parents = [], []
    rest = np.zeros((size, 3), dtype=np.float64)
    for bone in range(size):
        text, parent, *position = take(stream, '32si3f')
        require(-1 <= parent < bone or bone == parent == 0, 'Bones must follow their parents')
        keys.append(text.rstrip(b'\x00').decode('ascii'))
        parents.append(parent)
        rest[bone] = np.array(position) * .01
        if parent >= 0 and parent < bone:
            rest[bone] += rest[parent]
    return keys, parents, rest


def bake_track(raw, keys, parents, rest):
    # Convert local samples to absolute transforms, then remove rest offsets.
    # StationRoot drives a worker's whole transform, including the oven peel.
    frames, joints, _ = raw.shape
    q = raw[:,:,:4].reshape(-1, 4)
    require(np.isfinite(raw).all() and np.max(np.abs(np.linalg.norm(q, axis=1)-1)) < .006,
            'Invalid resident pose')
    rot = Rotation.from_quat(q).as_matrix().reshape(frames, joints, 3, 3)
    p = raw[:,:,4:].astype(float) * .01
    drive = keys.index('StationRoot') if 'StationRoot' in keys else None
    if drive is not None:
        station = rot[:,drive].copy(), p[:,drive].copy()
    if 'Ripeness' in keys:
        food = raw[:,keys.index('Ripeness'),4:6] * .1
        for i, key in enumerate(['OvenBread', 'ProofRound']):
            rot[:,keys.index(key)] *= np.clip(food[:,i,None,None], .0001, 1)
    for child, parent in enumerate(parents):
        if parent < 0 or parent == child:
            continue
        p[:,child] = p[:,parent] + np.einsum('nij,nj->ni', rot[:,parent], p[:,child])
        rot[:,child] = rot[:,parent] @ rot[:,child]
    if drive is not None:
        basis, offset = station
        rot = basis[:,None] @ rot
        p = np.einsum('nij,nkj->nki', basis, p) + offset[:,None]
    p -= np.einsum('njab,jb->nja', rot, rest)
    # Conjugation by the Y/Z swap preserves the measured bone spaces.
    order = [0,2,1]
    pose = np.empty((frames, joints, 3, 4), dtype='<f')
    pose[:,:,:,:3] = rot[:,:,order,:][:,:,:,order]
    pose[:,:,:,3] = p[:,:,order]
    require(np.isfinite(pose).all(), 'Non-finite skin matrix')
    return pose


def mesh(stream, record, palette, level, keys, rest, ambient):
    points, tris = take(stream, '2i')
    require([points, tris] == record['lods'][level] and 0 < points < 2000000 and 0 < tris < 4000000,
            'Resident geometry length mismatch')
    src = array(stream, PERSON, points)
    faces = array(stream, '<i', tris * 4).reshape(-1, 4)
    ids = faces[:,:3]
    material = faces[:,3]
    require(ids.min() >= 0 and ids.max() < points and material.min() >= 0 and material.max() < len(palette),
            'Invalid resident triangle')
    require(src['j'].max() < record['bones'] and np.all(src['w'].sum(axis=1) == 255), 'Invalid weights')
    require(np.isfinite(src['p']).all() and np.isfinite(src['uv']).all() and
            np.max(np.abs(src['uv'])) < 65500 and np.isfinite(src['n']).all(), 'Invalid vertex')
    out = np.zeros(points, dtype=PACKED)
    out['p'] = src['p'][:,[0,2,1]]
    out['n'] = np.rint(np.clip(src['n'][:,[0,2,1]] * 127, -127, 127))
    out['color'] = src['rgba']
    out['uv'] = src['uv']
    out['surface'][ids] = material[:,None]
    require(np.all(out['surface'][ids] == material[:,None]), 'Conflicting vertex tints')
    out['w'] = src['w']
    out['j'] = src['j']
    index = ids.astype('<u2' if points <= 65535 else '<u4')
    names = record['materials']
    anchors = None
    if ambient is None:
        ambient = Ambient(src['p'], ids, material, names)
        anchors = landmarks(keys, rest, src, ids, material, names)
    # Preserve the 40-byte record and native index order. An optional
    # postamble carries one byte of light visibility and the close face UVs.
    extra = ambient.sample(src, out['surface'], names).tobytes()
    if ambient.detailed and level < 2:
        require(np.isfinite(src['detail']).all(), 'Invalid portrait UV')
        extra = src['detail'].astype('<f2').tobytes() + extra
    return out.tobytes() + index.tobytes() + extra, len(extra) // points, ambient, anchors


def bake_residents(world, folder, surface_index, write, read_map=None, map_size=512):
    records = world['people']
    visits_stream = io.BytesIO((folder / 'Visits.regiapath').read_bytes())
    paths = visits(visits_stream, [rec['key'] for rec in records])
    require(len(paths) == world['population'], 'Count and paths disagree')
    clips = io.BytesIO((folder / world['motions']).read_bytes())
    token, size = take(clips, '2i')
    require(token in (115073,115076,115077,115078) and size == len(records), 'Unsupported rig library')
    start = take(clips, 'i')[0] if token == 115078 else size
    require(0 < start <= size, 'Unknown household offset')
    required = {v['name'] for v in paths}
    models = {}

    def store(data):
        tag = hashlib.sha256(data).hexdigest()[:24]
        path = 'residents/' + tag + '.bin'
        write(path + '.gz', data)
        return path

    for i, record in enumerate(records):
        name = record['key']
        geo = io.BytesIO((folder / (name + '.person')).read_bytes())
        keys, parents, rest = skeleton(geo, record)
        joints, stride = take(clips, 'if')
        require(joints == len(keys) and stride > 0, 'Invalid skeleton')
        count = 5 if i >= start else 3
        if 'HeldLoaf' in keys and token >= 115076:
            count = 6 if token >= 115077 else 5
        tracks, blocks = [], []
        for _ in range(count):
            frames, duration = take(clips, 'if')
            require(1 < frames <= 1024 and duration > 0, 'Invalid motion track')
            raw = array(clips, '<f', frames * joints * 7).reshape(frames, joints, 7)
            if name in required:
                tracks.append(dict(frames=frames, seconds=duration))
                blocks.append(bake_track(raw, keys, parents, rest).tobytes())
        if name not in required:
            continue
        palette = [surface_index[k] for k in record['materials']]
        levels = []
        ambient = None
        for lod, (points, triangles) in enumerate(record['lods']):
            payload, extra, ambient, marks = mesh(geo, record, palette, lod, keys, rest, ambient)
            if lod == 0:
                anchors = marks
            levels.append(dict(vertices=points, triangles=triangles, appearance=extra, path=store(payload)))
        require(not geo.read(1), 'Trailing resident bytes')
        models[name] = dict(joints=joints, gait=stride*.01, tracks=tracks, palette=palette,
                            motion=store(b''.join(blocks)), levels=levels, landmarks=anchors)
    require(not clips.read(1) and set(models) == required, 'Incomplete crowd')
    print('Residents ready.', len(paths), 'people,', len(models), 'wardrobes and',
          sum(len(m['tracks']) for m in models.values()), 'local performances.', flush=True)
    result = dict(version=1, models=models, paths=paths)
    if read_map is not None:
        result['complexion'] = complexion(read_map, map_size, store)
        result['complexion']['light'] = complexion(read_map, min(128, map_size), store)
    return result
