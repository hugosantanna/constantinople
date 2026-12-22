"""Lightweight in-memory check of the Milion generator and route clearances.

Run standalone. Optional --prepared points at an already baked District
directory and checks its material registrations and generated walk scripts.
No editor, world rebuild or asset writes.
"""
import argparse
import json
import math
from pathlib import Path
import struct
from unittest.mock import patch

import numpy as np
from shapely.geometry import LineString, MultiPoint
from shapely.ops import unary_union

import stonework as sw
from arcades import market_marker
from milion_arch import CENTRE, YAW
from street import ANGLE, MILION
from finishes import maps
from milion_finishes import RECIPES


def read_piece(data):
    code, nv, nf, nm = struct.unpack_from('<4i', data)
    assert code == 115023
    v = np.frombuffer(data, sw.VERTEX, nv, offset=16)
    f = np.frombuffer(data, '<i4', 4 * nf, offset=16 + nv * sw.VERTEX.itemsize).reshape(-1, 4)
    assert f[:, 3].min() >= 0 and f[:, 3].max() < nm
    assert np.isfinite(v['detail']).all()
    assert np.max(abs(np.linalg.norm(v['normal'], axis=1) - 1)) < .0001
    tri = v['pos'][f[:, :3]]
    geom = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    shading = v['normal'][f[:, :3]].mean(1)
    # stonework serializes the reverse of the mathematical winding for UE.
    assert ((geom * shading).sum(1) < 0).all()
    return tri


def standing_obstacles(body):
    keep = (body[:, :, 2].min(1) < CENTRE[2] + 2.6) & (body[:, :, 2].max(1) > CENTRE[2] + .05)
    return unary_union([MultiPoint(tri[:, :2]).convex_hull for tri in body[keep]])


def first_up(tris, points):
    # The export winding points into the surface. A hit from underneath
    # must have a positive signed area in XY. Cast in the same direction
    # as the district's clearance survey, from above a rider's head.
    a, b, c = tris.transpose(1, 0, 2)
    u, v = b - a, c - a
    det = np.cross(u, v)[:, 2]
    idx = np.where((abs(det) > 1e-10) & (tris[:, :, 2].max(1) > 2.5))[0]
    a, u, v, det = (x[idx] for x in (a, u, v, det))
    dx = points[:, 0, None] - a[:, 0]
    dy = points[:, 1, None] - a[:, 1]
    s = (dx * v[:, 1] - dy * v[:, 0]) / det
    t = (dy * u[:, 0] - dx * u[:, 1]) / det
    z = a[:, 2] + s * u[:, 2] + t * v[:, 2]
    z[(z <= 2.5) | (s < -1e-6) | (t < -1e-6) | (s + t > 1.000001)] = np.inf
    index = np.argmin(z, axis=1)
    return z[np.arange(len(z)), index], det[index]


def check_cover(tris, n):
    axis = np.linspace(-5.93, 5.93, n)
    points = np.array([(x, y) for x in axis for y in axis if min(abs(x), abs(y)) < 3.15])
    c, s = math.cos(math.radians(-YAW)), math.sin(math.radians(-YAW))
    local = (tris - CENTRE) @ np.array(((c, s, 0), (-s, c, 0), (0, 0, 1)))
    # Discard elements outside the overhead span before allocating ray batches.
    keep = (local[:, :, 2].max(1) > 2.5) & (local[:, :, :2].min(1) < 6).all(1)
    subset = local[keep & (local[:, :, :2].max(1) > -6).all(1)]
    step = max(1, 150000 // len(subset))
    for i in range(0, len(points), step):
        heights, areas = first_up(subset, points[i:i + step])
        assert np.isfinite(heights).all() and (areas > 0).all() and heights.min() > 4.5
    return len(points)


def check_routes(stops, obstacles):
    for name in ('Headway', 'BasilicaApproach', 'Zeuxippos'):
        route = json.loads((stops / (name + '.json')).read_bytes())['stops']
        clearance = min(LineString([a[1:3], b[1:3]]).distance(obstacles)
                        for a, b in zip(route, route[1:]) if not b[7])
        assert 1.0 < clearance < 3.35, (name, clearance)
        print(name, 'minimum distance to Milion collision', round(clearance, 3), 'm')


def memory_material(module, key, label, size):
    # Exercise the same production recipes while keeping the bake cache and
    # PNG files untouched. Verify direct tangent normals and packed masks.
    color, normals, masks, repeat = module.make(key, size)
    for image in (color, normals, masks):
        assert image.dtype == np.uint8 and image.shape == (size, size, 3)
        if key in ('MilionRoofLead', 'MilionRoofGold', 'MilionGilding',
                   'MilionBronze', 'MilionCasting'):
            # The tiling boundary should behave like an ordinary sampling
            # step in the interior, including the metal and roughness maps.
            for axis in (0, 1):
                x = image.astype('f')
                step = np.abs(x - np.roll(x, 1, axis=axis))
                border = np.take(step, 0, axis=axis).mean()
                assert border < 1.5 * step.mean() + .06, (key, axis, border)
    if key in ('MilionRoofLead', 'MilionRoofGold'):
        # PBR detail in the folds and fine pits, no high-contrast stains
        # as large as the original roof tile. The 1.17 m bronze recipe
        # had a red-channel standard deviation of 31 digital levels.
        assert np.std(color[:, :, 0]) < 16
        assert size >= 1024 and min(repeat) >= 2.
    assert normals[:, :, 2].min() >= 127 and np.ptp(masks[:, :, 1]) > 12
    assert np.ptp(color[:, :, 0]) > 22
    maps(label, 1., 1., repeat)


def check(prepared):
    assert CENTRE[:2] == MILION[:2]
    assert not (sw.chunks or sw.mesh_records), 'Run this test in its own interpreter'
    if prepared:
        stage = json.loads((prepared / 'Checks/Stages/Forecourt.json').read_bytes())
        sw.surfaces.update(stage['surfaces'])
    payload = {}
    with (patch.object(sw, 'writebytes', lambda path, data: payload.update({path.stem: data})),
          patch('district_surfaces.material', memory_material)):
        market_marker()
    assert set(payload) == {'Milion', 'Milion_Body', 'MilionOrder'}
    assert sw.mesh_records['Milion_Body']['proxy'] and not sw.mesh_records['Milion']['collision']
    assert sum(row[0] == 'MilionOrder' for row in sw.chunks) == 8
    assert [row[0] for row in sw.chunks[-3:]] == ['SpindleLamp', 'Milion', 'Milion_Body']
    materials = set(sw.mesh_records['Milion']['materials']) | set(sw.mesh_records['MilionOrder']['materials'])
    assert materials == RECIPES.keys()
    assert all(sw.surfaces[name]['colorMap'] == name + '_C' for name in materials)
    print('Dedicated surfaces', len(materials), 'faces in one spring column', len(read_piece(payload['MilionOrder'])))
    art, body = (read_piece(payload[key]) for key in ('Milion', 'Milion_Body'))
    print('Faces', len(art), 'art and', len(body), 'collision')
    print('Overhead hits', check_cover(art, 35), 'art and', check_cover(body, 73), 'collision')
    obstacles = standing_obstacles(body)
    axis = sw.rot(12, 0, YAW)
    clear = LineString([(CENTRE[0] + s * axis[0], CENTRE[1] + s * axis[1])
                        for s in (-1, 1)]).distance(obstacles)
    assert clear > 3.3
    print('Clear width', round(clear * 2, 3), 'm')
    east = (-98.089, 115.125)
    west = np.add(CENTRE[:2], sw.rot(-18., 0., ANGLE))
    for label, end in (('Mese', west), ('Augustaion', east)):
        clearance = LineString([CENTRE[:2], end]).distance(obstacles)
        assert clearance > 1.9
        print(label, 'axis clearance', round(clearance, 3), 'm')
    if prepared:
        check_routes(prepared / 'Saved/DistrictReview', obstacles)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepared', type=Path)
    check(parser.parse_args().prepared)
