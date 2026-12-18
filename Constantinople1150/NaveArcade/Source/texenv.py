"""Shared set-up for the nave arcade texture scripts.

Puts this folder first on sys.path (so `layout` is the arcade layout), then
the approved stone generators of SouthAisleBay/Source (texlib) and the
second-generation stones of Library (stones).  Nothing is copied from them
and nothing is written outside NaveArcade/Textures: texlib.TEX_DIR is
pointed at this asset's own folder before anything is saved.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PROJECT = os.path.dirname(ROOT)
for p in (os.path.join(PROJECT, 'Library'), os.path.join(PROJECT, 'SouthAisleBay', 'Source'), HERE):
    if p in sys.path:
        sys.path.remove(p)
    sys.path.insert(0, p)

import numpy as np                     # noqa: E402
from PIL import Image                  # noqa: E402
import layout as L                     # noqa: E402
import texlib as T                     # noqa: E402
import stones as S                     # noqa: E402

assert os.path.samefile(os.path.dirname(L.__file__), HERE), 'wrong layout module on the path'
TEX_DIR = os.path.join(ROOT, 'Textures')
T.TEX_DIR = TEX_DIR
os.makedirs(TEX_DIR, exist_ok=True)
SCRATCH = os.environ.get('NAVE_SCRATCH')          # optional folder for check pictures
F = np.float32


def check(name, arr, size=1600):
    """Small JPEG of an array for visual checks (only when NAVE_SCRATCH is set)."""
    if not SCRATCH:
        return
    os.makedirs(SCRATCH, exist_ok=True)
    a = (np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8)
    im = Image.fromarray(a)
    im.thumbnail((size, size), Image.LANCZOS)
    im.save(os.path.join(SCRATCH, name + '.jpg'), quality=90)


def save_gray(name, arr):
    """8-bit grey PNG (height maps read by the build script)."""
    Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(TEX_DIR, name + '.png'))
    print('saved', name, arr.shape[1], 'x', arr.shape[0], flush=True)


def normal_aniso(h, px_x, px_y, strength=1.0, wrap_x=False):
    """OpenGL normal map from a height field (metres) whose texels are not square."""
    from scipy import ndimage as ndi
    mx = 'wrap' if wrap_x else 'nearest'
    dx = ndi.sobel(h, axis=1, mode=mx) / (8 * px_x) * strength
    dy = ndi.sobel(h, axis=0, mode='nearest') / (8 * px_y) * strength
    n = np.stack([-dx, dy, np.ones_like(h)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return n * 0.5 + 0.5


def stack_halves(a):
    """World-wide strip (H, 2W) -> stored map (2H, W): -X half on top."""
    w = a.shape[1] // 2
    return np.concatenate([a[:, :w], a[:, w:]], 0)


QUARRY2 = {}


def quarry2(stone):
    """2048 px blocks of the stones this asset adds to texlib's quarry."""
    if stone not in QUARRY2:
        s = (2048, 2048)
        QUARRY2[stone] = {
            'giallo2': lambda: S.giallo_antico(s, 2301),
            'bosporus2': lambda: S.bosporus_black(s, 2302),
            'porphyry2': lambda: S.imperial_porphyry(s, 2303),
            'cipollino': lambda: S.cipollino_verde(s, 2304, 0.25),
            'iasian': lambda: S.iasian_red(s, 2305, 0.2),
            'onyx': lambda: S.onyx_alabaster(s, 2306, 1.2),
        }[stone]()
    return QUARRY2[stone]


def cut(stone, h, w, seed, vertical=False, mirror=False):
    """Like texlib.cut, for both generations of stone."""
    if stone not in ('giallo2', 'bosporus2', 'porphyry2', 'cipollino', 'iasian', 'onyx'):
        return T.cut(stone, h, w, seed, vertical=vertical, mirror=mirror)
    c, m = quarry2(stone)
    r = T.rng(seed)
    if vertical:
        c, m = np.rot90(c), np.rot90(m)
    if r.random() < 0.5:
        c, m = c[::-1], m[::-1]
    oy = int(r.random() * (c.shape[0] - h - 4))
    ox = int(r.random() * (c.shape[1] - w - 4))
    c, m = c[oy:oy + h, ox:ox + w], m[oy:oy + h, ox:ox + w]
    if mirror:
        c, m = c[:, ::-1], m[:, ::-1]
    return c, m
