"""Hero mosaic map for the vault of an aisle end compartment (13.67 x 10.04 m).
Same design and tessera generator as the SouthAisleBay vault, laid out for
this span, and shown as kept in 1150: a few lost tesserae, light lamp soot,
no plaster patches, no crack.   Run:  python tex_vault_end.py"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, '..', '..', 'SouthAisleBay', 'Source')))
sys.path.insert(0, HERE)
import dims as D
import layout as L
for k in ('BAY_L', 'BAY_W', 'XN_MAX_X', 'XN_MAX_Y', 'VAULT_E'):
    setattr(L, k, getattr(D, k))
import texlib as T
import tex_mosaic as M
from tex_mosaic import GOLD, RED, BLUE, GREEN, LEAF, SILVER, WHITE, PITCH, cross_arms
from texlib import F, smooth, fbm
T.TEX_DIR = os.path.normpath(os.path.join(HERE, '..', 'Textures'))


def gen():
    N = 4096
    shape = (N, N)
    a, b = L.BAY_L / 2, L.BAY_W / 2
    t0x, t0y = math.acos(L.XN_MAX_X) / math.pi, math.acos(L.XN_MAX_Y) / math.pi
    rows, cols = T.grid(shape)
    u, v = (cols + 0.5) / N, 1 - (rows + 0.5) / N
    xn = -np.cos(np.pi * (t0x + u * (1 - 2 * t0x)))
    yn = -np.cos(np.pi * (t0y + v * (1 - 2 * t0y)))
    Sx, Sy = math.pi * (1 - 2 * t0x) * a, math.pi * (1 - 2 * t0y) * b
    tx, ty = (u - 0.5) * Sx, (v - 0.5) * Sy
    px = Sx / N                      # metres per pixel along X (Y is finer; tesserae follow X)
    del u, v
    X2, Y2 = xn * xn, yn * yn
    E2 = L.VAULT_E ** 2
    q = np.sqrt(np.clip((1 - E2) * (X2 + Y2) - (1 - 2 * E2) * X2 * Y2, 0, 1))
    gy, gx = np.gradient(q)
    g = np.hypot(gx, gy)
    nb = 400
    qi = np.clip((q / q.max() * (nb - 1)).astype(int), 0, nb - 1)
    gm = np.bincount(qi.ravel(), g.ravel(), nb) / np.maximum(np.bincount(qi.ravel(), minlength=nb), 1)
    gm = np.maximum(gm, np.median(gm) * 0.15)
    G = np.concatenate([[0], np.cumsum((q.max() / (nb - 1)) / gm)])[:nb]
    R = (np.interp(q, np.linspace(0, q.max(), nb), G) / PITCH).astype(F)
    R += 1.1 * fbm(shape, 34, 171, 3) + 0.3 * fbm(shape, 150, 172, 2)
    del gx, gy, g, qi, X2, Y2
    ri = np.floor(R).astype(np.int64)
    rho = np.hypot(cols - N / 2, rows - N / 2)
    rho_r = np.bincount(ri.ravel() - ri.min(), rho.ravel()) / np.maximum(np.bincount(ri.ravel() - ri.min()), 1)
    hr = T.hash01(np.arange(len(rho_r)), np.arange(len(rho_r)) * 0 + 5, 173)
    n_r = np.maximum(6, np.round(2 * math.pi * rho_r / (PITCH * (0.85 + 0.4 * hr))))
    theta = np.arctan2(yn, xn)
    k = ri - ri.min()
    Cn = ((theta + math.pi) / (2 * math.pi) * n_r[k] + hr[k] * 7 + 0.45 * fbm(shape, 60, 174, 2)).astype(F)
    del rho, theta, ri, k, rows, cols

    pat = np.zeros(shape, np.uint8)
    rad = np.hypot(tx, ty)
    ang = np.arctan2(ty, tx)

    def put(mask, colour):
        pat[mask] = colour
    diag = math.hypot(Sx, Sy)
    for sgn in (1, -1):              # bands from corner to corner
        d = np.abs(tx * Sy * sgn - ty * Sx) / diag
        s = (tx * Sx * sgn + ty * Sy) / diag
        band = (d < 0.27) & (rad > 1.0)
        put(band, BLUE)
        put(band & (d > 0.235), RED)
        put(band & (d > 0.20) & (d <= 0.235), SILVER)
        put(band & (d > 0.175) & (d <= 0.20), GOLD)
        sp = (np.abs(s) + 0.22) % 0.44 - 0.22
        loz = (d / 0.115 + np.abs(sp) / 0.15) < 1
        put(band & loz, GOLD)
        put(band & ((d / 0.115 + np.abs(sp) / 0.15) < 0.62), RED)
        sp2 = np.abs(s) % 0.44 - 0.22
        put(band & (np.hypot(d, sp2) < 0.05), SILVER)
        put(band & (np.hypot(d - 0.10, sp2) < 0.03), LEAF)
    ex, ey = Sx / 2 - np.abs(tx), Sy / 2 - np.abs(ty)
    e = np.minimum(ex, ey)
    al = np.where(ex < ey, ty, tx)
    bord = e < 0.46
    put(bord & (e < 0.06), RED)
    put(bord & (e >= 0.06) & (e < 0.10), BLUE)
    put(bord & (e >= 0.36) & (e < 0.40), BLUE)
    put(bord & (e >= 0.40), SILVER)
    w = 0.23 + 0.07 * np.sin(2 * math.pi * al / 0.62)
    put(bord & (np.abs(e - w) < 0.02), GREEN)
    k2 = np.floor(al / 0.31)
    fa = al - (k2 + 0.5) * 0.31
    side = np.where(k2 % 2 == 0, 1.0, -1.0)
    lf = np.hypot(fa / 0.062, (e - 0.23 + side * 0.035) / 0.042) < 1
    m = bord & lf & (e > 0.11) & (e < 0.35)
    put(m, np.where(k2 % 4 < 2, RED, LEAF)[m])
    for cx, cy in ((0.60 * Sx / 2, 0), (-0.60 * Sx / 2, 0), (0, 0.545 * Sy / 2), (0, -0.545 * Sy / 2)):
        dx, dy = tx - cx, ty - cy
        d = np.hypot(dx, dy)
        put((d < 0.50) & (d >= 0.44), BLUE)
        put((d < 0.44) & (d >= 0.39), RED)
        put((d < 0.39) & (d >= 0.36), SILVER)
        put((d < 0.36) & cross_arms(dx, dy, 0.29, 0.028, 0.055, (0, math.pi / 2)), GREEN)
    put(rad < 1.12, BLUE)
    put((rad < 1.06) & (rad >= 0.92), RED)
    pearl = np.hypot((ang * 0.99 / 0.13 % 1 - 0.5) * 0.13, rad - 0.99) < 0.04
    put(pearl, WHITE)
    put((rad < 0.92) & (rad >= 0.88), SILVER)
    wre = (rad < 0.88) & (rad >= 0.62)
    put(wre, GREEN)
    saw = (ang * 0.75 / 0.16 + np.abs(rad - 0.75) / 0.13 * 0.8) % 1
    put(wre & (saw < 0.45), LEAF)
    put(wre & (saw > 0.9), GOLD)
    put((rad < 0.62) & (rad >= 0.57), SILVER)
    put(rad < 0.57, BLUE)
    put((rad < 0.53) & cross_arms(tx, ty, 0.47, 0.030, 0.050,
                                  (math.pi / 2, math.pi / 2 + math.pi / 3, math.pi / 2 - math.pi / 3)), GOLD)
    put(rad < 0.07, GOLD)

    # age, as kept in 1150: scattered lost tesserae, soot over the lamp, nothing else
    low = fbm(shape, 7, 176, 4)
    loss = 0.008 + 0.02 * smooth(0.2, 0.9, low)
    soot = 0.20 + 0.14 * np.exp(-(rad / 2.4) ** 2) + 0.04 * smooth(-0.3, 0.8, low)
    base = M.set_tesserae('VaultEnd', pat, R, Cn, loss, soot, px, 179, None)
    T.preview('vaultend_base', base, 1400)


def gen_plain_and_band():
    """The tiling gold ground and the arch band of the bay, regenerated with
    the same light ageing as the vault above (names EndGold, EndArchBand)."""
    real = M.set_tesserae
    names = {'MosaicGold': 'EndGold', 'ArchBand': 'EndArchBand'}

    def kept(name, pat, R, Cn, loss, soot, px, seed, repair=None, wrap=False):
        loss = np.full(pat.shape, 0.010, F)
        soot = (0.20 + 0.25 * (soot - float(soot.mean()))).astype(F)
        return real(names[name], pat, R, Cn, loss, soot, px, seed, None, wrap)
    M.set_tesserae = kept
    try:
        M.gen_mosaic_tile()
        M.gen_arch()
    finally:
        M.set_tesserae = real


if __name__ == '__main__':
    gen()
    gen_plain_and_band()
