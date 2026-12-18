"""Small tiling sets: white marble, bronze with verdigris, forged iron,
and a close-up tessera detail normal for the game engine."""
import math
import numpy as np
from scipy import ndimage as ndi

import texlib as T
from texlib import F, col, lerp, smooth, fbm, vnoise, blur, rng


def gen_small():
    """Write MarbleWhite (1024), Bronze (512), Iron (512), TesseraDetail (1024)."""
    # ---- white Proconnesian, about 2 m per tile
    s = (1024, 1024)
    c, band = T.white_marble(s, 601, tile=True)
    low = fbm(s, 4, 602, 4, tile=True)
    mid = fbm(s, 30, 603, 4, tile=True)
    dirt = np.clip(0.30 * smooth(-0.3, 0.7, low) + 0.25 * smooth(-0.1, 0.8, mid), 0, 1)
    c = c * col(0.98, 0.955, 0.90) * lerp(1.0, col(0.62, 0.54, 0.43), dirt[..., None] * 0.8)
    pits = smooth(0.86, 0.94, vnoise(s, 400, 604, True))
    h = 0.0006 * fbm(s, 20, 605, 3, tile=True) + 0.0002 * fbm(s, 300, 606, 2, tile=True) - 0.0012 * pits
    rough = 0.36 + 0.22 * smooth(-0.3, 0.6, mid) + 0.30 * dirt + 0.05 * band
    T.save('MarbleWhite', c * (1 - 0.2 * pits[..., None]), h, 2.0 / 1024, np.clip(rough, 0.1, 1), wrap=True)

    # ---- bronze: dark brown metal, verdigris in the recesses, rubbed bright spots
    s = (512, 512)
    low = fbm(s, 5, 611, 4, tile=True)
    mid = fbm(s, 24, 612, 4, tile=True)
    hammer = fbm(s, 14, 613, 2, tile=True)
    verd = smooth(0.30, 0.70, low * 0.45 + mid * 0.8 - 0.5 * hammer)
    rub = smooth(0.35, 0.7, hammer + 0.3 * mid) * (1 - verd)
    c = lerp(col(0.20, 0.135, 0.075), col(0.12, 0.085, 0.055), smooth(-0.5, 0.5, mid)[..., None])
    c = lerp(c, col(0.36, 0.26, 0.13), rub[..., None] * 0.45)
    c = lerp(c, lerp(col(0.13, 0.27, 0.23), col(0.25, 0.40, 0.33), smooth(-0.5, 0.5, fbm(s, 40, 614, 3, tile=True))[..., None]), verd[..., None] * 0.8)
    rough = 0.50 - 0.14 * rub + 0.40 * verd + 0.08 * mid
    metal = 1 - 0.9 * verd
    h = 0.0012 * hammer + 0.0004 * verd + 0.0002 * fbm(s, 150, 615, 2, tile=True)
    T.save('Bronze', c, h, 0.6 / 512, np.clip(rough, 0.12, 1), metal=metal, wrap=True)

    # ---- forged iron: black-brown scale, rust in patches
    low = fbm(s, 5, 621, 4, tile=True)
    mid = fbm(s, 30, 622, 4, tile=True)
    hammer = fbm(s, 9, 623, 2, tile=True)
    rust = smooth(0.25, 0.75, low * 0.6 + mid * 0.7)
    c = lerp(col(0.085, 0.075, 0.07), col(0.14, 0.11, 0.09), smooth(-0.5, 0.5, mid)[..., None])
    c = lerp(c, lerp(col(0.20, 0.10, 0.055), col(0.13, 0.07, 0.045), vnoise(s, 120, 624, True)[..., None]), rust[..., None] * 0.8)
    rough = 0.55 + 0.35 * rust + 0.08 * mid
    metal = 0.9 - 0.75 * rust
    h = 0.0018 * hammer + 0.0006 * rust * fbm(s, 120, 625, 2, tile=True)
    T.save('Iron', c, h, 0.6 / 512, np.clip(rough, 0.2, 1), metal=metal, wrap=True)

    # ---- tessera detail normal: 0.5 m tile, about 62 cubes each way, for close views in the engine
    s = (1024, 1024)
    rows, cols = T.grid(s)
    n = 62
    R = rows / 1024 * n + 0.35 * fbm(s, 8, 631, 3, tile=True)
    ri = np.floor(R).astype(np.int64) % n
    hr = T.hash01(np.arange(n), np.arange(n) * 0 + 1, 632)
    n_r = np.round(n * (0.9 + 0.25 * hr))
    C = cols / 1024 * n_r[ri] + 0.3 * fbm(s, 16, 633, 2, tile=True)
    ci = np.floor(C).astype(np.int64) % n_r[ri].astype(np.int64)
    fr, fc = R - np.floor(R), C - np.floor(C)
    edge = np.minimum(np.minimum(fr, 1 - fr), np.minimum(fc, 1 - fc))
    grout = 1 - smooth(0.04, 0.16, edge)
    hgt = -0.0015 * grout
    px = 0.5 / 1024
    dx = ndi.sobel(hgt, axis=1, mode='wrap') / (8 * px)
    dy = ndi.sobel(hgt, axis=0, mode='wrap') / (8 * px)
    tx = (T.hash01(ri, ci, 634) - 0.5) * 0.36 * (1 - grout)
    ty = (T.hash01(ri, ci, 635) - 0.5) * 0.36 * (1 - grout)
    nrm = np.stack([tx - dx, ty + dy, np.ones(s, F)], -1)
    nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
    import os
    from PIL import Image
    Image.fromarray(((nrm * 0.5 + 0.5) * 255 + 0.5).astype(np.uint8)).save(os.path.join(T.TEX_DIR, 'TesseraDetail_Normal.png'))
    print('saved TesseraDetail_Normal', flush=True)
