"""Tileable 512 px material sets for the street and shop props.
Run:  python make_textures.py        (writes ..\\Textures)
One tile covers 0.40 m.  Wood and straw have their grain along image X.
"""
import os
import shutil
import sys
import numpy as np
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '..', 'Textures'))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'SouthAisleBay', 'Source'))
import texlib as T  # noqa: E402
from texlib import F, col, lerp, smooth, fbm, vnoise  # noqa: E402

T.TEX_DIR = OUT
N = 512
S = (N, N)
PX = 0.40 / N
YY, XX = np.mgrid[0:N, 0:N].astype(F) / N


def streak(seed, cells, sigma, axis=1):
    n = fbm(S, cells, seed, 3, tile=True)
    return ndi.gaussian_filter1d(n, sigma, axis=axis, mode='wrap')


def clay(name, seed, a, b, slip=0.0):
    """Wheel-thrown earthenware: throwing rings run along image X."""
    low = fbm(S, 3, seed, 4, tile=True)
    mid = fbm(S, 14, seed + 1, 4, tile=True)
    fine = fbm(S, 120, seed + 2, 3, tile=True)
    rings = streak(seed + 3, 60, 60, 1)
    rings = rings / (np.abs(rings).max() + 1e-6)
    grit = smooth(0.82, 0.95, vnoise(S, 170, seed + 4, True))
    c = lerp(col(*a), col(*b), smooth(-0.6, 0.6, low + 0.5 * mid))
    c = c * (0.90 + 0.10 * smooth(-0.5, 0.5, rings)[..., None])
    c = lerp(c, col(0.80, 0.74, 0.62), grit * 0.35)                      # lime and sand temper
    soot = smooth(0.25, 0.9, fbm(S, 5, seed + 5, 4, tile=True)) * 0.35
    c = lerp(c, col(0.10, 0.08, 0.07), soot)
    if slip:
        s = smooth(0.1, 0.6, fbm(S, 6, seed + 6, 4, tile=True)) * slip
        c = lerp(c, col(0.78, 0.70, 0.55), s * 0.6)
    h = 0.0006 * rings + 0.0002 * fine + 0.0004 * grit + 0.0004 * mid
    rough = 0.80 + 0.12 * fine - 0.1 * soot
    T.save(name, c, h, PX, np.clip(rough, 0.3, 1), wrap=True)


def wood(name, seed, a, b, worn=0.4):
    """Sawn or adzed plank, grain along X, several boards' worth of figure."""
    g = streak(seed, 90, 46, 1) + 0.5 * streak(seed + 1, 30, 70, 1)
    g = g / (np.abs(g).max() + 1e-6)
    low = fbm(S, 3, seed + 2, 4, tile=True)
    fine = fbm(S, 140, seed + 3, 2, tile=True)
    rays = smooth(0.15, 0.6, np.abs(streak(seed + 4, 200, 8, 1)) * 6)
    checks = smooth(0.62, 0.9, streak(seed + 5, 120, 30, 1) / 0.12)       # drying checks
    c = lerp(col(*a), col(*b), smooth(-0.7, 0.7, g + 0.4 * low))
    c = c * (0.86 + 0.14 * rays[..., None])
    grey = smooth(0.0, 0.8, low + 0.4 * g) * worn
    c = lerp(c, col(0.36, 0.33, 0.29), grey * 0.7)                         # weathered silver-grey
    c = lerp(c, col(0.07, 0.05, 0.04), checks * 0.8)
    dirt = smooth(0.3, 0.9, fbm(S, 7, seed + 6, 4, tile=True)) * 0.3
    c = lerp(c, col(0.12, 0.10, 0.08), dirt)
    h = 0.0005 * g - 0.0012 * checks + 0.00015 * fine
    rough = 0.72 + 0.15 * grey + 0.08 * fine - 0.12 * (1 - grey) * smooth(0.2, 0.8, low)
    T.save(name, c, h, PX, np.clip(rough, 0.35, 1), wrap=True)


def weave(name, seed, nu, nv, a, b, depth, flat=0.0, rough0=0.85):
    """Plain weave: nu warp ends and nv weft passes per tile."""
    u = XX * nu
    v = YY * nv
    cu = np.floor(u)
    cv = np.floor(v)
    fu = u - cu
    fv = v - cv
    over = ((cu + cv) % 2) < 0.5                                           # weft on top here
    hw = np.sin(np.pi * fu) ** (1 - flat * 0.5)                              # weft strand bulges across u
    hv = np.sin(np.pi * fv) ** (1 - flat * 0.5)
    weft = hv * (0.55 + 0.45 * np.sin(np.pi * fu))
    warp = hw * (0.55 + 0.45 * np.sin(np.pi * fv))
    h = np.where(over, weft, warp * 0.8)
    var = fbm(S, 5, seed, 4, tile=True)
    strand = fbm(S, 90, seed + 1, 3, tile=True)
    c = lerp(col(*a), col(*b), smooth(-0.6, 0.6, var + 0.6 * strand))
    c = c * (0.45 + 0.55 * smooth(0.0, 0.8, h))[..., None]
    c = np.where(over[..., None], c, c * 0.88)
    rough = rough0 + 0.1 * strand
    T.save(name, c, depth * h + 0.0001 * strand, PX, np.clip(rough, 0.2, 1), wrap=True)


def bread():
    low = fbm(S, 4, 31, 4, tile=True)
    mid = fbm(S, 18, 32, 4, tile=True)
    fine = fbm(S, 110, 33, 3, tile=True)
    cracks = smooth(0.0, 0.05, np.abs(fbm(S, 9, 34, 4, tile=True)))        # 0 on the crack lines
    c = lerp(col(0.42, 0.24, 0.10), col(0.70, 0.50, 0.26), smooth(-0.6, 0.6, low + 0.5 * mid))
    c = lerp(col(0.82, 0.72, 0.52), c, cracks)                             # pale crumb in the splits
    flour = smooth(0.2, 0.8, fbm(S, 26, 35, 4, tile=True)) * 0.45
    c = lerp(c, col(0.86, 0.82, 0.74), flour)
    h = 0.0012 * mid + 0.0003 * fine - 0.0015 * (1 - cracks)
    T.save('Bread', c, h, PX, np.clip(0.82 + 0.1 * fine, 0, 1), wrap=True)


def melon():
    ribs = 0.5 + 0.5 * np.cos(XX * 2 * np.pi * 10)
    low = fbm(S, 4, 41, 4, tile=True)
    net = smooth(0.0, 0.06, np.abs(fbm(S, 22, 42, 3, tile=True)))
    c = lerp(col(0.16, 0.26, 0.09), col(0.36, 0.44, 0.16), ribs ** 2)
    c = lerp(c, col(0.55, 0.52, 0.25), smooth(0.2, 0.9, low) * 0.5)
    c = lerp(col(0.62, 0.60, 0.40), c, 0.35 + 0.65 * net)
    h = 0.0006 * (1 - net) + 0.001 * ribs
    T.save('Melon', c, h, PX, np.clip(0.55 + 0.2 * (1 - net), 0, 1), wrap=True)


def fish():
    nu, nv = 40, 20
    u = XX * nu
    v = YY * nv + 0.5 * (np.floor(u) % 2)
    fu = u - np.floor(u)
    fv = v - np.floor(v)
    d = np.sqrt((fu - 1.0) ** 2 + ((fv - 0.5) * 1.0) ** 2)
    scale = smooth(1.0, 0.55, d)                                           # lit crescent of each scale
    back = smooth(0.25, 0.75, np.abs(YY - 0.5) * 2)                        # v=0.5 is the belly line
    c = lerp(col(0.78, 0.78, 0.74), col(0.20, 0.27, 0.30), back)
    c = c * (0.72 + 0.28 * scale[..., None])
    c = lerp(c, col(0.85, 0.62, 0.50), smooth(0.7, 1.0, fbm(S, 6, 51, 3, tile=True)) * 0.25)
    T.save('Fish', c, 0.0004 * scale, PX, np.clip(0.28 + 0.25 * back, 0, 1),
           metal=0.35 * (1 - back), wrap=True)


def straw():
    g = streak(61, 160, 50, 1)
    g = g / (np.abs(g).max() + 1e-6)
    s2 = streak(62, 220, 30, 1)
    gaps = smooth(0.5, 0.9, s2 / (np.abs(s2).max() + 1e-6))
    c = lerp(col(0.32, 0.22, 0.10), col(0.62, 0.50, 0.26), smooth(-0.6, 0.6, g))
    c = lerp(c, col(0.05, 0.04, 0.03), gaps * 0.85)
    T.save('Straw', c, 0.0015 * g - 0.002 * gaps, PX, np.full(S, 0.9, F), wrap=True)


def silk():
    """Red samite with a small repeating roundel in gold thread."""
    twill = 0.5 + 0.5 * np.sin((XX * 180 + YY * 180) * 2 * np.pi / 1.0)
    k = 4
    fu = (XX * k) % 1 - 0.5
    fv = (YY * k) % 1 - 0.5
    r = np.sqrt(fu ** 2 + fv ** 2)
    ring = smooth(0.035, 0.0, np.abs(r - 0.40)) + smooth(0.02, 0.0, np.abs(r - 0.33))
    pearls = smooth(0.02, 0.0, np.abs(r - 0.365)) * (np.cos(np.arctan2(fv, fu) * 20) > 0.2)
    bird = smooth(0.16, 0.13, np.abs(fu) * 0.9 + np.abs(fv) * 1.3) * (np.abs(fu) > 0.012)
    star = smooth(0.06, 0.04, np.abs(np.abs(fu) - 0.5) + np.abs(np.abs(fv) - 0.5))
    gold = np.clip(ring + pearls + bird + star, 0, 1)
    low = fbm(S, 4, 71, 4, tile=True)
    c = lerp(col(0.33, 0.035, 0.05), col(0.50, 0.06, 0.07), smooth(-0.6, 0.6, low))
    c = lerp(c, col(0.72, 0.52, 0.18), gold * 0.9)
    c = c * (0.90 + 0.10 * twill[..., None])
    rough = 0.38 + 0.12 * twill - 0.1 * gold
    T.save('Silk', c, 0.00012 * twill + 0.0002 * gold, PX, np.clip(rough, 0, 1), metal=0.5 * gold, wrap=True)


def main():
    os.makedirs(OUT, exist_ok=True)
    clay('Clay', 11, (0.52, 0.25, 0.13), (0.66, 0.36, 0.19))
    clay('ClayPale', 15, (0.62, 0.46, 0.30), (0.74, 0.60, 0.42), slip=0.6)
    wood('Wood', 21, (0.26, 0.16, 0.08), (0.46, 0.31, 0.17))
    wood('WoodPale', 25, (0.42, 0.31, 0.18), (0.62, 0.49, 0.31), worn=0.55)
    weave('Wicker', 81, 20, 34, (0.36, 0.25, 0.12), (0.60, 0.46, 0.25), 0.004, rough0=0.7)
    weave('Sackcloth', 85, 110, 110, (0.42, 0.35, 0.24), (0.62, 0.54, 0.40), 0.0006, rough0=0.92)
    bread()
    melon()
    fish()
    straw()
    silk()
    lit = os.path.join(ROOT, 'Furnishings', 'Lighting', 'Textures')
    for n in ('Iron', 'Bronze'):                                           # metals come from the lighting kit
        for s in ('BaseColor', 'Normal', 'ORM'):
            shutil.copyfile(os.path.join(lit, f'{n}_{s}.png'), os.path.join(OUT, f'{n}_{s}.png'))
    print('done')


if __name__ == '__main__':
    main()
