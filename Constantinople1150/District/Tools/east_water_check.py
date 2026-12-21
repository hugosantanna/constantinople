"""Check the baked First Hill sluice before Unreal import.

Only the station's own meshes, pivots, packed gardener and walk proxy are
tested. Moving rigs, ground joins, audio and prompts still need a live walk.
"""
from math import dist, radians
from pathlib import Path
import argparse
import json
import struct

import numpy as np
from shapely.geometry import LineString, Point, box

import east_water as station
from sight import read_mesh
from surface_policy import check_architecture


def _worker(scene, visits, board):
    """Read the final, remapped roster as APassers reads it."""
    signature, count = struct.unpack_from('<2i', visits)
    assert signature == 115081 and count == scene['population']
    offset = 8
    matched = []
    for _ in range(count):
        model, expression, flags, stops, yaw, _, _, _, _, delay, _ = struct.unpack_from('<4i7f', visits, offset)
        offset += 44
        if flags & 1 and stops > 1 and dist(struct.unpack_from('<3f', visits, offset), board*100.) < .5:
            assert scene['people'][model]['key'] == 'Gardener' and flags == 1
            assert expression == 0 and yaw == 0. and delay == station.STOP
            matched.append(np.frombuffer(visits, '<f4', 5*stops, offset).reshape(-1, 5))
        offset += 20*stops
    assert len(matched) == 1, 'Expected one daylight gardener on the treadle'
    packed = matched[0]
    intended = np.asarray(station.round_points())
    assert np.allclose(packed[:, :4], intended*[100, 100, 100, 1], rtol=0., atol=.01)
    return LineString([*intended[:, :2], intended[0, :2]]), float(packed[:, 4].max()/100.)


def check(scene, visits, folder):
    tags = {name: np.add(station.ORIGIN, pivot) for name, pivot, _ in station.MOTION}
    names = {'FH_EastWater', 'FH_EastWaterBody', 'FH_EastHerbs'} | {'FH_'+tag for tag in tags}
    rows = [a for a in scene['actors'] if a[0] in names or a[-1] in tags]
    assert len(rows) == len(names) and {a[0] for a in rows} == names
    meshes = {name: scene['meshes'][name] for name in names}
    check_architecture(meshes, scene['materials'])
    obstacles = []
    flow = {}
    for name, x, y, z, yaw, sx, sy, sz, _, fixed, tag in rows:
        meta = meshes[name]
        assert (yaw, sx, sy, sz) == (0., 1., 1., 1.)
        if tag:
            assert name == 'FH_'+tag and not fixed and not meta['nanite']
            assert dist([x, y, z], tags[tag]) < .0001
        else:
            assert fixed and name[3:] not in tags
        v, f = read_mesh(name, folder)
        assert len(f) == meta['triangles'] and np.isfinite(v['uv']).all()
        xyz = v['pos']+[x, y, z]
        assert np.isfinite(xyz).all()
        assert (xyz.min(0) >= [169., 375., -13.70]).all() and (xyz.max(0) <= [184., 405., -11.40]).all()
        tri = v['pos'][f[:, 2::-1]]
        normals = np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0])
        assert (np.sum(normals*v['normal'][f[:, 2::-1]].mean(1), axis=1) > 0.).all(), name
        if name == 'FH_EastWaterBody':
            assert meta['collision'] and meta['proxy']
            # Every simple box contributes twelve consecutive triangles.
            for body in xyz[f[:, :3]].reshape(-1, 36, 3):
                assert len(np.unique(body, axis=0)) == 8
                obstacles.append(box(*body[:, :2].min(0), *body[:, :2].max(0)))
        else:
            assert not meta['collision'], name
        if tag and 'Water' in meta['materials']:
            flow[tag] = xyz-np.asarray(station.ORIGIN)

    # Both falls must meet their lip and their runnel at full flow.
    for side in (-1, 1):
        channel = flow['EastBranches']
        spout = flow['EastSpills']
        runnel = flow['EastRills']
        for water in (channel, spout, runnel):
            assert abs(water[:, 0]-station.BED*side).min() < .13
        water = spout[spout[:, 0]*side > 0.]
        assert water[:, 1].min() < channel[:, 1].max() and water[:, 1].max() > runnel[:, 1].min()
        assert water[:, 2].max() >= channel[:, 2].min() and water[:, 2].min() <= runnel[:, 2].max()
    assert abs(station.LIFT-radians(93)*station.WHEEL) < .0001

    walk, margin = _worker(scene, visits, tags['EastBoard'])
    clearance = min(walk.distance(shape) for shape in obstacles)
    assert clearance > .31+margin, 'Worker course approaches masonry or spokes'
    assert box(169., 375., 184., 405.).contains(walk.buffer(.31+margin))
    # Test the visitor position while the gardener occupies the treadle.
    visitor = Point(174.90, 385.18)
    assert min(visitor.distance(shape) for shape in obstacles) > .31
    assert visitor.distance(Point(tags['EastBoard'][:2])) > .74
    assert visitor.distance(Point(tags['EastSpindle'][:2])) < 1.87
    return dict(actors=len(rows), moving=len(tags), triangles=sum(m['triangles'] for m in meshes.values()),
                boxes=len(obstacles), circuitMetres=round(walk.length, 3),
                clearanceMetres=round(clearance, 3), spareMetres=round(clearance-.31-margin, 3))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path, nargs='?',
                        default=Path(__file__).resolve().parents[1]/'Checks'/'Campaign'/'Scene')
    root = parser.parse_args().folder
    print(json.dumps(check(json.loads((root/'world.json').read_bytes()),
                           (root/'Visits.regiapath').read_bytes(), root), indent=2))
