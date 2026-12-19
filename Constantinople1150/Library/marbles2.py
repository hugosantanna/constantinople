"""Second set of marbles, made after the owner's remark of 18 December 2026
that the stones in the game are 'drawn too loud'.  Three seamless tiling
sets, 2048 px for 2.73 m (1.33 mm per pixel), written to Library/Marbles2:

    ProconnesianCool    cool white-grey, straight parallel grey bands
    PavonazzettoVeined  ivory white with thin violet veins
    PorphyrySpeckled    deep purple-red, crowded with fine pale crystals

    python marbles2.py            (CPU only, about a minute)

Every noise call is periodic, so the maps repeat without a mirror."""
import math
import os
import sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'SouthAisleBay', 'Source'))
import texlib as T  # noqa: E402
from texlib import F, col, lerp, smooth, fbm, vnoise, rng  # noqa: E402

N = 2048
METRES = 2.73
PX = METRES / N
OUT = os.path.join(HERE, 'Marbles2')
SH = (N, N)


def profile(seed, n, sm, power):
    """Periodic random band profile 0..1 with n samples."""
    p = rng(seed).random(n).astype(F) ** power
    p = T.ndi.gaussian_filter1d(p, sm, mode='wrap')
    return (p - p.min()) / (p.max() - p.min())


def read(prof, t):
    """Read a periodic profile at t (in whole periods of the tile)."""
    n = len(prof)
    return np.interp(np.mod(t * n, n), np.arange(n + 1), np.append(prof, prof[0])).astype(F)


def proconnesian_cool():
    Y, X = T.grid(SH)
    # bedding runs along X; it wanders by a few centimetres, no folds
    t = Y / N + 0.012 * fbm(SH, (2, 3), 31, 3, tile=True) + 0.0025 * fbm(SH, (10, 24), 32, 3, tile=True)
    broad = read(profile(33, 96, 1.25, 2.8), t)                # bands about 3 cm apart, most of them faint
    fine = read(profile(34, 230, 1.1, 3.0), t)                 # pencil lines about 1 cm apart
    fade = smooth(-0.5, 0.5, fbm(SH, (3, 2), 35, 3, tile=True))        # bands strengthen and fade along their length
    band = np.clip(smooth(0.35, 1.0, broad) * 0.8 * (0.45 + 0.55 * fade) + 0.35 * smooth(0.55, 0.95, fine) * (0.3 + 0.7 * broad), 0, 1)
    c = lerp(col(0.875, 0.875, 0.865), col(0.50, 0.52, 0.55), band ** 1.2 * 0.85)
    cloud = smooth(0.1, 0.9, fbm(SH, 3, 36, 3, tile=True))
    c = c * lerp(1.0, col(0.965, 0.965, 0.975), cloud)         # faint cool clouding, no yellow
    grain = fbm(SH, N // 2, 37, 2, tile=True)
    c = c + grain[..., None] * 0.02
    h = 0.00006 * grain - 0.00010 * band
    rough = 0.30 + 0.10 * band + 0.05 * grain
    return np.clip(c, 0, 1), h, rough


def ridge(cells, seed, width, octaves=4):
    """Thin lines along the zero crossings of a noise field."""
    return 1 - smooth(0.0, 1.0, np.abs(fbm(SH, cells, seed, octaves, tile=True)) / width)


def pavonazzetto_veined():
    low = fbm(SH, 3, 51, 4, tile=True)
    zone = smooth(-0.55, 0.25, low)                            # veining thins out in places, never stops for long
    w = 0.6 + 0.8 * vnoise(SH, 7, 60, True)                    # veins swell and pinch
    v1 = ridge((6, 5), 52, 0.075 * w, 7) * (0.5 + 0.5 * zone)     # main veins, 1 to 2 cm
    v2 = ridge((13, 11), 53, 0.055 * w, 6) * zone                 # the net between them, about 5 mm
    v3 = ridge((30, 26), 54, 0.040, 5) * zone * smooth(-0.1, 0.5, fbm(SH, 8, 55, 3, tile=True))   # hair veins
    knot = smooth(0.55, 0.9, v1 * v2 + 0.6 * v1 * ridge((9, 8), 61, 0.10))   # violet pools where veins meet
    knot = np.clip(T.ndi.gaussian_filter(knot, 3, mode='wrap') * 1.8, 0, 1)
    vein = np.clip(v1 * 0.95 + v2 * 0.8 + v3 * 0.55 + knot * 0.8, 0, 1)
    halo = np.clip(T.ndi.gaussian_filter(vein, 9, mode='wrap') * 1.3, 0, 1)
    ground = lerp(col(0.905, 0.888, 0.855), col(0.875, 0.855, 0.835), smooth(-0.4, 0.5, fbm(SH, 7, 56, 3, tile=True)))
    tone = vnoise(SH, 6, 57, True)
    violet = lerp(col(0.33, 0.20, 0.35), col(0.48, 0.28, 0.42), tone)
    c = lerp(ground, col(0.82, 0.76, 0.80), halo * 0.45)       # faint violet blush beside the veins
    c = lerp(c, violet, vein * 0.9)
    grain = fbm(SH, N // 2, 58, 2, tile=True)
    c = c + grain[..., None] * 0.018
    h = 0.00006 * grain - 0.00015 * vein
    rough = 0.28 + 0.12 * vein + 0.05 * grain
    return np.clip(c, 0, 1), h, rough


def porphyry_speckled():
    low = fbm(SH, 3, 71, 4, tile=True)
    mid = fbm(SH, 22, 72, 3, tile=True)
    c = lerp(col(0.255, 0.060, 0.115), col(0.335, 0.085, 0.140), smooth(-0.9, 1.0, 0.5 * low + 0.3 * mid))
    c = c * (1 + 0.05 * mid)[..., None]
    a = vnoise(SH, N // 2, 73, True)                           # 2.7 mm crystals, everywhere
    b = vnoise(SH, int(N / 3.3), 74, True)                     # 4.4 mm
    d = vnoise(SH, N // 6, 75, True)                           # 8 mm, sparse
    dots = np.clip(smooth(0.79, 0.87, a) * 0.8 + smooth(0.83, 0.89, b) * 0.9 + smooth(0.90, 0.935, d) * 0.9, 0, 1)
    pink = vnoise(SH, N // 9, 76, True)[..., None]
    xt = lerp(col(0.87, 0.80, 0.79), col(0.72, 0.50, 0.54), pink)
    c = lerp(c, xt, dots * 0.9)
    dark = smooth(0.88, 0.93, vnoise(SH, N // 4, 77, True))
    c = lerp(c, col(0.09, 0.03, 0.06), dark * 0.7)
    h = 0.00004 * dots
    rough = 0.22 + 0.06 * dots + 0.05 * mid
    return np.clip(c, 0, 1), h, rough


def folded(seed, amp, cells=(3, 5)):
    """Bedding coordinate, one period over the tile, bent by slow folds."""
    Y, X = T.grid(SH)
    return (Y / N + amp * fbm(SH, cells, seed, 4, tile=True)
            + 0.25 * amp * fbm(SH, (cells[0] * 5, cells[1] * 5), seed + 1, 3, tile=True)).astype(F)


def iasian_red_tile():
    """Iasian red (cipollino rosso): the Library stone, laid out to repeat."""
    t = folded(101, 0.072)
    low = fbm(SH, 4, 106, 3, tile=True)
    mid = fbm(SH, 24, 108, 3, tile=True)
    grain = fbm(SH, N // 3, 105, 2, tile=True)
    a = read(profile(102, 182, 1.4, 1.0), t)
    b = read(profile(103, 473, 0.8, 2.2), t + 0.022 * mid)
    red = lerp(col(0.47, 0.13, 0.12), col(0.30, 0.09, 0.10), smooth(0.2, 0.9, read(profile(104, 237, 1.2, 1.0), t)))
    red = lerp(red, col(0.36, 0.17, 0.20), smooth(0.0, 0.6, low)[..., None] * 0.5)
    white = smooth(0.62, 0.82, a) * (0.55 + 0.45 * smooth(-0.5, 0.3, mid))      # fewer, narrower white lenses than the first stone
    white = np.maximum(white, smooth(0.84, 0.95, b) * 0.8)
    c = lerp(red, col(0.87, 0.82, 0.78), white)
    c = lerp(c, col(0.66, 0.40, 0.38), smooth(0.25, 0.6, white) * (1 - smooth(0.6, 0.95, white)) * 0.6)
    thread = ridge((5, 3), 130, 0.007, 2) * smooth(0.0, 0.5, fbm(SH, 6, 132, 3, tile=True))
    c = lerp(c, col(0.88, 0.84, 0.80), thread * 0.7)
    c = c * (1 + 0.05 * grain)[..., None]
    return np.clip(c, 0, 1), 0.00005 * grain - 0.00008 * white, 0.26 + 0.08 * white + 0.05 * grain


def cipollino_verde_tile():
    """Karystian cipollino: pale grey-green layers and dark green seams, folded."""
    t = folded(201, 0.085)
    grain = fbm(SH, N // 3, 205, 2, tile=True)
    low = fbm(SH, 4, 206, 3, tile=True)
    a = read(profile(202, 206, 1.6, 1.6), t)
    b = read(profile(203, 640, 0.7, 3.0), t + 0.008 * fbm(SH, 30, 207, 3, tile=True))
    c = lerp(col(0.80, 0.82, 0.76), col(0.50, 0.60, 0.50), smooth(0.25, 0.85, a))
    c = lerp(c, col(0.86, 0.86, 0.82), smooth(0.80, 0.98, read(profile(204, 350, 1.2, 2.0), t))[..., None] * 0.7)
    seam = smooth(0.50, 0.80, b) * (0.45 + 0.55 * smooth(-0.4, 0.4, low))
    c = lerp(c, col(0.16, 0.27, 0.20), seam * 0.85)
    c = c * (1 + 0.05 * grain + 0.05 * low)[..., None]
    return np.clip(c, 0, 1), 0.00005 * grain - 0.00010 * seam, 0.28 + 0.10 * seam + 0.05 * grain


def onyx_alabaster_tile():
    """Banded calcite alabaster: honey, cream and amber in agate-like bands."""
    f = fbm(SH, (2, 3), 301, 5, tile=True) * 2.2 + 0.25 * fbm(SH, 14, 302, 3, tile=True)
    pa, pb, pc = profile(303, 384, 1.6, 1.0), profile(304, 384, 0.8, 3.0), profile(305, 384, 2.0, 1.5)
    rd = lambda prof, x: np.interp(np.mod(x * 8, 384), np.arange(385), np.append(prof, prof[0])).astype(F)
    a, b = rd(pa, f * 14), rd(pb, f * 40)
    c = lerp(col(0.90, 0.80, 0.60), col(0.74, 0.52, 0.28), smooth(0.2, 0.9, a))
    c = lerp(c, col(0.95, 0.92, 0.84), smooth(0.70, 0.95, rd(pc, f * 9 + 3))[..., None] * 0.8)
    seam = smooth(0.72, 0.92, b)
    c = lerp(c, col(0.56, 0.30, 0.15), seam * 0.45)
    c = lerp(c, col(0.93, 0.90, 0.82), smooth(0.2, 0.8, fbm(SH, 7, 306, 4, tile=True)) * 0.35)
    grain = fbm(SH, N // 3, 307, 2, tile=True)
    c = c * (1 + 0.04 * grain)[..., None]
    return np.clip(c, 0, 1), 0.00004 * grain, 0.20 + 0.08 * seam + 0.04 * grain


def giallo_antico_tile():
    """Numidian yellow: a fine breccia of cream to golden fragments in a thin rose cement."""
    low = fbm(SH, 4, 401, 4, tile=True)
    mid = fbm(SH, 20, 402, 4, tile=True)
    grain = fbm(SH, N // 3, 403, 2, tile=True)
    c = lerp(col(0.60, 0.26, 0.20), col(0.45, 0.20, 0.24), smooth(-0.4, 0.5, mid))
    cover = np.zeros(SH, F)
    crush = 0.6 * smooth(0.1, 0.9, fbm(SH, 9, 404, 3, tile=True))      # smaller, weaker crushed zones than the first stone
    for k, (mul, warp, wc, shr) in enumerate(((1, 34.0, 6, 0.5), (7, 12.0, 14, 0.4), (40, 4.0, 40, 0.3))):
        m_ = int(2600 * mul)
        r = rng(410 + k)
        i, d1, d2 = T.voronoi(SH, m_, 410 + k, warp=warp, warp_cells=wc, tile=True, stretch=(1.0, 1.0))
        edge = (d2 - d1) * 0.5 - shr - (3.4 - 1.0 * k) * crush ** 2 + (1.6 - 0.4 * k) * fbm(SH, N // (8 + 8 * k), 420 + k, 3, tile=True)
        m = smooth(0.0, 2.2, edge) * (r.random(m_).astype(F)[i] < (0.97 if k == 0 else 0.8))
        hue = r.random(m_).astype(F)[i]
        tone = r.uniform(0.92, 1.06, m_).astype(F)[i]
        cc = lerp(col(0.90, 0.80, 0.58), col(0.82, 0.60, 0.30), smooth(0.15, 0.85, hue + 0.35 * low))
        cc = lerp(cc, col(0.84, 0.56, 0.42), smooth(0.80, 1.0, hue)[..., None] * 0.7)
        cc = cc * (tone * (1 + 0.05 * grain + 0.06 * mid))[..., None]
        cc = lerp(cc, cc * col(1.0, 0.80, 0.70), smooth(5.0, 0.0, edge) * 0.5)
        c = lerp(c, cc, np.where(m > cover, m, 0) if k else m)
        cover = np.maximum(cover, m)
    c = c * lerp(1.0, col(1.0, 0.92, 0.80), smooth(-0.3, 0.7, low) * 0.4)
    vein = ridge((4, 3), 430, 0.010, 2) * smooth(0.1, 0.6, fbm(SH, 6, 432, 3, tile=True))
    c = lerp(c, col(0.42, 0.14, 0.13), vein * 0.6)
    return np.clip(c, 0, 1), 0.00005 * grain - 0.00010 * (1 - cover), 0.26 + 0.10 * (1 - cover) + 0.05 * grain


def bosporus_black_tile():
    """Black limestone with white calcite fracture fillings of very different widths."""
    low = fbm(SH, 4, 501, 4, tile=True)
    mid = fbm(SH, 30, 502, 3, tile=True)
    grain = fbm(SH, N // 3, 503, 2, tile=True)
    c = lerp(col(0.060, 0.060, 0.068), col(0.135, 0.135, 0.145), smooth(-0.5, 0.6, low + 0.4 * mid))
    c = c * (1 + 0.18 * grain)[..., None]
    veins = np.clip(T.hairlines(SH, 3, 510, 3.2, True) + 0.9 * T.hairlines(SH, 6, 511, 1.6, True)
                    + 0.7 * T.hairlines(SH, 13, 512, 0.9, True), 0, 1)
    c = lerp(c, col(0.82, 0.81, 0.77) * (1 + 0.10 * mid)[..., None], veins * 0.92)
    sel = np.clip(T.ndi.gaussian_filter(veins, 2.5, mode='wrap') * 1.2 - veins, 0, 1)
    c = lerp(c, col(0.30, 0.30, 0.31), sel * 0.5)
    shell = smooth(0.90, 0.96, vnoise(SH, N // 3, 505, True)) * smooth(0.0, 0.5, mid)
    c = lerp(c, col(0.42, 0.41, 0.39), shell * 0.6)
    return np.clip(c, 0, 1), 0.00005 * grain + 0.00006 * veins, 0.24 + 0.06 * veins + 0.05 * grain


def verde_antico_tile():
    """Thessalian green breccia: the Library stone with its own periodic option on."""
    c, m = T.verde_antico(SH, 2003, clasts=9000, tile=True)
    grain = fbm(SH, N // 3, 603, 2, tile=True)
    return np.clip(c, 0, 1), 0.00005 * grain, 0.24 + 0.06 * m + 0.05 * grain


SETS2 = [('IasianRedTile', iasian_red_tile), ('VerdeAnticoTile', verde_antico_tile), ('GialloAnticoTile', giallo_antico_tile),
         ('CipollinoVerdeTile', cipollino_verde_tile), ('OnyxAlabasterTile', onyx_alabaster_tile), ('BosporusBlackTile', bosporus_black_tile)]

SETS = [('ProconnesianCool', proconnesian_cool), ('PavonazzettoVeined', pavonazzetto_veined), ('PorphyrySpeckled', porphyry_speckled)]


def main(sets=None, contact='contact.jpg'):
    sets = sets or SETS
    os.makedirs(OUT, exist_ok=True)
    T.TEX_DIR = OUT
    sheet = Image.new('RGB', (len(sets) * 520 + 10, 2 * 520 + 10), (20, 20, 20))
    for i, (name, fn) in enumerate(sets):
        c, h, rough = fn()
        T.save(name, c, height=h.astype(F), px=PX, rough=np.clip(rough, 0.05, 1).astype(F), wrap=True)
        a = (c * 255 + 0.5).astype(np.uint8)
        two = np.tile(a, (2, 2, 1))                            # tiled twice each way: any seam would show
        Image.fromarray(two).resize((512, 512), Image.LANCZOS).save(os.path.join(OUT, name + '_tiled_5m.jpg'), quality=90)
        Image.fromarray(a[:768, :768]).save(os.path.join(OUT, name + '_close_1m.jpg'), quality=90)
        sheet.paste(Image.fromarray(two).resize((512, 512), Image.LANCZOS), (10 + i * 520, 10))
        sheet.paste(Image.fromarray(a[:768, :768]).resize((512, 512), Image.LANCZOS), (10 + i * 520, 530))
        print(name, [round(float(v), 3) for v in c.reshape(-1, 3).mean(0)], flush=True)
    sheet.save(os.path.join(OUT, contact), quality=90)


if __name__ == '__main__':
    if 'six' in sys.argv:
        main(SETS2, 'contact_six.jpg')
    else:
        main()
