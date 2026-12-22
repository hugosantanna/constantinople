"""Locate gaps in Galata planting from the moving saddle and low beside the track.

Run with the same full-city bake as rider.py. Optional external planting tables
use metres in Blender's water frame (X, Y, H). Never alter the input scene.
A clump centre near a terrain hit is a proximity test, not evidence of visible
blades. Solid tree cards may hide more ground than their masked textures do.
"""
import argparse
import csv
import hashlib
import json
from math import cos, radians, sin, tan
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from rider import EYE, ROAD, SEA, assemble, route, sw


def plan(eyes, headings):
    for s in (192, 346, 380, 386, 389, 392, 398, 405, 414, 420):
        yield f'Road{s}', eyes[s], headings[s], -4., 72., 1440, 810
    yield 'Tight', eyes[389], 48.5, -1.3, 37., 2560, 1092
    # Keep the lens on the road. Aim across its left shoulder at close range.
    yield 'Low389', eyes[389] + [0, 0, .62-EYE], headings[389]-30., -11., 72., 1440, 810


def plants(files):
    coords = []
    for table in files:
        start = len(coords)
        with table.open(encoding='utf-8-sig', newline='') as f:
            reader = csv.DictReader(f)
            if not {'X', 'Y', 'prototype'}.issubset(reader.fieldnames or []):
                raise ValueError(f'{table.name} requires X, Y and prototype')
            for row in reader:
                kind = row['prototype'].split('_', 1)[0].upper()
                if kind in {'TURF', 'CLUMP', 'SEED', 'ROSETTE', 'FLOWER', 'HERB',
                            'OLDSTALK', 'SCRUB', 'GRASS', 'STRAW', 'FERN'}:
                    xy = (float(row['X']), -float(row['Y']))
                    if not (-2400 < xy[0] < -600 and -2000 < xy[1] < -800):
                        raise ValueError(f'{table.name} outside Galata. Check Y sign and units.')
                    coords.append(xy)
        if len(coords) == start:
            raise ValueError(f'No herb or grass centres found in {table.name}. Check prototype names.')
    return cKDTree(coords)


def cast(scene, view):
    _, eye, degrees, angle, field, width, height = view
    yaw, pitch = radians(degrees), radians(angle)
    forward = np.array([cos(yaw)*cos(pitch), sin(yaw)*cos(pitch), sin(pitch)])
    right = np.array([-sin(yaw), cos(yaw), 0.])
    up = np.cross(forward, right)
    # Use horizontal sensor fit for both aspect ratios.
    f = .5*width/tan(radians(field)*.5)
    px, py = np.meshgrid(np.arange(0, width, 12), np.arange(0, height, 6))
    delta = forward*f + (px.ravel()+.5-width/2)[:, None]*right
    delta += (height/2-py.ravel()-.5)[:, None]*up
    unit = np.ascontiguousarray(delta/np.linalg.norm(delta, axis=1)[:, None], 'f')
    origins = np.tile(eye.astype('f'), (len(unit), 1))
    hits = scene.run(origins, unit, output=True)
    return px, py, hits, origins, unit


def digest(f):
    sha = hashlib.sha256()
    with f.open('rb') as source:
        for chunk in iter(lambda: source.read(1024*1024), b''):
            sha.update(chunk)
    return sha.hexdigest()


def scan(out, tables, road):
    sources = [sw.ROOT/'Art/Scene/world.json', road, *tables]
    before = [digest(f) for f in sources]
    _, eyes, headings = route(road)
    paths = cKDTree(eyes[:, :2])
    planted = plants(tables) if tables else None
    scene, keep, actors = assemble()
    terrain, = [i for i, row in enumerate(actors) if row[0] == 'Sykai']
    evidence = {}
    for view in plan(eyes, headings):
        name, eye, yaw, pitch, fov, w, h = view
        px, py, hits, origins, unit = cast(scene, view)
        # Compare only existing ground, never water, houses, trees or fort.
        mask = (hits['geomID'] == terrain) & (hits['tfar'] > 0) & (hits['tfar'] < 450)
        distance = hits['tfar'][mask]
        xyz = origins[mask] + unit[mask]*distance[:, None]
        xyz[:, 2] -= SEA
        if not len(xyz) or not np.isfinite(xyz).all():
            raise ValueError(f'No valid ground at {name}')
        # The one-metre samples yield an upper bound. Refine with adjacent
        # segments so a half-metre gap between samples is not a false verge.
        _, nearest = paths.query(xyz[:, :2])
        offsets = []
        for side in (-1, 1):
            idx = np.clip(nearest + min(0, side), 0, len(eyes)-2)
            ab = eyes[idx+1, :2] - eyes[idx, :2]
            ap = xyz[:, :2] - eyes[idx, :2]
            t = np.clip((ab*ap).sum(axis=1)/(ab*ab).sum(axis=1), 0., 1.)
            offsets.append(np.linalg.norm(ap-t[:, None]*ab, axis=1))
        offset = np.minimum(*offsets)
        nearest_plant = planted.query(xyz[:, :2])[0] if planted else None
        u, v = px.ravel()[mask], py.ravel()[mask]
        columns = [u, v, *xyz.T, distance, offset]
        header = 'px,py,x,y,H,range_m,track_offset_m'
        if planted:
            columns.append(nearest_plant)
            header += ',nearest_plant_m'
        np.savetxt(out/(name+'.csv'), np.column_stack(columns), delimiter=',',
                   fmt=['%d', '%d']+['%.4f']*(len(columns)-2), header=header, comments='')
        summary = dict(eye_game=eye.tolist(), yaw=float(yaw), pitch=pitch,
                       field=fov, size=[w, h], samples=int(mask.sum()), bands=[])
        for a, b in ((0, 8), (8, 20), (20, 45), (45, 100), (100, 450)):
            take = (distance >= a) & (distance < b) & (offset > 2.)
            if not take.any():
                continue
            s = dict(range_m=[a, b], outside_lane=int(take.sum()))
            if planted:
                near = nearest_plant[take]
                s['within_60cm'] = int((near <= .60).sum())
                s['over_2m'] = int((near > 2.).sum())
                j = np.flatnonzero(take)[near.argmax()]
                s['widest_gap_probe'] = [round(float(q), 3) for q in
                                         (u[j], v[j], *xyz[j], nearest_plant[j])]
            summary['bands'].append(s)
        evidence[name] = summary
    if before != [digest(f) for f in sources]:
        raise RuntimeError('Inputs changed during the survey. Repeat in an unused directory.')
    info = dict(world=before[0], route=before[1], planting=before[2:], views=evidence)
    (out/'Meadow.json').write_text(json.dumps(info, indent=1)+'\n', encoding='utf8')
    print(len(keep), 'placed surfaces,', len(evidence), 'view checks,',
          sum(r['samples'] for r in evidence.values()), 'ground probes')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--plants', type=Path, action='append', default=[])
    parser.add_argument('--road', type=Path, default=ROAD)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    scan(args.output, args.plants, args.road)
