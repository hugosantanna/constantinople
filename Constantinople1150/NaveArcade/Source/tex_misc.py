"""Smaller texture sets of the nave arcade: arch soffit casing, first
cornice, aisle face of the wall, pier revetment, and the small tiling sets
(white marble, bronze, iron, silver, close-range detail maps)."""
import math
import os
import numpy as np
from scipy import ndimage as ndi

from texenv import L, T, F, TEX_DIR, check, normal_aniso, cut
from texlib import col, lerp, smooth, fbm, vnoise, blur, rng, edge_field


# =================================================================== soffit
def gen_soffit():
    """2048 x 1024 strip for one arch soffit: u along the curve (4.59 m),
    v across the 1.70 m thickness, nave edge at v = 0.  Five bands (KNOWN):
    1, 3, 5 plain, 2 and 4 carved with a running interlace (the pattern
    itself is CONJECTURE); seven slabs round the arch (KNOWN)."""
    Wd, Hd = 2048, 1024
    shape = (Hd, Wd)
    arc = math.pi * L.RISE
    pu, pv = arc / Wd, L.WALL_T / Hd
    rows, cols = T.grid(shape)
    s = (cols + 0.5) * pu                                  # metres along
    y = (Hd - rows - 0.5) * pv                             # metres across from the nave edge (v up)
    bw = L.WALL_T / 5
    bi = np.clip(np.floor(y / bw), 0, 4).astype(np.int32)
    t = y - (bi + 0.5) * bw                                # from the band centre
    carved = (bi == 1) | (bi == 3)
    marble, band = T.proconnesian(shape, 1881, 0.0)
    white, _ = T.white_marble(shape, 1882)
    low = fbm(shape, (4, 8), 5701, 4)
    mid = fbm(shape, (30, 60), 5702, 4)
    fine = fbm(shape, (300, 600), 5703, 2)
    # interlace: two ribbons crossing every 0.18 m, a rosette in each eye
    per = 0.36
    ph = 2 * math.pi * s / per + bi * 1.3
    w1 = np.abs(t - 0.092 * np.sin(ph)) / np.sqrt(1 + (0.092 * 2 * math.pi / per * np.cos(ph)) ** 2)
    w2 = np.abs(t + 0.092 * np.sin(ph)) / np.sqrt(1 + (0.092 * 2 * math.pi / per * np.cos(ph)) ** 2)
    rib = np.minimum(w1, w2)
    ribbon = smooth(0.019, 0.015, rib) * (1 - 0.6 * smooth(0.004, 0.002, rib))          # a cut line down each ribbon
    es = ((s + bi * 1.3 * per / (2 * math.pi) + per / 4) % (per / 2)) - per / 4          # from the eye centre
    rr = np.hypot(es, t)
    th = np.arctan2(t, es)
    ros = (rr < 0.050) & (rr > 0.012) & (np.cos(th * 6) * 0.5 + 0.5 > (rr / 0.050) ** 2.2) | (rr < 0.010)
    border = np.abs(t) > bw / 2 - 0.034
    tri = (np.abs(t) > bw / 2 - 0.050) & ~border & (np.abs(((s / 0.022) % 1.0) - 0.5) * 2 < (np.abs(t) - (bw / 2 - 0.050)) / 0.016)
    solid_c = np.clip(np.maximum(np.maximum(ribbon, blur(ros.astype(F), 0.8)), np.maximum(border, tri).astype(F)), 0, 1)
    solid = np.where(carved, solid_c, 1.0)
    height = np.where(carved, -0.014 + 0.014 * blur(solid_c, 0.9), 0.0)
    # joints: between bands, and seven slabs round the arch (staggered a little band to band)
    jb = smooth(0.0035, 0.0012, np.abs(np.abs(t) - bw / 2))
    stag = np.array([0.0, 0.012, -0.008, 0.015, -0.01], F)[bi]
    js = smooth(0.0036, 0.0012, np.abs(((s + stag) / (arc / 7) + 0.5) % 1.0 - 0.5) * (arc / 7))
    joint = np.maximum(jb, js)
    hol = 1 - solid
    cav = np.clip(blur(hol, 3.0) * 1.3, 0, 1)
    # colour: the plain bands are a greyer streaked marble, the carved ones fine white
    c = np.where(carved[..., None], white * col(0.97, 0.94, 0.87), marble * col(0.90, 0.86, 0.78))
    # soot: the lamp hangs under the crown; smoke has blackened the middle of the soffit for centuries
    u = s / arc
    soot = np.exp(-((u - 0.5) / 0.20) ** 2) * (0.55 + 0.45 * np.exp(-((y - L.HT) / 0.5) ** 2)) * (0.75 + 0.35 * mid)
    soot = np.clip(soot + 0.25 * smooth(-0.2, 0.7, low), 0, 1)
    plainb = ~carved
    c = c * lerp(1.0, col(0.66, 0.56, 0.44), np.clip(cav * 0.8 + 0.30 + 0.25 * plainb, 0, 1)[..., None])   # brown skin, heavier on the plain bands
    c = c * lerp(1.0, col(0.30, 0.27, 0.24), soot * 0.85)
    red = (hol > 0.45) * smooth(0.2, 0.7, fbm(shape, (6, 12), 5704, 3) + 0.2)
    c = lerp(c, col(0.055, 0.046, 0.04), smooth(0.4, 0.88, hol)[..., None])
    c = lerp(c, col(0.26, 0.10, 0.07), (red * 0.30 * (1 - soot))[..., None])
    gold = (fbm(shape, (200, 400), 5705, 3) > 0.75) & (hol < 0.4) & (cav > 0.15) & (soot < 0.5) & carved
    c = np.where(gold[..., None], col(0.78, 0.58, 0.24), c)
    c = lerp(c, col(0.06, 0.05, 0.045), joint[..., None] * 0.9)
    # a crack across one slab and a chipped edge
    r = rng(5706)
    lines = []
    for pl in T.crack_path(r, 0.62 * Wd, 20, math.pi / 2 + 0.2, 0.8 * Hd, wander=0.15, branch=0.02):
        lines.append([(min(max(p[0], 2), Wd - 3), min(max(p[1], 2), Hd - 3)) for p in pl])
    crack = np.clip(T.line_mask(shape, lines, 1, 0.55) * 2.2, 0, 1)
    c = lerp(c, col(0.06, 0.05, 0.045), crack[..., None] * 0.8)
    height = height - 0.005 * joint - 0.003 * crack + 0.0004 * fine
    rough = 0.38 + 0.12 * fine + 0.28 * cav + 0.4 * smooth(0.35, 0.8, hol) + 0.3 * soot - 0.12 * plainb * (1 - soot)
    rough = np.where(gold, 0.32, rough)
    rough = np.maximum(rough, 0.9 * np.maximum(joint, crack))
    ao = np.clip(1 - 0.75 * smooth(0.2, 0.9, cav), 0.2, 1) * (1 - 0.5 * joint)
    # the mesh steps the carved field back, so the map keeps only the fine relief there
    broad = ndi.gaussian_filter(height, 5.0)
    nrm = normal_aniso((height - 0.7 * broad).astype(F), pu, pv, 0.9)
    T.save('Soffit', c, None, None, np.clip(rough, 0.08, 1), metal=gold.astype(F) * 0.9, ao=ao, normal=nrm)
    check('soffit', c, 2048)


# =================================================================== cornice
def gen_cornice():
    """2048 x 1024, repeating every 3.2 m (eight modillions).  v follows the
    developed profile of layout.CORNICE_PROFILE.  Lower register: modillions
    carved with an ivy leaf, square leaf panels between; a row of beads; an
    upper register of upright acanthus leaning outward (KNOWN scheme,
    Salzenberg; the leaf drawing is CONJECTURE)."""
    Wd, Hd = 2048, 1024
    shape = (Hd, Wd)
    vs, dev = L.cornice_v()
    rows, cols = T.grid(shape)
    x = (cols + 0.5) / Wd * L.CORNICE_REPEAT
    v = 1 - (rows + 0.5) / Hd
    dl = v * dev                                           # metres along the developed profile
    pu, pv = L.CORNICE_REPEAT / Wd, dev / Hd
    d = [a * dev for a in vs]
    white, band = T.white_marble(shape, 1991, tile=True)
    low = fbm(shape, (4, 8), 5801, 4, tile=True)
    mid = fbm(shape, (30, 60), 5802, 4, tile=True)
    fine = fbm(shape, (300, 600), 5803, 2, tile=True)
    solid = np.ones(shape, F)
    # lower register (profile points 4..5)
    reg = (dl >= d[4]) & (dl < d[5])
    tz = (dl - d[4]) / (d[5] - d[4])                       # 0 at the wall, 1 at the bead
    k = np.floor(x / L.MOD_PITCH)
    fx = x - (k + 0.5) * L.MOD_PITCH                       # from the middle of a modillion
    onmod = np.abs(fx) < L.MOD_W / 2
    # ivy leaf on the modillion: a heart with a stalk and a rib
    lx, lz = fx / (L.MOD_W / 2), (tz - 0.52) / 0.36
    heart = (lx * lx + (lz - 0.35 * np.sqrt(np.abs(lx))) ** 2) < 0.62
    stalk = (np.abs(lx) < 0.07) & (lz < -0.5) & (tz > 0.06)
    rimm = onmod & ((np.abs(np.abs(fx) - L.MOD_W / 2) < 0.012) | (tz > 0.93) | (tz < 0.05))
    mod_s = ((heart & (np.abs(lx) > 0.05)) | stalk | rimm)
    # square panel between: a sunk square with a four-leaved flower
    gx = (x / L.MOD_PITCH) % 1.0                          # 0 at the middle of a gap? gaps centre on integers
    gxc = (gx - np.round(gx)) * L.MOD_PITCH               # metres from the gap centre
    hw = (L.MOD_PITCH - L.MOD_W) / 2 - 0.022
    px_, pz_ = gxc / hw, (tz - 0.5) / 0.40
    inpan = (np.abs(px_) < 1) & (np.abs(pz_) < 1)
    ang = np.arctan2(pz_, px_)
    rad = np.hypot(px_, pz_)
    flower = (rad < 0.95 * np.abs(np.cos(2 * ang)) ** 0.5) & (rad > 0.16) | (rad < 0.12)
    framep = inpan & (np.maximum(np.abs(px_), np.abs(pz_)) > 0.86)
    pan_s = np.where(inpan, flower | framep, True)
    solid = np.where(reg, np.where(onmod, mod_s, pan_s), solid)
    # astragal (0..3) and bead row (6..9)
    for a, b, pitch in ((d[0], d[3], 0.036), (d[6], d[9], 0.040)):
        m = (dl >= a) & (dl < b)
        bz = (dl - a) / (b - a)
        bp = (x / pitch) % 1.0
        bead = (np.hypot((bp - 0.5) * 1.25, (bz - 0.5) * 0.9) < 0.42)
        solid = np.where(m, bead, solid)
    # cymatium (10..14): upright acanthus leaves, each with a rib and three lobes a side, dark between
    cy = (dl >= d[9]) & (dl < d[14])
    cz = (dl - d[9]) / (d[14] - d[9])
    pitch = 0.10
    lp = (x / pitch) % 1.0 - 0.5
    lobes = 0.5 + 0.5 * np.cos(cz * math.pi * 6.2)
    wl = (0.47 - 0.30 * cz ** 1.6) * (0.72 + 0.28 * lobes) * smooth(1.02, 0.9, cz)
    leaf = (np.abs(lp) < wl) & (np.abs(lp) > 0.022 * (1 - cz)) & (cz > 0.03)
    eye = (np.hypot((np.abs(lp) - 0.20) * pitch, (cz % (1 / 3.1) - 0.16) * (d[14] - d[9])) < 0.0075) & (cz < 0.8)
    back = (np.abs(lp) > 0.40) & (cz > 0.45) & (np.abs(lp) < 0.5) & (cz < 0.96)             # tips of a second row behind
    solid = np.where(cy, (leaf & ~eye) | back | (cz > 0.97), solid)
    solid = blur(np.asarray(solid, F), 0.8)
    hol = 1 - solid
    cav = np.clip(blur(hol, 3.5) * 1.3, 0, 1)
    depth = np.where(reg, 0.012, np.where(cy, 0.016, 0.007))
    height = -depth * hol
    # the cymatium leaves swell outward toward their tips (also in the mesh profile)
    c = white * col(0.975, 0.945, 0.875)
    under = smooth(d[14], d[0], dl)                        # 1 low on the underside
    dirtv = np.clip(cav * 0.85 + 0.30 * smooth(-0.2, 0.7, low) + 0.30 * under + 0.25 * smooth(-0.1, 0.7, mid) * under, 0, 1)
    c = c * lerp(1.0, col(0.60, 0.52, 0.41), dirtv[..., None])
    c = lerp(c, col(0.060, 0.050, 0.042), smooth(0.4, 0.88, hol)[..., None])
    red = (hol > 0.45) * smooth(0.35, 0.9, fbm(shape, (6, 12), 5804, 3, tile=True))
    c = lerp(c, col(0.26, 0.10, 0.07), (red * 0.40)[..., None])
    flake = fbm(shape, (200, 400), 5805, 3, tile=True) * 0.5 + 0.5
    patch = smooth(0.0, 0.7, fbm(shape, (6, 12), 5806, 4, tile=True))
    gold = (flake < 0.45 * patch * (0.03 + 0.97 * smooth(0.15, 0.5, cav))) & (hol < 0.5) & (dl < d[15])
    c = np.where(gold[..., None], col(0.80, 0.60, 0.25) * (0.85 + 0.25 * fine)[..., None], c)
    # the walkway on top (17..18): dusty, scuffed, wax spilt by the lamplighters
    topm = dl >= d[17]
    c = np.where(topm[..., None], white * col(0.70, 0.64, 0.54) * (0.85 + 0.2 * mid)[..., None], c)
    wax = topm & (vnoise(shape, (60, 120), 5807, True) > 0.93)
    c = np.where(wax[..., None], col(0.78, 0.72, 0.55), c)
    rough = 0.42 + 0.13 * fine + 0.30 * cav + 0.4 * smooth(0.35, 0.8, hol) + 0.2 * under + 0.3 * topm
    rough = np.where(gold, 0.32, rough)
    height = height + 0.0004 * fine
    ao = np.clip(1 - 0.8 * smooth(0.2, 0.9, cav), 0.15, 1)
    nrm = normal_aniso(height.astype(F), pu, pv, 0.9, wrap_x=True)
    T.save('Cornice', c, None, None, np.clip(rough, 0.08, 1), metal=gold.astype(F) * 0.9, ao=ao, normal=nrm)
    check('cornice', c, 2048)


# =================================================================== aisle face
def gen_aisle_face():
    """4096 x 512, X -11.2..11.2 by Z 10.45..13.25.  CONJECTURE throughout:
    the decoration of this face is not recorded.  Kept restrained: a plain
    moulded archivolt, upright Proconnesian slabs, a plain string course,
    sooted plaster above (where the aisle vault would close against it)."""
    Wd, Hd = 4096, 512
    shape = (Hd, Wd)
    px, pz = 2 * L.PIER_X / Wd, (L.AF_Z1 - L.AF_Z0) / Hd
    rows, cols = T.grid(shape)
    X = -L.PIER_X + (cols + 0.5) * px
    Z = L.AF_Z1 - (rows + 0.5) * pz
    xs = X[0]
    ext = np.array([L.extrados(float(a)) for a in xs], F)[None, :]
    d_arch = np.full(shape, 9.0, F)
    for (xc, a, b) in L.ARCHES:
        dx, dz = X - xc, Z - L.SPRING
        rho = np.hypot(dx / a, dz / b)
        g = np.hypot(dx / (a * a), dz / (b * b)) / np.maximum(rho, 1e-6)
        d_arch = np.minimum(d_arch, np.where(dz >= 0, (rho - 1) / np.maximum(g, 1e-6), 9.0))
    dband = np.minimum(d_arch, np.where(Z >= L.SPRING, Z - L.SPRING, 9.0))
    band = (Z < ext) & (dband >= 0)
    r = rng(5901)
    base = np.zeros(shape + (3,), F)
    edge = np.full(shape, 9.0, F)
    qc, qm = T.quarry('proc_v')
    x = -L.PIER_X
    k = 0
    r0, r1 = int((L.AF_Z1 - L.CORNICE_Z0) / pz), Hd
    while x < L.PIER_X - 1e-6:
        w = r.uniform(0.95, 1.35)
        if L.PIER_X - (x + w) < 0.6:
            w = L.PIER_X - x
        c0, c1 = int(round((x + L.PIER_X) / px)), int(round((x + w + L.PIER_X) / px))
        h_, w_ = r1 - r0, c1 - c0
        oy, ox = int(r.integers(0, 2048 - h_ - 2)), int(r.integers(0, 2048 - w_ - 2))
        cc = qc[oy:oy + h_, ox:ox + w_]
        if k % 2:
            cc = cc[:, ::-1]
        base[r0:r1, c0:c1] = cc * r.uniform(0.92, 1.04)
        edge[r0:r1, c0:c1] = np.minimum(np.arange(w_)[None, :] + 0.5, w_ - 0.5 - np.arange(w_)[None, :])
        x += w
        k += 1
    white, _ = T.white_marble(shape, 1992)
    string = (Z >= L.CORNICE_Z0) & (Z < L.AISLE_FACE_Z1)
    above = Z >= L.AISLE_FACE_Z1
    base = np.where((band | string)[..., None], white, base)
    low = fbm(shape, (3, 24), 5902, 4)
    mid = fbm(shape, (20, 160), 5903, 4)
    fine = fbm(shape, (120, 960), 5904, 2)
    plaster = col(0.50, 0.44, 0.36) * (0.8 + 0.25 * mid + 0.1 * fine)[..., None]
    base = np.where(above[..., None], plaster, base)
    joint = (1 - smooth(0.3, 1.1, edge)) * ~band * ~string * ~above
    joint = np.maximum(joint, smooth(0.004, 0.0015, np.abs(Z - ext)) * (Z < L.CORNICE_Z0))
    # plain mouldings: two cut lines round the archivolt, a roll on the string course
    q = np.clip(dband / L.ARCHIVOLT, 0, 1)
    groove = band * (smooth(0.03, 0.012, np.abs(q - 0.30)) + smooth(0.03, 0.012, np.abs(q - 0.82)))
    sz = (Z - L.CORNICE_Z0) / (L.AISLE_FACE_Z1 - L.CORNICE_Z0)
    height = -0.004 * groove - 0.005 * joint + np.where(string, 0.006 * np.sin(np.clip(sz, 0, 1) * math.pi) ** 0.6, 0) - 0.004 * above
    streak = smooth(0.0, 0.8, fbm(shape, (2, 400), 5905, 3))
    soot = np.clip(0.35 + 0.35 * smooth(11.0, 12.6, Z) + 0.3 * low + 0.35 * streak * smooth(12.6, 11.2, Z) * (Z < 12.45), 0, 1)
    c = base * col(0.97, 0.94, 0.88)
    c = c * lerp(1.0, col(0.50, 0.43, 0.34), soot * 0.8)
    c = lerp(c, col(0.07, 0.06, 0.05), np.clip(joint + groove * 0.5, 0, 1)[..., None] * 0.85)
    lines = []
    for (x0, ang, ln) in ((-4.6, 1.3, 0.9), (4.9, 1.8, 1.1), (0.1, 1.5, 0.7)):
        for pl in T.crack_path(r, (x0 + L.PIER_X) / px, (L.AF_Z1 - 12.28) / pz, -ang, ln / pz, wander=0.16):
            lines.append([(min(max(p[0], 2), Wd - 3), min(max(p[1], 2), Hd - 3)) for p in pl])
    crack = np.clip(T.line_mask(shape, lines, 1, 0.5) * 2.2, 0, 1)
    c = lerp(c, col(0.07, 0.06, 0.05), crack[..., None] * 0.8)
    height = height - 0.003 * crack + 0.0005 * fine
    rough = 0.30 + 0.10 * fine + 0.45 * soot + 0.3 * above
    rough = np.maximum(rough, 0.9 * np.maximum(joint, crack))
    T.save('AisleFace', c, None, None, np.clip(rough, 0.08, 1), ao=T.ao_from_height(height, pz), normal=normal_aniso(height.astype(F), px, pz))
    check('aisleface', c, 4096)


# =================================================================== pier
def gen_pier():
    """2048 x 4096: the revetment of a pier stub unrolled (7.0 m by 12.45 m).
    Nave-side sequence after Salzenberg (see layout.pier_slabs)."""
    Wd, Hd = 2048, 4096
    shape = (Hd, Wd)
    px, pz = L.PIER_DEV / Wd, L.PIER_H / Hd
    base = np.zeros(shape + (3,), F)
    vein = np.zeros(shape, F)
    edge = np.zeros(shape, F)
    hadd = np.zeros(shape, F)
    radd = np.zeros(shape, F)
    metal = np.zeros(shape, F)
    gap = np.zeros(shape, F)
    r = rng(1989)
    cracks, stains = [], []
    rows, cols = T.grid(shape)
    Xw = (cols + 0.5) * px
    Zw = L.PIER_H - (rows + 0.5) * pz
    del rows, cols
    for s in L.pier_slabs():
        c0 = max(0, round(s['x0'] / px)); c1 = min(Wd, round(s['x1'] / px))
        r0 = max(0, round((L.PIER_H - s['z1']) / pz)); r1 = min(Hd, round((L.PIER_H - s['z0']) / pz))
        h, w = r1 - r0, c1 - c0
        if h <= 0 or w <= 0:
            continue
        sl = (slice(r0, r1), slice(c0, c1))
        sr = rng(s['seed'])
        kind, stone = s['kind'], s['stone']
        e = edge_field(h, w)
        hh = np.zeros((h, w), F)
        if stone in ('framed_porphyry', 'framed_verde'):
            # a framed panel: white margin, a red Iasian border, the precious stone in the middle
            c, m = cut('white', h, w, s['seed'])
            c = c.copy()
            b1, b2 = int(0.035 / px), int(0.115 / px)
            cb, mb = cut('iasian', h, w, s['seed'] + 1, vertical=True)
            ci, mi = cut('porphyry2' if stone == 'framed_porphyry' else 'verde', h, w, s['seed'] + 2)
            inner1 = e > b1
            inner2 = e > b2
            c = np.where(inner1[..., None], cb, c)
            c = np.where(inner2[..., None], ci, c)
            m = np.where(inner2, mi, np.where(inner1, mb, m))
            line = (np.abs(e - b1) < 0.8) | (np.abs(e - b2) < 0.8)
            hh -= 0.004 * line
            c = np.where(line[..., None], c * 0.25, c)
        elif s['pair']:
            c, m = cut(stone, h, w, 1989 * 31 + s['pair'], vertical=True)
            if s['mirror']:
                c, m = c[:, ::-1], m[:, ::-1]
        else:
            c, m = cut(stone, h, w, s['seed'], vertical=s['vv'])
        c = c * (np.array([1 + sr.normal(0, 0.012), 1.0, 1 + sr.normal(0, 0.015)], F) * s['tone'])
        if kind == 'fillet':
            n = max(h, w)
            tooth = ((np.arange(n) + sr.integers(0, 11)) % 11) < 6
            tooth = tooth[:, None] if h > w else tooth[None, :]
            notch = np.broadcast_to(~tooth, (h, w)) & (e > 1.2)
            nz = vnoise((h, w), (max(1, h // 3), max(1, w // 3)), s['seed'])
            red = lerp(c * 0.45, col(0.50, 0.13, 0.08), smooth(0.35, 0.75, nz)[..., None])
            gold = nz > 0.80
            red = np.where(gold[..., None], col(0.85, 0.63, 0.25), red)
            c = np.where(notch[..., None], red, c)
            hh = np.where(notch, -0.006, 0.0)
            metal[sl] = (notch & gold).astype(F)
            radd[sl] = 0.14
        if kind in ('plinth', 'band'):
            zz = np.linspace(1, 0, h, dtype=F)[:, None]
            roll = np.sin(np.clip((zz - 0.55) / 0.45, 0, 1) * math.pi)
            hh = hh + 0.010 * roll - 0.006 * smooth(0.50, 0.56, zz) * (1 - smooth(0.56, 0.62, zz))
            radd[sl] = 0.10
        if kind == 'respond_base':
            # flat mouldings ranging with the column bases
            zz = np.linspace(s['z1'], s['z0'], h, dtype=F)[:, None]
            prof = (0.010 * smooth(L.PLINTH_H + 0.02, L.PLINTH_H - 0.02, zz)
                    + 0.014 * np.exp(-((zz - 0.62) / 0.16) ** 2) + 0.008 * np.exp(-((zz - 0.98) / 0.07) ** 2)
                    - 0.006 * np.exp(-((zz - 0.84) / 0.05) ** 2))
            hh = hh + prof * np.ones((1, w), F)
            radd[sl] = 0.10
        if kind == 'respond_cap':
            # the capital in low relief: flat leaves and two flat scrolls
            yy, xx = np.mgrid[0:h, 0:w].astype(F)
            u, v = (xx + 0.5) / w - 0.5, 1 - (yy + 0.5) / h
            lp = (u * 9) % 1.0 - 0.5
            wl = (0.46 - 0.3 * ((v % 0.42) / 0.42) ** 1.4)
            leafs = (np.abs(lp) < wl) & (np.abs(lp) > 0.03) & (v < 0.80) & (v > 0.04)
            rr = np.hypot((np.abs(u) - 0.36) * w * px, (v - 0.74) * h * pz)
            th = np.arctan2((v - 0.74) * h * pz, (np.abs(u) - 0.36) * w * px)
            scr = (rr < 0.13) & (np.abs(((rr / 0.052 - th / (2 * math.pi)) % 1.0) - 0.5) > 0.2)
            top = v > 0.86
            sol = blur((leafs | scr | top).astype(F), 0.8)
            hh = hh - 0.010 * (1 - sol)
            c = lerp(c, c * col(0.35, 0.30, 0.26), (1 - sol)[..., None] * 0.9)
            radd[sl] = 0.15
        if s['state'] == 'slipped':
            dd = int(sr.integers(3, 6))
            c = np.concatenate([c[:dd] * 0, c[:-dd]], 0)
            m = np.concatenate([m[:dd] * 0, m[:-dd]], 0)
            e = np.concatenate([np.zeros((dd, w), F), edge_field(h - dd, w)], 0)
            gap[r0:r0 + dd, c0:c1] = 1
        if s['state'] == 'cracked':
            x = c0 + sr.uniform(0.25, 0.75) * w
            for ln in T.crack_path(sr, x, r0 + 1, math.pi / 2 + sr.normal(0, 0.25), h * sr.uniform(0.6, 1.2), wander=0.18):
                cracks.append([(min(max(p[0], c0 + 1), c1 - 2), min(max(p[1], r0 + 1), r1 - 2)) for p in ln])
        base[sl], vein[sl], edge[sl], hadd[sl] = c, m, e, hh
        if kind in ('panel', 'run') and sr.random() < 0.22 and h > 100:
            stains.append((c0 + sr.uniform(0.15, 0.85) * w, r0, sr.uniform(0.25, 1.0) / pz, sr.uniform(0.012, 0.03) / px, sr.random() < 0.3))
    crack = np.clip(T.line_mask(shape, cracks, 1, 0.5) * 2.2, 0, 1)
    low = fbm(shape, (8, 4), 5951, 4)
    mid = fbm(shape, (48, 24), 5952, 4)
    fine = fbm(shape, (600, 300), 5953, 3)
    streak = smooth(-0.1, 0.7, fbm(shape, (3, 180), 5954, 3))
    reach = 0.35 + 0.65 * smooth(2.1, 0.2, Zw)
    chip = smooth(0.40, 0.8, fbm(shape, (180, 90), 5955, 3)) * smooth(0.0, 0.5, fbm(shape, (32, 16), 5956, 3))
    de = edge + 0.7 * fbm(shape, (800, 400), 5957, 2) - chip * 7.0 * reach
    joint = 1 - smooth(0.35, 1.25, de)
    chipm = smooth(0.2, 1.0, chip * reach) * (1 - smooth(1.0, 6.0, de)) * (1 - joint)
    height = hadd - 0.003 * (1 - smooth(0.0, 4.5, de)) ** 2 - 0.008 * joint - 0.03 * gap - 0.003 * crack
    foot = np.exp(-Zw / 0.30) * (0.75 + 0.5 * mid)
    ledge = np.zeros(shape, F)
    for z in (1.52, 2.02, 4.52, 5.02, 7.30, 7.80, 10.90, 11.40, 0.32):
        ledge += np.exp(-np.clip(z - Zw, 0, 9) / (0.10 + 0.5 * streak)) * (Zw < z) * 0.5
    soot = smooth(5.0, 12.0, Zw) * (0.30 + 0.3 * low)
    film = 0.30 * smooth(-0.3, 0.7, low) + 0.20 * smooth(-0.2, 0.8, mid)
    dirt = np.clip(foot + ledge * (0.5 + 0.5 * streak) + soot + film, 0, 1)
    grease = np.exp(-((Zw - 1.25) / 0.38) ** 2) * smooth(0.0, 0.7, fbm(shape, (20, 10), 5958, 3))
    base = base * col(0.985, 0.96, 0.915)
    base = lerp(base, lerp(base, col(0.80, 0.78, 0.72), 0.75), chipm)
    base = lerp(base, col(0.12, 0.105, 0.09), np.clip(joint, 0, 1))
    base = lerp(base, col(0.03, 0.03, 0.03), gap)
    base = lerp(base, col(0.10, 0.09, 0.08), crack * 0.75)
    base = base * lerp(1.0, col(0.50, 0.42, 0.33), dirt * 0.72)
    base = base * lerp(1.0, col(0.72, 0.62, 0.50), grease * 0.5)
    rough = 0.17 + radd + 0.10 * smooth(-0.3, 0.6, mid) + 0.06 * fine + 0.05 * vein + 0.50 * dirt - 0.07 * grease + 0.25 * chipm
    rough = np.maximum(rough, 0.95 * joint)
    rough = np.maximum(rough, 0.9 * crack)
    for (cx, cy, ln, wd, green) in stains:
        x0, x1 = int(max(0, cx - 4 * wd)), int(min(Wd, cx + 4 * wd))
        y0, y1 = int(cy), int(min(Hd, cy + ln))
        if x1 - x0 < 2 or y1 - y0 < 2:
            continue
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(F)
        t = (yy - y0) / ln
        m = np.exp(-((xx - cx) / (wd * (0.6 + 1.6 * t))) ** 2) * (1 - t) ** 1.2 * (0.55 + 0.45 * streak[y0:y1, x0:x1]) * 0.75
        tint = col(0.30, 0.50, 0.40) if green else col(0.50, 0.25, 0.10)
        base[y0:y1, x0:x1] = lerp(base[y0:y1, x0:x1], base[y0:y1, x0:x1] * 0.5 + tint * 0.5, m)
        rough[y0:y1, x0:x1] += 0.35 * m
    height += 0.0005 * fbm(shape, (40, 20), 5959, 3) + 0.00008 * fine
    ao = T.ao_from_height(height, pz) * lerp(1.0, 0.6, np.exp(-Zw / 0.08))
    T.save('Pier', base, None, None, np.clip(rough, 0.07, 1), metal=metal, ao=ao, normal=normal_aniso(height.astype(F), px, pz))
    check('pier', base, 2400)


# =================================================================== small sets
def gen_small():
    """White marble, bronze and iron come from the approved generators of
    the south aisle bay (written into this asset's own Textures folder);
    silver for the lamp dishes is made here."""
    import tex_small
    import tex_detail
    tex_small.gen_small()
    tex_detail.gen_detail()
    for junk in ('TesseraDetail_Normal.png',):
        p = os.path.join(TEX_DIR, junk)
        if os.path.exists(p):
            os.remove(p)
    for f in os.listdir(TEX_DIR):                         # check pictures the bay scripts drop beside the maps
        if f.endswith('.jpg'):
            os.remove(os.path.join(TEX_DIR, f))
    s = (512, 512)
    low = fbm(s, 5, 641, 4, tile=True)
    mid = fbm(s, 24, 642, 4, tile=True)
    hammer = fbm(s, 16, 643, 2, tile=True)
    tarn = smooth(0.05, 0.75, low * 0.6 + mid * 0.7)                      # black sulphide tarnish and lamp soot
    rub = smooth(0.3, 0.7, hammer + 0.3 * mid) * (1 - tarn)
    c = lerp(col(0.62, 0.60, 0.56), col(0.46, 0.44, 0.40), smooth(-0.5, 0.5, mid)[..., None])
    c = lerp(c, col(0.80, 0.79, 0.76), rub[..., None] * 0.5)
    c = lerp(c, lerp(col(0.10, 0.09, 0.08), col(0.20, 0.16, 0.11), vnoise(s, 60, 644, True)[..., None]), tarn[..., None] * 0.85)
    rough = 0.30 - 0.12 * rub + 0.45 * tarn + 0.08 * mid
    metal = 1 - 0.7 * tarn
    h = 0.0009 * hammer + 0.0002 * fbm(s, 150, 645, 2, tile=True)
    T.save('Silver', c, h, 0.5 / 512, np.clip(rough, 0.12, 1), metal=metal, wrap=True)


if __name__ == '__main__':
    import sys
    for n in sys.argv[1:]:
        globals()['gen_' + n]()
