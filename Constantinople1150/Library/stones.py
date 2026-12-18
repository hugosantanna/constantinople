"""Stone library, second generation generators.

These replace the weaker first-generation stones in
SouthAisleBay/Source/texlib.py (giallo, bosporus, porphyry).  Same
conventions: float32 sRGB images, row 0 at the top, tuned for 3.6 mm per
pixel, deterministic for a seed.  Each returns (colour, mask) where the
mask marks veins or crystals for roughness and relief.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'SouthAisleBay', 'Source'))
import texlib as T  # noqa: E402
from texlib import F, col, lerp, smooth, fbm, vnoise, blur, rng  # noqa: E402


def giallo_antico(shape, seed):
    """Numidian yellow (marmor numidicum, Chemtou).  A fine breccia: cream
    to deep golden fragments, some flushed rose, in a thin rose-red to
    plum cement; cloudy rather than lined, with a few dark red hair veins."""
    low = fbm(shape, 4, seed, 4)
    mid = fbm(shape, 20, seed + 1, 4)
    grain = fbm(shape, min(shape) // 3, seed + 2, 2)
    n = max(60, int(2600 * shape[0] * shape[1] / 2048 ** 2))
    cement = lerp(col(0.60, 0.26, 0.20), col(0.45, 0.20, 0.24), smooth(-0.4, 0.5, mid))
    c = np.broadcast_to(cement, shape + (3,)).copy() if cement.ndim == 1 else cement
    cover = np.zeros(shape, F)
    crush = smooth(0.0, 0.7, fbm(shape, 6, seed + 3, 3))                 # where the cement is wide
    for k, (mul, warp, wc, shr) in enumerate(((1, 34.0, 6, 0.5), (7, 12.0, 14, 0.4), (40, 4.0, 40, 0.3))):
        m_ = int(n * mul)
        r = rng(seed + 10 + k)
        i, d1, d2 = T.voronoi(shape, m_, seed + 10 + k, warp=warp, warp_cells=wc, stretch=(1.0, 1.5))
        edge = (d2 - d1) * 0.5 - shr - (3.4 - 1.0 * k) * crush ** 2 + (1.6 - 0.4 * k) * fbm(shape, min(shape) // (8 + 8 * k), seed + 20 + k, 3)
        m = smooth(0.0, 2.2, edge) * (r.random(m_).astype(F)[i] < (0.97 if k == 0 else 0.8))
        hue = r.random(m_).astype(F)[i]
        tone = r.uniform(0.92, 1.06, m_).astype(F)[i]
        cc = lerp(col(0.90, 0.80, 0.58), col(0.82, 0.60, 0.30), smooth(0.15, 0.85, hue + 0.35 * low))
        cc = lerp(cc, col(0.84, 0.56, 0.42), smooth(0.80, 1.0, hue)[..., None] * 0.7)      # rose-flushed blocks
        cc = cc * (tone * (1 + 0.05 * grain + 0.06 * mid))[..., None]
        cc = lerp(cc, cc * col(1.0, 0.80, 0.70), smooth(5.0, 0.0, edge) * 0.5)             # stained in from the rim
        c = lerp(c, cc, np.where(m > cover, m, 0) if k else m)
        cover = np.maximum(cover, m)
    c = c * lerp(1.0, col(1.0, 0.92, 0.80), smooth(-0.3, 0.7, low) * 0.4)
    v = np.abs(fbm(shape, (4, 3), seed + 30, 2) + 0.02 * fbm(shape, 50, seed + 31, 2))
    vein = (1 - smooth(0.0, 1.0, v / 0.010)) * smooth(0.1, 0.6, fbm(shape, 6, seed + 32, 3))
    c = lerp(c, col(0.42, 0.14, 0.13), vein * 0.6)
    return np.clip(c, 0, 1), np.clip((1 - cover) + vein, 0, 1)


def bosporus_black(shape, seed, angle=0.0):
    """Black limestone with white calcite: sets of nearly straight fracture
    fillings at two or three bearings, of very different widths, some
    stepped where they cross; grey clouds and pale shell specks between."""
    H, W = shape
    r = rng(seed)
    low = fbm(shape, 4, seed + 1, 4)
    mid = fbm(shape, 30, seed + 2, 3)
    grain = fbm(shape, min(shape) // 3, seed + 3, 2)
    c = lerp(col(0.060, 0.060, 0.068), col(0.135, 0.135, 0.145), smooth(-0.5, 0.6, low + 0.4 * mid))
    c = c * (1 + 0.18 * grain)[..., None]
    scale = math.sqrt(H * W) / 768.0
    veins = np.zeros(shape, F)
    bearings = [angle + r.uniform(0.2, 0.5), angle + r.uniform(1.5, 2.0), angle + r.uniform(2.5, 2.9)]
    for b, count, wmax in zip(bearings, (6, 4, 2), (6, 4, 2)):
        for _ in range(max(1, int(count * scale * scale + 0.5))):
            x, y = r.uniform(-0.2, 1.2) * W, r.uniform(-0.2, 1.2) * H
            ang = b + r.normal(0, 0.10)
            # a nearly straight fracture through (x, y): gentle bends, small steps, no random walk
            L_ = 1.6 * max(H, W)
            nx, ny = -math.sin(ang), math.cos(ang)
            a1, a2, p1, p2 = r.uniform(4, 14) * scale, r.uniform(1, 4) * scale, r.uniform(0, 6.28), r.uniform(0, 6.28)
            f1, f2 = r.uniform(0.6, 1.6), r.uniform(4, 9)
            pts, off = [], 0.0
            for k in range(161):
                t = k / 160 - 0.5
                if r.random() < 0.02:
                    off += r.normal(0, 5 * scale)                        # stepped where another fracture crosses
                d = a1 * math.sin(2 * math.pi * f1 * t + p1) + a2 * math.sin(2 * math.pi * f2 * t + p2) + off
                pts.append((x + math.cos(ang) * L_ * t + nx * d, y + math.sin(ang) * L_ * t + ny * d))
            lines = [pts]
            wd = int(r.choice([1, 1, 1, 2, 2, 3, wmax]))
            m = T.line_mask(shape, lines, wd, 0.45 + 0.25 * wd)
            m = m * smooth(-0.55, 0.15, fbm(shape, 5, int(r.integers(1 << 30)), 3))        # veins pinch out and resume
            veins = np.maximum(veins, np.clip(m * 1.6, 0, 1))
    c = lerp(c, col(0.82, 0.81, 0.77) * (1 + 0.10 * mid)[..., None], veins * 0.92)
    c = lerp(c, col(0.30, 0.30, 0.31), np.clip(blur(veins, 2.5) * 1.2 - veins, 0, 1) * 0.5)   # grey selvage
    shell = smooth(0.90, 0.96, vnoise(shape, (H // 3, W // 3), seed + 5)) * smooth(0.0, 0.5, mid)
    c = lerp(c, col(0.42, 0.41, 0.39), shell * 0.6)
    return np.clip(c, 0, 1), veins


def imperial_porphyry(shape, seed, tile=False):
    """Egyptian imperial porphyry: a deep purple-red ground crowded with
    small white to pink feldspar crystals of mixed size, a few black
    hornblende specks, and slow changes of tone across the block."""
    H, W = shape
    low = fbm(shape, 4, seed, 4, tile=tile)
    mid = fbm(shape, 26, seed + 1, 3, tile=tile)
    c = lerp(col(0.30, 0.075, 0.12), col(0.40, 0.10, 0.15), smooth(-0.5, 0.6, low + 0.3 * mid))
    c = c * (1 + 0.10 * mid)[..., None]
    sp1 = vnoise(shape, (H // 2, W // 2), seed + 2, tile)
    sp2 = vnoise(shape, (int(H / 3.3), int(W / 3.3)), seed + 3, tile)
    sp3 = vnoise(shape, (H // 7, W // 7), seed + 4, tile)
    pink = vnoise(shape, (H // 9, W // 9), seed + 5, tile)[..., None]
    xt = lerp(col(0.86, 0.78, 0.76), col(0.74, 0.50, 0.52), pink)
    dots = np.clip(smooth(0.80, 0.88, sp1) * 0.75 + smooth(0.84, 0.90, sp2) * 0.9 + smooth(0.90, 0.94, sp3) * (0.4 + 0.6 * smooth(-0.2, 0.4, low)), 0, 1)
    c = lerp(c, xt, dots * 0.9)
    dark = smooth(0.87, 0.93, vnoise(shape, (H // 4, W // 4), seed + 6, tile))
    c = lerp(c, col(0.10, 0.035, 0.06), dark * 0.7)
    return np.clip(c, 0, 1), dots


def _folds(shape, seed, wave, amp, cells, angle=0.0, oct_=4):
    """A folded-layer coordinate: distance across the bedding, bent by slow
    folds and fine crenulation.  Bands are read off it with any profile."""
    Y, X = T.grid(shape)
    t = (X * math.sin(angle) + Y * math.cos(angle)) / wave
    t = t + amp * fbm(shape, cells, seed, oct_) + 0.25 * amp * fbm(shape, (cells[0] * 5, cells[1] * 5) if not np.isscalar(cells) else cells * 5, seed + 1, 3)
    return t.astype(F)


def _bands(t, seed, power=1.0, n=384, sm=1.2):
    """Read a random banded profile 0..1 along coordinate t."""
    r = rng(seed)
    prof = r.random(n).astype(F) ** power
    prof = T.ndi.gaussian_filter1d(prof, sm, mode='wrap')
    prof = (prof - prof.min()) / (prof.max() - prof.min())
    return np.interp(np.mod(t * 8, n), np.arange(n + 1), np.append(prof, prof[0])).astype(F)


def cipollino_verde(shape, seed, angle=0.0):
    """Karystian marble (Euboea): 'onion stone'.  Pale grey-green and white
    layers alternating with dark green micaceous seams, thrown into tight
    wavy folds; the seams are thin, sharp on one side and feathered on the other."""
    t = _folds(shape, seed, 30.0, 1.9, (3, 5), angle)
    grain = fbm(shape, min(shape) // 3, seed + 5, 2)
    low = fbm(shape, 4, seed + 6, 3)
    a = _bands(t, seed + 2, 1.6, sm=1.6)                        # broad pale and mid layers
    b = _bands(t * 3.1 + 0.7 * fbm(shape, 30, seed + 7, 3), seed + 3, 3.0, sm=0.7)   # thin dark seams
    c = lerp(col(0.80, 0.82, 0.76), col(0.50, 0.60, 0.50), smooth(0.25, 0.85, a))
    c = lerp(c, col(0.86, 0.86, 0.82), smooth(0.80, 0.98, _bands(t * 1.7, seed + 4, 2.0))[..., None] * 0.7)
    seam = smooth(0.50, 0.80, b) * (0.45 + 0.55 * smooth(-0.4, 0.4, low))
    c = lerp(c, col(0.16, 0.27, 0.20), seam * 0.85)
    c = c * (1 + 0.05 * grain + 0.05 * low)[..., None]
    return np.clip(c, 0, 1), seam


def iasian_red(shape, seed, angle=0.0):
    """Iasian marble (Caria), 'cipollino rosso': deep blood-red to liver
    brown layers with white and grey-white bands and lenses, folded like
    cipollino; thin white calcite threads cut across the layering."""
    t = _folds(shape, seed, 34.0, 1.6, (3, 5), angle)
    grain = fbm(shape, min(shape) // 3, seed + 5, 2)
    low = fbm(shape, 4, seed + 6, 3)
    mid = fbm(shape, 24, seed + 8, 3)
    a = _bands(t, seed + 2, 1.0, sm=1.4)
    b = _bands(t * 2.6 + 0.5 * mid, seed + 3, 2.2, sm=0.8)
    red = lerp(col(0.47, 0.13, 0.12), col(0.30, 0.09, 0.10), smooth(0.2, 0.9, _bands(t * 1.3, seed + 4)))
    red = lerp(red, col(0.36, 0.17, 0.20), smooth(0.0, 0.6, low)[..., None] * 0.5)      # violet-brown clouds
    white = smooth(0.55, 0.75, a) * (0.55 + 0.45 * smooth(-0.5, 0.3, mid))              # lenses that pinch out
    white = np.maximum(white, smooth(0.78, 0.92, b) * 0.9)
    c = lerp(red, col(0.87, 0.82, 0.78), white)
    c = lerp(c, col(0.66, 0.40, 0.38), smooth(0.25, 0.6, white) * (1 - smooth(0.6, 0.95, white)) * 0.6)   # pink margins
    v = np.abs(fbm(shape, (5, 3), seed + 30, 2) + 0.02 * fbm(shape, 60, seed + 31, 2))
    thread = (1 - smooth(0.0, 1.0, v / 0.007)) * smooth(0.0, 0.5, fbm(shape, 6, seed + 32, 3))
    c = lerp(c, col(0.88, 0.84, 0.80), thread * 0.7)
    c = c * (1 + 0.05 * grain)[..., None]
    return np.clip(c, 0, 1), np.clip(white + thread, 0, 1)


def onyx_alabaster(shape, seed, angle=0.0):
    """Banded calcite alabaster ('onyx'): translucent honey, cream and
    amber layers in concentric, agate-like bands, with rusty seams and
    cloudy white patches."""
    Y, X = T.grid(shape)
    H, W = shape
    r = rng(seed)
    f = fbm(shape, (2, 3), seed, 5) * 2.2 + 0.25 * fbm(shape, 14, seed + 1, 3)        # level sets curl like agate
    f = f + 0.012 * (X * math.sin(angle) + Y * math.cos(angle))
    a = _bands(f * 14, seed + 2, 1.0, sm=1.6)
    b = _bands(f * 40, seed + 3, 3.0, sm=0.8)
    c = lerp(col(0.90, 0.80, 0.60), col(0.74, 0.52, 0.28), smooth(0.2, 0.9, a))
    c = lerp(c, col(0.95, 0.92, 0.84), smooth(0.70, 0.95, _bands(f * 9 + 3, seed + 4, 1.5, sm=2.0))[..., None] * 0.8)
    c = lerp(c, col(0.56, 0.30, 0.15), smooth(0.72, 0.92, b) * 0.45)
    cloud = smooth(0.2, 0.8, fbm(shape, 7, seed + 5, 4))
    c = lerp(c, col(0.93, 0.90, 0.82), cloud * 0.35)
    c = c * (1 + 0.04 * fbm(shape, min(shape) // 3, seed + 6, 2))[..., None]
    return np.clip(c, 0, 1), smooth(0.72, 0.92, b)


if __name__ == '__main__':
    from PIL import Image
    out = sys.argv[1]
    ims = []
    for f in (cipollino_verde, iasian_red, onyx_alabaster):
        a = (f((768, 768), 2100)[0] * 255 + 0.5).astype(np.uint8)
        ims.append(a)
    Image.fromarray(np.concatenate(ims, 1)).save(os.path.join(out, 'stones2.jpg'), quality=90)
