"""Gold-ground mosaic texture sets: the vault (hero), the arch band and a
tiling plain gold ground.  Tesserae are laid out as irregular hand-set
rows; every tessera gets its own tone, tilt and gloss."""
import math
import numpy as np
from scipy import ndimage as ndi

import layout as L
import texlib as T
from texlib import F, col, lerp, smooth, fbm, vnoise, blur, rng

# glass colours (sRGB) and whether the tessera is metal-leaf under glass
GOLD, RED, BLUE, GREEN, LEAF, SILVER, WHITE = range(7)
PAL = np.array([[0.96, 0.77, 0.38], [0.56, 0.10, 0.07], [0.06, 0.10, 0.31],
                [0.09, 0.33, 0.19], [0.38, 0.56, 0.28], [0.80, 0.81, 0.78],
                [0.86, 0.84, 0.78]], F)
METAL = np.array([0.78, 0, 0, 0, 0, 0.8, 0], F)   # leaf under glass: not a bare metal
PITCH = 3.6            # tessera pitch in pixels (about 10.5 mm at 2.9 mm/px)


def set_tesserae(name, pat, R, Cn, loss_p, soot, px, seed, repair=None, wrap=False):
    """Turn a pattern (palette index per pixel) and a tessera layout
    (continuous row and column coordinates R, Cn) into PBR maps."""
    shape = pat.shape
    r = np.floor(R).astype(np.int64)
    c = np.floor(Cn).astype(np.int64)
    fr, fc = (R - r).astype(F), (Cn - c).astype(F)
    r -= r.min(); c -= c.min()
    K = int(c.max()) + 2
    tid = (r * K + c).ravel()
    cnt = np.maximum(np.bincount(tid), 1)

    def per(x):
        """Mean of a pixel field over each tessera, spread back to pixels."""
        return (np.bincount(tid, x.ravel().astype(np.float64)) / cnt)[tid].reshape(shape).astype(F)

    h1, h2, h3 = T.hash01(r, c, seed), T.hash01(r, c, seed + 1), T.hash01(r, c, seed + 2)
    h4, h5 = T.hash01(r, c, seed + 3), T.hash01(r, c, seed + 4)
    rgb = np.stack([per(PAL[pat][..., k]) for k in range(3)], -1)
    metal = np.clip(per(METAL[pat]) * (0.80 + 0.30 * h3), 0, 1)
    gold = per((pat == GOLD).astype(F))
    # gold leaf varies: redder, greener, a few silver cubes, some flaked to dull glass
    warm = np.stack([1 + 0.06 * (h2 - 0.5), 1 + 0.10 * (h3 - 0.5), 1 + 0.5 * (h4 - 0.5)], -1)
    rgb = rgb * lerp(1.0, warm, gold) * (0.74 + 0.5 * h1)[..., None]
    silver = (h5 > 0.965) & (gold > 0.6)
    rgb = np.where(silver[..., None], PAL[SILVER] * (0.8 + 0.3 * h1[..., None]), rgb)
    flaked = (h4 < 0.07 + 0.10 * soot) & (gold > 0.6)
    rgb = np.where(flaked[..., None], col(0.33, 0.23, 0.11) * (0.7 + 0.6 * h1[..., None]), rgb)
    metal = np.where(flaked, 0.0, metal)
    if repair is not None:
        # a medieval repair: paler, flatter gold
        rp = per(repair)
        rgb = lerp(rgb, rgb * col(1.05, 1.0, 0.78) * 0.9 + 0.04, rp * gold)
    else:
        rp = 0.0

    lost = (h5 < per(loss_p))
    edge = np.minimum(np.minimum(fr, 1 - fr), np.minimum(fc, 1 - fc))
    grout = 1 - smooth(0.05, 0.24, edge)
    und = fbm(shape, 28, seed + 5, 3, tile=wrap)
    height = -0.0012 * grout + 0.003 * und
    height = np.where(lost, -0.004 + 0.0007 * grout + 0.0008 * fbm(shape, 300, seed + 6, 2, tile=wrap), height)
    # ragged lip of plaster shadow round each loss
    lostf = blur(lost.astype(F), 1.0)

    plaster = col(0.74, 0.70, 0.61) * (1 + 0.10 * fbm(shape, 60, seed + 7, 4, tile=wrap))[..., None]
    plaster = plaster * lerp(1.0, col(0.80, 0.72, 0.62), smooth(0.2, 0.9, fbm(shape, 12, seed + 8, 3, tile=wrap))[..., None] * 0.6)
    groutc = col(0.52, 0.45, 0.33)
    base = lerp(rgb, groutc, grout[..., None] * 0.65)
    base = np.where(lost[..., None], plaster * (1 - 0.12 * grout[..., None]), base)
    sootc = lerp(1.0, col(0.30, 0.25, 0.20), np.clip(soot, 0, 1)[..., None])
    base = base * sootc

    tilt = lerp(0.05, 0.20, gold) * (1 - 0.6 * rp) * (1 - grout)
    tx, ty = (h2 - 0.5) * 2 * tilt, (h3 - 0.5) * 2 * tilt
    # the setter's hand: whole patches lean a little one way or another
    tx = tx + 0.08 * fbm(shape, 80, seed + 11, 2, tile=wrap)
    ty = ty + 0.08 * fbm(shape, 80, seed + 12, 2, tile=wrap)
    mode = 'wrap' if wrap else 'nearest'
    dx = ndi.sobel(height, axis=1, mode=mode) / (8 * px)
    dy = ndi.sobel(height, axis=0, mode=mode) / (8 * px)
    n = np.stack([np.where(lost, 0, tx) - dx, np.where(lost, 0, ty) + dy, np.ones(shape, F)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)

    rough = 0.16 + 0.34 * h4 ** 2 + 0.10 * (1 - metal) + 0.42 * np.clip(soot, 0, 1) + 0.05 * und
    rough = np.where(flaked, 0.55, rough)
    rough = lerp(rough, 0.85, grout * 0.8)
    rough = np.where(lost, 0.92, rough)
    metal = np.where(lost, 0.0, metal * (1 - 0.75 * grout))
    ao = np.clip(1 - 0.30 * grout - 0.35 * lostf * (~lost), 0.3, 1)
    T.save(name, base, rough=np.clip(rough, 0.08, 1), metal=metal, ao=ao, normal=n * 0.5 + 0.5)
    return base


def cross_arms(dx, dy, length, width, flare, arms):
    """Mask of a cross with flared arms at the given angles (radians)."""
    m = np.zeros(dx.shape, bool)
    for a in arms:
        along = dx * math.cos(a) + dy * math.sin(a)
        across = np.abs(-dx * math.sin(a) + dy * math.cos(a))
        m |= (np.abs(along) < length) & (across < width + flare * (np.abs(along) / length) ** 2)
    return m


def gen_vault():
    """Hero map of the domical vault: gold ground in rings round the crown,
    bands up the four groins, a crown medallion with a six-armed cross,
    a vine border, four cross roundels; losses, soot, a crack, a repair."""
    N = 4096
    shape = (N, N)
    a, b = L.BAY_L / 2, L.BAY_W / 2
    t0x, t0y = math.acos(L.XN_MAX_X) / math.pi, math.acos(L.XN_MAX_Y) / math.pi
    rows, cols = T.grid(shape)
    u, v = (cols + 0.5) / N, 1 - (rows + 0.5) / N
    xn = -np.cos(np.pi * (t0x + u * (1 - 2 * t0x)))
    yn = -np.cos(np.pi * (t0y + v * (1 - 2 * t0y)))
    Sx, Sy = math.pi * (1 - 2 * t0x) * a, math.pi * (1 - 2 * t0y) * b   # 'texture metres'
    tx, ty = (u - 0.5) * Sx, (v - 0.5) * Sy
    px = Sx / N
    del u, v
    # ---- tessera layout: rows are level rings round the crown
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
    R += 1.1 * fbm(shape, 34, 71, 3) + 0.3 * fbm(shape, 150, 72, 2)
    del gx, gy, g, qi, X2, Y2
    ri = np.floor(R).astype(np.int64)
    rho = np.hypot(cols - N / 2, rows - N / 2)
    rho_r = np.bincount(ri.ravel() - ri.min(), rho.ravel()) / np.maximum(np.bincount(ri.ravel() - ri.min()), 1)
    hr = T.hash01(np.arange(len(rho_r)), np.arange(len(rho_r)) * 0 + 5, 73)
    n_r = np.maximum(6, np.round(2 * math.pi * rho_r / (PITCH * (0.85 + 0.4 * hr))))
    theta = np.arctan2(yn, xn)
    k = ri - ri.min()
    Cn = ((theta + math.pi) / (2 * math.pi) * n_r[k] + hr[k] * 7 + 0.45 * fbm(shape, 60, 74, 2)).astype(F)
    del rho, theta, ri, k, rows, cols

    # ---- ornament, drawn in texture metres
    pat = np.zeros(shape, np.uint8)
    rad = np.hypot(tx, ty)
    ang = np.arctan2(ty, tx)

    def put(mask, colour):
        pat[mask] = colour

    # groin bands
    for sgn in (1, -1):
        d = np.abs(tx * sgn - ty) / math.sqrt(2)
        s = (tx * sgn + ty) / math.sqrt(2)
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
    # vine border along the four arches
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
    put(bord & lf & (e > 0.11) & (e < 0.35), np.where(k2 % 4 < 2, RED, LEAF)[bord & lf & (e > 0.11) & (e < 0.35)])
    # four roundels with flared crosses in the gold fields
    for cx, cy in ((3.25, 0), (-3.25, 0), (0, 3.15), (0, -3.15)):
        dx, dy = tx - cx, ty - cy
        d = np.hypot(dx, dy)
        put((d < 0.50) & (d >= 0.44), BLUE)
        put((d < 0.44) & (d >= 0.39), RED)
        put((d < 0.39) & (d >= 0.36), SILVER)
        put((d < 0.36) & cross_arms(dx, dy, 0.29, 0.028, 0.055, (0, math.pi / 2)), GREEN)
    # crown medallion: wreath, pearled ring and the six-armed cross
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

    # ---- age: losses, a crack, soot, a repair
    r = rng(75)
    lines = T.crack_path(r, 0.93 * N, 0.80 * N, math.pi + 0.5, 0.75 * N, step=9, wander=0.16, branch=0.004)
    crack = blur(T.line_mask(shape, lines, 2, 0), 2.0)
    crack = np.clip(crack * 3, 0, 1)
    low = fbm(shape, 7, 76, 4)
    patch = smooth(0.56, 0.74, fbm(shape, 11, 77, 4) + 0.30 * smooth(0.9, 0.1, e)
                   + 0.34 * smooth(1.8, 0.0, Sy / 2 - ty))          # worst beside the damp wall
    loss = 0.022 + 0.9 * patch + 0.9 * smooth(0.3, 0.8, crack) + 0.06 * smooth(0.0, 0.8, low)
    soot = 0.05 + 0.55 * np.exp(-(rad / 1.7) ** 2) * (0.75 + 0.35 * low) + 0.14 * smooth(-0.3, 0.8, low) \
        + 0.20 * smooth(1.0, 0.0, e)
    repair = smooth(1.0, 0.75, np.hypot((tx - 2.3) / 1.0, (ty + 2.1) / 0.7) + 0.25 * fbm(shape, 20, 78, 3))
    base = set_tesserae('Vault', pat, R, Cn, loss, soot, px, 79, repair)
    T.preview('vault_base', base, 1400)
    T.preview('vault_crop', base[1700:2300, 1500:2300], 1200)


def gen_mosaic_tile():
    """Tiling plain gold ground (2048, about 5.9 m) for lunettes, arch faces
    and the strip vaults beside the bay."""
    N = 2048
    shape = (N, N)
    rows, cols = T.grid(shape)
    nrow = round(N / PITCH)
    R = (rows / N * nrow + 0.9 * fbm(shape, 16, 81, 3, tile=True)).astype(F)
    ri = np.floor(R).astype(np.int64) % nrow
    hr = T.hash01(np.arange(nrow), np.arange(nrow) * 0 + 3, 82)
    n_r = np.round(N / (PITCH * (0.85 + 0.4 * hr)))
    Cn = (cols / N * n_r[ri] + 0.5 * fbm(shape, 32, 83, 2, tile=True)).astype(F)
    # keep ids periodic so the hash repeats across the seam
    Rw = np.mod(R, nrow)
    Cw = np.mod(Cn, n_r[ri])
    pat = np.zeros(shape, np.uint8)
    low = fbm(shape, 5, 84, 4, tile=True)
    loss = 0.03 + 0.85 * smooth(0.62, 0.78, fbm(shape, 8, 85, 4, tile=True))
    soot = 0.12 + 0.22 * smooth(-0.4, 0.8, low)
    base = set_tesserae('MosaicGold', pat, Rw, Cw, loss, soot, 5.9 / N, 86, wrap=True)
    T.preview('mosaic_tile', base, 1000)


def gen_arch():
    """Arch band, 4096 x 512: U runs round the arch (about 13.7 m), V crosses
    a 0.27 m face band, the 0.96 m soffit and the other face band."""
    W, H = 4096, 512
    shape = (H, W)
    rows, cols = T.grid(shape)
    px = 1.5 / H
    s = cols * (13.7 / W)                     # metres round the arch
    t = (H - rows) * px                       # metres across the strip
    R = (rows / PITCH + 0.8 * fbm(shape, (8, 60), 91, 3)).astype(F)
    ri = np.floor(R).astype(np.int64) - int(np.floor(R.min()))
    hr = T.hash01(np.arange(ri.max() + 1), np.arange(ri.max() + 1) * 0 + 3, 92)
    Cn = (cols / (PITCH * (0.85 + 0.4 * hr[ri])) + hr[ri] * 9 + 0.5 * fbm(shape, (16, 120), 93, 2)).astype(F)
    pat = np.zeros(shape, np.uint8)
    face = (t < 0.27) | (t > 1.23)
    f = np.where(t < 0.27, 0.27 - t, t - 1.23)          # distance from the arris
    pat[face & (f < 0.05)] = RED
    pat[face & (f >= 0.05) & (f < 0.09)] = SILVER
    pat[face & (f >= 0.09) & (f < 0.21)] = BLUE
    step = ((s % 0.24) < 0.12)                           # stepped merlon pattern
    pat[face & (f >= 0.09) & (f < 0.21) & (step ^ (f < 0.15))] = GOLD
    pat[face & (f >= 0.21) & (f < 0.25)] = RED
    so = ~face
    d = np.abs(t - 0.75)
    pat[so & (d > 0.43)] = BLUE
    pat[so & (d > 0.37) & (d <= 0.43)] = SILVER
    pat[so & (d > 0.33) & (d <= 0.37)] = RED
    per = 1.37
    k = np.floor(s / per)
    fs = s - (k + 0.5) * per
    dd = np.hypot(fs, t - 0.75)
    disc = so & (dd < 0.27)
    pat[disc] = BLUE
    pat[so & (dd < 0.31) & (dd >= 0.27)] = RED
    cr = disc & cross_arms(fs, t - 0.75, 0.21, 0.022, 0.045, (0, math.pi / 2))
    pat[cr] = np.where(k % 2 == 0, GOLD, SILVER)[cr]
    # leaf pairs between the discs
    fs2 = s - np.round(s / per) * per
    for sg in (-1, 1):
        lf = np.hypot((fs2 - sg * 0.13) / 0.10, (t - 0.75) / 0.055) < 1
        pat[so & lf] = GREEN
        pat[so & (np.hypot((fs2 - sg * 0.13) / 0.06, (t - 0.75) / 0.025) < 1)] = LEAF
    pat[so & (np.hypot(fs2, t - 0.75) < 0.04)] = RED
    low = fbm(shape, (2, 12), 94, 4)
    loss = 0.025 + 0.9 * smooth(0.62, 0.78, fbm(shape, (3, 22), 95, 4)) + 0.5 * smooth(0.5, 0.0, s) + 0.5 * smooth(13.2, 13.7, s)
    soot = 0.10 + 0.25 * smooth(-0.4, 0.8, low)
    base = set_tesserae('ArchBand', pat, R, Cn, loss, soot, px, 96)
    T.preview('arch_band', base[:, :1600], 1600)
