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


SETS = [('ProconnesianCool', proconnesian_cool), ('PavonazzettoVeined', pavonazzetto_veined), ('PorphyrySpeckled', porphyry_speckled)]


def main():
    os.makedirs(OUT, exist_ok=True)
    T.TEX_DIR = OUT
    sheet = Image.new('RGB', (3 * 520 + 10, 2 * 520 + 10), (20, 20, 20))
    for i, (name, fn) in enumerate(SETS):
        c, h, rough = fn()
        T.save(name, c, height=h.astype(F), px=PX, rough=np.clip(rough, 0.05, 1).astype(F), wrap=True)
        a = (c * 255 + 0.5).astype(np.uint8)
        two = np.tile(a, (2, 2, 1))                            # tiled twice each way: any seam would show
        Image.fromarray(two).resize((512, 512), Image.LANCZOS).save(os.path.join(OUT, name + '_tiled_5m.jpg'), quality=90)
        Image.fromarray(a[:768, :768]).save(os.path.join(OUT, name + '_close_1m.jpg'), quality=90)
        sheet.paste(Image.fromarray(two).resize((512, 512), Image.LANCZOS), (10 + i * 520, 10))
        sheet.paste(Image.fromarray(a[:768, :768]).resize((512, 512), Image.LANCZOS), (10 + i * 520, 530))
        print(name, [round(float(v), 3) for v in c.reshape(-1, 3).mean(0)], flush=True)
    sheet.save(os.path.join(OUT, 'contact.jpg'), quality=90)


if __name__ == '__main__':
    main()
