"""Independent checks of the combined scene for city_audit.py."""
from dataclasses import dataclass
from hashlib import sha256
import json
import math
import re
import struct
import zlib

import numpy as np
import shapely as geo


def require(test, message):
    if not np.all(test):
        raise ValueError(message)


def route_checks(audit, root):
    """Probe the straight segments, not just the named stops."""
    folder = root / 'District/Saved/DistrictReview'
    with np.load(root / 'District/Checks/MapAll.npz', allow_pickle=False) as grid:
        origin = np.array([grid['x'], grid['y']])
        step = float(grid['unit'])
        reach = grid['reach']
    require(0 < step <= .2 and reach.dtype == np.bool_, 'Unexpected reach grid')
    summaries = {}
    pair = []
    for key in ('Enclosure', 'Embassy', 'ManganaWalk', 'ManganaDusk', 'Senate',
                'Council', 'Chalke', 'Audience', 'Porters', 'Garden'):
        stops = audit.load(folder / (key + '.json'))['stops']
        require(stops[0][7] and not any(s[7] for s in stops[1:]), f'{key} resets after departure')
        xy = np.array([s[1:3] for s in stops])
        lengths = np.linalg.norm(np.diff(xy, axis=0), axis=1)
        require(len(stops) > 1 and np.isfinite(xy).all() and lengths.sum() > 0, f'{key} empty path')
        points = np.vstack([np.linspace(a, b, 2+int(length/.05))
                            for a, b, length in zip(xy, xy[1:], lengths)])
        i, j = np.rint((points - origin) / step).astype(int).T
        require((i >= 0) & (j >= 0) & (i < reach.shape[1]) & (j < reach.shape[0]), f'{key} off map')
        miss = ~reach[j, i]
        summaries[key] = dict(plan_m=round(float(lengths.sum()), 2),
                              samples=len(points), misses=int(miss.sum()), start=stops[0][0])
        if np.any(miss):
            x, y = points[miss][0]
            audit.warn(f'{key} has {miss.sum()} nearest grid misses starting at ({x:.2f},{y:.2f}).')
            # The raster is conservative near columns. A sub-cell disagreement
            # warrants inspection. A gap wider than one cell is a hard finding.
            cols = np.clip(i[miss, None]+[-1,0,1], 0, reach.shape[1]-1)
            rows = np.clip(j[miss, None]+[-1,0,1], 0, reach.shape[0]-1)
            close = reach[rows[:, :, None], cols[:, None, :]].any(axis=(1, 2))
            audit.check(close, f'{key} crosses an unreachable patch larger than one grid cell')
        if key in ('Enclosure', 'ManganaWalk', 'ManganaDusk'):
            audit.check(np.linalg.norm(xy[0]-xy[-1]) < .5, f'{key} lacks a return to its start')
        if key in ('Enclosure', 'Embassy'):
            # A named stop can be renamed. Require geometric visits in order.
            points_of_interest = [(48, 138), (48, 174), (48, 198), (80, 217), (48, 138)]
            if key == 'Embassy':
                points_of_interest.insert(0, (65, 94))
            offset = 0
            for target in points_of_interest:
                passed = np.flatnonzero(np.linalg.norm(points[offset:]-target, axis=1) < 2.)
                require(len(passed) > 0, f'{key} skips {target}')
                offset += passed[0]+1
        if key.startswith('Mangana'):
            pair.append(xy)
            require(np.all([s[8] == (key == 'ManganaDusk') for s in stops]), f'{key} light flag')
            require(np.min(np.linalg.norm(xy-[481., -412.], axis=1)) < 2., f'{key} misses landing')
    audit.check(np.array_equal(*pair), 'Mangana day and night paths differ')
    audit.data['routes'] = summaries
    audit.note(f'{sum(r["samples"] for r in summaries.values()):,} plan samples over '
               f'{len(summaries)} prescribed routes. No engine playthrough implied.')


@dataclass
class Visits:
    courses: list
    model: np.ndarray
    day: np.ndarray
    seated: np.ndarray
    inside: np.ndarray
    height: np.ndarray
    crc: str


def household_tail(data, offset, tag, paths):
    """Initial home state and floor records, without simulating the schedule."""
    inside = np.zeros(len(paths), bool)
    if tag >= 115079:
        houses, = struct.unpack_from('<i', data, offset)
        offset += 4
        require(0 < houses <= len(paths), 'Invalid household count')
        seen = set()
        for _ in range(houses):
            visit, seed, duty, n, size = struct.unpack_from('<5i', data, offset)
            require(0 <= visit < len(paths) and visit not in seen and 0 <= duty <= 8 and seed >= 0
                    and 2 <= n <= 120 and 0 < size <= 100, 'Invalid household record')
            seen.add(visit)
            offset += 20 + size
            stops = {}
            for _ in range(n):
                key, task, angle = struct.unpack_from('<2if', data, offset)
                require(0 <= key < len(paths[visit]) and key not in stops and 1 <= task <= 6
                        and math.isfinite(angle), 'Invalid household activity')
                stops[key] = task
                offset += 12
            require(1 in stops.values(), 'Household route lacks a return')
            inside[visit] = stops.get(0) == 1
    if tag == 115081:
        floors, = struct.unpack_from('<i', data, offset)
        offset += 4
        require(0 < floors <= 64, 'Invalid floor count')
        for _ in range(floors):
            datum, w, h, x, y, step = struct.unpack_from('<f2i3f', data, offset)
            require(min(w, h) > 0 and w*h < 4000000 and 4. < step < 20.
                    and np.isfinite([datum, x, y]).all(), 'Invalid floor grid')
            offset += 24 + w*h
    require(offset == len(data), 'Visit binary truncated or unsupported trailing data')
    return inside


def residents(audit, scene):
    """Read actual visit data and inspect the highest detail of each used rig."""
    data = (scene.folder / 'Visits.regiapath').read_bytes()
    tag, count = struct.unpack_from('<2i', data)
    require(tag in (115075, 115081) and count == scene.world['population'] and count > 0,
            'Resident count differs from visit binary')
    people = scene.world['people']
    offset, moving = 8, 0
    paths, indices, daylight, seated, scales = [], [], [], [], []
    for _ in range(count):
        model, _, flags, n, *params = struct.unpack_from('<4i7f', data, offset)
        require(0 <= model < len(people) and 0 < n <= 8096 and flags >= 0, 'Invalid visit')
        require(np.isfinite(params).all() and params[4] > 0., 'Invalid resident scale or timing')
        xyz = np.frombuffer(data, '<f4', n * 5, offset+44).reshape(n, 5)[:, :3].astype(float) / 100.
        require(np.isfinite(xyz), 'Invalid resident waypoint')
        if np.linalg.norm(np.ptp(xyz[:, :2], axis=0)) > .10:
            moving += 1
        paths.append(xyz)
        indices.append(model)
        scales.append(params[4])
        daylight.append(bool(flags & 1))
        seated.append(bool(flags & 2))
        offset += 44 + 20*n
    inside = household_tail(data, offset, tag, paths)
    iris = {}
    eye_lights = {'GraveWalker':'GroveCold', 'VaultWarden':'GroveEmber',
                  'TombBearer':'GroveCold', 'AshShroud':'GroveCold'}
    for model in sorted(set(indices)):
        person = people[model]
        raw = (scene.folder / (person['key'] + '.person')).read_bytes()
        stamp = sha256(raw)
        stamp.update(json.dumps(person['materials']).encode())
        require(stamp.hexdigest() == person['hash'], f'Outdated character {person["key"]}')
        version, bones, slots, lods = struct.unpack_from('<4i', raw)
        require(version == 115071 and bones == person['bones'] and slots == len(person['materials'])
                and lods == len(person['lods']), f'Invalid model header {person["key"]}')
        n, m = struct.unpack_from('<2i', raw, 16+48*bones)
        require([n, m] == person['lods'][0] and n > 0 and m > 0, f'Invalid LOD0 {person["key"]}')
        f = np.frombuffer(raw, '<i4', 4*m, 24+48*bones+60*n).reshape(m, 4)
        require(f.min() >= 0 and f[:, :3].max() < n and f[:, 3].max() < slots, 'Bad rig triangles')
        eyes = eye_lights.get(person['key'], 'Iris')
        require(eyes in person['materials'], f'{person["key"]} lacks {eyes} eyes')
        ids = np.unique(f[f[:, 3] == person['materials'].index(eyes), :3])
        vertices = np.ndarray((n, 3), dtype='<f4', buffer=raw, offset=24+48*bones, strides=(60, 4))
        require(len(ids) and np.isfinite(vertices[ids]).all(), f'Invalid eyes for {person["key"]}')
        if eyes != 'Iris':
            require(np.any(np.array(scene.world['materials'][eyes].get('glow', [])) > 0),
                    f'Missing eye glow for {person["key"]}')
            # The warden has a single amber light in the +X socket.
            # The other three heads have a cold light on either side.
            left, right = vertices[ids, 0].min(), vertices[ids, 0].max()
            if person['key'] == 'VaultWarden':
                require(.019 < left < right < .048 and .004 < right-left < .012,
                        'Missing or misplaced solitary warden eye')
            else:
                require(-.05 < left < -.021 and .021 < right < .05,
                        f'Expected a pair of eye lights for {person["key"]}')
        iris[model] = float(np.mean(vertices[ids, 2]))
        require(.70 < iris[model] < 2., f'Unexpected bind-pose eye height for {person["key"]}')
    audit.data['inputs']['Visits.regiapath'] = sha256(data).hexdigest()
    audit.note(f'{count} placements including {moving} multi-position paths, {sum(daylight)} day-only. '
               f'{len(iris)} distinct model indices, all with LOD0 eye geometry. '
               'No inference of unique identities or runtime movement.')
    heights = np.where(seated, 1.22, [iris[i] for i in indices]) * scales
    return Visits(paths, np.array(indices), np.array(daylight), np.array(seated), inside,
                  heights, f'{zlib.crc32(data):08X}')


def check_core(audit, scene, root):
    # A fitted base can require a different join cut at each column.
    col = [a for k, group in scene.actors.items()
           if re.fullmatch(r'MarbleOfSenate(?:_Join[1-9][0-9]*)?', k) for a in group]
    require(len(col) == 6, 'Senate column count')
    xy = np.array([r[1:3] for r in col])
    front = xy[xy[:, 0] < 42]
    rear = xy[xy[:, 0] > 42]
    require(len(front) == 4 and len(rear) == 2 and np.ptp(front[:, 0]) < .02 and
            np.ptp(rear[:, 0]) < .02 and np.min(np.diff(np.sort(front[:, 1]))) > 6 and
            np.allclose(np.sort(rear[:, 1]), [front[:, 1].min(), front[:, 1].max()], atol=.02),
            'Senate lost its aligned front four and two rear columns')
    audit.note('Six Senate column placements. Four face west with two behind the outside pair.')
    tower, fort = scene.single('GalataTower'), scene.single('Kastellion')
    separation = math.dist(tower[1:3], fort[1:3])
    require(tower[-1] == 'LaterGalata' and fort[-1] != 'LaterGalata', 'Period comparison tags')
    require(abs(separation-404.5) < .2, 'Unexpected Galata separation')
    for name in ('GalataTower', 'Kastellion'):
        scene.mesh(name, scenic=True)
    audit.note(f'Kastellion to comparison tower {separation:.1f} m between model pivots.')
    route_checks(audit, root)
    residents(audit, scene)


def surface(grid, indices, xy):
    """Vertical intersections with exported faces of a rectilinear grid.

    Different terrain meshes use different spacing. Index occupied cells by
    their actual vertices and barycentrically test the two authored faces.
    Absent seabed triangles stay absent. Never extrapolate to the next cell.
    """
    x, y = np.unique(grid[:, 0]), np.unique(grid[:, 1])
    cols = np.searchsorted(x, grid[:, 0])[indices]
    rows = np.searchsorted(y, grid[:, 1])[indices]
    require((np.ptp(cols, axis=1) == 1) & (np.ptp(rows, axis=1) == 1),
            'Expected a rectangular terrain grid')
    keys = cols.min(axis=1) + len(x)*rows.min(axis=1)
    del cols, rows
    order = np.argsort(keys)
    keys = keys[order]
    require(not np.any(keys[:-2] == keys[2:]), 'Multiple overlapping terrain faces per cell')
    heights = np.full(len(xy), -np.inf)
    valid = np.flatnonzero((xy[:, 0] >= x[0]) & (xy[:, 0] <= x[-1]) &
                           (xy[:, 1] >= y[0]) & (xy[:, 1] <= y[-1]))
    i = np.clip(np.searchsorted(x, xy[valid, 0], side='right')-1, 0, len(x)-2)
    j = np.clip(np.searchsorted(y, xy[valid, 1], side='right')-1, 0, len(y)-2)
    cell = i + len(x)*j
    start = np.searchsorted(keys, cell)
    for half in (0, 1):
        k = np.minimum(start+half, len(keys)-1)
        ok = keys[k] == cell
        at = valid[ok]
        a, b, c = grid[indices[order[k[ok]]]].transpose(1, 0, 2)
        bx, by, bz = (b-a).T
        cx, cy, cz = (c-a).T
        px, py = (xy[at] - a[:, :2]).T
        det = bx*cy-by*cx
        require(np.abs(det) > 0, 'Degenerate terrain face')
        u = (px*cy-py*cx)/det
        v = (bx*py-by*px)/det
        hit = (u >= -1.e-8) & (v >= -1.e-8) & (u+v <= 1.+1.e-8)
        heights[at[hit]] = (a[:, 2]+u*bz+v*cz)[hit]
    return heights


def check_relief(audit, scene, survey, centres, envelopes, pins):
    """Reconstruct visible ground from actual .regia triangles, never from a height API."""
    houses = [q for q in survey['lots'] if q['levels']]
    doors = np.array([q['door'] for q in houses])
    corners = geo.get_coordinates(envelopes).reshape(-1, 5, 2)[:, :4].reshape(-1, 2)
    watch = list(audit.data['pins'])
    sample = np.arange(-30., 31., 3.)
    offsets = np.array(np.meshgrid(sample, sample)).reshape(2, -1).T
    around = np.vstack([np.array(pins[key].coords[0])+offsets for key in watch])
    points = np.vstack((centres[:, :2], doors[:, :2], corners, around))
    ground = np.full(len(points), -np.inf)
    for name in ('Peninsula', 'Slopes', 'Sykai', 'BaseGround'):
        v, f = scene.placed(name)
        ix = f[:, :3]
        if name == 'BaseGround':
            ix = ix[np.all(v[ix, 2] == v[:, 2].max(), axis=1)]
        ground = np.maximum(ground, surface(v, ix, points))
    roads, thresholds, lots, sites = np.split(ground, np.cumsum([len(centres), len(doors), len(corners)]))
    water, _ = scene.placed('GoldenHorn')
    sea = water[:, 2].max()
    require(np.isfinite(roads).all() and np.isfinite(thresholds).all() and np.isfinite(lots).all(),
            'Ground missing at a road, threshold or lot sample')
    gaps = centres[:, 2] - roads
    dh = doors[:, 2] - thresholds
    audit.check((gaps > .01) & (gaps < .09), f'Unexpected road height range {gaps.min():.4f}–{gaps.max():.4f}')
    audit.check(np.abs(dh-.026) < .002, f'Unexpected thresholds {dh.min():.4f}–{dh.max():.4f}')
    audit.check(lots > sea + 1.98, 'Lot corner below dry margin')
    audit.check(roads > sea + 1.5, 'Road centroid below dry margin')
    audit.note(f'Binary terrain probes. Road centres {gaps.min()*1000:.1f}–{gaps.max()*1000:.1f} mm '
               f'above surface. Door pivots {dh.min()*1000:.1f}–{dh.max()*1000:.1f} mm above surface.')
    for k, heights in zip(watch, sites.reshape(len(watch), len(sample), len(sample))):
        slopes = []
        for axis in (0, 1):
            left, right = np.take(heights, range(len(sample)-1), axis=axis), np.take(
                heights, range(1, len(sample)), axis=axis)
            dry = (left > sea) & (right > sea)
            slopes.extend(np.abs(left[dry]-right[dry]) / 3.)
        if slopes:
            audit.data['pins'][k]['peak_dry_grade_pct_3m'] = round(max(slopes)*100., 2)
            if max(slopes) > .50:
                audit.warn(f'{k} nearby dry ground exceeds 50% over 3 m. Inspect terrace or slope.')
