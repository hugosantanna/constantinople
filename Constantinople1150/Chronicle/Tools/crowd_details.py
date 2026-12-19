"""Resident-only light loss, boot landmarks and authored complexion charts."""
import math

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates


def complexion(read_map, size, store):
    """Pack linear mask data, including the native roughness and flush fields."""
    size = min(512, size)
    pore = read_map('Visage_M', size)
    tint = read_map('Expression_M', size)
    layers = np.empty((3, size, size, 4), dtype='u1')
    layers[0, :, :, :2] = read_map('Visage_N', size)[:, :, :2]
    layers[0, :, :, 2:] = pore[:, :, 1:]
    layers[1, :, :, :2] = read_map('Expression_N', size)[:, :, :2]
    layers[1, :, :, 2:] = tint[:, :, :2]
    layers[2, :, :, 0] = tint[:, :, 2]
    layers[2, :, :, 1:] = 255
    return dict(size=size, path=store(layers.tobytes()))


def landmarks(keys, rest, vertices, ids, material, palette):
    """Attach each footprint to the ankle and the toe of its own measured boot."""
    if 'Cobbler' not in palette:
        return None
    names = ['foot_l', 'ball_l', 'foot_r', 'ball_r', 'globe_l', 'globe_r']
    if not all(k in keys for k in names):
        return None
    boot_ids = np.unique(ids[material == palette.index('Cobbler')])
    shoes = vertices['p'][boot_ids]
    points = {}
    for suffix in ['l', 'r']:
        foot, ball, eye = [keys.index(k + '_' + suffix) for k in ('foot', 'ball', 'globe')]
        heel = rest[foot].copy()
        toes = rest[ball].copy()
        same_side = shoes[(shoes[:, 0] * heel[0] > 0) & (shoes[:, 2] < heel[2])]
        if not len(same_side):
            return None
        ground = np.percentile(same_side[:, 2], 1)
        sole = same_side[same_side[:, 2] < ground + .018]
        heel[2] = toes[2] = ground
        heel[1] = .63 * heel[1] + .37 * sole[:, 1].min()
        toes[1] = .56 * toes[1] + .44 * sole[:, 1].max()
        for label, index, where in [('heel', foot, heel), ('toe', ball, toes), ('eye', eye, rest[eye])]:
            points[f'{label}_{suffix}'] = [index, *np.round(where[[0, 2, 1]], 6).tolist()]
    return points


class Ambient:
    """Approximate concavity from nearby surface area at two distances.

    A flat sheet has unit area density. Sampling two Gaussian widths
    *outside* it discounts the sheet itself, retaining nearby folds and
    occluders. The same continuous field is sampled at every mesh level.
    """
    step = .014

    def __init__(self, points, triangles, materials, palette):
        self.detailed = any(k.endswith('_Near') for k in palette)
        emit = np.array([not key.startswith('Held') for key in palette])
        indices = triangles[emit[materials]]
        a, b, c = points[indices].transpose(1, 0, 2)
        area = .5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
        weights = np.bincount(indices.ravel(), np.repeat(area / 3., 3), minlength=len(points))
        keep = weights > 0
        p = points[keep]
        self.offset = p.min(axis=0) - .15
        extent = np.ceil((p.max(axis=0) - self.offset + .15) / self.step).astype('i')
        if int(np.prod(extent)) > 8000000:
            raise ValueError('Check the resident rest mesh scale')
        cells = np.rint((p - self.offset) / self.step).astype('i')
        base = np.ravel_multi_index(cells.T, extent)
        volume = np.bincount(base, weights[keep] / self.step**2, minlength=np.prod(extent))
        volume = np.minimum(6., volume.reshape(extent)).astype('f')
        self.fields = []
        for width in (1.28, 2.42):
            field = gaussian_filter(volume, width, mode='constant', truncate=3.)
            field *= width * math.sqrt(2. * math.pi)
            self.fields.append((width, field))

    def sample(self, vertices, surface, palette):
        coords = (vertices['p'] - self.offset) / self.step
        normal = vertices['n']
        loss = np.zeros(len(vertices), dtype='f')
        for (width, field), amount in zip(self.fields, (.32, .18)):
            at = coords + 2.19 * width * normal
            density = map_coordinates(field, at.T, order=1, mode='constant')
            loss += amount * (1. - np.exp(-np.maximum(0., density - .146)))
        # The close bakery rigs already have short-range ambient colour and
        # circulation in their vertex tints (District/Tools/atelier.py).
        strength = np.array([
            0. if k.startswith('Held') else .24 if self.detailed else .62 if k == 'Lock' else 1.
            for k in palette
        ], dtype='f')
        return np.rint(255. * (1. - loss * strength[surface])).astype('u1')
