"""Small tiling close-range detail maps (third pass).

The hero maps are 3.6 mm per pixel and go soft when the camera is nearer
than about 1.5 m.  These 512 px maps repeat every DETAIL_REPEAT metres
(0.6 mm per pixel) and are mixed in by the material:

    DetailMarble_Normal   polished stone: fine scratches, pits, faint orange peel
    DetailGrain_Normal    matt stone, brick and mortar: sandy grain and pocks
    Detail_Mask           R roughness breakup (0.5 neutral), G albedo breakup
                          (0.5 neutral), B cavity (1 open, darker in pits)
    Detail_Jitter         R, G: a texel-scale offset for the hero UV lookup
                          (0.5 neutral) so magnified texel edges turn grainy

glTF cannot carry detail maps, so they are used by the Blender preview
materials only and are documented for the Unreal material.
"""
import math
import numpy as np

import texlib as T
from texlib import F, fbm, vnoise, smooth, blur, rng

DETAIL_REPEAT = 0.30          # metres per repeat
N = 512


def _wrap_lines(r, count, lmin, lmax, spread):
    """Random short strokes, each drawn nine times so the mask tiles."""
    lines = []
    main = r.uniform(0, math.pi)
    for _ in range(count):
        x, y = r.uniform(0, N), r.uniform(0, N)
        a = main + r.normal(0, spread) if r.random() < 0.6 else r.uniform(0, math.pi)
        ln = r.uniform(lmin, lmax)
        dx, dy = math.cos(a) * ln, math.sin(a) * ln
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                lines.append([(x + ox, y + oy), (x + ox + dx, y + oy + dy)])
    return lines


def gen_detail():
    """Write the four detail maps."""
    shape = (N, N)
    px = DETAIL_REPEAT / N
    r = rng(1812)
    # ---- polished marble: scratches of two weights, pits, crystal-scale orange peel
    fine = T.line_mask(shape, _wrap_lines(r, 420, 30, 220, 0.35), 1, 0.45)
    deep = T.line_mask(shape, _wrap_lines(r, 26, 60, 300, 0.6), 1, 0.7)
    pit = smooth(0.955, 0.985, vnoise(shape, 200, 7, True)) * smooth(-0.1, 0.4, fbm(shape, 6, 8, 3, tile=True))
    pit2 = smooth(0.975, 0.992, vnoise(shape, 80, 9, True))
    peel = fbm(shape, 90, 10, 3, tile=True)
    swell = fbm(shape, 9, 11, 3, tile=True)
    hm = (-0.000035 * fine - 0.00010 * deep - 0.00014 * pit - 0.00022 * blur(pit2, 0.7)
          + 0.000022 * peel + 0.00012 * swell)
    nm = T.normal_from_height(hm.astype(F), px, 1.0, wrap=True)
    T.save('DetailMarble', nm[..., :3] * 0 + 0.5, normal=nm)        # BaseColor file is removed below
    # ---- matt stone / brick / mortar grain
    g1 = fbm(shape, 128, 20, 2, tile=True)
    g2 = fbm(shape, 40, 21, 3, tile=True)
    pock = smooth(0.86, 0.94, vnoise(shape, 96, 22, True))
    grit = smooth(0.90, 0.96, vnoise(shape, 200, 23, True))
    hg = 0.00016 * g1 + 0.00030 * g2 - 0.0009 * blur(pock, 0.8) + 0.00035 * grit
    ng = T.normal_from_height(hg.astype(F), px, 1.0, wrap=True)
    T.save('DetailGrain', ng * 0 + 0.5, normal=ng)
    # ---- mask: roughness breakup, albedo breakup, cavity
    rough = 0.5 + 0.30 * np.clip(fine * 0.9 + deep * 1.2 + pit * 1.5 + blur(pit2, 0.7) * 1.5, 0, 1) \
        + 0.16 * fbm(shape, 24, 30, 4, tile=True) + 0.07 * peel
    alb = 0.5 + 0.22 * fbm(shape, 150, 31, 2, tile=True) + 0.16 * fbm(shape, 30, 32, 3, tile=True) \
        - 0.14 * pit - 0.18 * blur(pit2, 0.7) - 0.08 * deep
    cav = 1 - 0.35 * np.clip(pit + blur(pit2, 0.7) + 0.5 * deep, 0, 1)
    mask = np.stack([rough, alb, cav], -1)
    jit = np.stack([0.5 + 0.5 * fbm(shape, 150, 40, 2, tile=True) + 0.2 * fbm(shape, 37, 42, 2, tile=True),
                    0.5 + 0.5 * fbm(shape, 150, 41, 2, tile=True) + 0.2 * fbm(shape, 37, 43, 2, tile=True),
                    np.full(shape, 0.5, F)], -1)
    import os
    from PIL import Image
    for name, arr in (('Detail_Mask', mask), ('Detail_Jitter', jit)):
        a = (np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8)
        Image.fromarray(a).save(os.path.join(T.TEX_DIR, name + '.png'), compress_level=6)
        print('saved', name, N, 'x', N, flush=True)
    for name in ('DetailMarble', 'DetailGrain'):                     # only the normals are wanted
        p = os.path.join(T.TEX_DIR, name + '_BaseColor.png')
        if os.path.exists(p):
            os.remove(p)
    T.preview('detail_marble_n', nm, 512)
    T.preview('detail_grain_n', ng, 512)
    T.preview('detail_mask', mask, 512)
