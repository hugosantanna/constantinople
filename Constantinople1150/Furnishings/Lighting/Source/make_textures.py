"""Texture sets for the lighting kit.  CPU only (NumPy, SciPy, Pillow).

    python make_textures.py

Writes <Name>_BaseColor / _Normal (OpenGL) / _ORM (occlusion R, roughness G,
metallic B) PNG files, 512 px, into ../Textures.  The metal sets tile every
0.30 m.  Uses the noise and export helpers of SouthAisleBay/Source/texlib.py
(read only).  Deterministic: fixed seeds.
"""
import os
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '..', 'Textures'))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, '..', '..', '..', 'SouthAisleBay', 'Source')))
import texlib as T  # noqa: E402
from texlib import F, col, lerp, smooth, fbm, vnoise  # noqa: E402

T.TEX_DIR = OUT                       # texlib.save writes here, not into the bay
S = (512, 512)
PX = 0.30 / 512                       # metres per texel of the metal sets


def streak(seed, cells, sigma, axis):
    """Noise drawn out along one axis (scratches, runs, blow lines)."""
    n = fbm(S, cells, seed, 3, tile=True)
    return ndi.gaussian_filter1d(n, sigma, axis=axis, mode='wrap')


def bronze(name, seed, verd_amt, rub_amt):
    low = fbm(S, 3, seed, 4, tile=True)
    mid = fbm(S, 12, seed + 1, 4, tile=True)
    hammer = fbm(S, 22, seed + 2, 2, tile=True)            # planishing facets about 14 mm
    fine = fbm(S, 110, seed + 3, 3, tile=True)
    pits = smooth(0.80, 0.93, vnoise(S, 150, seed + 4, True)) * smooth(-0.2, 0.5, mid)
    scr = np.abs(streak(seed + 5, 90, 14, 1)) + np.abs(streak(seed + 6, 90, 14, 0))
    scr = smooth(0.10, 0.22, scr)
    hollow = smooth(0.25, -0.55, hammer)                   # 1 in the hollows between facets
    verd = smooth(0.35 - verd_amt, 1.45 - verd_amt, 0.45 * low + 0.40 * mid + 0.75 * hollow + 0.5 * pits + 0.30 * fine)
    verd = verd * (0.55 + 0.45 * smooth(-0.6, 0.6, fbm(S, 48, seed + 9, 3, tile=True)))
    rub = smooth(0.0, 1.1, hammer + 0.35 * mid + 0.2 * fine) * (1 - verd) * rub_amt
    c = lerp(col(0.175, 0.125, 0.075), col(0.095, 0.074, 0.054), smooth(-0.6, 0.6, mid + 0.4 * fine))
    c = lerp(c, col(0.090, 0.060, 0.050), smooth(0.2, 0.9, low) * 0.5)               # old dark patina
    c = lerp(c, col(0.40, 0.31, 0.16), rub * 0.6)                                    # bright where rubbed
    c = lerp(c, col(0.60, 0.46, 0.24), scr * rub * 0.45)
    vc = lerp(col(0.13, 0.21, 0.17), col(0.27, 0.37, 0.29), smooth(-0.6, 0.6, fbm(S, 36, seed + 7, 3, tile=True)))
    vc = lerp(vc, col(0.50, 0.62, 0.53), smooth(0.6, 0.95, vnoise(S, 90, seed + 8, True)) * 0.5)   # pale powdery bloom
    c = lerp(c, vc, verd * 0.8)
    c = c * (1 - 0.45 * pits[..., None])
    rough = 0.46 - 0.22 * rub + 0.42 * verd + 0.10 * smooth(-0.5, 0.5, fine) + 0.2 * pits
    metal = 1 - 0.92 * verd - 0.4 * pits
    h = 0.0011 * hammer + 0.00035 * verd * (0.5 + fine) + 0.00018 * fine - 0.0009 * pits - 0.00012 * scr
    T.save(name, c, h, PX, np.clip(rough, 0.14, 1), metal=np.clip(metal, 0, 1), wrap=True)


def silver():
    low = fbm(S, 3, 711, 4, tile=True)
    mid = fbm(S, 11, 712, 4, tile=True)
    hammer = fbm(S, 26, 713, 2, tile=True)
    fine = fbm(S, 120, 714, 3, tile=True)
    scr = smooth(0.08, 0.2, np.abs(streak(715, 100, 18, 1)) + 0.7 * np.abs(streak(716, 100, 18, 0)))
    hollow = smooth(0.15, -0.6, hammer)
    black = smooth(0.75, 1.55, 0.55 * hollow + 0.4 * smooth(-0.3, 0.8, low) + 0.35 * smooth(-0.2, 0.7, mid) + 0.2 * fine)   # sulphide in hollows
    film = smooth(-0.9, 0.9, mid + 0.5 * low + 0.3 * fine) * (1 - black)                                                  # yellow-brown tarnish film
    rub = smooth(-0.1, 1.2, hammer + 0.3 * mid) * (1 - black)
    c = np.broadcast_to(col(0.55, 0.54, 0.51), S + (3,)).copy()
    c = lerp(c, col(0.43, 0.38, 0.30), film * 0.5)
    c = lerp(c, col(0.30, 0.27, 0.30), smooth(0.2, 0.9, fbm(S, 7, 717, 3, tile=True)) * film * 0.35)         # bluish bloom
    c = lerp(c, col(0.76, 0.75, 0.71), rub * 0.5)
    c = lerp(c, col(0.90, 0.89, 0.86), scr * rub * 0.5)
    c = lerp(c, lerp(col(0.050, 0.046, 0.050), col(0.10, 0.09, 0.085), smooth(-0.5, 0.5, fine)), black * 0.9)
    rough = 0.34 + 0.16 * film - 0.16 * rub + 0.42 * black + 0.06 * fine + 0.05 * scr
    metal = 1 - 0.55 * black
    h = 0.0009 * hammer + 0.00012 * fine - 0.0001 * scr + 0.00015 * black * fine
    T.save('Silver', c, h, PX, np.clip(rough, 0.12, 1), metal=metal, wrap=True)


def iron():
    low = fbm(S, 4, 721, 4, tile=True)
    mid = fbm(S, 24, 722, 4, tile=True)
    hammer = fbm(S, 12, 723, 2, tile=True)
    fine = fbm(S, 130, 725, 2, tile=True)
    rust = smooth(0.15, 0.75, low * 0.6 + mid * 0.7)
    scale = smooth(0.1, 0.5, vnoise(S, 40, 726, True) - 0.5 + 0.4 * hammer)          # flaking forge scale
    c = lerp(col(0.080, 0.072, 0.068), col(0.15, 0.125, 0.105), smooth(-0.5, 0.5, mid))
    c = lerp(c, col(0.21, 0.20, 0.19), smooth(0.4, 0.9, hammer) * (1 - rust) * 0.5)   # worn steel-grey highs
    c = lerp(c, lerp(col(0.24, 0.115, 0.055), col(0.13, 0.068, 0.042), vnoise(S, 110, 724, True)), rust * 0.85)
    rough = 0.52 + 0.38 * rust + 0.08 * mid - 0.1 * scale * (1 - rust)
    metal = 0.92 - 0.78 * rust
    h = 0.0017 * hammer + 0.0005 * rust * fine + 0.0005 * scale
    T.save('Iron', c, h, PX, np.clip(rough, 0.2, 1), metal=metal, wrap=True)


def glass():
    """u tiles round the vessel; v runs from the foot (bottom row) to the rim (top row)."""
    rows = np.mgrid[0:512, 0:512][0].astype(F) / 511.0     # 0 at the rim, 1 at the foot
    r = np.random.default_rng(731)
    lines = streak(732, (60, 3), 22, 1)                    # blow striations round the vessel
    cloud = fbm(S, 5, 733, 4, tile=True)
    fine = fbm(S, 90, 734, 3, tile=True)
    # seed bubbles, drawn out along the stretch of the glass
    bub = np.zeros(S, F)
    for _ in range(150):
        y, x = r.integers(0, 512, 2)
        bub[y, x] = r.uniform(0.4, 1.0)
    big = ndi.gaussian_filter(bub, (2.6, 1.3), mode='wrap')
    big = big / big.max()
    core = smooth(0.10, 0.40, big)
    rim = smooth(0.04, 0.12, big) - core
    soot = smooth(0.24, 0.02, rows + 0.06 * cloud) ** 1.3 * 0.85      # smoke round the rim
    runs = smooth(0.25, 0.8, streak(735, (3, 40), 60, 0) * 2.2 + 0.3) * smooth(0.02, 0.2, rows) * smooth(0.95, 0.4, rows)
    film = np.clip(0.30 * runs + 0.30 * smooth(-0.2, 0.8, cloud), 0, 1)                           # oily bloom and runs
    dust = smooth(0.6, 1.0, rows + 0.2 * cloud) * 0.25
    c = lerp(col(0.32, 0.54, 0.38), col(0.48, 0.64, 0.42), smooth(-0.6, 0.6, cloud))
    c = lerp(c, col(0.58, 0.72, 0.54), smooth(-0.3, 0.6, lines) * 0.3)
    c = lerp(c, col(0.50, 0.40, 0.16), film * 0.6)
    c = lerp(c, col(0.86, 0.92, 0.84), rim * 0.7)
    c = lerp(c, col(0.52, 0.50, 0.44), dust)
    c = lerp(c, col(0.075, 0.062, 0.05), soot * 0.92)
    rough = 0.035 + 0.05 * smooth(-0.3, 0.7, fine) + 0.18 * film + 0.55 * soot + 0.25 * dust
    h = 0.0005 * core + 0.00018 * lines + 0.00006 * fine
    T.save('Glass', c, h, 0.25 / 512, np.clip(rough, 0.04, 1), wrap=True, strength=0.5)
    trans = np.clip(0.97 - 0.85 * soot - 0.22 * film - 0.2 * dust - 0.12 * rim, 0.03, 1)
    Image.fromarray((np.repeat(trans[..., None], 3, -1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, 'Glass_Transmission.png'))
    # fallback for engines without glTF transmission: the same colour with opacity in alpha
    alpha = np.clip(0.30 + 0.66 * soot + 0.25 * film + 0.2 * dust + 0.3 * rim, 0, 1)
    rgba = np.concatenate([np.clip(c, 0, 1), alpha[..., None]], -1)
    Image.fromarray((rgba * 255 + 0.5).astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'Glass_BaseColorAlpha.png'))
    print('saved Glass_Transmission, Glass_BaseColorAlpha', flush=True)


def wax():
    low = fbm(S, 4, 741, 4, tile=True)
    runs = streak(742, (5, 34), 46, 0)                     # vertical runs
    fine = fbm(S, 70, 743, 3, tile=True)
    ridge = smooth(0.05, 0.5, runs * 2.4)
    specks = smooth(0.95, 0.99, vnoise(S, 190, 744, True))
    grey = smooth(0.1, 0.9, fbm(S, 6, 745, 3, tile=True) + 0.3 * fine)
    c = lerp(col(0.80, 0.68, 0.40), col(0.86, 0.77, 0.52), ridge * 0.6)                    # honey beeswax, paler on the fresh runs
    c = lerp(c, col(0.70, 0.54, 0.27), smooth(0.0, 0.9, low) * 0.4)
    c = lerp(c, col(0.46, 0.40, 0.30), grey * 0.28)                                  # dust and smoke taken up by old wax
    c = lerp(c, col(0.12, 0.09, 0.06), specks * 0.8)
    rough = 0.42 + 0.22 * grey + 0.1 * fine - 0.12 * ridge
    h = 0.0006 * ridge + 0.00015 * fine
    T.save('Wax', c, h, PX, np.clip(rough, 0.2, 1), wrap=True)


def soot():
    low = fbm(S, 5, 751, 4, tile=True)
    fine = fbm(S, 60, 752, 4, tile=True)
    flake = smooth(0.35, 0.6, vnoise(S, 34, 753, True) + 0.25 * fine)
    c = lerp(col(0.030, 0.027, 0.024), col(0.085, 0.070, 0.055), smooth(-0.5, 0.6, low + 0.4 * fine))
    c = lerp(c, col(0.13, 0.10, 0.07), (1 - flake) * 0.35)                          # brown greasy soot where the flakes have gone
    rough = 0.93 - 0.25 * (1 - flake) * smooth(0.0, 0.8, low)
    h = 0.0007 * flake + 0.0003 * fine
    T.save('Soot', c, h, PX, np.clip(rough, 0.3, 1), wrap=True)


def lamp_fill():
    """What is in the glass, bottom row to top row: water, the dark tide line,
    olive oil, the oil surface, the cork float, the charred wick."""
    H, W = 256, 64
    v = 1 - np.mgrid[0:H, 0:W][0].astype(F) / (H - 1)      # 0 at the bottom of the image
    n = fbm((H, W), 6, 761, 3, tile=True)
    c = np.broadcast_to(col(0.46, 0.55, 0.44), (H, W, 3)).copy()                    # water seen through green glass
    c = lerp(c, col(0.62, 0.66, 0.50), smooth(0.0, 0.42, v) * 0.5)
    c = lerp(c, col(0.16, 0.11, 0.04), smooth(0.43, 0.47, v))                       # tide line
    c = lerp(c, col(0.62, 0.40, 0.07), smooth(0.49, 0.53, v))                       # oil
    c = lerp(c, col(0.50, 0.30, 0.05), smooth(0.78, 0.82, v))                       # surface
    c = lerp(c, col(0.34, 0.24, 0.14), smooth(0.875, 0.885, v))                     # cork
    c = lerp(c, col(0.03, 0.028, 0.025), smooth(0.935, 0.945, v))                   # wick
    c = c * (1 + 0.08 * n[..., None])
    rough = np.where(v < 0.875, 0.08, 0.85).astype(F) + 0.04 * n
    T.save('LampFill', c, np.zeros((H, W), F), 0.001, np.clip(rough, 0.03, 1), wrap=True)


def flame():
    """Emission map.  Left half: the flame, base to tip.  Right half: the glow of
    a lit lamp seen through its glass, foot to oil surface."""
    H, W = 128, 64
    v = 1 - np.mgrid[0:H, 0:W][0].astype(F) / (H - 1)
    u = np.mgrid[0:H, 0:W][1].astype(F) / (W - 1)
    f = np.broadcast_to(col(0.10, 0.20, 0.55), (H, W, 3)).copy()
    f = lerp(f, col(1.0, 0.86, 0.50), smooth(0.03, 0.22, v))
    f = lerp(f, col(1.0, 0.62, 0.20), smooth(0.40, 0.75, v))
    f = lerp(f, col(0.85, 0.30, 0.06), smooth(0.75, 1.0, v))
    g = lerp(col(0.10, 0.11, 0.05), col(0.30, 0.30, 0.13), smooth(0.0, 0.45, v))    # water glows pale
    g = lerp(g, col(0.05, 0.03, 0.01), smooth(0.43, 0.47, v))
    g = lerp(g, col(0.42, 0.21, 0.035), smooth(0.49, 0.56, v))                      # oil glows amber
    g = lerp(g, col(0.50, 0.28, 0.06), smooth(0.80, 1.0, v))
    e = np.where((u < 0.5)[..., None], f, g)
    Image.fromarray((np.clip(e, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, 'Flame_Emissive.png'))
    print('saved Flame_Emissive', flush=True)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    bronze('Bronze', 701, 0.06, 0.45)            # cast plates and stands: aged, green in the recesses
    bronze('BronzeRubbed', 771, -0.32, 0.95)      # chains, hooks, lugs: kept bright by rubbing
    silver()
    iron()
    glass()
    wax()
    soot()
    lamp_fill()
    flame()
    # contact sheet for a quick look (written to the scratch folder if LIGHT_SCRATCH is set)
    sc = os.environ.get('LIGHT_SCRATCH')
    if sc:
        names = ['Bronze', 'BronzeRubbed', 'Silver', 'Iron', 'Glass', 'Wax', 'Soot']
        sheet = Image.new('RGB', (256 * len(names), 512))
        for i, n in enumerate(names):
            sheet.paste(Image.open(os.path.join(OUT, n + '_BaseColor.png')).convert('RGB').resize((256, 256)), (256 * i, 0))
            sheet.paste(Image.open(os.path.join(OUT, n + '_ORM.png')).resize((256, 256)), (256 * i, 256))
        sheet.save(os.path.join(sc, 'textures_sheet.jpg'), quality=88)
