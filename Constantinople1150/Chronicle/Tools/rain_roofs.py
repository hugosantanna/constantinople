"""Measure exposed surfaces and shelter from the District's placed meshes.

The upper ray stops falling drops. The lower ray tests for cover above a
person's waist independently of the height of the street. Data is optional
at run time. It shares the navigation origin and the District's Z-up metres.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

import cv2
import numpy as np


OPEN = -120.
TOP = 120.


def reference_height(path):
    # The nearest reachable floor is a stable datum behind the walls of a
    # shop. The raw field also contains roofs, ledges and missing samples.
    with np.load(path) as survey:
        z = survey['z'][1::2, 1::2].copy()
        reach = survey['reach'][1::2, 1::2] & np.isfinite(z) & (np.abs(z) < 32)
    if not reach.any():
        raise ValueError('Rain survey needs a connected floor')
    _, labels = cv2.distanceTransformWithLabels(
        (~reach).astype('u1'), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ground = np.empty(int(labels.max()) + 1, 'f')
    ground[0] = 0
    ground[labels[reach]] = z[reach]
    return ground[labels]


def reflectance(world, image, names):
    # Reflections resolve a lit mass and its silhouette. Sample the linear
    # value of the actual pigment instead of using a constant for every wall.
    pigments = {}
    def tint(key):
        row = world['materials'][key]
        name = row.get('mosaic', row.get('colorMap'))
        if name not in pigments:
            rgb = np.ones(3)
            if name:
                c = image(name, 20).astype('f') / 255
                rgb = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055)**2.4).mean((0, 1))
            pigments[name] = rgb
        return np.dot(pigments[name] * row['color'], [.2126, .7152, .0722])
    mean = {'Sky': 0}
    for name in set(names) - {'Sky'}:
        palette = world['meshes'][name]['materials']
        mean[name] = np.clip(np.mean([tint(k) for k in palette]), .015, .92) if palette else .15
    return np.array([mean[k] for k in names], 'f')


def survey_roofs(probe, floor, geometry, value, samples=4):
    """Cast top down and inside out at texel centres. Supersample eaves."""
    h, w = floor.shape
    out = np.empty((h, w, 4), '<f2')
    p = geometry['pitch']
    x, y = geometry['x'], geometry['y']
    for j in range(0, h, 56):
        v, u = np.mgrid[j:min(h, j+56), 0:w].astype('f')
        base = floor[j:j+len(v)]
        origins = np.stack([x + (u + .5) * p, y + (v + .5) * p, np.full_like(u, TOP)], axis=2)
        drop, tag = probe.cast(origins, [0, 0, -1])
        z = np.where((tag >= 0) & (drop < TOP - OPEN), TOP - drop, base)
        origins[:, :, 2] = base + 1.
        rise, roofs = probe.cast(origins, [0, 0, 1])
        hit = (roofs >= 0) & (rise < TOP)
        under = np.where(hit, np.minimum(z, origins[:, :, 2] + rise), OPEN)
        # A wall can contain the lower probe. Its top still interrupts rain.
        high = z >= base + 1.
        under = np.where(high & ~hit, z, under)
        shade = np.where(high, value[np.where(hit, roofs, tag)], 0)
        # Handle subpixel awnings and gaps without inflating solid cover
        # across narrow alleys. Edges remain fractional in the GPU sampler.
        cover = np.zeros_like(z)
        for a, b in [(-.25,-.25),(.25,-.25),(-.25,.25),(.25,.25)][:samples]:
            o = origins.copy()
            o[:, :, 0] += a * p
            o[:, :, 1] += b * p
            dist, ids = probe.cast(o, [0, 0, 1])
            cover += ((ids >= 0) & (dist < TOP)) / samples
        out[j:j+len(v)] = np.stack([z, under, shade, cover], axis=2)
    if not np.isfinite(out).all():
        raise ValueError('Invalid rain height')
    return out


def bake_roofs(world, nav, district, output, source, atlas, publish, image, force=False):
    sys.path.insert(0, str(district / 'Tools'))
    from sight import Probe
    signature = hashlib.sha256()
    signature.update(Path(__file__).read_bytes())
    signature.update((district / 'Tools' / 'sight.py').read_bytes())
    signature.update(json.dumps([source, nav, atlas['stamp']], sort_keys=True).encode())
    key = 'roofs-' + signature.hexdigest()[:24] + '.bin'
    config = dict(version=1, x=nav['x'], y=nav['y'], pitch=nav['step'] * 2,
                  width=nav['width']//2, height=nav['height']//2, path=key)
    path = key + '.gz'
    if not force and (output / path).is_file():
        return config
    floor = reference_height(district / 'Checks' / 'MapAll.npz')

    def solid(name, desc):
        # Individual twigs and cutout cards are porous, animated and far
        # smaller than this grid. Canvas roofs and broad overhangs do count.
        return (desc.get('cast', True) and not name.endswith(('Leaves', 'Bark')) and
                max(np.ptp(desc['bbox'], axis=0)) > .48 and
                not all(world['materials'][m].get('foliage') for m in desc['materials']))

    x, y, p = config['x'], config['y'], config['pitch']
    h, w = floor.shape
    print('Measuring shelter and roof heights', w, 'x', h, flush=True)
    probe = Probe(visual=True, filter=solid, manifest=world,
                  bounds=([x,y,OPEN], [x + w*p, y + h*p, TOP]))
    palette = reflectance(world, image, probe.names)
    values = survey_roofs(probe, floor, config, palette)
    publish(path, values.tobytes())
    print('Shelter pack', round((output / path).stat().st_size / 1e6, 2), 'MB', flush=True)
    return config
