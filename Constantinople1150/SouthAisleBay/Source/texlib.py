"""Procedural texture helpers: noise, marbles, damage masks, PBR export.

CPU only (NumPy, SciPy, Pillow).  All images are float32 arrays indexed
[row, column] with row 0 at the TOP of the picture.  Colours are authored
directly in sRGB, 0..1.
"""
import os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

F = np.float32
TEX_DIR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Textures'))


# ------------------------------------------------------------------ basics
def rng(seed):
    """Deterministic random generator for one seed."""
    return np.random.default_rng(seed)


def resize(a, shape, res=Image.BICUBIC):
    """Resample a float image to (rows, cols)."""
    im = Image.fromarray(np.ascontiguousarray(a, dtype=F), 'F')
    return np.asarray(im.resize((int(shape[1]), int(shape[0])), res), dtype=F)


def smooth(e0, e1, x):
    """Smoothstep from e0 to e1."""
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    """Linear blend; t may be a 2D mask blending 3-channel colours."""
    if np.ndim(t) == 2 and (np.ndim(a) == 3 or np.ndim(b) == 3 or np.ndim(a) == 1 or np.ndim(b) == 1):
        t = t[..., None]
    return a + (b - a) * t


def col(r, g, b):
    """Colour triple as float32."""
    return np.array([r, g, b], F)


def vnoise(shape, cells, seed, tile=False):
    """Smooth value noise 0..1 with the given number of cells (cy, cx)."""
    cy, cx = (cells, cells) if np.isscalar(cells) else cells
    H, W = shape
    cy, cx = max(1, min(int(cy), H)), max(1, min(int(cx), W))
    r = rng(seed)
    if tile:
        g = np.pad(r.random((cy, cx), dtype=F), 2, mode='wrap')
        big = resize(g, (round(H * (cy + 4) / cy), round(W * (cx + 4) / cx)))
        oy, ox = round(2 * H / cy), round(2 * W / cx)
        return big[oy:oy + H, ox:ox + W]
    g = r.random((cy + 3, cx + 3), dtype=F)
    big = resize(g, (int(H * (cy + 3) / cy) + 1, int(W * (cx + 3) / cx) + 1))
    oy = int(r.integers(0, big.shape[0] - H + 1))
    ox = int(r.integers(0, big.shape[1] - W + 1))
    return big[oy:oy + H, ox:ox + W]


def fbm(shape, cells, seed, octaves=5, gain=0.5, lac=2.0, tile=False):
    """Fractal noise roughly in -1..1; cells is the coarsest cell count."""
    cy, cx = (cells, cells) if np.isscalar(cells) else cells
    out = np.zeros(shape, F)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        out += amp * (vnoise(shape, (cy, cx), seed + 101 * o, tile) - 0.5) * 2
        tot += amp
        amp *= gain
        cy, cx = cy * lac, cx * lac
        if cy > shape[0] and cx > shape[1]:
            break
    return out / tot * 1.6


def grid(shape):
    """Pixel coordinate arrays (rows, cols) as float32."""
    return np.mgrid[0:shape[0], 0:shape[1]].astype(F)


def hash01(a, b, seed=0):
    """Per-cell pseudo-random 0..1 from two integer arrays."""
    h = (a.astype(np.int64) * 73856093) ^ (b.astype(np.int64) * 19349663) ^ (seed * 83492791)
    h = (h ^ (h >> 13)) * 1274126177
    h = h ^ (h >> 16)
    return ((h & 0xFFFFFF).astype(F)) / F(0xFFFFFF)


def voronoi(shape, n, seed, warp=0.0, warp_cells=6, tile=False, stretch=(1.0, 1.0)):
    """Cell id and distances to the two nearest seed points (pixels)."""
    H, W = shape
    r = rng(seed)
    pts = r.random((n, 2)) * [H / stretch[0], W / stretch[1]]
    Y, X = grid(shape)
    if warp:
        Y = Y + warp * fbm(shape, warp_cells, seed + 7, 4, tile=tile)
        X = X + warp * fbm(shape, warp_cells, seed + 8, 4, tile=tile)
    q = np.stack([(Y / stretch[0]).ravel(), (X / stretch[1]).ravel()], 1).astype(np.float64)
    if tile:
        box = [H / stretch[0], W / stretch[1]]
        q = np.mod(q, box)
        tree = cKDTree(pts, boxsize=box)
    else:
        tree = cKDTree(pts)
    d, i = tree.query(q, k=2, workers=-1)
    return (i[:, 0].reshape(shape), d[:, 0].reshape(shape).astype(F),
            d[:, 1].reshape(shape).astype(F))


def blur(a, s):
    """Gaussian blur."""
    return ndi.gaussian_filter(a, s, mode='nearest')


def line_mask(shape, lines, width=1, soft=0.6):
    """Draw polylines [(x, y), ...] (pixel coords) into a 0..1 mask."""
    im = Image.new('L', (shape[1], shape[0]), 0)
    d = ImageDraw.Draw(im)
    for ln in lines:
        d.line([tuple(p) for p in ln], fill=255, width=width)
    m = np.asarray(im, F) / 255
    return blur(m, soft) if soft else m


def crack_path(r, x, y, ang, length, step=6.0, wander=0.35, branch=0.04):
    """Random-walk crack as a list of polylines starting at (x, y)."""
    paths, cur = [], [(x, y)]
    n = int(length / step)
    step = step * 0.5
    for i in range(n * 2):
        ang += r.normal(0, wander * 0.3)
        loc = ang + r.normal(0, 0.55)             # jagged steps about a slow drift
        x += np.cos(loc) * step
        y += np.sin(loc) * step
        cur.append((x, y))
        if r.random() < branch and length > 40:
            paths += crack_path(r, x, y, ang + r.choice([-1, 1]) * r.uniform(0.5, 1.1),
                                length * r.uniform(0.15, 0.4), step, wander, 0)
    paths.append(cur)
    return paths


# ------------------------------------------------------------------ marbles
def _strata(shape, seed, angle, wave, warp, warp_cells, power=1.0, tile=False):
    """Wavy parallel bands 0..1: a random 1D profile swept along one axis."""
    r = rng(seed)
    Y, X = grid(shape)
    w = fbm(shape, warp_cells, seed + 1, 5, tile=tile)
    t = (X * np.cos(angle) + Y * np.sin(angle)) / wave + w * warp / wave
    n = 512
    prof = r.random(n).astype(F) ** power
    prof = ndi.gaussian_filter1d(prof, 0.6, mode='wrap')
    return np.interp(np.mod(t, n), np.arange(n + 1), np.append(prof, prof[0])).astype(F)


def proconnesian(shape, seed, angle=0.0, tile=False):
    """White-grey Marmara marble with parallel blue-grey stripes."""
    a = _strata(shape, seed, angle + np.pi / 2, 26, 46, 5, 2.2, tile)
    b = _strata(shape, seed + 3, angle + np.pi / 2, 5, 40, 5, 1.6, tile)
    cloud = fbm(shape, 4, seed + 5, 4, tile=tile)
    grain = fbm(shape, min(shape) // 2, seed + 9, 2, tile=tile)
    fine = smooth(0.55, 0.92, _strata(shape, seed + 4, angle + np.pi / 2, 2.3, 44, 5, 2.5, tile))
    band = np.clip(a * 0.85 + b * 0.30 * (0.4 + a) + cloud * 0.10 + fine * 0.30 * (0.25 + a), 0, 1)
    base = col(0.86, 0.855, 0.83)
    grey = col(0.47, 0.50, 0.55)
    c = lerp(base, grey, band ** 1.3 * 0.9)
    warm = smooth(0.25, 0.9, fbm(shape, 3, seed + 11, 3, tile=tile))
    c = c * lerp(1.0, col(1.0, 0.95, 0.84), warm * 0.5)
    return np.clip(c + grain[..., None] * 0.025, 0, 1), band


def bigio(shape, seed, angle=0.0):
    """Dark grey streaked marble used for a floor repair."""
    c, band = proconnesian(shape, seed, angle)
    return np.clip(c * col(0.50, 0.52, 0.56) + 0.02, 0, 1), band


def bosporus(shape, seed, angle=0.0):
    """Black limestone with white streaks ('Bosporus stone')."""
    v = np.abs(fbm(shape, (6, 3), seed, 5))
    vein = 1 - smooth(0.0, 0.05, v)
    v2 = 1 - smooth(0.0, 0.02, np.abs(fbm(shape, (12, 5), seed + 2, 4)))
    m = np.clip(vein * 0.8 + v2 * 0.6, 0, 1) * smooth(-0.3, 0.4, fbm(shape, 5, seed + 4, 3))
    base = col(0.085, 0.085, 0.095) * (1 + 0.25 * fbm(shape, 30, seed + 6, 3))[..., None]
    c = lerp(base, col(0.80, 0.79, 0.76), m)
    if abs(angle) > 0.1:
        c, m = np.rot90(c).copy(), np.rot90(m).copy()
    return np.clip(c, 0, 1), m


def clast_layer(shape, n, seed, warp, warp_cells, tile, stretch, present, shrink, rough, rough_cells,
                soft=None, fine=0.0):
    """One generation of rock fragments: Voronoi cells of which only some
    are kept, each shrunk back from its neighbours by its own amount and
    given a ragged outline.  Returns cell id, soft coverage 0..1, distance
    in from the outline (pixels) and the random generator.
    soft=(lo, hi): each fragment gets its own edge width in pixels, so some
    outlines are crisp and some melt into the ground (default 1.3 for all).
    fine: amplitude in pixels of a texel-scale wobble of the outline."""
    r = rng(seed)
    i, d1, d2 = voronoi(shape, n, seed, warp=warp, warp_cells=warp_cells, tile=tile, stretch=stretch)
    u = r.random(n).astype(F)[i]
    sh = r.uniform(shrink[0], shrink[1], n).astype(F)[i] if np.ndim(shrink[0]) == 0 else shrink[0] + (shrink[1] - shrink[0]) * r.random(n).astype(F)[i]
    edge = (d2 - d1) * 0.5 - sh + rough * fbm(shape, rough_cells, seed + 3, 3, tile=tile)
    if fine:
        edge = edge + fine * fbm(shape, (max(2, shape[0] // 2), max(2, shape[1] // 2)), seed + 4, 2, tile=tile)
    if soft is None:
        m = smooth(0.0, 1.3, edge) * (u < present)
    else:
        r2 = rng(seed + 5)
        w = (soft[0] + (soft[1] - soft[0]) * r2.random(n).astype(F) ** 2.0)[i]
        m = np.clip(edge / w + 0.15, 0, 1)
        m = m * m * (3 - 2 * m) * (u < present)
    return i, m.astype(F), edge.astype(F), r


def hairlines(shape, cells, seed, width=0.9, tile=False, breakup=6):
    """Thin fracture lines 0..1: the edges of a coarse, slightly warped
    Voronoi net (straight runs that meet at angles, as real fractures do),
    of which only stretches survive, so lines start and die out.
    cells: about how many polygons across; width: half width in pixels."""
    n = max(4, int(cells * cells * shape[1] / max(1, shape[0])))
    i, d1, d2 = voronoi(shape, n, seed, warp=min(shape) / cells * 0.12, warp_cells=cells * 2, tile=tile)
    r = rng(seed + 2)
    keep = (r.random(n) < 0.6).astype(F)[i]
    w = width * (0.6 + 0.8 * vnoise(shape, cells * 3, seed + 3, tile))
    ln = (1 - smooth(0.0, 1.0, (d2 - d1) * 0.5 / np.maximum(w, 0.05))) * keep
    return (ln * smooth(-0.25, 0.35, fbm(shape, breakup, seed + 1, 3, tile=tile))).astype(F)


def verde_antico(shape, seed, clasts=9000, tile=False, stretch=(1.0, 1.0), hue=0.0):
    """Thessalian green breccia.  A dark green serpentine ground holds
    several generations of fragments, from hand-sized blocks down to
    flecks: white and grey marble, pale and mid green serpentine, black.
    Fragments are mottled and foliated inside, pale ones are stained green
    at the rim, and a few thin calcite veins cross everything."""
    H, W = shape
    Y, X = grid(shape)
    low = fbm(shape, 3, seed + 90, 4, tile=tile)
    mid = fbm(shape, 22, seed + 91, 4, tile=tile)
    grain = fbm(shape, max(8, min(shape) // 3), seed + 92, 2, tile=tile)
    speck = vnoise(shape, (H // 2, W // 2), seed + 93, tile)
    # palette checked against photographs of the Hagia Sophia shafts: the stone is
    # a grey-green, most fragments are dark or grey, the pure whites are few
    pal = np.array([[0.74, 0.75, 0.68],      # 0 white marble
                    [0.45, 0.50, 0.45],      # 1 grey-green marble
                    [0.27, 0.375, 0.285],    # 2 pale serpentine
                    [0.125, 0.215, 0.160],   # 3 mid green serpentine
                    [0.030, 0.042, 0.040]],  # 4 black
                   F)
    pal[:, 0] += hue
    pal[:, 2] -= hue * 0.5
    # ground: cloudy dark green, almost black in places, with a fine sparkle
    c = lerp(col(0.032, 0.060, 0.049), col(0.085, 0.160, 0.115), smooth(-0.55, 0.65, mid * 0.65 + low * 0.55))
    c = c * (1 + 0.30 * grain)[..., None]
    c = lerp(c, col(0.20, 0.30, 0.23), smooth(0.86, 0.95, speck) * 0.55)
    cover = np.zeros(shape, F)
    dens = 0.75 + 0.5 * smooth(-0.6, 0.6, low)            # fragments crowd together in places
    #          count        warp cells present shrink      rough kinds (white, grey, pale, mid, black)
    levels = [(clasts * 20, 2.5, 70, 0.38, (0.2, 1.4), 0.7, (0.26, 0.16, 0.22, 0.17, 0.19)),
              (clasts * 4, 6.0, 40, 0.46, (0.4, 2.6), 1.2, (0.14, 0.14, 0.26, 0.26, 0.20)),
              (clasts, 13.0, 14, 0.46, (0.8, 5.5), 2.2, (0.10, 0.10, 0.28, 0.31, 0.21)),
              (max(12, clasts // 11), 34.0, 6, 0.30, (2.0, 10.0), 4.5, (0.11, 0.09, 0.32, 0.33, 0.15))]
    softs = [(0.9, 1.8), (0.9, 2.6), (0.9, 4.0), (1.0, 6.0)]
    for k, (n, warp, wc, present, shrink, rough, prob) in enumerate(levels):
        n = int(n)
        i, m, edge, r = clast_layer(shape, n, seed + 11 * k, warp, wc, tile, stretch,
                                    1.0, shrink, rough, max(8, min(shape) // (6 + 10 * k)),
                                    soft=softs[k], fine=0.55 if k else 0.0)
        m = m * (r.random(n).astype(F)[i] < present * dens)
        kind = r.choice(5, size=n, p=prob)
        tone = r.uniform(0.74, 1.24, n).astype(F)
        ang = r.uniform(0, np.pi, n).astype(F)
        wl = r.uniform(2.5, 7.0, n).astype(F) * (1 + k)
        ph = r.uniform(0, 6.28, n).astype(F)
        cc = pal[kind[i]] * tone[i][..., None]
        ki = kind[i]
        # foliation and mottling inside each fragment, turned differently in each
        fol = np.sin((X * np.cos(ang[i]) + Y * np.sin(ang[i])) / wl[i] + ph[i] + 2.5 * mid + 4.0 * grain)
        amt = np.where(ki >= 2, 0.17, 0.07) * (1.0 if k else 0.4)
        cc = cc * (1 + amt * fol + 0.20 * grain + 0.10 * mid)[..., None]
        # pale marble takes a green stain in from its rim and along hair cracks
        rim = smooth(2.0 + 2.5 * k, 0.0, edge) * (ki <= 1)
        cc = lerp(cc, cc * col(0.62, 0.86, 0.66), rim * 0.75)
        if k >= 1:
            # reaction rims: some serpentine fragments have a thin paler or darker skin
            rk = r.random(n).astype(F)[i]
            skin = smooth(1.2 + 1.3 * k, 0.2, edge) * (ki >= 2)
            cc = lerp(cc, cc * 1.45 + 0.02, skin * (rk < 0.30) * 0.6)
            cc = lerp(cc, cc * 0.55, skin * (rk > 0.72) * 0.6)
        if k >= 2:
            hair = (1 - smooth(0.0, 0.05, np.abs(fbm(shape, 30, seed + 60 + k, 3, tile=tile)))) * (ki <= 2)
            cc = lerp(cc, cc * 0.55, hair * 0.6)
            # the ground just outside some big fragments is bleached by calcite
            halo = smooth(-3.5, -0.3, edge) * (1 - m) * (r.random(n).astype(F)[i] < 0.35)
            c = lerp(c, c * 1.5 + col(0.03, 0.04, 0.035), halo * 0.45)
        c = lerp(c, cc, m)
        cover = np.maximum(cover, m)
    # regional tone, then a few thin broken calcite veins
    c = c * (1 + 0.14 * low + 0.06 * mid)[..., None]
    v = np.abs(fbm(shape, (3, 4), seed + 30, 2, tile=tile) + 0.03 * fbm(shape, 40, seed + 32, 3, tile=tile))
    wv = 0.006 + 0.016 * smooth(-0.2, 0.8, fbm(shape, 12, seed + 33, 3, tile=tile))
    vein = (1 - smooth(0.0, 1.0, v / wv)) * smooth(0.05, 0.55, fbm(shape, 5, seed + 31, 3, tile=tile))
    c = lerp(c, col(0.66, 0.73, 0.66), vein * 0.45)
    # hairline fractures cross fragments and ground alike: pale where calcite
    # healed them, dark where they stayed open
    h1 = hairlines(shape, 7, seed + 70, 0.8, tile)
    h2 = hairlines(shape, 13, seed + 72, 0.7, tile, breakup=9)
    c = lerp(c, c * 0.6 + col(0.36, 0.42, 0.37) * 0.4 + 0.02, h1 * 0.50)
    c = lerp(c, c * 0.45, h2 * 0.45)
    # a little of the green is greyed off, as in the real stone
    g = c.mean(-1, keepdims=True)
    c = lerp(c, g * col(0.96, 1.03, 1.0), 0.14)
    return np.clip(c, 0, 1), np.clip((1 - cover) * 0.55 + vein + 0.3 * h2, 0, 1)


def porphyry(shape, seed, tile=False):
    """Imperial purple porphyry: fine pale crystals in a purple-red ground."""
    low = fbm(shape, 5, seed, 4, tile=tile)
    c = col(0.34, 0.085, 0.13) * (1 + 0.22 * low)[..., None]
    sp = vnoise(shape, (shape[0] // 2, shape[1] // 2), seed + 1, tile)
    sp2 = vnoise(shape, (shape[0] // 4, shape[1] // 4), seed + 2, tile)
    dots = smooth(0.80, 0.9, sp) * 0.85 + smooth(0.86, 0.93, sp2) * 0.7
    c = lerp(c, col(0.80, 0.62, 0.64), np.clip(dots, 0, 1))
    dark = smooth(0.84, 0.92, vnoise(shape, (shape[0] // 5, shape[1] // 5), seed + 3, tile))
    c = lerp(c, col(0.16, 0.04, 0.07), dark * 0.6)
    return np.clip(c, 0, 1), np.clip(dots, 0, 1)


def pavonazzetto(shape, seed, angle=0.5):
    """Synnadan (Phrygian) marble: a breccia of ivory-white blocks in a
    violet-purple ground.  Where the rock is little crushed the blocks
    almost touch and the purple is a hairline; where it is crushed the
    purple widens into dark masses full of small white fragments."""
    H, W = shape
    low = fbm(shape, 3, seed + 12, 3)
    mid = fbm(shape, 16, seed + 2, 4)
    grain = fbm(shape, min(shape) // 3, seed + 6, 2)
    zone = smooth(-0.05, 0.70, fbm(shape, (7, 11), seed + 21, 3) + 0.25 * mid)       # crushed, purple-rich
    swell = smooth(0.15, 0.85, mid) ** 2                                          # veins thicken and thin
    white_cov = np.zeros(shape, F)
    tone = np.ones(shape, F)
    #          count  warp cells stretch      present            shrink
    levels = [(620, 60.0, 6, (2.3, 1.0), 1.0 - 0.80 * zone, 0.35 + 2.2 * swell + 11.0 * zone ** 1.4, 2.6, 5),
              (3600, 30.0, 10, (1.9, 1.0), 0.86, 0.35 + 1.2 * swell + 4.0 * zone, 1.6, 4),
              (20000, 12.0, 20, (1.5, 1.0), 0.72, 0.30 + 0.5 * swell + 1.6 * zone, 0.9, 3),
              (90000, 4.0, 40, (1.2, 1.0), 0.45, 0.25 + 0.8 * zone, 0.5, 2)]
    for k, (n, warp, wc, stretch, present, shrink, rough, div) in enumerate(levels):
        r = rng(seed + 7 * k)
        i, d1, d2 = voronoi(shape, n, seed + 7 * k, warp=warp, warp_cells=wc, stretch=stretch)
        edge = (d2 - d1) * 0.5 - shrink + rough * fbm(shape, min(shape) // div // 4, seed + 40 + k, 3)
        edge = edge + 0.5 * fbm(shape, min(shape) // 2, seed + 55 + k, 2)          # texel-scale ragged outline
        # some block edges are knife sharp, others melt into the vein
        soft = 1.1 + 3.2 * smooth(-0.25, 0.65, fbm(shape, 11, seed + 50 + k, 2)) * (0.4 + 0.6 * r.random(n).astype(F)[i])
        m = np.clip(edge / soft + 0.1, 0, 1)
        m = m * m * (3 - 2 * m) * (r.random(n).astype(F)[i] < present)
        tk = r.uniform(0.93, 1.03, n).astype(F)[i]
        tone = np.where(m > white_cov, tk, tone)
        white_cov = np.maximum(white_cov, m)
    # here and there neighbouring blocks are fused and the vein dies out
    heal = smooth(-0.55, -0.10, fbm(shape, 14, seed + 13, 3)) + zone
    vein = np.clip((1 - white_cov) * np.clip(heal, 0, 1), 0, 1)
    # ivory ground: cream and grey clouds, faint ghost banding, nothing drawn
    st = _strata(shape, seed + 4, angle, 70, 110, 4, 1.6)
    white = col(0.905, 0.875, 0.825) * (tone * (1 + 0.035 * grain))[..., None]
    white = white * lerp(1.0, col(1.0, 0.93, 0.80), smooth(-0.2, 0.8, low) * 0.5)
    white = lerp(white, col(0.73, 0.71, 0.70), (smooth(0.55, 0.95, st) * 0.22 * smooth(-0.3, 0.5, mid)))
    # purple ground: grey-violet where thin, violet to wine red in the masses
    # (checked against photographs of Docimian pavonazzetto: the veins are
    # greyer and more varied than a flat purple)
    body = np.clip(blur(vein, 3.0) * 1.25, 0, 1)
    purple = lerp(col(0.37, 0.17, 0.28), col(0.45, 0.18, 0.22), smooth(-0.4, 0.5, fbm(shape, 30, seed + 7, 3)))
    purple = lerp(purple, col(0.44, 0.36, 0.41), (1 - smooth(0.20, 0.75, body)) * 0.70)
    purple = lerp(purple, col(0.19, 0.085, 0.15), smooth(0.6, 1.0, body) * (0.20 + 0.45 * smooth(-0.3, 0.4, grain)))
    purple = purple * (1 + 0.22 * grain + 0.10 * fbm(shape, 90, seed + 8, 3))[..., None]
    # the stain bleeds a little way into the white, more on one side
    halo = np.clip(blur(vein, 4.0) * 0.9 + blur(vein, 16.0) * 0.6, 0, 1) * (0.55 + 0.45 * smooth(-0.5, 0.5, mid))
    white = lerp(white, white * col(0.86, 0.72, 0.80), halo)
    # hairline fractures cross the white blocks: grey-violet threads, and a
    # few rusty ones with a faint tan stain beside them
    h1 = hairlines(shape, 9, seed + 60, 0.75)
    h2 = hairlines(shape, 19, seed + 62, 0.6, breakup=10)
    h3 = hairlines(shape, 5, seed + 64, 0.8, breakup=4)
    white = lerp(white, col(0.50, 0.42, 0.47), np.clip(h1 * 0.50 + h2 * 0.32, 0, 1))
    tan = np.clip(blur(h3, 2.5) * 2.2, 0, 1)
    white = lerp(white, white * col(0.96, 0.86, 0.68), tan * 0.55)
    white = lerp(white, col(0.52, 0.36, 0.24), h3 * 0.45)
    out = lerp(white, purple, vein)
    return np.clip(out, 0, 1), np.clip(vein + 0.35 * h1 + 0.25 * h3, 0, 1)


def rosso(shape, seed, angle=0.0):
    """Rosy cipollino (Iasian): blood-red and white wavy streaks."""
    a = _strata(shape, seed, angle + np.pi / 2, 22, 70, 5, 1.0)
    b = _strata(shape, seed + 3, angle + np.pi / 2, 6, 60, 6, 1.5)
    t = np.clip(a * 0.8 + b * 0.35, 0, 1)
    red = lerp(col(0.44, 0.15, 0.14), col(0.30, 0.09, 0.10), vnoise(shape, 30, seed + 5))
    c = lerp(red, col(0.86, 0.80, 0.76), smooth(0.45, 0.75, t))
    c = lerp(c, col(0.62, 0.35, 0.33), smooth(0.3, 0.45, t) * (1 - smooth(0.45, 0.6, t)) * 0.7)
    return np.clip(c, 0, 1), smooth(0.45, 0.75, t)


def giallo(shape, seed):
    """Giallo antico (Numidian): golden yellow with pink and cream veins."""
    low = fbm(shape, 5, seed, 5)
    c = lerp(col(0.80, 0.63, 0.36), col(0.72, 0.47, 0.34), smooth(0.0, 0.7, low))
    i, d1, d2 = voronoi(shape, 900, seed + 1, warp=50, warp_cells=6)
    vein = 1 - smooth(0.0, 1.0, (d2 - d1) / (1.5 + 3 * vnoise(shape, 8, seed + 2)))
    c = lerp(c, col(0.93, 0.84, 0.66), vein * 0.75)
    c = lerp(c, col(0.55, 0.22, 0.18), (1 - smooth(0, 0.02, np.abs(fbm(shape, 9, seed + 3, 4)))) * 0.6)
    return np.clip(c, 0, 1), vein


def white_marble(shape, seed, tile=False):
    """Fine white Proconnesian for fillets, bases and capitals."""
    c, band = proconnesian(shape, seed, 0.3, tile)
    c = lerp(c, col(0.88, 0.87, 0.84), 0.65)
    return c, band * 0.35


def brick(shape, px, seed, courses=None):
    """Byzantine brickwork: thin bricks with mortar beds as thick as the
    bricks, the mortar pink with crushed brick.  Returns colour, height
    (metres, 0 at the brick face) and roughness.  `courses` is a list of
    (z0, z1, [(x0, x1), ...]) in metres measured from the top-left of the
    image (z down); without it a regular layout is made."""
    H, W = shape
    Y, X = grid(shape)
    r = rng(seed)
    low = fbm(shape, (3, 5), seed + 1, 3)
    mid = fbm(shape, (max(2, H // 40), max(2, W // 40)), seed + 2, 4)
    fine = fbm(shape, (max(2, H // 3), max(2, W // 3)), seed + 3, 2)
    if courses is None:
        courses, z = [], 0.02
        while z < H * px:
            t = r.uniform(0.036, 0.046)
            x, bs = -r.uniform(0.0, 0.3), []
            while x < W * px:
                ln = r.uniform(0.30, 0.38) if r.random() < 0.8 else r.uniform(0.14, 0.22)
                bs.append((x, x + ln))
                x += ln + r.uniform(0.015, 0.035)
            courses.append((z, z + t, bs))
            z += t + r.uniform(0.040, 0.052)
    # mortar: coarse, pinkish, with lime lumps and brick grit
    mortar = lerp(col(0.60, 0.53, 0.46), col(0.66, 0.50, 0.42), smooth(-0.4, 0.5, mid))
    mortar = mortar * (1 + 0.16 * fine + 0.10 * mid)[..., None]
    grit = vnoise(shape, (max(2, H // 2), max(2, W // 2)), seed + 5)
    mortar = lerp(mortar, col(0.80, 0.78, 0.72), smooth(0.90, 0.96, grit) * 0.6)
    mortar = lerp(mortar, col(0.50, 0.24, 0.16), smooth(0.11, 0.05, grit) * 0.6)
    c = mortar
    h = -0.004 - 0.004 * smooth(-0.2, 0.6, mid) + 0.0015 * fine          # beds weathered back unevenly
    rough = np.full(shape, 0.96, F)
    xm, zm = X * px, Y * px
    wob = 0.006 * mid + 0.003 * fine                                     # ragged arrises
    tones = [(0.56, 0.27, 0.17), (0.47, 0.20, 0.13), (0.62, 0.34, 0.20), (0.38, 0.17, 0.13), (0.50, 0.30, 0.24), (0.27, 0.15, 0.13)]
    for (z0, z1, bs) in courses:
        r0, r1 = max(0, int(z0 / px) - 3), min(H, int(z1 / px) + 4)
        if r1 <= r0:
            continue
        for (x0, x1) in bs:
            c0, c1 = max(0, int(x0 / px) - 3), min(W, int(x1 / px) + 4)
            if c1 <= c0:
                continue
            sl = (slice(r0, r1), slice(c0, c1))
            sag = 0.0
            dx = np.minimum(xm[sl] - x0, x1 - xm[sl])
            dz = np.minimum(zm[sl] - z0 - sag, z1 - zm[sl] + sag)
            rad = 0.008
            d = np.minimum(np.minimum(dx, dz), rad - np.hypot(np.clip(rad - dx, 0, None), np.clip(rad - dz, 0, None))) + wob[sl]
            m = smooth(0.0, 1.2 * px, d)
            t = np.array(tones[int(r.choice(len(tones), p=[0.30, 0.24, 0.16, 0.12, 0.10, 0.08]))], F) * r.uniform(0.85, 1.12)
            bc = t * (1 + 0.20 * fine[sl] + 0.16 * mid[sl])[..., None]
            core = smooth(0.004, 0.016, d) * r.uniform(0.0, 0.25)        # darker fired core showing through wear
            bc = bc * (1 - core)[..., None]
            spall = smooth(0.25, 0.6, fbm(d.shape, (2, 6), int(r.integers(1 << 30)), 3)) if r.random() < 0.3 else 0.0
            bh = -0.007 * spall + 0.0012 * fine[sl] - 0.002 * smooth(0.006, 0.0, d)
            if np.ndim(spall):
                bc = lerp(bc, bc * 1.18 + 0.03, spall * 0.7)
            c[sl] = lerp(c[sl], bc, m)
            h[sl] = lerp(h[sl], bh, m)
            rough[sl] = lerp(rough[sl], 0.86 + 0.08 * fine[sl], m)
    # soot and old dirt lie in the beds and under each brick
    c = c * lerp(1.0, col(0.62, 0.56, 0.50), np.clip(0.45 + 0.5 * low + 0.3 * smooth(-0.004, -0.009, h), 0, 1))
    return np.clip(c, 0, 1), h.astype(F), rough


QUARRY = {}
_LIB = []


def _library():
    """The second-generation stone library (Constantinople1150/Library/stones.py),
    imported on first use; None if it is not there, so the bay still builds."""
    if not _LIB:
        import sys
        lib = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Library'))
        try:
            if lib not in sys.path:
                sys.path.insert(0, lib)
            sys.modules.setdefault('texlib', sys.modules[__name__])
            import stones
            _LIB.append(stones)
        except Exception as e:                               # pragma: no cover
            print('stone library not available, using the first-generation stones:', e, flush=True)
            _LIB.append(None)
    return _LIB[0]


def quarry(stone, px=0.0036):
    """A 2048 px block of each stone, cached; slabs are cut out of it."""
    if stone not in QUARRY:
        s = (2048, 2048)
        seed = 1000 + 37 * sorted(['proc', 'verde', 'porphyry', 'pavonazzetto', 'rosso', 'giallo',
                                   'white', 'bigio', 'bosporus', 'proc_v']).index(stone)
        lib = _library()
        if lib is not None and stone in ('porphyry', 'giallo', 'bosporus', 'rosso'):
            # third pass: these four come from the shared stone library
            QUARRY[stone] = {'porphyry': lambda: lib.imperial_porphyry(s, seed),
                             'giallo': lambda: lib.giallo_antico(s, seed),
                             'bosporus': lambda: lib.bosporus_black(s, seed),
                             'rosso': lambda: lib.iasian_red(s, seed)}[stone]()
            QUARRY[stone] = (np.asarray(QUARRY[stone][0], F), np.asarray(QUARRY[stone][1], F))
            return QUARRY[stone]
        QUARRY[stone] = {
            'proc': lambda: proconnesian(s, seed),
            'proc_v': lambda: proconnesian(s, seed, np.pi / 2 + 0.25),
            'bigio': lambda: bigio(s, seed),
            'bosporus': lambda: bosporus(s, seed),
            'verde': lambda: verde_antico(s, seed),
            'porphyry': lambda: porphyry(s, seed),
            'pavonazzetto': lambda: pavonazzetto(s, seed),
            'rosso': lambda: rosso(s, seed),
            'giallo': lambda: giallo(s, seed),
            'white': lambda: white_marble(s, seed),
        }[stone]()
    return QUARRY[stone]


def cut(stone, h, w, seed, vertical=False, mirror=False):
    """Cut an h x w pixel slab from the quarry block at a random place.
    vertical turns the block so its veins run up the slab."""
    c, m = quarry(stone)
    r = rng(seed)
    if vertical:
        c, m = np.rot90(c), np.rot90(m)
    if r.random() < 0.5:
        c, m = c[::-1], m[::-1]
    oy = int(r.random() * (c.shape[0] - h - 4))     # fractions, so the two leaves
    ox = int(r.random() * (c.shape[1] - w - 4))     # of a pair land on the same crop
    c, m = c[oy:oy + h, ox:ox + w], m[oy:oy + h, ox:ox + w]
    if mirror:
        c, m = c[:, ::-1], m[:, ::-1]
    return c, m


# ------------------------------------------------------------------ fields
def rect_dist(X, Y, x0, x1, y0, y1):
    """Distance in metres from each point to an axis-aligned rectangle."""
    dx = np.maximum(np.maximum(x0 - X, X - x1), 0)
    dy = np.maximum(np.maximum(y0 - Y, Y - y1), 0)
    return np.hypot(dx, dy)


def edge_field(h, w):
    """Distance in pixels from each texel of an h x w slab to its edge."""
    y = np.minimum(np.arange(h) + 0.5, h - 0.5 - np.arange(h)).astype(F)
    x = np.minimum(np.arange(w) + 0.5, w - 0.5 - np.arange(w)).astype(F)
    return np.minimum(y[:, None], x[None, :])


def blobs(shape, r, centre, sigma, count, rad, px):
    """Soft round drops scattered about a centre (pixel coordinates)."""
    m = np.zeros(shape, F)
    for _ in range(count):
        cy, cx = centre[0] + r.normal(0, sigma), centre[1] + r.normal(0, sigma)
        rr = r.uniform(*rad) / px
        k = int(rr * 2 + 3)
        y0, x0 = int(cy) - k, int(cx) - k
        if y0 < 0 or x0 < 0 or y0 + 2 * k >= shape[0] or x0 + 2 * k >= shape[1]:
            continue
        yy, xx = np.mgrid[y0:y0 + 2 * k, x0:x0 + 2 * k]
        d = np.hypot(yy - cy, (xx - cx) * r.uniform(0.7, 1.3))
        m[y0:y0 + 2 * k, x0:x0 + 2 * k] = np.maximum(m[y0:y0 + 2 * k, x0:x0 + 2 * k],
                                                   smooth(rr + 0.8, rr - 0.8, d))
    return m


# ------------------------------------------------------------------ export
def normal_from_height(h, px, strength=1.0, wrap=False):
    """OpenGL tangent-space normal map from a height field in metres."""
    mode = 'wrap' if wrap else 'nearest'
    dx = ndi.sobel(h, axis=1, mode=mode) / (8 * px) * strength
    dy = ndi.sobel(h, axis=0, mode=mode) / (8 * px) * strength
    n = np.stack([-dx, dy, np.ones_like(h)], -1)        # +G is up the image
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return n * 0.5 + 0.5


def ao_from_height(h, px, radius_m=0.02, gain=60.0):
    """Cheap cavity occlusion: how far a texel lies below its surroundings."""
    d = blur(h, max(1.0, radius_m / px)) - h
    return np.clip(1 - np.clip(d, 0, None) * gain, 0.25, 1)


def save(name, base, height=None, px=None, rough=None, metal=None, ao=None,
         normal=None, strength=1.0, wrap=False):
    """Write <name>_BaseColor / _Normal / _ORM PNG files."""
    os.makedirs(TEX_DIR, exist_ok=True)

    def w(img, suffix):
        a = (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)
        Image.fromarray(a).save(os.path.join(TEX_DIR, f'{name}_{suffix}.png'), compress_level=6)
    w(base, 'BaseColor')
    if normal is None and height is not None:
        normal = normal_from_height(height, px, strength, wrap)
    if normal is not None:
        w(normal, 'Normal')
    if rough is not None:
        shp = rough.shape
        if ao is None:
            ao = ao_from_height(height, px) if height is not None else np.ones(shp, F)
        if metal is None:
            metal = np.zeros(shp, F)
        w(np.stack([ao, rough, metal], -1), 'ORM')
    print('saved', name, base.shape[1], 'x', base.shape[0], flush=True)


def preview(name, arr, size=1024):
    """Small JPEG of an array in the scratch folder for visual checks."""
    d = os.environ.get('BAY_SCRATCH', TEX_DIR)
    a = (np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8)
    im = Image.fromarray(a)
    im.thumbnail((size, size), Image.LANCZOS)
    im.save(os.path.join(d, name + '.jpg'), quality=88)
