"""Check the Regia hilt against the baked Wayfarer before import.

Run from District after the full geometry pass. The actor uses LOD0 with
eight packed bone weights. Test all three weapon LODs over any wrist roll.
This measures the closed grip. Mixed forearm vertices, clothing and open
hands during gestures need the rendered rehearsal.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
import sys

import numpy as np
from scipy.spatial.transform import Rotation

from shape import grip, guard, sockets, wheel

DISTRICT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DISTRICT / 'Tools'))


def wayfarer(installed):
    from ensemble import PERSON

    world = json.loads((DISTRICT / 'Art/Scene/world.json').read_bytes())
    record, = [p for p in world['people'] if p['key'] == 'Wayfarer']
    path = DISTRICT / 'Art/Scene/Wayfarer.person'
    if not path.is_file():
        path = DISTRICT / 'Checks/Bakehouse/Wayfarer.person'
    digest = hashlib.sha256(path.read_bytes() + json.dumps(record['materials']).encode()).hexdigest()
    assert digest == record['hash'], 'Wayfarer must match the scene recipe'
    actor = 'P_Wayfarer_' + digest[:12] + '_01'
    if installed:
        for suffix in ('.uasset', '_Rig.uasset'):
            asset = DISTRICT / 'Content/People' / (actor + suffix)
            if not asset.is_file() or asset.stat().st_size == 0:
                raise FileNotFoundError(f'Missing matching player import {asset}')
    print(actor)
    with path.open('rb') as stream:
        magic, count, materials, levels = struct.unpack('<4i', stream.read(16))
        assert (magic, count, materials, levels) == (
            115071, record['bones'], len(record['materials']), len(record['lods']))
        names, parents = [], []
        rest = np.zeros((count, 3))
        for i in range(count):
            name, parent, *offset = struct.unpack('<32si3f', stream.read(48))
            assert -1 <= parent < i
            names.append(name.rstrip(b'\0').decode('ascii'))
            parents.append(parent)
            rest[i] = 10. * np.array(offset)  # cm to mm
            if parent >= 0:
                rest[i] += rest[parent]
        n, m = struct.unpack('<2i', stream.read(8))
        assert [n, m] == record['lods'][0]
        vertices = np.fromfile(stream, PERSON, n)
        faces = np.fromfile(stream, '<i', m * 4).reshape(-1, 4)
    # This skin section includes the anatomical hands and head. The wrist
    # chain below excludes the head and every separate garment.
    skin, = [i for i, mat in enumerate(record['materials']) if mat.startswith('Portrait')]
    return vertices, faces[faces[:, 3] == skin, :3], names, parents, rest


def hand_pose():
    source = (DISTRICT / 'Source/Regia/YardPose.cpp').read_text(encoding='utf-8')
    table = source.split('static const double HandPose[2][15][4]={', 1)[1].split('};', 1)[0]
    hand = source.split('FTransform Contact(bool Left)const', 1)[1]
    small = hand.split('return FTransform(FQuat(')[2].split('}')[0]

    def values(text):
        return np.array(list(map(float, re.findall(r'-?\d*\.\d+', text))))

    palm = values(small)
    assert palm.shape == (7,)
    return values(table).reshape(2, 15, 4)[0], palm


def close_hand(model, pose, side):
    vertices, faces, names, parents, rest = model
    curl, palm = pose
    g = 1 if side == '_l' else -1
    wrist = names.index('hand' + side)
    chain = np.arange(wrist, wrist + 16)
    assert all(names[j].endswith(side) for j in chain)
    turns = np.zeros((len(names), 3, 3))
    centres = np.zeros_like(rest)
    turns[wrist] = Rotation.from_quat(palm[:4] * [1, g, g, 1]).as_matrix().T
    centres[wrist] = -turns[wrist] @ (palm[4:] * [g, 1, 1] * 10.)
    for joint, turn in zip(chain[1:], Rotation.from_quat(curl * [1, -g, -g, 1]).as_matrix()):
        parent = parents[joint]
        assert wrist <= parent < joint
        turns[joint] = turns[parent] @ turn
        centres[joint] = centres[parent] + turns[parent] @ (rest[joint] - rest[parent])

    bones, weights = vertices['bones'], vertices['weights']
    keep = (np.isin(bones, chain) | (weights == 0)).all(axis=1)
    triangles = faces[keep[faces].all(axis=1)]
    ids, inverse = np.unique(triangles, return_inverse=True)
    assert len(ids) > 1000 and np.all(weights[ids].sum(1) == 255)
    joints = bones[ids]
    offsets = vertices['corner']['pos'][ids, None, :].astype(float) * 1000. - rest[joints]
    skinned = centres[joints] + np.einsum('njki,nji->njk', turns[joints], offsets)
    points = np.einsum('nj,njk->nk', weights[ids] / 255., skinned)
    points += np.array(sockets('Regia')['Grip_L' if g == 1 else 'Grip_R']) * 1000.
    labels = np.array([names[i].split('_')[0] for i in joints[:, 0]])
    return points, inverse.reshape(-1, 3), labels


def minimum_radius(xy):
    """Closest point of each hand triangle to the Z axis, in projection."""
    edge = np.roll(xy, 1, axis=1) - xy
    cross = xy[:, :, 0] * edge[:, :, 1] - xy[:, :, 1] * edge[:, :, 0]
    assert not ((cross > 0).all(1) | (cross < 0).all(1)).any(), 'Hand crosses the shaft axis'
    along = -(xy * edge).sum(2) / np.maximum((edge * edge).sum(2), 1.e-20)
    closest = xy + np.clip(along, 0., 1.)[:, :, None] * edge
    return np.linalg.norm(closest, axis=2).min(1)


def measure(points, indices, labels, lod):
    leather = np.array(grip('Regia', lod).vertices) * 1000.
    leather = leather[np.linalg.norm(leather[:, :2], axis=1) > 0]
    rows = np.unique(leather[:, 2])
    z = points[:, 2]
    stop = 1000. * min(v[2] for v in guard(lod).vertices)
    base = 1000. * max(v[2] for v in wheel('Regia', lod).vertices)
    clearance = min(stop - z.max(), z.min() - base)
    assert clearance > 5., f'Hand too close to guard or pommel ({clearance:.2f} mm)'
    assert rows.min() < z.min() <= z.max() < rows.max(), 'Hand leaves the leather'
    rings = np.array([leather[leather[:, 2] == row, :2] for row in rows])
    # Uniformly scaled convex sections permit linear interpolation between rings.
    span = slice(np.searchsorted(rows, z.min()) - 1, np.searchsorted(rows, z.max()) + 1)
    profile = rings[span] / np.linalg.norm(rings[span, :1], axis=2, keepdims=True)
    assert np.allclose(profile, profile[0]), 'Grip cross section changes under the hand'
    edge = np.roll(rings, 1, axis=1) - rings
    normal = np.stack([edge[:, :, 1], -edge[:, :, 0]], axis=2)
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    distances = (normal * rings).sum(2)
    assert (distances > 0).all() or (distances < 0).all()
    # Verify every candidate supporting plane contains its entire ring.
    projected = np.einsum('rij,rkj->rik', normal, rings)
    assert (projected * np.sign(distances)[:, :, None] <= np.abs(distances)[:, :, None] + 1.e-7).all()
    inner = np.abs(distances).min(1)
    outer = np.linalg.norm(rings, axis=2).max(1)

    # A lower bound over whole triangles. Their closest radius and the
    # thickest section within their height span need not occur together.
    low, high = z[indices].min(1), z[indices].max(1)
    limit = np.maximum(np.interp(low, rows, outer), np.interp(high, rows, outer))
    for row, radius in zip(rows, outer):
        limit = np.where((low < row) & (row < high), np.maximum(limit, radius), limit)
    lower = (minimum_radius(points[indices, :2]) - limit).min()
    upper = np.linalg.norm(points[:, :2], axis=1) - np.interp(z, rows, inner)
    gap = max(upper[labels == d].min() for d in ('index', 'middle', 'ring', 'pinky', 'thumb'))
    return lower, gap, clearance


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--installed', action='store_true', help='Also require matching player and rig asset names')
    model, pose = wayfarer(parser.parse_args().installed), hand_pose()
    for side in ('_r', '_l'):
        hand = close_hand(model, pose, side)
        for level in range(3):
            lower, gap, clearance = measure(*hand, level)
            print(f'{side[-1]} LOD{level} {len(hand[1])} triangles   lower {lower:+.3f} mm   '
                  f'finger gap at most {gap:+.3f} mm   fittings {clearance:.2f} mm')
            assert lower > -1., 'Finger surface cuts into the leather'
            assert gap < 1., 'Finger too far from the grip'


if __name__ == '__main__':
    main()
