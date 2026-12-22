"""Measure the complete Galata approach against the actual exported colliders.

To keep this independent of the model tools, only the final mesh soup,
actor rows and the survey set-out are used. This is not a substitute for
the engine capsule test.
"""
from pathlib import Path
import argparse
import json
import math
import sys
import os
import numpy as np

from galata_stage import read, rows, unpack, positions, require, SITE
from galata_walk import write, sha


def route(studies):
    """Woods -> villa entrance -> pack junction -> hill -> market quay."""
    from galata_site import bank

    def read_road(path, labels):
        return np.array([[float(r[l]) for l in labels] for r in rows(studies / path)])

    trace = ('bank_u_m', 'bank_v_m', 'elevation_above_game_sea_m')
    grove = read_road('Woodland/Coppice.csv', trace)
    ridge = read_road('Woodland/RidgeRoad.csv', trace)
    port = read_road('Harbour/PackSetout.csv', ('bank_u_m', 'bank_v_m', 'design_z_m'))
    straight = read(studies / 'Woodland/Spec.json')['straight']
    require(np.allclose(grove[-1, :2], straight[1]) and
            np.allclose(ridge[0, :2], straight[0]) and
            np.allclose(port[0], ridge[-1], atol=.003), 'The three roads no longer meet')
    sections = [
        ('Coppice', grove), ('Spring', np.asarray([grove[-1], ridge[0]])),
        ('Ridge', ridge), ('Quay', port),
    ]
    labels, chainages, points = [], [], []
    for i, (label, data) in enumerate(sections):
        cumulative = np.r_[0., np.cumsum(np.linalg.norm(np.diff(data[:, :2], axis=0), axis=1))]
        require(np.all(np.diff(cumulative) > 0.), 'Repeated coordinates in ' + label)
        ticks = np.arange(0, cumulative[-1] - .01, .25)
        if i + 1 == len(sections):
            ticks = np.r_[ticks, cumulative[-1]]
        labels.extend([label] * len(ticks))
        chainages.extend(ticks)
        samples = np.column_stack([np.interp(ticks, cumulative, t) for t in data.T])
        points.extend(bank(*r) for r in samples)
    points = np.array(points)
    tangent = np.gradient(points[:, :2], axis=0)
    heading = np.arctan2(tangent[:, 1], tangent[:, 0])
    return np.array(labels), np.array(chainages), points, heading


def build_tree(scene, files, road):
    from sight import rtcore_scene, TriangleMesh
    engine = rtcore_scene.EmbreeScene()
    keep = []
    names = []
    geometry = {}
    low = road.min(0) - (5., 5., 5.)
    high = road.max(0) + (5., 5., 6.)
    total = 0
    for r in scene['actors']:
        name = r[0]
        m = scene['meshes'][name]
        if not m['collision']:
            continue
        if name not in geometry:
            verts, faces = unpack(files[name], m)
            geometry[name] = (verts['pos'].copy(), faces[:, :3].copy())
        p, f = geometry[name]
        q = positions(p, r).astype('f')
        if (q.min(0) > high).any() or (q.max(0) < low).any():
            continue
        keep.append(TriangleMesh(engine, q, f))
        names.append(name)
        total += len(f)
    print('Collision', len(keep), 'elements', total, 'triangles', flush=True)
    return engine, keep, np.array(names + ['MISS'])


def cast(engine, names, origins, delta):
    d = np.array(delta, 'f')
    if d.ndim == 1:
        d = np.tile(d, (len(origins), 1))
    result = engine.run(origins.astype('f'), d, output=True)
    names = names[result['geomID']]
    distances = np.where(result['geomID'] < 0, np.inf, result['tfar'])
    return distances, names


def sweep(scene, files, studies, output, review=None):
    labels, chainages, road, hd = route(studies)
    engine, keep, names = build_tree(scene, files, road)
    lateral = np.c_[-np.sin(hd), np.cos(hd), np.zeros(len(road))]
    flags = []
    report = {}

    def record(metric, mask, heights, origins, tags):
        ii = np.flatnonzero(mask)
        for group in np.split(ii, np.flatnonzero(np.diff(ii) > 1) + 1) if len(ii) else []:
            j = group[np.argmax(abs(heights[group]))]
            value = float(heights[j])
            flags.append(dict(check=metric, section=labels[j], metre=round(float(chainages[j]), 2),
                              count=len(group), value=round(value, 3) if math.isfinite(value) else None,
                              actor=str(tags[j]), at=origins[j].round(3).tolist()))

    for offset in (0., -.35, .35, -1.5, 1.5):
        p = road + lateral * offset
        floor_distance, surface = cast(engine, names, p + [0., 0., .61], [0., 0., -1.])
        error = .61 - floor_distance
        miss = ~np.isfinite(error)
        tolerance = .16 + abs(offset) * .17
        record('floor ' + str(offset), miss | (abs(error) > tolerance), error, p, surface)
        p[:, 2] += np.where(miss, 0., error)
        step = np.r_[0., np.diff(p[:, 2])]
        record('step ' + str(offset), abs(step) > .23, step, p, surface)
        clearance, overhead = cast(engine, names, p + [0., 0., .2], [0., 0., 1.])
        record('head ' + str(offset), clearance < 1.72, clearance, p, overhead)
        # A low rail or wall can be missed by vertical probes between stations.
        segments = np.diff(p, axis=0)
        seglen = np.linalg.norm(segments, axis=1)
        for h in (.32, 1., 1.7):
            distances, obstacle = cast(engine, names, p[:-1] + [0., 0., h],
                                       segments / np.maximum(.00001, seglen)[:, None])
            record(f'body {offset}/{h}', distances < seglen, distances, p, obstacle)
        report[str(offset)] = dict(no_floor=int(miss.sum()), longest_step=round(float(abs(step).max()), 3),
                                   deviation95=round(float(np.quantile(abs(error), .95)), 3))
        if offset == 0:
            foot = p
    write(output, dict(count=len(road), walk_m=round(float(np.linalg.norm(
          np.diff(road[:, :2], axis=0), axis=1).sum()), 2), tracks=report, flags=flags))
    print('Sweep', report['0.0'], len(flags), 'issues. First', flags[:3], flush=True)
    if review is not None:
        review_paths(review, labels, chainages, foot, np.degrees(hd))
        # Exercise both shoulders in Unreal, including the woods-to-meadow join
        # and the paved lane where the grass gives way to the market.
        crossings = []
        for section, stations in (('Ridge', (24, 54, 90, 114, 150, 176, 191, 226, 301, 355)),
                                  ('Quay', (25, 54, 86, 105, 126))):
            for station in stations:
                i = int(np.argmin(np.where(labels == section, abs(chainages - station), 1.e7)))
                strip = road[i] + np.linspace(-3., 3., 13)[:, None] * lateral[i]
                down, _ = cast(engine, names, strip + [0., 0., .72], [0., 0., -1.])
                if not np.isfinite(down).all():
                    raise ValueError(f'No shoulder at {section} {station} m')
                strip[:, 2] += .72 - down
                for j, position in enumerate(strip):
                    crossings.append([f'{section}{station}X{j}', *position.tolist(), -12.,
                                      float(np.degrees(hd[i])) + 90., .55 if not j else .13,
                                      j == 0, False, 72., False])
        write(review / 'GalataVerge.json', dict(stops=crossings))
    return flags


def review_paths(dest, labels, metres, foot, heading):
    def stop(n, jump=False, night=False, late=False):
        label = labels[n] + str(int(round(4 * metres[n]))) + ('N' if night else 'D')
        return [label, *foot[n].tolist(), -4., float(heading[n]), 3.3 if jump else .14,
                jump, night, 72., late]

    def point(zone, station):
        return int(np.argmin(np.where(labels == zone, abs(metres-station), 1.e7)))

    selections = {
        'GalataGrove': [('Coppice', 0), ('Coppice', 210), ('Coppice', 493),
                        ('Coppice', 522), ('Spring', 0), ('Spring', 31.4)],
        'GalataRidge': [('Ridge', 0), ('Ridge', 176), ('Ridge', 192), ('Ridge', 389),
                        ('Ridge', 440), ('Ridge', 549), ('Ridge', 699)],
        'GalataMarket': [('Quay', 0), ('Quay', 48), ('Quay', 82), ('Quay', 125), ('Quay', 160.4)],
    }
    descent, overview = [], []
    for key, pairs in selections.items():
        first, last = [point(*p) for p in (pairs[0], pairs[-1])]
        walk = [stop(i, i == first) for i in range(first, last - 4, 24)] + [stop(last)]
        # Jump to the first point only. The engine walks every remaining leg.
        write(dest / (key + '.json'), dict(stops=walk))
        views = [stop(point(*p), True) for p in pairs]
        write(dest / (key + 'Views.json'), dict(stops=views))
        overview.extend(views)
        # The individual legs start at a camera mark. In the through walk
        # the visitor must actually cross both joins on foot.
        if descent:
            walk[0][7] = False
            walk[0][6] = .14
        descent.extend(walk)
    write(dest / 'GalataRide.json', dict(stops=descent))
    dusk = [stop(point('Ridge', 192), True, True), stop(point('Ridge', 389), True, True),
            stop(point('Ridge', 405), True, True, True), stop(point('Quay', 160), True, True, True)]
    write(dest / 'GalataTwilight.json', dict(stops=dusk))
    overview.extend(dusk)
    for label, zone, s, turn in [('VillaTurn', 'Spring', 0, 63), ('VillaGarden', 'Spring', 31.4, -135),
                                  ('WestJoin', 'Ridge', 192, 95), ('HarbourTurn', 'Ridge', 440, 115),
                                  ('MarketTurn', 'Quay', 125, -95)]:
        p = stop(point(zone, s), True)
        p[0], p[5] = label, (p[5] + turn + 180) % 360 - 180
        overview.append(p)
    write(dest / 'GalataOverview.json', dict(stops=overview))


def main():
    os.environ['REGIA_FIRST_HILL'] = '0'
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    root = args.root.resolve()
    sys.path.insert(0, str(root / 'Tools'))
    from galata_walk import overlay
    world = {}
    files, _ = overlay(world, root)
    for name in world['meshes']:
        files.setdefault(name, root / 'Art/Scene' / (name + '.regia'))
    flags = sweep(world, files, root / SITE, root / 'Checks/GalataWalk/WalkReport.json',
                  root / 'Saved/DistrictReview')
    if any(row['check'].split()[1].split('/')[0] in ('0.0', '-0.35', '0.35') for row in flags):
        raise SystemExit('Investigate the central corridor in WalkReport.json')


if __name__ == '__main__':
    main()
