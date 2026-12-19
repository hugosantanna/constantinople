"""Measure local paths to five district loops at roughly ear height.

The walk grid includes shoulders and low furniture. Audio can carry above
a counter, through an opening, or around a corner too tight for a body.
Use the placed meshes and leave the navigation survey untouched.
"""
from __future__ import annotations

import gzip
import hashlib
import math
from pathlib import Path
import sys

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra


# The existing loop centres and audible radii in Engine/street-sound.mjs.
# Use a local floor for each small neighbourhood, not the navigation grid's
# height at the source. Both the oven and basin sit outside the walkable area.
POINTS = (
    ('LoopOven', -140.15, 136.08, 11, -.399),
    ('LoopVoices0', -216.9, 141.9, 32, -.482),
    ('LoopVoices1', -131.5, 117.3, 28, -.381),
    ('LoopSpout', -173.9, 155.6, 13, -.482),
    ('LoopCourt', -75.595, 0., 27, .33),
)
PITCH = .192


def survey_patch(world, site, probe_class):
    name, x, y, radius, floor = site
    half = math.ceil(radius / PITCH) + 2
    size = 2 * half + 1
    offset = np.arange(-half, half + 1, dtype='f') * PITCH
    u, v = np.meshgrid(offset, offset)
    eye = np.stack((x + u, y + v, np.full_like(u, floor + 1.49)), axis=2)
    margin = PITCH * half + 9

    def structure(key, record):
        # Curtains, branches and stand-alone small objects do not close a
        # doorway. A waist-high parapet can be passed by the upper rays.
        h = np.ptp(record['bbox'], axis=0)
        palette = [world['materials'][item] for item in record['materials']]
        return (h[2] > .51 and max(h[:2]) > .28 and record.get('cast', True) and
                not key.endswith(('Leaves', 'Bark')) and
                not all(m.get('thin') or m.get('foliage') or m.get('cutout') for m in palette))

    solids = {key for key, record in world['meshes'].items() if structure(key, record)}
    probe = probe_class(visual=True, filter=lambda key, _: key in solids, manifest=world,
                        bounds=([x-margin, y-margin, floor+.9], [x+margin, y+margin, floor+12]))

    def passages(axis):
        crossings = np.zeros((size, size), 'u1')
        start = eye.copy()
        for height in (1.04, 1.49, 1.84):
            start[:, :, 2] = floor + height
            distance, tag = probe.cast(start, axis)
            crossings += (tag >= 0) & (distance < PITCH)
        return crossings < 2

    east, south = passages([1, 0, 0]), passages([0, 1, 0])
    east[:, -1] = False
    south[-1, :] = False
    # A roof on its own is a canopy. Estimate the additional loss of the
    # wide street ambience from walls close to the listener on several sides.
    ceiling, above = probe.cast(eye, [0, 0, 1])
    covered = (above >= 0) & (ceiling < 9)
    wall = np.zeros((size, size), 'f')
    for angle in np.arange(12) * (math.pi / 6):
        distance, tag = probe.cast(eye, [math.cos(angle), math.sin(angle), 0])
        wall += np.where(tag < 0, 0., np.clip(1 - distance / 9, 0, 1)) / 12.
    room = covered * np.clip((wall - .18) / .54, 0., 1.)
    return east, south, room


def graph_links(east, south):
    """Unoriented weights in survey cells. Forbid corner cuts through walls."""
    height, width = east.shape
    ids = np.arange(height * width, dtype='i4').reshape((height, width))
    links = []

    def connect(dx, dy, open_edge):
        a = ids[open_edge]
        links.append((a, a + dy * width + dx, np.full_like(a, math.hypot(dx, dy), dtype='f')))

    connect(1, 0, east)
    connect(0, 1, south)
    # Both L paths across a square must be clear for a diagonal. A knight
    # move across two such squares improves distance and angle resolution.
    free = east & south & np.roll(east, -1, 0) & np.roll(south, -1, 1)
    connect(1, 1, free)
    connect(-1, 1, np.roll(free, 1, 1))
    long_x = free & np.roll(free, -1, 1)
    long_y = free & np.roll(free, -1, 0)
    connect(2, 1, long_x)
    connect(-2, 1, np.roll(long_x, 2, 1))
    connect(1, 2, long_y)
    connect(-1, 2, np.roll(long_y, 1, 1))
    start, end, weight = [np.concatenate(group) for group in zip(*links)]
    return csr_matrix((weight, (start, end)), shape=(ids.size, ids.size))


def screen(east, south, room, site):
    key = site[0]
    size = east.shape[0]
    mid = size // 2
    v, u = np.mgrid[-mid:mid+1, -mid:mid+1]
    launch = mid * size + mid
    # The basin has a stone centre. Treat the water around it as a ring of
    # sources, preserving a listener's sense of the centre when walking past.
    if key == 'LoopCourt':
        origins = [launch + int(round(math.cos(a)*6)) + size*int(round(math.sin(a)*6))
                   for a in np.arange(16) * math.pi / 8]
    else:
        origins = [launch]
    graph = graph_links(east, south)
    cost, previous, source = dijkstra(graph, directed=False, indices=origins, min_only=True,
                                      return_predecessors=True)
    seen = np.isfinite(cost).reshape(east.shape)
    if seen.sum() < mid * mid / 16:
        raise ValueError(f'{key} source is enclosed. Review the ear-height survey.')
    source = np.where(seen, source.reshape(east.shape), launch)
    dx = u - (source % size - mid)
    dy = v - (source // size - mid)
    # Exact cost on an unobstructed grid with the same stencil. Subtract
    # this, rather than a Euclidean length, so an open street stays bright.
    low, high = np.minimum(abs(dx), abs(dy)), np.maximum(abs(dx), abs(dy))
    direct = np.where(high >= 2 * low,
                      high + (math.sqrt(5) - 2) * low,
                      (high-low) * math.sqrt(5) + (2*low-high) * math.sqrt(2))
    extra = np.maximum(0, cost.reshape(east.shape) - direct) * PITCH
    extra[extra < .0001] = 0
    # Use the arriving direction up to about two metres ahead. The
    # unoccluded path uses the exact bearing, unaffected by grid directions.
    previous = np.where(previous >= 0, previous, np.arange(size * size))
    ahead = np.arange(size * size)
    for _ in range(7):
        ahead = previous[ahead]
    ahead = ahead.reshape(east.shape)
    vx, vy = ahead % size - mid - u, ahead // size - mid - v
    denom = np.maximum(np.hypot(vx, vy), 1)
    direct = np.maximum(np.hypot(u, v), 1)
    mix = np.clip(np.sqrt(extra) * 2., 0., 1.)
    x = (1 - mix) * (-u / direct) + mix * vx / denom
    y = (1 - mix) * (-v / direct) + mix * vy / denom

    # Diffuse in air only. A plain Gaussian filter would leak a sound
    # directly through the shared wall of neighbouring rooms.
    shadow = np.sqrt(np.minimum(extra, 16) / 16)
    data = np.stack([x, y, shadow, room], axis=2).astype('f')
    e = east[:, :-1, None].astype('f') * .18
    s = south[:-1, :, None].astype('f') * .18
    for _ in range(5):
        a = (data[:, 1:] - data[:, :-1]) * e
        b = (data[1:, :] - data[:-1, :]) * s
        data[:, :-1] += a
        data[:, 1:] -= a
        data[:-1, :] += b
        data[1:, :] -= b
    out = np.empty_like(data, dtype='u1')
    out[:, :, :2] = np.rint(128 + 127 * np.clip(data[:, :, :2], -1, 1))
    out[:, :, 2] = np.rint(255 * data[:, :, 2])
    # Keep the two crossing bits in the high bits of the enclosure value.
    # At run time a listener between samples cannot hear through a thin wall.
    out[:, :, 3] = np.rint(63 * data[:, :, 3]).astype('u1') | (east << 6) | (south << 7)
    out[~seen] = [0, 0, 255, 63]
    return out


def streets_above(sky, output):
    """Room tone needs to extend beyond the edge of every local sound."""
    with gzip.open(output / (sky['path'] + '.gz'), 'rb') as stream:
        data = np.frombuffer(stream.read(), 'u1').reshape(sky['height'], sky['width'], 4)
    # The two lower baked sky channels measure exposure at .35 and 2.4 m.
    # Preserve quiet interiors outside the listener patches. A 1 m grid
    # suffices for this slow-moving component of the outdoor ambience.
    exposure = (.43 * data[:, :, 0] + .57 * data[:, :, 1]) / 255.
    room = np.clip((.67 - exposure) / .51, 0., 1.)
    room = room * room * (3. - 2. * room)
    room = np.pad(room, ((0, room.shape[0] % 2), (0, room.shape[1] % 2)), mode='edge')
    field = room.reshape(room.shape[0]//2, 2, room.shape[1]//2, 2).mean(axis=(1, 3))
    return np.rint(field * 255).astype('u1')


def bake_street_sound(world, district, output, source, sky, publish, force=False):
    """Return an optional, source-keyed map. No work on a warm pack."""
    signature = hashlib.sha256()
    signature.update(Path(__file__).read_bytes())
    signature.update((district / 'Tools' / 'sight.py').read_bytes())
    signature.update(source.encode('ascii'))
    signature.update(sky['path'].encode('ascii'))
    key = 'ears-' + signature.hexdigest()[:24] + '.bin'
    sites = [dict(key=name, x=x, y=y, radius=r, size=2 * math.ceil(r / PITCH) + 5)
             for name, x, y, r, _ in POINTS]
    cover = dict(x=sky['x'], y=sky['y'], width=(sky['width']+1)//2,
                 height=(sky['height']+1)//2, pitch=2 * sky['pitch'])
    config = dict(version=1, pitch=PITCH, sites=sites, cover=cover, path=key)
    file = key + '.gz'
    if not force and (output / file).is_file():
        return config
    sys.path.insert(0, str(district / 'Tools'))
    from sight import Probe
    sections = []
    # Bound memory to one patch even on a full rebuild.
    for point, site in zip(POINTS, sites):
        print('Tracing sound around', point[0], flush=True)
        field = screen(*survey_patch(world, point, Probe), point)
        if field.shape != (site['size'], site['size'], 4):
            raise ValueError(f'Unexpected dimensions at {point[0]}')
        sections.append(field.tobytes())
    sections.append(streets_above(sky, output).tobytes())
    publish(file, b''.join(sections))
    print('Street acoustics', round((output / file).stat().st_size / 1e6, 2), 'MB', flush=True)
    return config
